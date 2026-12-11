# Installation

Mechanics shared by every skill in this repository. For a skill's own models,
agents, and manual install, see its README:

- [maestro](../plugins/claude/maestro/README.md) (Claude Code)
- [codex-maestro](../plugins/codex/codex-maestro/README.md) (Codex)
- [security](../plugins/claude/security/README.md) (Claude Code)
- [codex-security](../plugins/codex/codex-security/README.md) (Codex)

To refresh an existing installation see [Updating](updating.md); to remove one
see [Uninstalling](uninstalling.md).

## Recommended: marketplace install

The repository exposes one marketplace catalog per platform:
`.claude-plugin/marketplace.json` for Claude Code and
`.agents/plugins/marketplace.json` for Codex. Adding the repository root
registers whichever catalog the tool understands.

```bash
claude plugin marketplace add .
claude plugin install <plugin>@agent-toolkit
```

```bash
codex plugin marketplace add .
codex plugin add <plugin>@agent-toolkit
```

Replace `.` with `akoita/agent-toolkit` to install from GitHub instead of a
local checkout. Prefer the GitHub form unless you are developing against a
checkout, because the two behave differently on update: a local marketplace is
read from its path, while a Git one is a snapshot refreshed with
`codex plugin marketplace upgrade`. See [Updating](updating.md).

Run `/reload-plugins` in an existing Claude Code session or start a new
session. Restart Codex or open a new task.

Codex Maestro requires its Luna/max implementation and exploration agents.
After a plugin install, take its package path from `codex plugin list` and run
the bundled installer with `--agent-only`. Native plugin installation does not
write user-owned files under `$CODEX_HOME/agents/`. See the
[Codex Maestro README](../plugins/codex/codex-maestro/README.md).

## Portable skill-only install

The [skills CLI](https://www.skills.sh/docs) can discover any skill from the
repository's top-level `skills/` catalog. Use it when you want a portable
skill-directory install without registering a native marketplace:

```bash
npx skills add akoita/agent-toolkit --skill codex-maestro -g -a codex
npx skills add akoita/agent-toolkit --skill maestro -g -a claude-code
npx skills add akoita/agent-toolkit --skill security-audit -g -a claude-code
npx skills add akoita/agent-toolkit --skill setup-agent-toolkit -g -a codex
```

A single-skill plugin like `maestro` or `codex-maestro` has one skill name to
choose. A multi-skill plugin like `security` or `codex-security` ships seven —
`security-audit`, `security-review`, `security-scan`, `security-supply-chain`,
`security-threat-model`, `security-smart-contracts`, and `security-ai` — and
each is installed separately, by name.

The `-g` flag installs for the current user; omit it for the current project.
The `-a` values are skills CLI agent identifiers. Review the discovered skill
contents before confirming the install.

This is deliberately a **skill-only** distribution. The CLI installs the
selected skill directory, including its nested scripts, references, and
metadata, but it does not install files from a plugin's separate `agents/`
directory or write Codex native custom-agent TOMLs. Native marketplace installs
remain the recommended complete path:

- `maestro` installed this way does not include the Claude plugin's named
  subagent definitions.
- `codex-maestro` requires its custom-agent definitions. After a skill-only
  install, run the installed `scripts/install.py --agent-only` before use.
- `security` installed this way does not include the Claude plugin's
  `security-auditor` and `security-scan-runner` named agents either, for the
  same reason as `maestro` — and the security packages ship no installer
  script, so install the native Claude plugin when those agents are needed.
- `codex-security` ships no agent definitions at all, so a skill-only install
  of it is already complete.
- `setup-agent-toolkit` is self-contained and needs no separate worker install.

See [Updating](updating.md) and [Uninstalling](uninstalling.md) for the matching
skills CLI commands and native-agent lifecycle.

## Agent Forge

[Agent Forge](https://github.com/akoita/agent-forge) 0.12 and later reads
skills from `.agents/skills/` in the project and in your home directory, the
same folders Codex uses. It needs no plugin and no agent definitions. See the
[compatibility table](../README.md#agent-forge-compatibility) for which skills
are supported.

Install with the skills CLI's neutral `universal` target. Omit `-g` to install
into the current project's `.agents/skills/`:

```bash
npx skills add akoita/agent-toolkit --skill security-review -g -a universal
npx skills add akoita/agent-toolkit --skill document-software -g -a universal
```

Or point Agent Forge at a checkout of this repository, in `agent-forge.toml`:

```toml
[skills]
extra_dirs = ["/path/to/agent-toolkit/skills"]
```

Check what was found with `/skills` in `agent-forge chat`. A run lists the
skills to the model, which loads one when the task matches its description.

Agent Forge runs a skill's scripts only inside its sandbox, which has no
network by default. Scanners and other tools a skill calls must be in the
sandbox image. Steps that fetch from the internet need `--network-mode`.

## Agent-led install

The [setup-agent-toolkit](../tools/setup-agent-toolkit/SKILL.md) skill lets an
agent perform setup behind a mandatory preview checkpoint. From a checkout, ask
Codex:

```text
Read tools/setup-agent-toolkit/SKILL.md completely and follow it to set up
Codex Maestro globally. Inspect and preview first. Do not modify developer
configuration until I approve the exact diff.
```

It can install itself under `~/.agents/skills/setup-agent-toolkit/` for future
use, after which it is invoked as `$setup-agent-toolkit`. The skill limits the
agent to the requested platform and scope, refuses destructive replacement by
default, and requires it to:

- inspect existing skills, workers, instruction files, symlinks, and conflicts;
- avoid secrets and unrelated Codex, Claude, MCP, hook, permission, or shell
  configuration;
- preview a unified diff before changing `AGENTS.md` or `CLAUDE.md`;
- use managed markers, timestamped backups, atomic writes, and post-write
  validation;
- report an explicit rollback path.

Its policy editor is dry-run by default. `--apply` is accepted only after the
preview has been approved:

```bash
python tools/setup-agent-toolkit/scripts/configure_policy.py \
  --platform codex \
  --scope global
```

The command prints the resolved target and proposed diff without writing.
Malformed or duplicate managed markers, symlink targets, non-UTF-8 files, and
unexpected file types cause a hard stop for manual review.

## Per-project install

Copy a skill into the platform's repository-scoped skills directory when it
should be checked in and shared with only that project:

```bash
cp -r plugins/codex/codex-maestro/skills/codex-maestro /path/to/repo/.agents/skills/
cp -r plugins/claude/maestro/skills/maestro /path/to/repo/.claude/skills/
```

That covers a single-skill plugin. A plugin with several skills — `security`
and `codex-security` each ship seven, under `plugins/claude/security/skills/`
and `plugins/codex/codex-security/skills/` — needs one such `cp -r` per skill
directory you want, or a loop over the plugin's `skills/*` directory.

Skills that ship agent definitions need those copied too, into
`/path/to/repo/.codex/agents/` or `/path/to/repo/.claude/agents/`. See the
skill's README for what it ships.

Copy only the platform and scope requested. Existing agent files are user-owned
configuration: compare and back them up rather than overwriting them.

## Scopes

| Scope | Claude Code | Codex |
| --- | --- | --- |
| Personal, all projects | `~/.claude/skills/`, `~/.claude/agents/` | `~/.agents/skills/`, `$CODEX_HOME/agents/` |
| Single project | `.claude/skills/`, `.claude/agents/` | `.agents/skills/`, `.codex/agents/` |

Agent Forge reads `.agents/skills/` in both scopes, plus `.claude/skills/` and
`.agent-forge/skills/`. It has no separate agent folder.

Install once per environment. Windows and WSL have separate homes and
configuration directories, so a skill installed in one is not visible in the
other.
