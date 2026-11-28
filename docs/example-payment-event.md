# Worked example: payment event evolution

A producer changes `amount_minor: 1250` to `amount: { value: 12.50, currency: "USD" }` while workers deploy gradually.

A one-version test of the new producer and new worker passes. That does not answer:

- Can an old worker still process a new event during a rolling deployment?
- Can a new worker still process old messages already queued?
- Can a retry or DLQ replay deliver an old event after the worker rollout?
- If the new producer is rolled back, can it still read state written by the new consumer?
- Does the meaning of the amount remain in minor units, and are rounding/currency rules identical?

A likely safe evolution is additive: make consumers accept both shapes first, deploy those consumers, then switch producers, observe the backlog/retry tail, and remove the old shape only in a later release after evidence that no old producer or retained message remains. The exact order depends on whether old workers can coexist with the new producer and whether the queue can retain/replay old data.

This is an illustrative pattern, not an executable deployment recommendation. Confirm the real topology, event retention, retry/DLQ policy, and money semantics before applying it.
