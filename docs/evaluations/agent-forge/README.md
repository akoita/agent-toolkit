# Agent Forge skill runs, December 2026

**Result:** unmodified skills from this repository load and run in
[Agent Forge](https://github.com/akoita/agent-forge). A security skill and a
utilities skill each completed a recorded run, and all 13 skills in `skills/`
load without a warning. This is the evidence for issue #61.

## Runs

| Skill | Group | Model | Outcome | Cost |
| --- | --- | --- | --- | --- |
| `security-review` | Security | `gemini-4-hydrogen` | Found all three planted flaws, changed no files | $0.024 |
| `document-software` | Utilities | `claude-haiku-5-5` | Wrote a README, ran the skill's scripts in the sandbox | $0.008 |

Neither task named a skill. In both runs the model picked the skill from the
catalog and loaded it at step 1.

### security-review

- **Setup:** Agent Forge 0.14.0, this repository at `c3b9b46`. The skill was
  installed into the fixture with
  `npx skills add <checkout> --skill security-review -a universal`.
- **Fixture:** [`make-review-fixture.sh`](make-review-fixture.sh) builds a
  two-file Python app. Its `feature/search` branch removes a path check, adds
  `subprocess.run(..., shell=True)` on user input and adds an f-string SQL
  query.
- **Task:** "Review the security of the changes on this branch
  (feature/search) compared with main. Report what you find; do not change any
  files."
- **Command:** `agent-forge run --provider gemini --model gemini-4-hydrogen
  --max-iterations 20 --max-cost 0.25 --sandbox-backend bwrap`, with
  `AGENT_FORGE_SKILLS_USER=false`.

| Step | Tool calls |
| --- | --- |
| 1 | `activate_skill(security-review)`, `git_diff(base_ref=main)` |
| 2 | `run_shell` with the skill's triple-dot `git diff main...HEAD`, two `read_file` |
| 3 | `run_shell` to list the repository |
| 4 | Final report |

The report named the command injection (CWE-78), the path traversal from the
removed check (CWE-22) and the SQL injection (CWE-89), each with file, line and
a fix. It followed the skill's format: severity, confidence, preconditions and
open questions. Full text:
[`security-review-report.md`](security-review-report.md). Run summary:
[`security-review-summary.json`](security-review-summary.json).

### document-software

Recorded in Agent Forge's
[Agent Skills live check](https://github.com/akoita/agent-forge/blob/main/docs/eval/agent-skills-2026-12.md)
against this repository at `10e2c65`. `skills/document-software/` is unchanged
between that commit and `c3b9b46`, so the run still applies. The model loaded
the skill, ran its `install_policy.py` and `docs_check` scripts inside the
sandbox, and wrote a README with 0 check errors.

A fresh run on `gemini-4-hydrogen` loaded the skill but stopped at step 3 on
the free tier's quota, so it is not counted.

## Load check

`python .github/scripts/check_agent_forge_skills.py` runs Agent Forge's own
loader over `skills/`. It found 13 skills and 0 diagnostics. CI runs it on
every pull request.

## Limits

- One run per skill, on economy models. This shows the skills work in Agent
  Forge; it does not measure their quality there.
- The remaining supported skills are covered by the load check only.
- `plan-milestone` needs tracker access from the sandbox, which was not tested.
