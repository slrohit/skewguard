# catalog-service

Publishes product change events to the shared `catalog.product-updated` topic. This PR removes the deprecated `price_cents` field (replaced by `price.amount_minor` in 2025).
