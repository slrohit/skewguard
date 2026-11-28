#!/usr/bin/env python3
"""Dependency-free structural validation for the SkewGuard repository."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL_DIR = ROOT / "skills" / "version-skew-safety"
SKILL_FILE = SKILL_DIR / "SKILL.md"
EVALS_FILE = SKILL_DIR / "evals" / "evals.json"
PLUGIN_FILE = ROOT / ".claude-plugin" / "plugin.json"


def fail(message: str) -> None:
    print(f"FAIL: {message}", file=sys.stderr)
    raise SystemExit(1)


def require(condition: bool, message: str) -> None:
    if not condition:
        fail(message)


def parse_frontmatter(path: Path) -> tuple[dict[str, str], str]:
    content = path.read_text(encoding="utf-8")
    parts = content.split("---", 2)
    require(len(parts) == 3 and parts[0].strip() == "", "SKILL.md must start with YAML frontmatter")
    raw = parts[1]
    values: dict[str, str] = {}
    for line in raw.splitlines():
        if not line.strip() or line.lstrip().startswith("#") or line[:1].isspace():
            continue
        match = re.match(r"^([a-zA-Z0-9_-]+):\s*(.*?)\s*$", line)
        if match:
            values[match.group(1)] = match.group(2).strip().strip("\"'")
    return values, parts[2]


def main() -> None:
    for path in (SKILL_FILE, EVALS_FILE, PLUGIN_FILE):
        require(path.is_file(), f"missing required file: {path.relative_to(ROOT)}")

    metadata, body = parse_frontmatter(SKILL_FILE)
    skill_name = metadata.get("name", "")
    description = metadata.get("description", "")
    require(skill_name == SKILL_DIR.name, "frontmatter name must match the skill directory")
    require(bool(re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", skill_name)), "skill name must be kebab-case")
    require(1 <= len(description) <= 1024, "description must be 1..1024 characters")
    require(len(SKILL_FILE.read_text(encoding="utf-8").splitlines()) <= 500, "SKILL.md must stay under 500 lines")

    for reference in re.findall(r"references/([a-zA-Z0-9_.-]+\.md)", body):
        require((SKILL_DIR / "references" / reference).is_file(), f"missing referenced file: {reference}")

    plugin = json.loads(PLUGIN_FILE.read_text(encoding="utf-8"))
    require(plugin.get("name") == "skewguard", "plugin name mismatch")
    require(bool(plugin.get("version")), "plugin version is required")

    suite = json.loads(EVALS_FILE.read_text(encoding="utf-8"))
    require(suite.get("skill_name") == skill_name, "eval skill_name must match SKILL.md")
    cases = suite.get("evals")
    require(isinstance(cases, list) and len(cases) >= 5, "at least five eval cases are required")
    ids: set[str] = set()
    negative_controls = 0
    for case in cases:
        case_id = str(case.get("id", ""))
        require(bool(case_id), "every eval needs an id")
        require(case_id not in ids, f"duplicate eval id: {case_id}")
        ids.add(case_id)
        require(bool(case.get("prompt")), f"eval {case_id} needs a prompt")
        require(bool(case.get("expected_output")), f"eval {case_id} needs expected_output")
        require(bool(case.get("assertions")), f"eval {case_id} needs assertions")
        require(case.get("side_effect_level", "local-only") in {"static", "local-only"},
                f"eval {case_id} must not use a live side-effect level")
        if case.get("should_trigger") is False:
            negative_controls += 1
        for fixture in case.get("files", []):
            fixture_path = SKILL_DIR / "evals" / fixture
            require(fixture_path.is_file(), f"eval {case_id} references missing fixture: {fixture}")

    require(negative_controls >= 1, "at least one negative trigger control is required")
    require("UNKNOWN" in body and "rollback" in body.lower(), "skill must address unknowns and rollback")
    require((ROOT / "benchmarks" / "protocol.md").is_file(), "benchmark protocol is required")
    require((ROOT / "benchmarks" / "RESULTS.md").is_file(), "benchmark results status is required")

    print("PASS: required files, skill metadata, references, plugin manifest and evaluation fixtures are valid")
    print(f"PASS: {len(cases)} evaluation cases ({negative_controls} negative control)")
    print("NOTE: this is structural validation only; it does not prove the agent follows the skill correctly.")


if __name__ == "__main__":
    main()
