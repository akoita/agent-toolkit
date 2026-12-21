# The Retire record

The Retire record answers one question: **when something stops, did
everything it touched stop with it?** It covers a product, a hosted service,
a deployment, a feature or a supported version.

It is a one-page form of the ISO/IEC/IEEE 12207 disposal process and ITIL
service retirement, with the end-of-life duties of data protection law and
the EU Cyber Resilience Act cut down to what one person can check. Formal
disposal strategies, archive audits and sign-off boards are left out.

## When to use it

- **Before** a planned stop: write it, then work through the checklist.
- **After** an unplanned stop, such as a suspended cloud account or an
  expired contract: replay the checklist on what already happened. Unplanned
  stops leave the most gaps.

## Sections

| Section | Write | A good answer | A weak answer |
| --- | --- | --- | --- |
| What retires | The exact thing that stops, and what keeps running | "The dev deployment on cloud project X; staging config stays as a template" | "Dev" |
| Reason | Why now, with its source | "Billing suspended on 2030-03-01, owner chose not to restore it" | "No longer needed" |
| People who rely on it | Users, systems, documents and claims that depend on it, and how each is told | "No outside users; feature catalog row and status page" | Empty |
| End state | Deleted, frozen on purpose, or kept as a template, with a date | "Project deleted by 2030-04-01" | "Suspended" |
| Checklist | Each check with a verdict and its evidence | Verdicts backed by a path, link or date | All "met" with no source |
| Owner confirmations | What only the owner can check, and why | "Key revoked at the vendor? The vendor console is not readable by the agent" | Empty |
| Way back | How to restore it and the cost, or why it is ruled out | "Terraform template kept; about an hour to rebuild" | Empty |
| Evidence | Each source used, and each claim that is only an assumption | A list with paths, links or dates | Empty |

## Verdicts

Each checklist row takes one verdict:

| Verdict | Meaning |
| --- | --- |
| Met | Checked, with evidence. |
| Missed | Checked, and the step was not done. Say what to do. |
| Not applicable | The check does not apply. Say why. |
| Not enough evidence | The agent could not verify it. Never a pass. |
| Owner to confirm | Only the owner can verify it: a console, a contract or an account the agent cannot read. Add a row to Owner confirmations. |

`records_check.py` rejects any other verdict, so a row cannot quietly read
"done" or "probably".

## Where the gaps usually are

A replay on a retired cloud deployment found that the decision and the way
back were recorded, but the end state, credentials at their issuer, data and
public claims were not. Look hardest at:

- **End state.** "Suspended" is not an end state. A suspended account can be
  purged by the provider or come back with everything in it.
- **Credentials at their issuer.** Deleting a secret store does not revoke
  the key at the vendor that issued it.
- **Claims.** A feature marked available, a benchmark or a status page that
  the retired thing was the only proof of.

## Closing the record

The owner marks the record `decided` when they choose to retire. Set
`review_by` to the date by which every row should be Met or Not applicable.
At that date, any row still Missed, Not enough evidence or Owner to confirm is
reported. When every row is closed, the owner marks the record `retired`.
