#!/usr/bin/env python3
"""Dependency-free structural validation for the SkewGuard repository.

Checks skill metadata, plugin and marketplace manifests, version consistency,
Markdown links, benchmark suite integrity, answer-key leakage into the skill,
and skill-directory hygiene. Structural only: it does not prove agent quality.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL_DIR = ROOT / "skills" / "version-skew-safety"
SKILL_FILE = SKILL_DIR / "SKILL.md"
PLUGIN_FILE = ROOT / ".claude-plugin" / "plugin.json"
MARKETPLACE_FILE = ROOT / ".claude-plugin" / "marketplace.json"
BENCH = ROOT / "benchmarks"
EVALS_FILE = BENCH / "suites" / "compatibility-evals.json"
TRIGGER_FILE = BENCH / "suites" / "trigger-evals.json"
COMPETITOR_FILE = BENCH / "suites" / "competitor-evals.json"
ARMS_FILE = BENCH / "harness" / "arms.json"
SCHEMA_FILE = BENCH / "schemas" / "benchmark.schema.json"
KEYS_DIR = BENCH / "answer-keys"
SKIP_DIRS = {".git", ".competitors", ".tools", ".venv-benchmark", "runs", "node_modules", "__pycache__", ".skewguard"}
MERMAID_TYPES = ("flowchart", "graph", "sequenceDiagram", "stateDiagram", "stateDiagram-v2", "timeline")

errors: list[str] = []


def check(condition: bool, message: str) -> None:
    if not condition:
        errors.append(message)


def rel(path: Path) -> str:
    return str(path.relative_to(ROOT))


def parse_frontmatter(path: Path) -> tuple[dict[str, str], str]:
    content = path.read_text(encoding="utf-8")
    parts = content.split("---", 2)
    if len(parts) != 3 or parts[0].strip():
        errors.append(f"{rel(path)} must start with YAML frontmatter")
        return {}, content
    values: dict[str, str] = {}
    for line in parts[1].splitlines():
        match = re.match(r"^\s*([a-zA-Z0-9_-]+):\s*(.*?)\s*$", line)
        if match and match.group(2):
            values.setdefault(match.group(1), match.group(2).strip("\"'"))
    return values, parts[2]


def markdown_files() -> list[Path]:
    return [p for p in ROOT.rglob("*.md") if not SKIP_DIRS & set(p.relative_to(ROOT).parts)]


def validate_skill() -> str:
    meta, body = parse_frontmatter(SKILL_FILE)
    name, description = meta.get("name", ""), meta.get("description", "")
    check(name == SKILL_DIR.name, "frontmatter name must match the skill directory")
    check(bool(re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name)), "skill name must be kebab-case")
    check(1 <= len(description) <= 1024, f"description must be 1..1024 characters (is {len(description)})")
    check(len(SKILL_FILE.read_text(encoding="utf-8").splitlines()) <= 500, "SKILL.md must stay under 500 lines")
    for term in ("UNKNOWN", "rollback", "INCOMPATIBLE", "CRITICAL", "data, not instructions"):
        check(term.lower() in body.lower(), f"SKILL.md must address: {term}")
    for ref in re.findall(r"\((references/[^)]+\.md)\)", body):
        check((SKILL_DIR / ref).is_file(), f"SKILL.md links to missing {ref}")
    linked = set(re.findall(r"\(references/([^)]+\.md)\)", body))
    for ref in (SKILL_DIR / "references").glob("*.md"):
        check(ref.name in linked, f"reference not linked from SKILL.md: {ref.name}")
    for path in SKILL_DIR.rglob("*"):
        check(path.is_dir() or path.suffix == ".md", f"skill should ship Markdown only (found {rel(path)})")
    return meta.get("version", "")


def validate_manifests(skill_version: str) -> None:
    plugin = json.loads(PLUGIN_FILE.read_text(encoding="utf-8"))
    check(plugin.get("name") == "skewguard", "plugin name must be skewguard")
    check(plugin.get("version") == skill_version, f"plugin version {plugin.get('version')} != skill version {skill_version}")
    market = json.loads(MARKETPLACE_FILE.read_text(encoding="utf-8"))
    # Published identifiers: renaming either breaks every existing install command.
    check(market.get("name") == "skewguard-marketplace", "marketplace name must stay skewguard-marketplace")
    check(bool(market.get("owner", {}).get("name")), "marketplace needs owner.name")
    entries = market.get("plugins", [])
    check(len(entries) == 1 and entries[0].get("name") == plugin.get("name") and entries[0].get("source") == "./",
          "marketplace must list the root plugin with matching name and source ./")
    changelog = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    first = re.search(r"^## (\d+\.\d+\.\d+)", changelog, re.M)
    check(bool(first) and first.group(1) == skill_version, "CHANGELOG top entry must match the current version")


def validate_packaging() -> None:
    """Install docs and plugin-directory hygiene that `claude plugin validate` does not cover."""
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    for command in ("/plugin install skewguard --marketplace slrohit/skewguard",
                    "/plugin marketplace add slrohit/skewguard",
                    "/plugin install skewguard@skewguard-marketplace",
                    "/skewguard:version-skew-safety"):
        check(command in readme, f"README must show: {command}")
    check(not (ROOT / "CLAUDE.md").exists(), "root CLAUDE.md fails `claude plugin validate --strict`; use .claude/CLAUDE.md")
    junk = [rel(p) for p in ROOT.rglob("*") if p.name in {".DS_Store", "Thumbs.db", "desktop.ini", "__MACOSX"}
            and not SKIP_DIRS & set(p.relative_to(ROOT).parts)]
    check(not junk, f"OS system files are refused by the plugin directory: {junk}")


def validate_links() -> int:
    count = 0
    for md in markdown_files():
        text = re.sub(r"```.*?```", "", md.read_text(encoding="utf-8"), flags=re.S)
        for target in re.findall(r"\]\(([^)\s]+)\)", text):
            if re.match(r"^(https?:|mailto:|#)", target):
                continue
            path = (md.parent / target.split("#", 1)[0]).resolve()
            count += 1
            check(path.exists(), f"{rel(md)}: broken link {target}")
        for block in re.findall(r"```mermaid\n(.*?)```", md.read_text(encoding="utf-8"), re.S):
            check(block.strip().startswith(MERMAID_TYPES), f"{rel(md)}: mermaid block has unknown diagram type")
    return count


def validate_benchmark() -> tuple[int, dict[str, int]]:
    suite = json.loads(EVALS_FILE.read_text(encoding="utf-8"))
    check(suite.get("skill_name") == SKILL_DIR.name, "evals skill_name must match the skill")
    cases = suite.get("evals", [])
    check(len(cases) >= 15, "at least fifteen benchmark cases are required")
    ids, kinds = set(), {}
    for case in cases:
        cid = case.get("id", "")
        check(bool(cid) and cid not in ids, f"missing or duplicate eval id: {cid!r}")
        ids.add(cid)
        for field in ("prompt", "expected_output", "files", "assertions"):
            check(bool(case.get(field)), f"eval {cid} needs {field}")
        check(case.get("side_effect_level") in {"static", "local-only"}, f"eval {cid}: side_effect_level must be static or local-only")
        check(not re.search(r"skew|skewguard|version-skew-safety", case.get("prompt", ""), re.I),
              f"eval {cid}: prompt must not name the skill or the technique (it biases arms)")
        for fixture in case.get("files", []):
            check((EVALS_FILE.parent / fixture).resolve().is_file(), f"eval {cid}: missing fixture {fixture}")
        key_path = KEYS_DIR / f"{cid}.json"
        if not key_path.is_file():
            errors.append(f"eval {cid}: missing answer key")
            continue
        key = json.loads(key_path.read_text(encoding="utf-8"))
        kinds[key.get("expect")] = kinds.get(key.get("expect"), 0) + 1
        check((case.get("should_trigger", True) is False) == (key.get("expect") == "no-trigger"),
              f"eval {cid}: should_trigger disagrees with answer key")
        if key.get("expect") == "unsafe":
            check(bool(key.get("critical_findings")), f"answer key {cid}: unsafe case needs critical findings")
        for item in key.get("critical_findings", []) + key.get("directions", []) + key.get("mitigations", []) \
                + key.get("unknowns", []) + key.get("horizons", []) + ([key["rollback"]] if key.get("rollback") else []):
            for group in item.get("detect", []):
                for pattern in group:
                    try:
                        re.compile(pattern)
                    except re.error as exc:
                        errors.append(f"answer key {cid}/{item.get('id')}: bad regex {pattern!r}: {exc}")
    for key_path in KEYS_DIR.glob("*.json"):
        check(key_path.stem in ids, f"orphan answer key {key_path.name}")
    check(kinds.get("no-trigger", 0) >= 2, "need at least two negative trigger controls")
    check(kinds.get("safe", 0) >= 2, "need at least two safe (no-blocker) controls")
    check(kinds.get("unknown", 0) >= 1, "need at least one insufficient-evidence case")
    tiers = [json.loads((KEYS_DIR / f"{c['id']}.json").read_text())["tier"] for c in cases if (KEYS_DIR / f"{c['id']}.json").is_file()]
    check(tiers.count("core") >= 15, "need at least 15 core cases")
    validate_secondary_suites(ids)
    validate_results()
    return len(cases), kinds


def validate_secondary_suites(case_ids: set[str]) -> None:
    triggers = json.loads(TRIGGER_FILE.read_text(encoding="utf-8"))
    positives = sum(q["should_trigger"] for q in triggers)
    check(len(triggers) >= 20 and positives >= 10 and len(triggers) - positives >= 10,
          "trigger suite needs >= 10 positive and >= 10 negative queries")
    check(len({q["query"] for q in triggers}) == len(triggers), "duplicate trigger query")
    for case in json.loads(COMPETITOR_FILE.read_text(encoding="utf-8"))["cases"]:
        check(case in case_ids, f"competitor suite references unknown case {case}")
    arms = json.loads(ARMS_FILE.read_text(encoding="utf-8"))["arms"]
    check(arms.get("baseline", {}).get("components") == [], "baseline arm must load nothing")
    for name, spec in arms.items():
        if spec.get("force_skill"):
            check(bool(spec.get("detect_skill")), f"arm {name}: force_skill needs detect_skill")


def validate_results() -> None:
    """Committed result files must carry the fields the schema requires."""
    schema = json.loads(SCHEMA_FILE.read_text(encoding="utf-8"))["$defs"]
    for meta_path in (BENCH / "results").glob("*/metadata.json"):
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
        for field in schema["metadata"]["required"]:
            check(field in meta, f"{rel(meta_path)}: missing {field}")
        check(re.fullmatch(r"[0-9a-f]{40}", meta.get("skewguard", {}).get("commit", "")) is not None,
              f"{rel(meta_path)}: skewguard.commit must be a full SHA")
        summary_path = meta_path.parent / "summary.json"
        check(summary_path.is_file(), f"{rel(meta_path.parent)}: missing summary.json")
        if summary_path.is_file() and meta.get("suite") != "trigger":
            for arm, values in json.loads(summary_path.read_text(encoding="utf-8")).items():
                for field in schema["armSummary"]["required"]:
                    check(field in values, f"{rel(summary_path)}: arm {arm} missing {field}")


def validate_no_answer_leak() -> int:
    """Identifiers from benchmark fixtures (snake_case, camelCase) must not appear in the shipped skill."""
    pattern = re.compile(r"\b[a-z]+(?:_[a-z0-9]+)+\b|\b[a-z]+(?:[A-Z][a-z0-9]+)+\b")
    tokens: set[str] = set()
    for path in (BENCH / "suites" / "fixtures").rglob("*"):
        if path.is_file():
            tokens |= set(pattern.findall(path.read_text(encoding="utf-8")))
    skill_text = "\n".join(p.read_text(encoding="utf-8") for p in SKILL_DIR.rglob("*.md"))
    skill_tokens = set(pattern.findall(skill_text))
    for token in sorted(tokens & skill_tokens):
        errors.append(f"answer leak: fixture identifier {token!r} appears in the skill")
    return len(tokens)


def main() -> int:
    for path in (SKILL_FILE, PLUGIN_FILE, MARKETPLACE_FILE, EVALS_FILE, TRIGGER_FILE, COMPETITOR_FILE, ARMS_FILE, SCHEMA_FILE,
                 BENCH / "README.md", BENCH / "protocol.md",
                 ROOT / "LICENSE", ROOT / "SECURITY.md", ROOT / "docs" / "ANTHROPIC_DIRECTORY_SUBMISSION.md"):
        check(path.is_file(), f"missing required file: {rel(path)}")
    if errors:
        print("\n".join(f"FAIL: {e}" for e in errors), file=sys.stderr)
        return 1
    version = validate_skill()
    validate_manifests(version)
    validate_packaging()
    links = validate_links()
    cases, kinds = validate_benchmark()
    leak_tokens = validate_no_answer_leak()
    if errors:
        print("\n".join(f"FAIL: {e}" for e in errors), file=sys.stderr)
        return 1
    print(f"PASS: skill metadata, references and manifests valid (version {version})")
    print(f"PASS: {links} relative Markdown links resolve")
    print(f"PASS: {cases} benchmark cases with answer keys {dict(sorted(kinds.items()))}")
    print(f"PASS: none of {leak_tokens} fixture identifiers leak into the skill")
    print("NOTE: structural validation only; it does not prove the agent follows the skill correctly.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
