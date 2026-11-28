# Rollback assessment

"The previous image can be redeployed" answers only whether rollback is *mechanically possible*. Rollback is *safe* only if the restored version works with everything the new version has already changed.

## Questions to answer

1. **Application:** can the old version be redeployed (image retained, config compatible, feature flags reversible)?
2. **Data written by new code:** can old code read rows, cache entries, files, and sessions written by the new version?
3. **Messages emitted by new producers:** can old consumers process new-format messages still in the queue, retry, or DLQ?
4. **Schema:** does the old code run against the migrated schema? Is there a tested down-migration? Is it lossless?
5. **Irreversible steps:** dropped columns/tables, in-place data transformations, deleted keys, external side effects (emails, payments, partner calls) — these cannot be undone by rollback.
6. **Clients:** new clients already shipped that require new server behavior.
7. **Forward fix:** is fixing forward faster and safer than rolling back? Say which, and why.

## Classification

| Verdict | Meaning |
|---|---|
| `SAFE` | Old version handles all new-written data and schema, with evidence |
| `CONDITIONAL` | Safe only before a named step (e.g. before producers switch, before the contract migration) or with a named precondition |
| `UNSAFE` | Old version fails on data or schema the new version will have produced; or an irreversible step occurred |
| `UNKNOWN` | Old-version reader behavior or data state cannot be established |

State the **rollback window**: the last step after which rollback becomes unsafe. Put this step behind a human approval gate in the rollout sequence.

## Common traps

- Rolling back a consumer after producers switched to a new format.
- Rolling back an app after a rename/drop migration ran.
- Rolling back after new cache entries were written under the same key.
- Down-migrations that exist but were never run, or that lose data written after the up-migration.
- Treating "feature flag off" as rollback when data was already written in the new format.
