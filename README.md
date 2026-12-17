# agent-toolkit

Project-agnostic agent skills, workers, and plugin packages for Claude Code and
Codex. Most skills also run in [Agent Forge](#agent-forge-compatibility). Both platforms are first-class; platform-specific configuration stays
isolated so each tool loads only the format it understands.

> **Experimental.** Used regularly by the maintainer, but not comprehensively
> tested. Review generated changes before relying on them.

## Agent Plugins compatibility

Agent Toolkit publishes every eligible Codex skill plugin in the experimental
[Agent Plugins v1.0.0 format](https://agent-plugins.org/specification). Clients
that implement the specification can discover the root `plugin.json` and its
`skills/` directly; generated Codex adapters preserve the established native
marketplace names and metadata.

| Capability | Agent Plugins package | Native Codex install | Claude Code |
| --- | --- | --- | --- |
| Orchestration | [`codex-maestro`](plugins/portable/codex-maestro/) | `codex-maestro@agent-toolkit` | Native-only `maestro`; separate implementation |
| Security | [`security`](plugins/portable/security/) | `codex-security@agent-toolkit` | Native-only `security`; generated skill mirror |

Claude Code does not currently consume the Agent Plugins package format, so its
packages are deliberately excluded from this compatibility claim. Native
marketplace installation remains the recommended complete path for both
platforms. The [compatibility decision](docs/decisions/0002-portable-codex-packages.md)
records the mapping and boundary.

## Agent Forge compatibility

[Agent Forge](https://github.com/akoita/agent-forge) 0.12 and later loads
skills from the `.agents/skills/` folder of a project or the home directory.
Install a skill there with the skills CLI's neutral `universal` target, or see
[Installation](docs/installation.md#agent-forge):

```bash
npx skills add akoita/agent-toolkit --skill security-review -a universal
```

| Skill | Agent Forge | Notes |
| --- | --- | --- |
| `security-review` | Supported | Recorded run found all three planted flaws. |
| `security-audit` | Supported | Scanners run only if they are in the sandbox image. |
| `security-scan` | Supported | Lists missing scanners with install commands. The sandbox has no network by default. |
| `security-supply-chain` | Supported | Online lookups need sandbox network (`--network-mode`). |
| `security-threat-model` | Supported | |
| `security-smart-contracts` | Supported | Slither and Aderyn must be in the sandbox image. |
| `security-ai` | Supported | |
| `document-software` | Supported | Recorded run used the skill's own scripts in the sandbox. |
| `plan-milestone` | Supported | Reading the tracker needs sandbox network. Not live-tested. |
| `project-baseline` | Supported | Install the skills it delegates to, such as `document-software`. |
| `product-file` | Supported | Not live-tested. |
| `maestro` | Not supported | Needs Claude Code named subagents and agent teams. |
| `codex-maestro` | Not supported | Needs Codex custom agents. |
| `setup-agent-toolkit` | Not supported | Installs and configures Claude Code and Codex only. |

Every skill in `skills/` loads in Agent Forge without warnings; CI checks this
with Agent Forge's own loader. The [recorded runs](docs/evaluations/agent-forge/README.md)
are the evidence for the two marked rows.

## What it ships

A plugin is the unit of installation and versioning; it ships one or more
skills. Everything below installs from the same marketplace.

### Orchestration

| Plugin | Platform | Install as | What it does |
| --- | --- | --- | --- |
| [maestro](plugins/claude/maestro/) | Claude Code | `maestro@agent-toolkit` | Capability-based orchestration across named subagents, agent teams, and dynamic workflows. |
| [codex-maestro](plugins/codex/codex-maestro/) | Codex | `codex-maestro@agent-toolkit` | GPT-6.1 Sol/medium root orchestration with GPT-6 Luna/max workers for bounded implementation and exploration. |

### Security

Seven skills — repository audit, diff review, the free deterministic toolchain,
supply chain, threat modeling, smart contracts, and AI systems — shipped as one
plugin per platform. The skill bodies are identical on both; the Claude package
additionally ships two named agents.

| Plugin | Platform | Install as |
| --- | --- | --- |
| [security](plugins/claude/security/) | Claude Code | `security@agent-toolkit` |
| [codex-security](plugins/codex/codex-security/) | Codex | `codex-security@agent-toolkit` |

The security skills are authored once in the portable package and mirrored into
the native packages without claiming that Claude Code consumes the portable
format.

### Utilities

| Plugin | Platform | Install as | What it does |
| --- | --- | --- | --- |
| [utilities](plugins/claude/utilities/) | Claude Code | `utilities@agent-toolkit` | General-purpose milestone-planning and software-documentation workflows. |
| [codex-utilities](plugins/codex/codex-utilities/) | Codex | `codex-utilities@agent-toolkit` | General-purpose milestone-planning and software-documentation workflows. |

The utilities plugin ships `document-software` and `plan-milestone`; future
additions must remain broadly reusable and independent of the specialized
Maestro, Security, and setup capabilities.

### Baseline

| Plugin | Platform | Install as | What it does |
| --- | --- | --- | --- |
| [baseline](plugins/claude/baseline/) | Claude Code | `baseline@agent-toolkit` | Audits a new or existing repository against shared agent, docs, quality, delivery, security and release practices and adopts the ones that apply. |
| [codex-baseline](plugins/codex/codex-baseline/) | Codex | `codex-baseline@agent-toolkit` | Audits a new or existing repository against shared agent, docs, quality, delivery, security and release practices and adopts the ones that apply. |

`project-baseline` owns the list of practices, a read-only audit and a
previewed apply step for the mechanical ones. Each practice's content stays
in the skill that owns it, mostly `document-software`.

### Product

| Plugin | Platform | Install as | What it does |
| --- | --- | --- | --- |
| [product](plugins/claude/product/) | Claude Code | `product@agent-toolkit` | Prepares the decision records that surround implementation, starting with product direction, for a person to decide. |
| [codex-product](plugins/codex/codex-product/) | Codex | `codex-product@agent-toolkit` | Prepares the decision records that surround implementation, starting with product direction, for a person to decide. |

`product-file` drafts a record, argues the opposite case and checks records
for due reviews. A named person takes each decision. Experimental.

### Standalone

| Skill | Platform | What it does |
| --- | --- | --- |
| [setup-agent-toolkit](tools/setup-agent-toolkit/) | Codex | Safely inspects, previews, installs, and configures Agent Toolkit without overwriting developer configuration. |

Each plugin's own README covers its skills, configuration, models, and manual
install. The guides below cover mechanics shared by every plugin.

## Install

Native marketplaces are the recommended, complete installation path. Add the
repository root as a marketplace once, then install any plugin from the tables
above by name. Replace `.` with `akoita/agent-toolkit` to install straight from
GitHub.

Claude Code:

```bash
claude plugin marketplace add .
claude plugin install <plugin>@agent-toolkit
```

Codex:

```bash
codex plugin marketplace add .
codex plugin add <plugin>@agent-toolkit
```

The capability plugins on Claude Code, for example:

```bash
claude plugin install maestro@agent-toolkit
claude plugin install security@agent-toolkit
claude plugin install utilities@agent-toolkit
claude plugin install baseline@agent-toolkit
claude plugin install product@agent-toolkit
```

The utilities plugin on Codex:

```bash
codex plugin add codex-utilities@agent-toolkit
```

Restart the tool afterwards, then invoke a skill by name or let its description
trigger it.

For a portable, skill-only install through the
[skills CLI](https://www.skills.sh/docs), name the **skill** rather than the
plugin — individual skills can be installed without their plugin:

```bash
npx skills add akoita/agent-toolkit --skill maestro -g -a claude-code
npx skills add akoita/agent-toolkit --skill codex-maestro -g -a codex
npx skills add akoita/agent-toolkit --skill security-audit -g -a claude-code
npx skills add akoita/agent-toolkit --skill document-software -g -a codex
npx skills add akoita/agent-toolkit --skill plan-milestone -g -a codex
npx skills add akoita/agent-toolkit --skill project-baseline -g -a claude-code
npx skills add akoita/agent-toolkit --skill product-file -g -a claude-code
npx skills add akoita/agent-toolkit --skill setup-agent-toolkit -g -a codex
```

This path installs skill directories, not separate Claude agents or Codex
custom-agent TOMLs. See [Installation](docs/installation.md) for the worker
setup and tradeoffs. Use `npx skills update -g <skill>` to update a global
install and `npx skills remove -g <skill>` to remove one.

## Update

```bash
claude plugin update <plugin>@agent-toolkit
```

Codex has no update subcommand. For a marketplace added from GitHub, refresh
the snapshot and reinstall:

```bash
codex plugin marketplace upgrade agent-toolkit
codex plugin add <plugin>@agent-toolkit
```

Packages are released in lockstep, so one repository tag covers every plugin —
but each installed plugin is still updated on its own. Restart the tool
afterwards; reloading plugins does not pick up a version change.

Installed another way — from a local path, or with a skill's own installer? The
steps differ. See [Updating](docs/updating.md).

## Remove

```bash
claude plugin uninstall <plugin>
codex plugin remove <plugin>@agent-toolkit
```

Codex requires the `@agent-toolkit` qualifier. See
[Uninstalling](docs/uninstalling.md) for installer-based and manual installs.

## Documentation

| Guide | Contents |
| --- | --- |
| [Installation](docs/installation.md) | Marketplace, per-project, and agent-led install; scopes |
| [Updating](docs/updating.md) | Refreshing each install path; checking what you have |
| [Uninstalling](docs/uninstalling.md) | Removing each install path |
| [Contributing](docs/contributing.md) | Layout, conventions, adding a skill, releasing |
| [Routing evaluation](docs/research/2026-09-maestro-routing-evaluation.md) | Orchestrator, worker, and advisor pilot results and methodology |
