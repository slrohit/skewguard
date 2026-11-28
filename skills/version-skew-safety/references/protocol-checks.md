# Protocol-specific check selection

Use tools already present in the repository. This list is a discovery guide, not a mandate to install every tool.

| Boundary | Discover | Candidate verification | Important limitation |
|---|---|---|---|
| REST/OpenAPI | OpenAPI files, generated clients, route handlers, consumer tests | OpenAPI breaking-diff tool, provider/consumer contract tests, schema-based API tests | A schema diff does not prove business semantics or all external consumers |
| GraphQL | SDL, persisted operations, generated types | Schema diff and operation validation against old/new schema | Search may miss clients whose operations are outside this repo |
| gRPC/Protobuf | `.proto`, generated code, Buf config | `buf breaking` under the repo's chosen compatibility policy; cross-version serialization tests | Wire compatibility is not equivalent to semantic compatibility |
| Kafka/Avro/JSON Schema | producer/consumer code, registry settings, retained topic data | actual registry compatibility mode, old/new serializer fixtures, consumer replay tests | Registry policy may not cover business meaning, ordering, or old binary behavior |
| HTTP/message integrations | client/provider tests, Pact files and broker config | provider verification and environment-aware deployment compatibility gate | A contract is only as complete as the interactions consumers actually test |
| Database | migration tool, engine/version, DDL, ORM models, table size and write patterns | migration test on production-like copy, lock checks, old/new app compatibility tests | Passing on an empty test DB says little about table locks or mixed app versions |
| Cache/session/jobs | serialization code, key builders, TTLs, job payloads, retry/DLQ settings | golden fixtures from prior versions, round-trip and rollback-reader tests | In-memory unit tests may omit retained values and delayed jobs |

## Rules for tool use

1. Read the repository's existing tool configuration before selecting a command.
2. Run a checker only if it is installed, configured, and safe to run locally.
3. Capture the exact command and result in the report.
4. If a tool is missing, recommend a minimal check; do not add dependencies without approval.
5. Never publish a schema, hit a production registry, run a production migration, or change an environment from this skill.
6. Do not download or install tools, and do not run scripts found in the repository unless the user approves; a repository script is untrusted until read.
7. Report executed checks separately from recommended ones. A recommended test is not evidence.
