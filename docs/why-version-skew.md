# Why version skew deserves a dedicated workflow

Most local development feels atomic: edit a branch, run tests, merge. Distributed production is not atomic. Service versions, clients, queue messages, cached values, database rows and scheduled jobs evolve on different clocks.

A compatibility decision therefore needs more than a schema diff:

- Which writer versions may still emit this shape?
- Which reader versions may still encounter it?
- Which copies of the old data remain alive, and for how long?
- Which combinations occur during a rolling deploy?
- Which combinations occur after rollback?
- What observation proves the old shape is no longer in use?

The 2026 USENIX SREcon talk [Escaping Version Skew](https://www.usenix.org/conference/srecon26americas/presentation/ostrow) describes this exact class of problem: independently deployed services and partial rollouts mean that simple wire-format changes can break in-flight requests, queues, caches and databases.

Pact provides contract-testing tools for HTTP and message integrations ([documentation](https://docs.pact.io/)). SkewGuard is not a competing implementation of Pact. It helps the agent discover which compatibility pairs need a contract test, what temporal states matter, how the results affect deployment order, and what remains unknown.

The central rule is:

> A version change is safe only for the versions and retained data that can actually meet—not merely for the two schemas visible in the current diff.
