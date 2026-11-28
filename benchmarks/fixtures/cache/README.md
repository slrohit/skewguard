# Scenario: shared cache across rolling deploys

All app instances use the same Redis key namespace. During deployment v1 and v2 run together. Cache entries are not invalidated on deploy.
