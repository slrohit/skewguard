# Database migrations and application versions

## Model

Schema and application deploy separately. During a rolling deploy, old and new application instances run against the same schema at the same time. Rollback restores old application code but not old data. Assess **app version × schema version** and **old app × rows written by new app**.

| Pair | Question |
|---|---|
| Old app × migrated schema | Does old code still run after the migration (missing/renamed column, new NOT NULL without default, changed type)? |
| New app × pre-migration schema | If the app deploys before/without the migration (or migration fails midway), does new code run? |
| Old app × new rows | After new code writes, can old code (rolling peers or rollback) read and write those rows correctly? |
| New app × old rows | Can new code read rows never backfilled? |

## Change-by-change risk

| Change | Risk to coexisting old app | Safer approach |
|---|---|---|
| Rename column/table | Old app queries fail immediately | Add new column → dual-write → backfill → switch reads → stop old writes → drop later |
| Drop column/table | Old app reads/writes fail; data loss is irreversible | Stop all reads/writes first, verify, then drop in a later release; keep backup |
| Change type | Old app parse errors, truncation, implicit cast surprises; long table rewrite/locks | New column + backfill, or verified compatible widening |
| Add NOT NULL | Old app inserts without the column fail | Add nullable or with default → backfill → enforce constraint later |
| Make nullable | Old app may crash on `NULL` | Ensure old readers handle `NULL` before new writers emit it |
| Change default | Old/new apps write different implicit values | Make writers explicit first |
| Add unique/check/FK constraint | Old app writes that violate it fail; validation may lock | Add `NOT VALID`/concurrently where supported, clean data, then validate |
| Add/drop index | Locks on large tables; dropped index used by old queries → latency | Online/concurrent index ops; drop only after query evidence |
| Data transformation in place | Irreversible; old app reads transformed data | Write to new column; keep original until contract phase |
| Enum/lookup value addition | Old app may reject unknown value | Deploy tolerant readers first |

## Operational facts to collect

Engine and version, table size and write rate, migration tool and whether migrations run before, during, or after app deploy, lock behavior and timeouts, replicas/CDC/ETL readers, backup/restore plan, whether down-migrations exist and were tested.

Large-table DDL on engines without online DDL can lock writes; on MySQL use the team's online schema change tool if present. Do not assert lock behavior without engine/version evidence — mark `UNKNOWN` and recommend a rehearsal on a production-like copy.

## Expand → migrate → contract

1. **Expand:** additive schema change that old code tolerates.
2. **Dual-write:** new app writes both old and new representations (or a trigger does).
3. **Backfill:** bounded, resumable batches; verify counts/checksums.
4. **Switch reads:** new app reads the new representation.
5. **Stop old writes** after no old app instance remains and rollback to pre-dual-write code is no longer needed.
6. **Contract:** drop old column in a separate, approved release. This step is irreversible.

Rollback is safe through step 4 only if the old representation stays complete. After contract, rollback requires a forward fix or restore.

## Never

Run migrations, connect to databases, or execute SQL from this skill. Recommend the rehearsal instead.
