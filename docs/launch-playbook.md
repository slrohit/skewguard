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
- Run the seven-case suite with at least five repetitions for baseline and SkewGuard.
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

## Potential v0.2+ expansion (only after the core is validated)

- `compatibility-test-plan`: turn each `INCOMPATIBLE` or `UNKNOWN` matrix pair into focused contract/serialization/rollback test cases using the repository's existing test stack.
- Additional boundary playbooks for GraphQL persisted operations, Kafka schema registry modes, workflow engines, object-storage formats and long-lived background jobs.
- Optional machine-readable report format for CI policy checks.

Do not ship an all-in-one release until the first skill proves it can find real issues with an acceptable false-positive rate.
