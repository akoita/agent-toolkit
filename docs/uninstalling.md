# Uninstalling

Remove a skill the same way it was installed.

| Installed with | Remove with |
| --- | --- |
| `claude plugin install` | `claude plugin uninstall <plugin>` |
| `codex plugin add` | `codex plugin remove <plugin>@agent-toolkit` |
| `npx skills add` | `npx skills remove -g <skill>` for a global install, or omit `-g` for a project install |
| Copied by hand | Delete the copied files |

Restart the tool afterwards so it stops loading the removed skill.

## Claude Code

```bash
claude plugin uninstall <plugin>
```

Add `--scope project` or `--scope local` to remove an installation made at
those scopes; the default is `user`. `--keep-data` preserves the plugin's data
directory, and `--prune` also removes auto-installed dependencies that nothing
else needs.

## Codex

```bash
codex plugin remove <plugin>@agent-toolkit
```

The marketplace qualifier is required. `codex plugin remove <plugin>` on its
own reports that it needs `--marketplace` or a `<plugin>@<marketplace>` name.

Removing a plugin leaves the marketplace registered, which is usually what you
want. To deregister the catalog as well:

```bash
codex plugin marketplace remove agent-toolkit
```

## skills CLI

Remove the global skill-only installs from their target agents:

```bash
npx skills remove -g document-software plan-milestone
```

A multi-skill plugin such as `security` or `codex-security` needs one name per
skill installed, for example `npx skills remove -g security-audit
security-review`.

Omit `-g` for project-scoped installs. With no `-a` filter, the skills CLI
removes the selected skills from every agent path where it installed them,
including its canonical shared copy. It never installed Claude's separate
named-agent definitions, so there is nothing additional to remove for
`security`.

## Files installed by hand

A per-project or manual install is a plain copy, so removal is a delete. Check
both the skill and any agent definitions it shipped:

```bash
rm -rf ~/.agents/skills/<skill> ~/.claude/skills/<skill>
rm -f ~/.codex/agents/<agent>.toml ~/.claude/agents/<agent>.md
```

A multi-skill plugin has several skill directories to remove this way — the
security packages ship seven each — so repeat the `rm -rf` for each one you
copied or symlinked in.

Agent files in those directories are user-owned configuration and may have been
edited since installation. Inspect before deleting.
