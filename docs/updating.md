# Updating

How you update depends on how you installed. Installed packages do not track
this repository, and a stale one fails quietly: the skill still loads, but it
describes agents, scripts, or defaults the package no longer has. No skill in
this repository ships its own installer.

| Installed with | Update with |
| --- | --- |
| `claude plugin install` | `claude plugin update <plugin>@agent-toolkit` |
| `codex plugin add`, Git marketplace | `codex plugin marketplace upgrade agent-toolkit` then `codex plugin add <plugin>@agent-toolkit` |
| `codex plugin add`, local marketplace | `git pull` in the checkout, then `codex plugin add <plugin>@agent-toolkit` |
| `npx skills add` | `npx skills update -g <skill>` for a global install, or omit `-g` for a project install |
| Symlinked by hand to a checkout | `git pull` in the checkout |
| Copied by hand | Copy the skill directory again |

Restart the tool afterwards. In Claude Code, `/reload-plugins` does not pick up
a new version.

## Which one am I?

```bash
claude plugin list
codex plugin list
ls -ld ~/.agents/skills/<skill>
```

The first two report the installed version. The third distinguishes a symlink,
which follows a checkout, from a copy, which never changes again.

`codex plugin marketplace list` shows whether a marketplace is local or Git.
Only Git marketplaces are snapshots, so only they can be upgraded — running
`codex plugin marketplace upgrade` against a local one reports that it is not a
Git marketplace. A local marketplace is read from its path, so pulling the
checkout is the update and the re-`add` reinstalls from it.

## skills CLI installs

Update several global skill-only installs together by naming them all:

```bash
npx skills update -g document-software plan-milestone product-file
```

A multi-skill plugin such as `security` or `codex-security` has one entry per
skill (`security-audit`, `security-review`, and so on), so update each name
you installed. Or name one skill, and omit `-g` for a project-scoped
installation. This updates the installed skill directory only.

## Reinstalling over an existing install

`codex plugin add` succeeds over an already-installed plugin and replaces it in
place; no removal step is needed first. Both platforms cache packages by
version, so a release that does not change the version can be ignored by an
existing installation.

## Removed in 0.8.0

Version 0.8.0 removed the `maestro` and `codex-maestro` orchestration plugins
and the `setup-agent-toolkit` skill. An update does not delete what an earlier
version installed, so remove these by hand if you had them:

- the plugins: `claude plugin uninstall maestro` and
  `codex plugin remove codex-maestro@agent-toolkit`;
- skills CLI copies: `npx skills remove -g maestro codex-maestro
  setup-agent-toolkit`;
- agent definitions named `maestro-*.md` in `~/.claude/agents/` and the
  `implementation-worker.toml`, `exploration-worker.toml` and
  `luna-worker.toml` files in `$CODEX_HOME/agents/`, after checking that
  nothing else of yours uses them;
- the block between the `agent-toolkit:maestro-policy` markers in `AGENTS.md`
  or `CLAUDE.md`, if the setup skill wrote one.
