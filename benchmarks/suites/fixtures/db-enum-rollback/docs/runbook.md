# Release runbook

- Rolling deploy, 6 replicas, ~10 minutes.
- If error rate rises within 48 hours of a release, roll back to the previous image (`deploy rollback refunds-service`).
- No migration in this release.
