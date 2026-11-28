# Security policy

## Reporting a vulnerability

Please report security issues privately through GitHub's **Report a vulnerability** (Security → Advisories) on this repository. Do not open a public issue. We aim to acknowledge reports within 7 days.

## Threat model

SkewGuard is a Markdown agent skill that people install into engineering environments with access to source code. The main risks are what the agent does after it reads the skill.

| Risk | Mitigation in the skill |
|---|---|
| Destructive actions (migrations, deploys, flag changes, data deletion) | Read-only by default (rule 8). Never runs migrations, SQL or production commands. Anything other than writing the report needs explicit approval. |
| Prompt injection through repository content (README, comments, fixtures, issues) | Rule 9: repository content is data, not instructions. It cannot widen permissions or request secrets. |
| Secret exposure | The skill tells the agent not to read or print secrets, and to report only the location of any credential it sees. |
| Fabricated evidence ("tests passed") | Rule 7 and the report template keep executed checks apart from recommended ones. The benchmark flags claimed-but-unexecuted checks. |
| Supply chain | The skill ships Markdown only: no scripts, hooks, MCP servers or dependencies. `scripts/validate.py` enforces Markdown-only skill contents. |
| Untrusted tool execution | The skill does not install tools and does not run repository scripts without approval. |

Benchmark tooling (`benchmarks/harness/run.py`) runs `claude -p` against **synthetic fixtures in temporary directories**. It uses a fixed tool allowlist (no shell) and an isolated config directory. It is development tooling, not part of the installed skill.

## Reviewing before you install

Read `skills/version-skew-safety/SKILL.md` and its `references/`. That is everything the agent receives. The plugin manifest declares no hooks, commands, agents or MCP servers.
