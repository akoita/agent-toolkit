# The Release record

The Release record answers one question: **did this release do its job, so
we keep it, adjust it or roll it back?** It is written before the release,
frozen, and filled in after.

It is a one-page form of the ISO/IEC/IEEE 12207 validation and transition
processes: state what success looks like before transition, then validate
the deployed result against it. Formal validation plans and acceptance
boards are left out.

```mermaid
flowchart LR
    Plan["Before release:<br/>goal, evidence, checks, triggers"] --> Freeze["Freeze at release<br/>(digest in header)"]
    Freeze --> Check["At each check:<br/>results on the deployed version"]
    Check --> Decide{"Owner decides"}
    Decide -->|keep| Keep["Keep"]
    Decide -->|adjust| Fix["Fix forward"]
    Decide -->|roll back| Back["Roll back"]
```

## Sections

| Section | Written | A good answer | A weak answer |
| --- | --- | --- | --- |
| Goal | Before release | "A new user starts Studio on WSL without a hang" | "Bug fixes" |
| Evidence needed | Before release | Signals read from the exact published artifact, with expected values | "Check it works" |
| When to check | Before release | Dated checks, each naming its signals | "Later" |
| Triggers | Before release | Conditions on the signals for roll back, adjust and keep | "If something breaks" |
| Results | After release | Per signal: deployed version confirmed, actual value, verdict, time spent | Verdicts with no value |
| Decision | After release | The trigger that fired and the owner's words | A decision with no trigger |
| Evidence | Both | Paths, links, run ids and dates | Empty |

## Freezing

Goal, Evidence needed, When to check and Triggers are frozen at release.
Before the tag, run:

```bash
python3 scripts/records_check.py --digest path/to/release.md
```

Copy the printed value into `frozen_sha256` and set `released_on`. From then
on the checker reports any change to those four sections. A plan edited
after the facts are in is no longer a test.

## Verdicts

| Verdict | Meaning |
| --- | --- |
| Meets | The actual value is in the expected range, measured on the deployed version. |
| Misses | Measured on the deployed version, and out of range. |
| Not enough evidence | Not measured, or not on the deployed version. Never a pass. |
| Pending | Its check date has not come yet. |

## Lessons from the first trial

- **Check the published artifact, not the checkout.** A fix that works from
  source may not exist in the package users install.
- **A good plain checklist plans the same checks.** The record's value is
  writing them before the tag and running them on the artifact. If gathering
  evidence is quick, do it by hand; build tooling only when it is the hard
  part.
