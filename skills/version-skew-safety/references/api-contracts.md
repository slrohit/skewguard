# API contracts (REST, GraphQL, gRPC/Protobuf)

## Who coexists

- Server instances of old and new versions during rolling/canary deploy.
- Clients that update on their own schedule: mobile/desktop apps (store tail, supported-version policy), partners, other services, generated SDKs pinned to older versions.
- Cached or persisted requests/responses (CDN, offline queues in mobile apps, persisted GraphQL operations).

## Response changes (server → client)

| Change | Old client impact | Notes |
|---|---|---|
| Add optional field | Usually safe | Unsafe if client deserializer rejects unknown fields (strict JSON, `additionalProperties: false` codegen, some Swift/Kotlin decoders configured strict) |
| Remove field / rename | Unsafe if any live client reads it | Rename = remove + add. Check client code, not only the spec |
| Make field nullable / optional | Unsafe if client dereferences it | Non-null typed clients crash on `null` |
| Change type / format / units | Unsafe | Includes number → string, cents → decimal, date format |
| Add enum value | Unsafe if client switch has no default or decoder rejects unknown values | Common in Swift/Kotlin/TypeScript exhaustive switches |
| Change error codes/shape | Possibly unsafe | Clients may branch on status or error body |

## Request changes (client → server)

| Change | Impact |
|---|---|
| New required request field | Old clients rejected → unsafe |
| Tighter validation | Old clients' valid inputs rejected → unsafe |
| Removed accepted field | Old clients' input silently ignored → semantic risk |
| New optional field | Old server (during rollout/rollback) may reject unknown field if strict → check |

## Rollout and rollback specifics

- Rolling server deploy: a client may hit new then old server within one session. A new client feature backed only by the new server fails on old instances.
- Server rollback: new clients (already shipped) may call endpoints/fields the old server lacks. Ship server support before clients depend on it.
- Prefer additive change + dual-field response; retire the old field only with evidence (client version telemetry, supported-version policy, partner confirmation).

## GraphQL

- Removing or renaming a field breaks persisted/registered operations even if no code in this repo references it.
- Making a nullable field non-null in input types breaks old clients; in output types it is usually safe.

## Protobuf / gRPC

- Never reuse a field number or name after deletion; mark it `reserved`. Reuse makes old binaries decode new data as the old field (wrong type or meaning) silently.
- Changing a field's type is wire-incompatible except for a few documented compatible groups; treat as unsafe unless proven.
- Renaming a field is wire-safe but breaks JSON mapping and source compatibility.
- Adding an enum value: proto3 open enums preserve unknown values; application `switch` may still mishandle them.
- `buf breaking` (if configured) checks schema rules, not application semantics. Report whether it actually ran.

## Smallest useful verification

- Old client fixture (recorded response consumer or contract test) against the new server response.
- New server response with an unknown-field-strict decoder, if any client uses one.
- Old request payloads replayed against the new validation.
- Proto: serialize with new schema, parse with old generated code (and vice versa).
