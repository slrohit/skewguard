# Anthropic plugin directory submission

Human-only steps for listing SkewGuard in Anthropic's plugin directory. Checked against <https://claude.com/docs/plugins/submit>, <https://claude.com/docs/plugins/pre-submission-checklist> and <https://claude.com/docs/directory/publish> on 2026-11-28. Re-read those pages before you start; the portal may have changed.

Two distribution channels, do not mix them up:

| Channel | Who controls it | User install |
|---|---|---|
| Our marketplace (this repo) | us, live as soon as `main` has the manifests | `/plugin install skewguard --marketplace slrohit/skewguard` |
| Anthropic plugin directory | Anthropic review | add on claude.ai; Claude Code loads it as `skewguard@synced` |

`claude-plugins-official` (Anthropic's first-party marketplace) does **not** take portal submissions. Never tell users to install `skewguard@claude-plugins-official`.

## Before you open the portal

- [ ] Changes merged to `main` and pushed (the portal validates one commit on the tracked branch).
- [ ] `claude plugin validate . --strict` passes (CI job `plugin`).
- [ ] `claude plugin validate . --strict --profile directory` passes. Today it fails only on `ICON_MISSING`. **Add the icon before the first save in the portal**: the portal may take the icon only once, the first time the plugin is saved or submitted. Requirements: square PNG or JPEG, 512–2048 px, under 2 MB, at `.claude-plugin/icon.png` or set via `icon` in `plugin.json`. SVG and WebP are refused.
- [ ] Repository is public (it is). Publishing needs a public repo.

Already verified for v0.2.0 (local checks only; the portal runs more, plus a security scan and policy review, so passing these does not guarantee approval):

| Requirement | Status |
|---|---|
| `.claude-plugin/plugin.json` at repo root, name `skewguard` (lowercase kebab, not reserved) | yes |
| `description`, `author`, `version`, `displayName` | yes |
| README ≥ 40 words outside code blocks | yes |
| License: `LICENSE` (MIT) at plugin root and `license` in `plugin.json` | yes |
| No symlinks, submodules, LFS pointers, `.gitattributes` export rules | yes (`git ls-files -s`) |
| No `.DS_Store`/`Thumbs.db`/`desktop.ini`/`__MACOSX` | yes (enforced by `scripts/validate.py`) |
| ≤ 512 files, every file < 256 KiB, no held binary types | 211 files, largest well under 256 KiB, no binaries |
| Repo < 50 MiB archived, < 10,000 entries | ~1 MB tracked |
| No hooks, MCP servers, launchers (`npx`/`uvx`/…), secrets | none |
| Everything run/sent/fetched disclosed in README | README → Security |

## Step 1: Account eligibility (you check)

- [ ] Plan is Pro, Max, Ultra, Team or Enterprise (Free cannot submit).
- [ ] Team/Enterprise: you are an Owner, or (Enterprise) have a custom role with the **Directory** permission (Organization settings → Roles).
- [ ] The listing belongs to the organization you submit from. Submit from the one that should own it.
- [ ] A GitHub account that can **push** to `slrohit/skewguard` is connected to that Claude organization. Checked at create, submit, publish, relist and auto-publish. Note: on this machine `gh` is logged in as an account with READ access only.

## Step 2: Open the portal

1. Open <https://claude.ai/directory/manage> and sign in.
2. If prompted, click **Connect GitHub** and authorize the account with push access.
3. Click **Submit new**.
4. At **What would you like to submit?** choose **Plugin bundle** (not MCP connector).

## Step 3: Source

| Field | Value |
|---|---|
| Repository | `slrohit/skewguard` |
| Plugin path (optional) | leave blank (manifest is at repo root) |
| Branch or tag (optional) | `main` |

## Step 4: Validate

Click **Validate**. Review every blocking finding and every "held for a reviewer" item. To fix: change the repo, merge to `main`, push, then **Re-validate** (validation is per commit).

The repo root also contains `marketplace.json`; the portal treats the folder as a plugin, which is what we want.

## Step 5: Listing details

Read from `plugin.json` and README. Expect:

| Field | Value |
|---|---|
| Name | `skewguard` (permanent: it prefixes every skill command) |
| Display name | SkewGuard |
| Description | Find compatibility failures between old and new versions that coexist during deployments, migrations and rollbacks. |
| Author | slrohit |
| Homepage | https://github.com/slrohit/skewguard |
| Icon | whatever is in the repo at first save (see above) |

## Step 6: Data handling — suggested answers (verify before entering)

Based on the code at v0.2.0: the plugin is one Markdown skill; no hooks, MCP servers, scripts run by the plugin, or network calls.

| Question | Suggested answer | Evidence |
|---|---|---|
| Reads or stores personal data? | No. It reads repository source files the user asks Claude to analyze, through Claude Code's normal tools and permissions; it stores nothing except a local report file in the user's repo. It instructs Claude not to print secrets. | `SKILL.md`, README → Security |
| Sends data to services other than declared connectors? | No. No connectors, no network calls. | no hooks/MCP; `claude plugin details` shows Skills (1) only |
| Retention | The plugin retains nothing. The optional report (`.skewguard/compatibility-report.md`) stays in the user's repo until they delete it. | README → Security |
| Intended for people under 18? | No. Professional developer tool. | — |

## Step 7: Compliance (you only)

- Enter a contact email where Anthropic can reach you. Your choice; not stored in this repo.
- Read the Anthropic Software Directory Terms and Policy, then select all four acknowledgements yourself.

## Step 8: Review and submit

- **Auto-publish passing versions**: recommended default, "An Anthropic reviewer publishes each version", until the listing is established.
- **Update delivery**: **GitHub push webhook** (recommended; needs GitHub admin on the repo — setup from **Set up push updates** after submit, or Settings → Updates → **Set up**). Alternative: **Scheduled check only**.
- Click **Submit for review**.

## Step 9: States — do not conflate

| State | Meaning |
|---|---|
| Validated | One commit passed portal validation. Not submitted. |
| Submitted for review | In Anthropic's queue. Not approved. |
| Scan result on Versions tab | "Passes every check" / "Held for a reviewer" / "Doesn't pass". A first submission failing the security scan is rejected. |
| Published | Live in the directory. Only now may README mention the directory listing. |

If changes are requested: fix, merge, push, re-validate, **Resubmit for review**.

## Step 10: Publish and updates

For a passing version, select **Publish**; under the default setting a reviewer publishes it. Later releases: bump `version` in `plugin.json` (required; the directory and `claude plugin update` key on it), merge to `main`, then the webhook or **Check for new commits** picks it up. The listing keeps serving the last published version until the new one publishes.

## Release checklist (both channels)

1. Bump `version` in `.claude-plugin/plugin.json` and `metadata.version` in `SKILL.md`; add the `CHANGELOG.md` entry.
2. `python3 scripts/validate.py && claude plugin validate . --strict`
3. Relevant evals (`benchmarks/`, paid, manual).
4. Isolated install test (`CLAUDE_CONFIG_DIR=$(mktemp -d) claude plugin install skewguard --marketplace <path-or-repo>`).
5. Merge to `main`, push (maintainer approval).
6. `claude plugin tag . --push` → tag `skewguard--v<version>`.
7. Users update with `claude plugin update skewguard@skewguard-marketplace`; directory picks up the push.

Documentation-only changes do not need a version bump.
