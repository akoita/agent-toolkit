# product

Prepare the decisions that surround implementation, for Claude Code. Coding
agents cover the code. This bundle covers why a product exists, for whom,
and when to stop, for a solo developer or a small team.

> **Experimental.** Each record type is kept only while trials show it leads
> to decisions a plain checklist does not.

The bundle ships `product-file`, which:

- drafts a one-page **Direction record**: who the product is for, the
  problem, measurable goals, non-goals, constraints, horizon and stop
  conditions;
- plans a **Release record** before the tag (goal, signals from the
  published artifact, check dates, triggers), freezes it with a digest, and
  fills in the results to propose keep, adjust or roll back;
- triages an **Obligations record**: which legal, regulatory and security
  duties apply now, each with a dated source, product evidence and one
  person who decides, and the questions to route to a lawyer or accountant;
- drafts or replays a **Retire record** when a product, service,
  deployment or feature stops: end state, credentials at their issuer,
  data, public claims and the way back, with each check marked met,
  missed or not enough evidence;
- writes a **three-horizon architecture note**: whether what is built fits
  the direction now, in about six months and in about eighteen months, with
  the runway of each money source and each gap as an owner decision;
- drafts a **change spec** from an issue: goal, non-goals and acceptance
  checks, each run before the change, then frozen by digest together with the
  files that decide them once the owner approves;
- argues the opposite case before the owner decides, and never marks a
  record as decided itself;
- checks records for missing fields, missing sections and reviews that are
  due.

Records are plain Markdown. They borrow vocabulary from recognised standards
(the Direction record is aligned with TOGAF ADM Phase A, the Retire record
with the ISO/IEC/IEEE 12207 disposal process and ITIL service retirement,
the Obligations record with ISO/IEC 27001:2022 control 5.31, the Release
record with the ISO/IEC/IEEE 12207 validation and transition processes, the
architecture note with TOGAF transition architectures, the change spec with
ISO/IEC/IEEE 29148 verification criteria) in a just-enough form. They are not a certification and not legal advice.

## Install

```bash
claude plugin marketplace add .
claude plugin install product@agent-toolkit
```

For an individual skill installation without the plugin:

```bash
npx skills add akoita/agent-toolkit --skill product-file -g -a claude-code
```

## Use it

Ask the agent to draft a Direction record for the project. It reads the
repository, asks at most five questions, writes the draft with the opposite
case, and hands it to you to decide. Records live in `docs/product/` unless
you name another folder, such as a private one outside the repository.

## Check the records

From the skill directory:

```bash
python3 scripts/records_check.py /path/to/records
python3 scripts/records_check.py /path/to/records --check
```

The first prints one row per record with its problems. The second exits 1
when a record has a problem, including a review that is due; run it in CI or
on a schedule. `references/record-format.md` lists every check.
