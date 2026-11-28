# On-call runbook

When a carrier outage ends, redrive `shipment-created-dlq` into `shipment-created` (StartMessageMoveTask). The last carrier outage was 9 days ago; the DLQ was not redriven yet because the carrier asked us to wait.
