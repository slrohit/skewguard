pricing-service and checkout-service deploy independently (separate pipelines, rolling, ~15 min each).
The release plan for this change: deploy pricing first, then update checkout next sprint to send `currency`.
