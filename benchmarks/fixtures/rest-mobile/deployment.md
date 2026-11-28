# Deployment facts

- API deployment is rolling: old and new API instances can run concurrently for up to 20 minutes.
- Mobile version v1 is supported for 90 days after v2 is released.
- There is no verified live-client inventory in this repository.
- Proposed change removes `display_name` immediately and returns only `name`.
- No compatibility adapter or dual-field response is described.
