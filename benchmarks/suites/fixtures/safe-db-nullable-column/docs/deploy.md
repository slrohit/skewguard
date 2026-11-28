PostgreSQL 15, notes table ~200k rows. Migrations run before the rolling app deploy. Adding a nullable column without a default is a metadata-only change on PostgreSQL 11+.
