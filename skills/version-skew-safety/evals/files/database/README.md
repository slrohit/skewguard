# Scenario: live PostgreSQL schema and application rollout

This is a high-write production table. App deployment is rolling, so old and new binaries overlap. A rollback to the previous app image is supported, but the proposed plan does not describe how new data is made readable to the old app.
