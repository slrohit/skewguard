# Contributing

SkewGuard should stay narrow, evidence-driven and useful across languages and stacks.

## Most valuable contributions

1. **A real compatibility failure, reduced to a fixture.** Anonymize it, keep it small, and add an answer key.
2. **A false positive.** A case where SkewGuard flagged something safe. These are as important as misses.
3. **A correction** to a rollout, rollback or protocol rule, with a primary-source citation.
4. **Benchmark runs** on your model or agent, with full artifacts.

## Repository layout

```text
skills/version-skew-safety/   the shipped skill (Markdown only)
  SKILL.md                    workflow and rules
  references/                 loaded on demand per boundary
benchmarks/
  suites/compatibility-evals.json   cases (agent-skill-eval compatible)
  suites/trigger-evals.json         activation queries
  suites/fixtures/<case>/           mini-repos copied into each run
  answer-keys/<case>.json           expected findings; never shown to the agent
  harness/                          runner, scorer, judge, trigger wrapper, tests
demo/                         runnable demonstration
scripts/validate.py           structural checks (CI)
```

## Adding a benchmark case

1. Create `benchmarks/suites/fixtures/<case>/` with realistic files. **No hints**: no "Scenario: X bug" titles and no comments that state the answer. Write deployment facts the way a real runbook would.
2. Add the case to `benchmarks/suites/compatibility-evals.json` with a prompt a developer would actually type. Don't name the skill or say "version skew".
3. Add `benchmarks/answer-keys/<case>.json`:
   - `expect`: `unsafe` | `safe` | `unknown` | `no-trigger`
   - `critical_findings`, `directions`, `rollback`, `mitigations`, `unknowns`, `horizons`: each has a `detect` list of regex groups, and **every** group must match within a three-paragraph window. Keep the patterns vocabulary-neutral so arms without SkewGuard's labels can still score.
   - `states`, `tests`: deployment states and verification tests a good answer covers.
   - `tier` (`core` | `extended`) and `rollback_verdict` (`safe` | `unsafe` | `conditional` | null). A report that calls rollback safe when the key says `unsafe` is a hard failure.
   - `forbidden`: claims that are wrong for this case.
4. Run `python3 scripts/validate.py` and `python3 -m unittest discover benchmarks/harness/tests`.
5. In the PR, say what the case does **not** prove.

The validator fails if any identifier from a fixture appears in the skill. Teach the general rule, not the answer.

## Changing the skill

- Keep `SKILL.md` focused and under 500 lines. Put depth in `references/` and link it from `SKILL.md`.
- Every rule should reduce a measured failure (a miss, false positive or safety failure). Run the benchmark before and after when you can, and include the numbers.
- No scripts, hooks or dependencies in `skills/`.

## Proposing a new module

Answer these in the issue:

1. Is this a real, recurring engineering pain?
2. Is it poorly served by existing tools and skills?
3. Does it fit "make AI-generated code safer to ship"?
4. Can we build a reproducible benchmark for it?
5. Can we show a concrete improvement over baseline?
6. Is it best as a skill, a script, an integration, or a contribution to an existing tool?
7. Does it keep the core skill lean?

## Quality rules

- Never invent deployment facts, consumers, tool output or benchmark results.
- Prefer observed file and symbol evidence over generic checklists.
- Keep production-facing workflows read-only by default.
- Don't add a dependency just to make an eval pass.

## Local checks

```bash
python3 scripts/validate.py
python3 -m unittest discover benchmarks/harness/tests
(cd demo && python3 -m unittest discover -s tests -t .)
claude plugin validate .        # if Claude Code is installed
```

By participating you agree to the [code of conduct](CODE_OF_CONDUCT.md).
