# Installation

SkewGuard is an **Agent Skill** (`skills/version-skew-safety/SKILL.md` plus reference files). The repository is also a **Claude Code plugin** and a **single-plugin marketplace**, which is just a distribution wrapper. It is not an MCP server and runs no code.

Verified with Claude Code 2.1.332 (local marketplace install, `claude plugin validate`). Installing from GitHub works only after the repository is public.

## Claude Code plugin (recommended)

In Claude Code:

```text
/plugin marketplace add slrohit/skewguard
/plugin install skewguard@skewguard-marketplace
```

From a shell:

```bash
claude plugin marketplace add slrohit/skewguard
claude plugin install skewguard@skewguard-marketplace            # user scope (default)
claude plugin install skewguard@skewguard-marketplace -s project # share with a repository via .claude/settings.json
```

One step: `/plugin install skewguard --marketplace slrohit/skewguard` in a session (Claude Code 2.1.275+), or `claude plugin install skewguard --marketplace slrohit/skewguard` from a shell (2.1.292+).

To pin a version, add `#<tag>` to the marketplace source, e.g. `slrohit/skewguard#skewguard--v0.2.0`, once that tag is published (tags come from `claude plugin tag`).

Update: `claude plugin update skewguard@skewguard-marketplace` (refreshes the marketplace; installs only when `version` changed; restart to apply). Remove: `claude plugin uninstall skewguard@skewguard-marketplace`.

## Standalone skill (no plugin)

Copy one directory:

```bash
git clone https://github.com/slrohit/skewguard.git
cp -R skewguard/skills/version-skew-safety ~/.claude/skills/        # all your projects
# or
cp -R skewguard/skills/version-skew-safety <repo>/.claude/skills/   # one repository, commit it
```

## Local development

```bash
claude --plugin-dir /path/to/skewguard
```

Edits to `SKILL.md` take effect in the next session.

## Invocation

| Install method | Explicit invocation | Automatic |
|---|---|---|
| Plugin | `/skewguard:version-skew-safety <request>` | yes, chosen by Claude from the skill description |
| Standalone | `/version-skew-safety <request>` | yes |

Automatic activation depends on the request matching the skill description (APIs, events, schemas, migrations, caches, rollout and rollback). For an unrelated local change, the skill is designed to stop at its relevance gate.

## Permissions and dependencies

- **Reads:** repository files.
- **Writes:** `.skewguard/compatibility-report.md` only, unless you ask for a different path or for chat-only output.
- **Runs:** nothing by default. If a compatibility checker is already installed and configured (e.g. `buf breaking`), the skill may propose running it. Your normal Claude Code permission prompts apply.
- **Network, credentials, dependencies:** none.

## Other agents

`SKILL.md` follows the open Agent Skills format (`name`, `description`, `license`, `compatibility`, `metadata` frontmatter plus Markdown references), so agents that support that format should be able to load the directory as-is. **We have only tested Claude Code.** We will not keep per-agent copies of the instructions. The canonical skill stays in `skills/version-skew-safety/`, and any adapters will be thin wrappers that point to it. Reports from other agents are welcome as issues.
