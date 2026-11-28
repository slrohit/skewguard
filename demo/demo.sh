#!/usr/bin/env bash
# Two-minute walkthrough: green tests, hidden version-skew failure, corrected rollout.
# Local, deterministic, no network. Usage: ./demo.sh [--pause]
set -euo pipefail
cd "$(dirname "$0")"

pause() {
  if [[ "${1:-}" == "--pause" ]]; then read -r -p "  (press enter) " _; fi
}

echo "== 1. The PR's own tests pass =="
python3 -m unittest tests.test_happy_path
pause "${1:-}"

echo
echo "== 2. Replay the rollout the PR implies =="
python3 simulate.py unsafe
pause "${1:-}"

echo
echo "== 3. The corrected sequence: tolerant reader first, then switch the writer =="
python3 simulate.py safe
pause "${1:-}"

echo
echo "== 4. Version-skew tests that pin the failure (expected exceptions are asserted) =="
python3 -m unittest tests.test_mixed_versions tests.test_messages
echo
echo "Next: ask Claude Code with SkewGuard installed (see README.md, 'Ask an agent')."
