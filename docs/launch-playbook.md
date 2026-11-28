# Launch playbook

The launch objective is to earn trust from engineers who own distributed systems. Do not optimize for raw stars before the workflow demonstrates value.

## Audience

Start with backend, platform, SRE and data-platform engineers working on systems with independently deployed services, background workers, queues, mobile clients, persistent schemas or cached payloads. The early-adopter profile is an engineer who has personally experienced a deploy/rollback compatibility incident.

## One-line positioning

**SkewGuard answers: can the old and new versions safely coexist during this change—and can we still roll back after the new version has written data?**

## Demonstration that should lead the launch

Use the queue fixture. Show a producer switching `amount_minor: 1200` (integer) to `amount: { value: 12, currency: "USD" }` while an old worker remains live and queued/DLQ messages can outlive the deployment.

The demo should show:

1. A normal diff review that sees the new producer and the new worker.
2. The compatibility matrix's missed direction: new producer → old worker.
3. The delayed-data path: old queued message → new worker, and replay after rollback.
4. The evidence-backed verdict and staged mitigation.
5. The negative control where an isolated pure function does not invoke SkewGuard.

Do not fake a competitor result or edit the competitor's output. Use the same prompt, fixture and model for each shown comparison; publish full run artifacts.

## Launch sequence

### Before launch

- Run the static validator and verify the plugin loads in a clean Claude Code installation.
- Run the 18-case suite with at least five repetitions for baseline and SkewGuard.
- Fix any safety failure before publishing.
- Add three independently authored held-out cases, ideally drawn from anonymized real incidents.
- Have at least two experienced backend/SRE engineers review the answer key and sample reports.
- Publish benchmark protocol, raw artifacts, model/agent versions and all negative results.
- Record exact dependency versions and the SkewGuard release commit.

### Launch day

- Publish one short, runnable demo showing a realistic failure, not a generic feature list.
- Publish the benchmark results and a clear statement of what the skill does not replace (Pact, Buf, schema registries, migration frameworks, deployment controls).
- Share with relevant engineering communities where self-promotion is allowed; ask for adversarial test cases, not just stars.
- Open contribution issues for new boundary types and real-world fixtures.

### First month

- Prioritize independently reported false positives and missed version-pair cases.
- Add integrations only when there is evidence of demand; keep the core skill read-only and dependency-light.
- Re-run the suite for every meaningful skill change and publish trend data.
- Ask maintainers of adjacent projects whether a small integration or cross-link would help users.

## What to measure

- Installs/downloads where the distribution channel exposes reliable counts.
- Weekly active contributors and repeat users where measurable.
- Issues containing reproducible missed risks or false positives.
- Benchmark quality and safety metrics.
- Number of independent repositories using the skill in CI or development workflows.
- Stars as a discovery signal only, not as a proxy for production usage.

## Star ambition and reality check

100,000 stars is an aspiration, not a forecast. A strong skill does not automatically become viral. Reaching that scale usually requires a memorable, broad problem statement, a demo people immediately understand, trusted independent evidence, low-friction installation, cross-agent portability, community contributions and sustained distribution. Do not manufacture claims, buy engagement, spam communities or present stars as proof of quality.

The first milestone is not 100k stars. It is ten independent engineers who install it, use it on a real change, and come back with a concrete improvement or incident it helped prevent.

## Launch kit (drafts, not yet published)

**Hard rule:** every number in these drafts must come from `benchmarks/reports/BENCHMARK_RESULTS.md` with linked artifacts. Placeholders like `<recall>` stay unfilled until there's a real run. Post only where self-promotion is allowed, once per community.

### 1. Project announcement (GitHub release / blog intro)

> **SkewGuard: your tests passed, but will your deployment survive old and new versions running together?**
> SkewGuard is an open-source skill for Claude Code. It checks a change against every version that will coexist with it during a rollout: old workers, queued messages, cached values, migrated rows, installed mobile apps, and the version you roll back to. It produces a directional compatibility matrix, a rollback verdict, a safe rollout order and the tests that would prove it. It's read-only, Markdown-only, and MIT-licensed.

### 2. Technical problem demonstration

Use [`demo`](../demo/): the happy-path tests pass, `simulate.py unsafe` shows three failing states, and `simulate.py safe` shows the corrected sequence. Everything runs locally and deterministically in two minutes.

### 3. Benchmark announcement (after a real run only)

> We ran baseline Claude Code and SkewGuard on 18 version-skew cases (<reps> reps each, <model>, Claude Code <version>). Critical-risk recall went from <baseline> to <skewguard>, and the false-positive rate on safe/negative controls went from <a> to <b>. We also report every case where SkewGuard did worse. Raw transcripts: <link>.

### 4. Installation tutorial

Short: `/plugin marketplace add slrohit/skewguard` → `/plugin install skewguard@skewguard` → ask "Is this change safe to deploy?" in a repo with a queue or migration. Long form: [installation.md](installation.md).

### 5. Screen-recording script (≈90 seconds)

1. (0–15s) Show the PR diff: the producer and worker change `amount_minor` → `amount`. Run the happy-path tests: green.
2. (15–35s) `python3 simulate.py unsafe`: pause on the KeyError lines in rollout, DLQ redrive and rollback.
3. (35–70s) Ask Claude Code with SkewGuard and scroll the **real** report: matrix, deployment states, rollback verdict.
4. (70–90s) `python3 simulate.py safe`: all green. End on the install line.

Don't splice runs together or edit the model's output.

### 6. Technical blog post outline

1. Production never upgrades atomically (rolling deploys, queues, caches, mobile tails, rollback).
2. Compatibility is directional: four producer/consumer pairs.
3. Compatibility is temporal: the twelve deployment states.
4. Rollback is a compatibility test, not a button.
5. Worked example with the demo.
6. What we measured, and how (protocol, answer keys, isolation, limitations).
7. What SkewGuard does not do; how it complements Pact, Buf and schema registries.

### 7. Hacker News (Show HN)

Title: `Show HN: SkewGuard – check a change against the old versions still running in prod`
Body: two sentences of problem, a link to the 2-minute demo, the honest benchmark status, and what kind of feedback you want (missed cases, false positives). No superlatives.

### 8. Reddit drafts

- r/ExperiencedDevs: lead with the problem and the demo. Ask for incidents that a tool like this would or wouldn't have caught. Link to the repo at the end.
- r/devops / r/sre: frame it around rollback safety and the rollout-sequence output.
- r/ClaudeAI: frame it around installation and how the skill is structured (progressive disclosure, benchmark).
Check each subreddit's self-promotion rules first.

### 9. LinkedIn

> Most deploy incidents I've seen weren't bugs in the new code. They were the old code meeting the new data. I built SkewGuard, an open-source Claude Code skill that checks a change against every version that coexists during a rollout and a rollback. Two-minute demo and benchmark methodology: <link>. I'd value missed cases from your own incidents.

### 10. Contributor onboarding

- Label 10 starter issues: one fixture per untested boundary (GraphQL persisted operations, Avro registry modes, MySQL online DDL, session stores, feature-flag config skew).
- CONTRIBUTING.md explains how to write a case without answer hints. Review the first PRs from each contributor quickly.
- Monthly: re-run the benchmark, publish the trend and credit contributed cases.

## Potential expansion (only after validation)

- `compatibility-test-plan` (v0.3): map each `INCOMPATIBLE`/`UNKNOWN` pair to the smallest failing test.
- More boundary references driven by contributed fixtures.
- Machine-readable findings for CI (v0.4).

Don't ship an all-in-one release until the core skill shows measured value with an acceptable false-positive rate.
