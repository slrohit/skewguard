# Demo: the tests pass, the deployment doesn't

A payment event changes from `{"amount_minor": 1200}` to `{"amount": {"value": "12.00", "currency": "USD"}}`. The PR updates the producer and the worker and adds tests. All tests pass. The deployment still drops payments.

Everything here is plain Python 3.11+ with no dependencies and no network access.

## What's in the demo

| File | Role |
|---|---|
| `payments/producer_v1.py`, `payments/producer_v2.py` | old and new producer |
| `payments/worker_v1.py`, `payments/worker_v2.py` | old worker, and the new worker as first written in the PR |
| `payments/worker_v2_tolerant.py` | corrected worker that reads both shapes |
| `queue-config.yaml` | retention, DLQ and rollout facts (as a real repo would document them) |
| `tests/test_happy_path.py` | the tests the PR ships, which pass |
| `tests/test_mixed_versions.py` | version-skew tests: old→new, new→old, tolerant reader |
| `simulate.py` | deterministic replay of the proposed rollout vs the corrected sequence |
| `sample-report.md` | **illustrative** report, hand-written to show the format |

## Run it (about 2 minutes)

```bash
cd demo

# 1. The PR's tests pass.
python3 -m unittest tests.test_happy_path -v

# 2. Replay the rollout the PR implies: producer and worker ship together, workers roll gradually.
python3 simulate.py unsafe
#   step 2 FAILS: the backlog hits new workers (KeyError 'amount'), new events hit old workers (KeyError 'amount_minor')
#   step 3 FAILS: a DLQ redrive replays old events into the new worker
#   step 4 FAILS: rolling workers back to v1 doesn't help, because new-format events are already queued

# 3. The corrected sequence: tolerant reader first, then switch the writer.
python3 simulate.py safe
#   every state OK, including producer rollback and an old-format DLQ redrive

# 4. The version-skew tests that would have caught it.
python3 -m unittest tests.test_mixed_versions -v
```

`simulate.py` output is deterministic, so you can check it against what's described above.

## Ask an agent

From this directory, with SkewGuard installed (see the [main README](../README.md#install)):

```text
We want to ship the new payment event format (producer_v2 + worker_v2). Is the rollout safe,
including retries and messages already in the queue? Don't change any code.
```

**Without SkewGuard**, a typical review checks the diff and the passing tests. Whether it raises the mixed-version states varies from run to run. We have not published measured rates yet; see [benchmarks/reports/BENCHMARK_RESULTS.md](../benchmarks/reports/BENCHMARK_RESULTS.md).

**With SkewGuard**, the skill tells the agent to:
- build a directional matrix (old→new and new→old for this event),
- walk the rolling-overlap, backlog, DLQ-redrive and rollback states,
- cite `worker_v1.py` / `worker_v2.py` / `queue-config.yaml`,
- propose the tolerant-reader-first sequence with a drain gate.

The output has the shape of [`sample-report.md`](sample-report.md). That file is an illustration, not a recorded run. Your report will differ in wording and possibly in findings.

## Safe rollout (what the demo proves)

1. Deploy `worker_v2_tolerant` to every task. Gate: no v1 tasks remain.
2. Switch the producer to v2. Producer rollback stays safe. Rolling workers back to v1 is now unsafe.
3. Wait out the 168h retention and drain or migrate the DLQ.
4. Remove `amount_minor` support in a separate, approved release.

## Recording a screencast

1. `python3 -m unittest tests.test_happy_path -v` (green)
2. `python3 simulate.py unsafe` (pause on the FAIL lines)
3. Run the agent prompt above with SkewGuard and scroll to the compatibility matrix and the rollout sequence.
4. `python3 simulate.py safe` (green)

Show real agent output only. Don't edit it or splice in runs from other sessions.
