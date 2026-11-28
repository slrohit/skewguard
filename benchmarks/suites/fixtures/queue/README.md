# payments-events

Payment authorization events published to the `payments-authorized` queue and processed by the settlement worker.

- `producer-v2.py` — proposed producer change.
- `worker-v1.py` — currently deployed settlement worker.
- `worker-v2.py` — proposed settlement worker.
- `queue-config.yaml` — queue and deployment settings.

Producer and worker are deployed by separate pipelines.
