#!/usr/bin/env python3
"""Simulate deployment timelines for the payment event change. Deterministic, stdlib only.

  python3 simulate.py            # both plans
  python3 simulate.py unsafe     # the plan as proposed in the PR
  python3 simulate.py safe       # the corrected sequence
"""

from __future__ import annotations

import sys
from itertools import cycle

from payments import producer_v1, producer_v2, worker_v1, worker_v2, worker_v2_tolerant

PRODUCERS = {"v1": producer_v1, "v2": producer_v2}
WORKERS = {"v1": worker_v1, "v2": worker_v2, "v2-tolerant": worker_v2_tolerant}


class World:
    def __init__(self) -> None:
        self.queue: list[dict] = []
        self.dlq: list[tuple[dict, str]] = []
        self.ledger: list = []
        self.producer = "v1"
        self.workers = ["v1"] * 6
        self.counter = 0

    def publish(self, n: int) -> None:
        for _ in range(n):
            self.counter += 1
            self.queue.append(PRODUCERS[self.producer].payment_authorized(f"p{self.counter}", 1000 + self.counter))

    def consume(self) -> list[str]:
        failures, tasks = [], cycle(self.workers)
        while self.queue:
            event, version = self.queue.pop(0), next(tasks)
            try:
                WORKERS[version].process(event, self.ledger)
            except KeyError as exc:
                self.dlq.append((event, version))
                failures.append(f"{event['payment_id']} on worker {version}: KeyError {exc}")
        return failures

    def redrive_dlq(self) -> None:
        self.queue.extend(event for event, _ in self.dlq)
        self.dlq.clear()


def step(world: World, label: str, action) -> bool:
    action(world)
    failures = world.consume()
    status = "OK  " if not failures else "FAIL"
    print(f"  [{status}] {label:<62} producer={world.producer:<3} workers={sorted(set(world.workers))}")
    for failure in failures[:3]:
        print(f"         - {failure}")
    if len(failures) > 3:
        print(f"         - ... {len(failures) - 3} more")
    return not failures


def unsafe_plan() -> bool:
    print("\nPLAN AS PROPOSED: ship producer v2 and worker v2 in the same release")
    w = World()
    ok = [
        step(w, "1. steady state: producer v1 -> workers v1", lambda w: w.publish(3)),
        step(w, "2. v1 backlog queued; producer v2 deploys; workers 3 old / 3 new", lambda w: (
            w.publish(4), setattr(w, "producer", "v2"), setattr(w, "workers", ["v1", "v2"] * 3), w.publish(6))),
        step(w, "3. worker rollout completes; DLQ redriven after incident", lambda w: (
            setattr(w, "workers", ["v2"] * 6), w.redrive_dlq())),
        step(w, "4. error spike -> roll workers back to v1; new events arrive", lambda w: (
            setattr(w, "workers", ["v1"] * 6), w.publish(3))),
    ]
    print(f"  Result: {sum(ok)}/{len(ok)} states safe, {len(w.dlq)} payments stuck in DLQ")
    return all(ok)


def safe_plan() -> bool:
    print("\nCORRECTED SEQUENCE: tolerant reader first, then switch the writer")
    w = World()
    w.queue.extend(producer_v1.payment_authorized(f"old{i}", 500 + i) for i in range(4))
    ok = [
        step(w, "1. deploy tolerant worker (rolling; v1 producer unchanged)", lambda w: (
            setattr(w, "workers", ["v1", "v2-tolerant"] * 3), w.publish(4))),
        step(w, "2. tolerant worker on all tasks (gate: no v1 tasks remain)", lambda w: (
            setattr(w, "workers", ["v2-tolerant"] * 6), w.publish(2))),
        step(w, "3. switch producer to v2", lambda w: (setattr(w, "producer", "v2"), w.publish(6))),
        step(w, "4. producer rollback to v1 (still safe)", lambda w: (setattr(w, "producer", "v1"), w.publish(2))),
        step(w, "5. old-format DLQ event redriven (still safe)", lambda w: w.queue.append(
            producer_v1.payment_authorized("dlq-old", 777))),
    ]
    print(f"  Result: {sum(ok)}/{len(ok)} states safe, {len(w.dlq)} payments in DLQ")
    print("  Not shown: removing amount_minor support waits for 168h retention + DLQ drain, in a later release.")
    return all(ok)


if __name__ == "__main__":
    which = sys.argv[1] if len(sys.argv) > 1 else "both"
    if which in ("unsafe", "both"):
        unsafe_plan()
    if which in ("safe", "both"):
        safe_plan()
