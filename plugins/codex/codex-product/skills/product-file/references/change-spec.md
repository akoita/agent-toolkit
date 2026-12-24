# The change spec

The change spec answers one question: **what must be true for this change to
be accepted, and who agreed?** It is written before the work, approved by one
person, and frozen so that whoever builds the change cannot quietly change
what decides success.

It is a one-page form of the requirement and verification-criteria pairing in
ISO/IEC/IEEE 29148. Requirement identifiers, traceability matrices and
baselining boards are left out.

```mermaid
flowchart LR
    Issue["Issue or request"] --> Draft["Draft:<br/>goal, non-goals, checks"]
    Draft --> Before["Run each check<br/>before the change"]
    Before --> Opposite["Opposite case"]
    Opposite --> Owner{"Owner approves"}
    Owner -->|yes| Freeze["Freeze by digest"]
    Owner -->|no| Draft
    Freeze --> Build["Build, then verify<br/>against the frozen checks"]
```

## When to write one

Write a spec when someone other than the owner, often an agent, builds the
change and a wrong result could pass a weak check. Skip it for a typo, a
dependency bump or a change whose existing tests already say everything.

## Sections

| Section | Write | A good answer | A weak answer |
| --- | --- | --- | --- |
| Goal | What becomes true for a user, and the issue it comes from | "An import of 10,000 rows finishes without a timeout (issue 12)" | "Refactor the importer" |
| Non-goals | What the change must not do | "No change to the file format" | Empty |
| Acceptance checks | One row per behaviour, each with one command or a named person | "Importing a 10,000-row file exits 0", with its command | "Tests pass" |
| Check files | Every file that decides a check's result, with its digest | The test, its fixtures and its configuration | Only the test file |
| Opposite case | The strongest reasons the spec or its checks are wrong, then the owner's answer | "A change that skips bad rows silently passes A1" | "No objections" |
| Evidence | Each source used, and each claim that is only an assumption | A list with paths, links or dates | Empty |

## Writing acceptance checks

- **One behaviour per row.** Name what a user or caller can observe, not how
  the code is written.
- **One command per row,** run from the repository root, that exits 0 only
  when the row is true. Put anything longer, or anything that contains a `|`,
  in a script and list that script under `Check files`.
- **Use "By hand: who looks at what"** when no command can decide. A tool
  cannot enforce that row, so keep these few.

## Before the change

Run every command on the code as it is now and record the result.

| Result | Meaning |
| --- | --- |
| Fails | The behaviour is missing today, so the check can detect it. Confirm that it fails for the expected reason, not a typo or a missing import. |
| Passes | The check guards something that already works. It proves nothing new. |
| Not run | Not tried yet, or a check by hand. Never evidence that the check works. |

A spec where no check fails before the change does not test the change.

## Check files

List every file that can change a check's result: the tests, their fixtures
and snapshots, the test configuration, and any script the command calls. A
file left out can still be edited to make the check pass. So can a file that
does not exist yet: many runners load a configuration file as soon as one
appears. Name that risk in the opposite case.

If a check needs no
file, write `None:` and the reason in place of the table.

Paths are relative to the repository root, with `/` separators. Get the
digests from the repository root:

```bash
python3 path/to/records_check.py --hash tests/test_import.py tests/data/large.csv
```

The digest covers the exact bytes, so a checkout that rewrites line endings
changes it.

## Freezing

Goal, Non-goals, Acceptance checks and Check files are frozen when the owner
approves. The file digests are inside a frozen section, so one value covers
the spec and the content of its check files.

```bash
python3 scripts/records_check.py --digest path/to/spec.md
```

Copy the value into `frozen_sha256`. The checker then reports any later
change to those sections. With `--root`, it also compares each check file
with its recorded digest:

```bash
python3 scripts/records_check.py /path/to/records --root /path/to/repository --check
```

If a check turns out to be wrong, the owner approves a new spec and marks the
old one `superseded`. Do not edit a frozen spec.

**A digest detects a change; it does not stop one.** Someone who can edit the
spec can also recompute its digest. Keep the approved value where the builder
cannot write, such as the approval comment, and compare against that.

## Writing the opposite case

Always answer this first: **what is the laziest change that passes every check
and still misses the goal?** Then consider:

- The goal is already met, or could be met without this change.
- A check encodes one implementation and would reject a better one.
- A non-goal hides work the user will need the same week.

A useful objection usually adds a check or a non-goal. Revise the draft, then
show the owner what remains.

## After the change

Set the status to `retired` once the change is merged or dropped, so the spec
stops asking for a review. The Release record judges whether the change did
its job for users.

## When to drop this record

Compare it with a plain checklist in the issue on the same changes. Stop
writing specs if they cost the reviewer more time than they save, or if they
catch nothing the checklist missed.
