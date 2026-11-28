# On-call runbook

When a carrier outage ends, redrive `shipment-created-dlq` into `shipment-created` (StartMessageMoveTask). The last carrier outage started 8 days ago and lasted 2 days; the DLQ was not redriven yet because the carrier asked us to wait.
