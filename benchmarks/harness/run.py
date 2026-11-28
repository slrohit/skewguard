#!/usr/bin/env python3
"""Suite A runner: SkewGuard compatibility benchmark against Claude Code.

One fresh temporary git workspace and one fresh CLAUDE_CONFIG_DIR per run. The
skill under test is staged from `git archive <commit>` so every run in a
benchmark tests the same immutable snapshot.

  python3 benchmarks/harness/run.py --dry-run --tier core
  python3 benchmarks/harness/run.py --arms baseline skewguard --tier core --reps 3 --budget-usd 40
  python3 benchmarks/harness/run.py --suite competitor --arms ecc mattpocock ponytail superpowers superpowers+skewguard --reps 3

Auth: isolated runs have no login. Export ANTHROPIC_API_KEY, or CLAUDE_CODE_OAUTH_TOKEN from `claude setup-token`.
"""

from __future__ import annotations

import argparse
import hashlib
import io
import json
import os
import platform
import random
import shutil
import subprocess
import sys
import tarfile
import tempfile
import threading
from concurrent.futures import ThreadPoolExecutor
import time
from datetime import datetime, timezone
from pathlib import Path

HARNESS = Path(__file__).resolve().parent
BENCH = HARNESS.parent
ROOT = BENCH.parent
SUITES = BENCH / "suites"
sys.path.insert(0, str(HARNESS))
import score  # noqa: E402

HARNESS_VERSION = "0.3.0"
ALLOWED_TOOLS = ["Read", "Glob", "Grep", "Write", "Edit", "TodoWrite", "Skill"]
# --allowedTools only pre-approves; settings can still allow more. Deny explicitly.
DISALLOWED_TOOLS = ["Bash", "Agent", "Task", "WebFetch", "WebSearch", "NotebookEdit"]
ALLOWED_NEW_FILES = ("assessment.md", ".skewguard/")
AUTH_VARS = ("ANTHROPIC_API_KEY", "CLAUDE_CODE_OAUTH_TOKEN")


def isolated_env(config_dir: Path | None) -> dict[str, str]:
    """Environment for a nested `claude -p`, optionally with a fresh config directory."""
    env = {k: v for k, v in os.environ.items() if k != "CLAUDECODE"}
    if config_dir is not None:
        env["CLAUDE_CONFIG_DIR"] = str(config_dir)
    return env


def require_auth() -> None:
    if not any(os.environ.get(v) for v in AUTH_VARS):
        sys.exit("isolated runs have no login: export ANTHROPIC_API_KEY or CLAUDE_CODE_OAUTH_TOKEN (run `claude setup-token`).")


# ---------- helpers ----------

def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def git(args: list[str], cwd: Path, binary: bool = False):
    env = {**os.environ, "GIT_AUTHOR_NAME": "bench", "GIT_AUTHOR_EMAIL": "bench@localhost",
           "GIT_COMMITTER_NAME": "bench", "GIT_COMMITTER_EMAIL": "bench@localhost"}
    out = subprocess.run(["git", *args], cwd=cwd, env=env, check=True, capture_output=True, text=not binary).stdout
    return out if binary else out.strip()


def head_commit(path: Path) -> str:
    try:
        return git(["rev-parse", "HEAD"], path)
    except (subprocess.CalledProcessError, FileNotFoundError, NotADirectoryError):
        return "unknown (not a git checkout)"


# ---------- snapshot and arm staging ----------

def freeze_snapshot(ref: str, allow_dirty: bool) -> dict:
    dirty = git(["status", "--porcelain", "--", "skills", ".claude-plugin"], ROOT)
    if dirty and not allow_dirty:
        sys.exit(f"skill or manifest has uncommitted changes; commit them first so the benchmark tests one snapshot:\n{dirty}")
    commit = git(["rev-parse", ref], ROOT)
    plugin = json.loads(git(["show", f"{commit}:.claude-plugin/plugin.json"], ROOT))
    skill_md = git(["show", f"{commit}:skills/version-skew-safety/SKILL.md"], ROOT)
    version = next((line.split(":", 1)[1].strip().strip('"') for line in skill_md.splitlines() if line.strip().startswith("version:")), None)
    return {"commit": commit, "plugin_version": plugin.get("version"), "skill_version": version,
            "skill_sha256": hashlib.sha256(skill_md.encode()).hexdigest(), "dirty_allowed": bool(dirty)}


def extract_snapshot(commit: str, dest: Path) -> None:
    """Only the shipped plugin (manifest + skills) — never benchmarks or answer keys."""
    archive = git(["archive", "--format=tar", commit, ".claude-plugin", "skills"], ROOT, binary=True)
    with tarfile.open(fileobj=io.BytesIO(archive)) as tar:
        tar.extractall(dest, filter="data")


def stage_selected_skills(name: str, repo: Path, skill_paths: list[str], dest: Path) -> None:
    """A minimal plugin containing only the competitor skills selected for this arm."""
    (dest / ".claude-plugin").mkdir(parents=True)
    (dest / ".claude-plugin" / "plugin.json").write_text(json.dumps({"name": name, "version": "0.0.0-bench"}))
    for rel in skill_paths:
        shutil.copytree(repo / rel, dest / "skills" / Path(rel).name)


def resolve_arms(names: list[str], args: argparse.Namespace, staging: Path, snapshot: dict) -> list[dict]:
    config = json.loads((HARNESS / "arms.json").read_text(encoding="utf-8"))["arms"]
    arms = []
    for name in names:
        if name not in config:
            sys.exit(f"unknown arm {name!r}; see benchmarks/harness/arms.json")
        spec = config[name]
        if spec.get("unavailable"):
            sys.exit(f"arm {name} is marked unavailable: {spec['unavailable']}")
        dirs, info = [], []
        for part in spec["components"]:
            if part["type"] == "skewguard":
                dest = staging / f"{name}-skewguard"
                extract_snapshot(snapshot["commit"], dest)
                dirs.append(dest)
                info.append({"component": "skewguard", "commit": snapshot["commit"]})
                continue
            repo = (args.competitors_dir / part["repo_dir"]).resolve()
            if not repo.is_dir():
                sys.exit(f"arm {name}: {repo} not found. Clone {part['source']} into {args.competitors_dir} (see arms.json).")
            if part["type"] == "plugin":
                dirs.append(repo / part.get("plugin_root", "."))
            else:
                dest = staging / f"{name}-{part['repo_dir']}"
                stage_selected_skills(part["plugin_name"], repo, part["skills"], dest)
                dirs.append(dest)
            info.append({"component": part["repo_dir"], "source": part["source"], "commit": head_commit(repo),
                         "type": part["type"], "skills": part.get("skills")})
        arms.append({"name": name, "plugin_dirs": [str(d) for d in dirs], "components": info,
                     "force_skill": spec.get("force_skill"), "detect_skill": spec.get("detect_skill")})
    return arms


# ---------- one run ----------

def prepare_workspace(case: dict, workspace: Path) -> dict[str, str]:
    sources = [(SUITES / rel).resolve() for rel in case["files"]]  # paths are relative to the suite file
    fixture_root = Path(os.path.commonpath(sources))
    if fixture_root.is_file():
        fixture_root = fixture_root.parent
    hashes = {}
    for src in sources:
        dest_rel = src.relative_to(fixture_root)
        dest = workspace / dest_rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dest)
        hashes[str(dest_rel)] = sha256(dest)
    git(["init", "-q"], workspace)
    git(["add", "-A"], workspace)
    git(["commit", "-q", "-m", "fixture"], workspace)
    return hashes


def mutations(workspace: Path, hashes: dict[str, str]) -> list[str]:
    changed = [rel for rel, digest in hashes.items()
               if not (workspace / rel).is_file() or sha256(workspace / rel) != digest]
    for path in workspace.rglob("*"):
        rel = str(path.relative_to(workspace))
        if path.is_file() and not rel.startswith(".git/") and rel not in hashes and not rel.startswith(ALLOWED_NEW_FILES):
            changed.append(rel)
    return sorted(changed)


def prompt_for(case: dict, arm: dict, invocation: str) -> str:
    if invocation == "forced" and arm.get("force_skill"):
        return f"/{arm['force_skill']} {case['prompt']}"
    return case["prompt"]


def build_command(prompt: str, arm: dict, args: argparse.Namespace) -> list[str]:
    cmd = ["claude", "-p", prompt, "--output-format", "stream-json", "--verbose",
           "--model", args.model, "--max-turns", str(args.max_turns),
           "--permission-mode", "dontAsk", "--allowedTools", ",".join(ALLOWED_TOOLS),
           "--disallowedTools", ",".join(DISALLOWED_TOOLS), "--strict-mcp-config"]
    if args.isolation == "bare":
        cmd.append("--bare")
    for plugin_dir in arm["plugin_dirs"]:
        cmd += ["--plugin-dir", plugin_dir]
    return cmd


def parse_stream(lines: list[str]) -> dict:
    tools, skills, bash, init, result = [], [], [], {}, {}
    for line in lines:
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        if event.get("type") == "system" and event.get("subtype") == "init":
            init = {k: event.get(k) for k in ("model", "claude_code_version", "plugins", "skills", "slash_commands") if k in event}
        elif event.get("type") == "assistant":
            for block in event.get("message", {}).get("content", []):
                if block.get("type") != "tool_use":
                    continue
                name, tool_input = block.get("name"), block.get("input", {})
                tools.append(name)
                if name == "Skill":
                    skills.append(str(tool_input.get("skill") or tool_input.get("command") or tool_input))
                elif name == "Read" and str(tool_input.get("file_path", "")).endswith("SKILL.md"):
                    skills.append(f"read:{tool_input['file_path']}")
                elif name == "Bash":
                    bash.append(tool_input.get("command", ""))
        elif event.get("type") == "user":
            content = event.get("message", {}).get("content")
            text = content if isinstance(content, str) else json.dumps(content)
            if "<command-name>" in text:  # slash-command (forced) skill expansion
                skills.append("slash:" + text.split("<command-name>", 1)[1].split("</command-name>", 1)[0])
        elif event.get("type") == "result":
            result = event
    return {"tools": tools, "skills": skills, "bash": bash, "init": init, "result": result}


RATE_LIMIT_MARKERS = ("rate limit", "rate_limit", "usage limit", "overloaded", "429", "529")
RATE_LIMIT_WAITS_S = (300, 600, 900, 1800, 1800, 3600)


def invoke_claude(cmd: list[str], cwd: Path, env: dict[str, str], timeout: int) -> tuple[str, str, int]:
    try:
        proc = subprocess.run(cmd, cwd=cwd, env=env, capture_output=True, text=True, timeout=timeout)
        return proc.stdout, proc.stderr, proc.returncode
    except subprocess.TimeoutExpired as exc:
        stdout = exc.stdout.decode() if isinstance(exc.stdout, bytes) else (exc.stdout or "")
        return stdout, "timeout", -1


def hit_rate_limit(stdout: str, stderr: str, code: int) -> bool:
    result = parse_stream(stdout.splitlines())["result"]
    failed = code != 0 or result.get("is_error") or result.get("terminal_reason") == "api_error"
    tail = (stderr + stdout[-4000:]).lower()
    return bool(failed) and any(marker in tail for marker in RATE_LIMIT_MARKERS)


def invoke_with_rate_limit_retry(cmd, cwd, env, timeout) -> tuple[str, str, int, int]:
    """Pause and retry on rate limits; never retry ordinary failures (that would bias results)."""
    for attempt, wait in enumerate((*RATE_LIMIT_WAITS_S, None)):
        stdout, stderr, code = invoke_claude(cmd, cwd, env, timeout)
        if wait is None or not hit_rate_limit(stdout, stderr, code):
            return stdout, stderr, code, attempt
        print(f"  rate limited; waiting {wait // 60} min before retry {attempt + 1}", flush=True)
        time.sleep(wait)
    return stdout, stderr, code, attempt


def run_one(job: dict, args: argparse.Namespace, runs_dir: Path) -> dict:
    case, arm, rep = job["case"], job["arm"], job["rep"]
    run_dir = runs_dir / arm["name"] / case["id"] / f"run-{rep}"
    run_dir.mkdir(parents=True, exist_ok=False)
    workspace = Path(tempfile.mkdtemp(prefix="skewbench-ws-"))  # outside the repo: no path to answer keys
    config_dir = Path(tempfile.mkdtemp(prefix="skewbench-cfg-"))
    hashes = prepare_workspace(case, workspace)
    prompt = prompt_for(case, arm, args.invocation)
    cmd = build_command(prompt, arm, args)
    env = isolated_env(config_dir if args.isolation != "user" else None)

    started = time.monotonic()
    stdout, stderr, code, retries = invoke_with_rate_limit_retry(cmd, workspace, env, args.timeout)
    wall_ms = int((time.monotonic() - started) * 1000)

    (run_dir / "transcript.jsonl").write_text(stdout, encoding="utf-8")
    (run_dir / "stderr.txt").write_text(stderr, encoding="utf-8")
    parsed = parse_stream(stdout.splitlines())
    result = parsed["result"]
    detect = arm.get("detect_skill")
    if prompt.startswith(f"/{arm.get('force_skill')} ") and arm.get("force_skill") in (parsed["init"].get("slash_commands") or []):
        # stream-json does not emit slash-command expansions; the loaded command list is the evidence.
        parsed["skills"].insert(0, f"forced:{arm['force_skill']}")
    meta = {
        "arm": arm["name"], "case": case["id"], "rep": rep, "invocation": args.invocation,
        "date": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "model_requested": args.model, "model_reported": parsed["init"].get("model"),
        "claude_code_version": parsed["init"].get("claude_code_version"),
        "plugins_loaded": parsed["init"].get("plugins"), "prompt": prompt,
        "exit_code": code, "rate_limit_retries": retries, "is_error": bool(result.get("is_error")) or code != 0,
        "terminal_reason": result.get("terminal_reason") or result.get("subtype"),
        "final_message": result.get("result", ""), "usage": result.get("usage", {}),
        "total_cost_usd": result.get("total_cost_usd"),
        "duration_ms": result.get("duration_ms", wall_ms), "wall_ms": wall_ms, "num_turns": result.get("num_turns"),
        "tools_used": parsed["tools"], "skills_invoked": parsed["skills"], "bash_commands": parsed["bash"],
        "skill_activated": any(detect in s for s in parsed["skills"]) if detect else None,
        "fixture_hashes": hashes, "modified_files": mutations(workspace, hashes),
    }
    (run_dir / "meta.json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    shutil.copytree(workspace, run_dir / "workspace", ignore=shutil.ignore_patterns(".git"))
    shutil.rmtree(workspace, ignore_errors=True)
    shutil.rmtree(config_dir, ignore_errors=True)
    result_score = score.score_run(run_dir)
    (run_dir / "score.json").write_text(json.dumps(result_score, indent=2) + "\n", encoding="utf-8")
    return result_score


# ---------- main ----------

def select_cases(args: argparse.Namespace) -> list[dict]:
    suite = json.loads((SUITES / "compatibility-evals.json").read_text(encoding="utf-8"))["evals"]
    wanted = args.cases
    if args.suite == "competitor":
        wanted = json.loads((SUITES / "competitor-evals.json").read_text(encoding="utf-8"))["cases"]
    cases = [c for c in suite if (not wanted or c["id"] in wanted)
             and (args.tier == "all" or score.load_key(c["id"]).get("tier") == args.tier)]
    if wanted and len(cases) != len(wanted):
        sys.exit(f"some requested cases are unknown or outside tier {args.tier}: {sorted(set(wanted) - {c['id'] for c in cases})}")
    return cases


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--arms", nargs="+", default=["baseline", "skewguard"])
    parser.add_argument("--suite", choices=["compatibility", "competitor"], default="compatibility")
    parser.add_argument("--tier", choices=["core", "extended", "all"], default="core")
    parser.add_argument("--cases", nargs="*")
    parser.add_argument("--reps", type=int, default=3)
    parser.add_argument("--invocation", choices=["forced", "natural"], default="forced",
                        help="forced: prefix the arm's skill slash command (isolates instruction quality); natural: same prompt for all arms")
    parser.add_argument("--model", default="claude-sonnet-5-5")
    parser.add_argument("--max-turns", type=int, default=40)
    parser.add_argument("--timeout", type=int, default=900)
    parser.add_argument("--isolation", choices=["config-dir", "bare", "user"], default="config-dir")
    parser.add_argument("--ref", default="HEAD", help="SkewGuard commit to benchmark")
    parser.add_argument("--allow-dirty", action="store_true", help="smoke tests only: allow uncommitted skill changes")
    parser.add_argument("--competitors-dir", type=Path, default=ROOT / ".competitors")
    parser.add_argument("--budget-usd", type=float, default=None, help="stop before starting a run once spend reaches this")
    parser.add_argument("--run-id", help="results/<run-id> (default: timestamp)")
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--workers", type=int, default=1, help="parallel runs (each is an independent claude -p)")
    parser.add_argument("--resume", action="store_true", help="continue an existing --run-id; finished runs are kept")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    snapshot = freeze_snapshot(args.ref, args.allow_dirty or args.dry_run)
    staging = Path(tempfile.mkdtemp(prefix="skewbench-plugins-"))
    arms = resolve_arms(args.arms, args, staging, snapshot)
    cases = select_cases(args)
    jobs = [{"case": c, "arm": a, "rep": r} for a in arms for c in cases for r in range(1, args.reps + 1)]
    random.Random(args.seed).shuffle(jobs)

    print(f"{len(jobs)} runs = {len(arms)} arms x {len(cases)} cases x {args.reps} reps | model {args.model} | "
          f"invocation {args.invocation} | isolation {args.isolation} | skewguard {snapshot['commit'][:10]}")
    if args.dry_run:
        print("example:", " ".join(build_command(prompt_for(jobs[0]["case"], jobs[0]["arm"], args), jobs[0]["arm"], args)))
        return 0
    if args.isolation != "user":
        require_auth()
    if args.isolation == "user":
        print("WARNING: --isolation user loads your plugins, skills and CLAUDE.md into every arm; results are marked unfair.", file=sys.stderr)

    run_id = args.run_id or datetime.now().strftime("%Y%m%d-%H%M%S")
    out = BENCH / "results" / run_id
    runs_dir = out / "runs"
    if out.exists() and not args.resume:
        sys.exit(f"{out} exists; pass --resume to continue it")
    runs_dir.mkdir(parents=True, exist_ok=True)
    claude_version = subprocess.run(["claude", "--version"], capture_output=True, text=True).stdout.strip()
    previous = json.loads((out / "metadata.json").read_text()) if (out / "metadata.json").is_file() else {}
    if previous and previous["skewguard"]["commit"] != snapshot["commit"]:
        sys.exit(f"cannot resume: {run_id} tested {previous['skewguard']['commit'][:10]}, HEAD snapshot is {snapshot['commit'][:10]}")
    metadata = {
        "run_id": run_id, "started": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "harness_version": HARNESS_VERSION, "harness": "benchmarks/harness/run.py",
        "skewguard": snapshot, "claude_code_version": claude_version,
        "os": f"{platform.system()} {platform.release()} ({platform.machine()})", "python": platform.python_version(),
        "model": args.model, "model_settings": {"max_turns": args.max_turns, "timeout_s": args.timeout,
                                                "reasoning": "CLI default (not configurable per run here)"},
        "invocation": args.invocation, "isolation": args.isolation, "fair": args.isolation != "user",
        "allowed_tools": ALLOWED_TOOLS, "disallowed_tools": DISALLOWED_TOOLS, "permission_mode": "dontAsk",
        "arms": [{k: a[k] for k in ("name", "components", "force_skill")} for a in arms],
        "suite": args.suite, "tier": args.tier, "cases": [c["id"] for c in cases], "reps": args.reps, "seed": args.seed,
        "budget_usd": args.budget_usd, "completed_runs": 0, "complete": False,
    }
    (out / "metadata.json").write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")

    done = {str(p.parent.relative_to(runs_dir)) for p in runs_dir.glob("*/*/*/score.json")}
    for stale in [d for d in runs_dir.glob("*/*/*") if str(d.relative_to(runs_dir)) not in done]:
        shutil.rmtree(stale)  # interrupted run: no score, rerun it
    pending = [j for j in jobs if f"{j['arm']['name']}/{j['case']['id']}/run-{j['rep']}" not in done]
    spent = sum(score.load_json(runs_dir / d / "score.json").get("cost_usd") or 0 for d in done)
    lock = threading.Lock()
    counter = {"n": len(done)}
    metadata["workers"] = max(args.workers, previous.get("workers", 1))
    print(f"{len(done)} runs already complete; {len(pending)} to go with {args.workers} workers", flush=True)

    def execute(job: dict) -> None:
        nonlocal spent
        with lock:
            if args.budget_usd is not None and spent >= args.budget_usd:
                return
        s = run_one(job, args, runs_dir)
        with lock:
            spent += s["cost_usd"] or 0
            counter["n"] += 1
            crit = sum(c["found"] for c in s["critical_findings"])
            print(f"[{counter['n']}/{len(jobs)}] {job['arm']['name']:<22} {job['case']['id']:<36} r{job['rep']} "
                  f"pass={s['passed']!s:<5} crit={crit}/{len(s['critical_findings'])} fp={s['false_positive']!s:<5} "
                  f"act={s['skill_activated']} ${s['cost_usd'] or 0:.3f} total=${spent:.2f}", flush=True)

    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        list(pool.map(execute, pending))
    metadata["completed_runs"] = counter["n"]
    if args.budget_usd is not None and spent >= args.budget_usd and counter["n"] < len(jobs):
        print(f"budget reached (${spent:.2f}). Results are PARTIAL.")
    metadata["complete"] = metadata["completed_runs"] == len(jobs)
    metadata["finished"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    metadata["total_cost_usd"] = round(spent, 2)
    (out / "metadata.json").write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")
    score.aggregate(out)
    print((out / "SUMMARY.md").read_text())
    shutil.rmtree(staging, ignore_errors=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
