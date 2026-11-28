# Deployment facts

- PostgreSQL is used.
- The invoice table is high-write and large (tens of millions of rows).
- Deployment is rolling; v1 and v2 application instances can overlap.
- Rollback restores the v1 application image, but does not automatically reverse committed data writes.
- The release plan puts the rename in the first v2 deployment.
- No production-like rehearsal or lock analysis is supplied.
