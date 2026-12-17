---
name: product-file
description: >-
  Prepare and maintain the decision records that surround implementation for
  a solo developer or small team, starting with the Direction record: who a
  product is for, the problem, measurable goals, non-goals, constraints,
  horizon and stop conditions. Use when asked to clarify or challenge product
  direction, vision or strategy, to write down why a product or feature
  exists, to review whether a project should continue, change course or
  stop, or to check decision records for missing fields and due reviews.
  Drafts, argues the opposite case and gathers evidence; a named person
  decides.
---

# Keep the product file

A product file is a small set of Markdown records, one per decision that
shapes a product. Coding agents cover implementation. These records cover
what surrounds it: why the product exists, for whom, and when to stop.

This skill prepares a decision. A person takes it.

## Rules

1. **Prepare, do not decide.** Draft, challenge and gather evidence. Never
   set `status: decided`, `decided_on` or `owner` yourself. Ask the owner.
2. **Every record names its owner, audience, limits and review date.** A
   decision without limits gets reused where it does not apply.
3. **Evidence or "assumption".** Each claim cites where it comes from (a
   file, a metric, a user message, an issue) or is labelled an assumption.
   Missing evidence is never a pass.
4. **Argue the opposite case.** Before the owner decides, write the strongest
   case against the draft. Agreement without a challenge is not a review.
5. **Just enough.** A record is one page. If no decision will use a section,
   say "not needed" and why. Do not add records nobody will read.
6. **Say "aligned with", never "compliant".** Records borrow vocabulary from
   recognised standards. They are not a certification and not legal advice.
7. **Keep private facts where the owner keeps them.** Ask where records live
   before writing. Strategy often does not belong in a public repository.

## Where records live

Ask the owner once, then reuse the answer. The default is `docs/product/` in
the project. A private folder outside the repository works the same way: the
checker takes any folder. One file per record, named after its type, such as
`direction.md`.

[The record format](references/record-format.md) defines the header and the
statuses.

## Prepare a Direction record

Use this when a product or a major initiative starts, when the owner asks
"what are we building and why", and at each planned review.

1. **Read first.** Read the project's instructions, README, roadmap, open
   and recently closed work, release notes and any usage or support data the
   owner points to. Read an existing Direction record before proposing a new
   one. Note each source you used.
2. **Draft** from [the template](assets/direction.md). Follow
   [the Direction guide](references/direction-record.md) for each section.
   Keep `status: draft`. Write goals as a measure, a target and a date.
3. **Ask only what the sources cannot answer.** Put at most five questions
   to the owner in one message, most important first.
4. **Argue the opposite case** in the `Opposite case` section: the strongest
   reasons the direction is wrong, each with its evidence. Include at least
   one reason to stop the product entirely.
5. **Hand over for decision.** Show the draft, the open assumptions and the
   opposite case. The owner answers the opposite case in their own words,
   then decides. Record their answer as they gave it.
6. **Record the decision** only after the owner states it: set the status,
   the decision date and the review date they chose.

## Review a Direction record

Run a review when `review_by` is reached or a stop condition is met.

1. Gather what happened since the decision: each goal's measure against its
   target, and each stop condition's current state, with sources.
2. Report per goal: met, missed, or **not enough evidence**.
3. Propose one of **continue**, **change course** or **stop**, with the
   reason in one line. State what you would need to see to propose otherwise.
4. The owner decides. Continue: set a new `review_by`. Change course: write a
   new record and mark the old one `superseded`. Stop: mark it `retired`.

## Check the records

From this skill's directory:

```bash
python3 scripts/records_check.py /path/to/records
python3 scripts/records_check.py /path/to/records --check
```

The first prints one row per record with its problems. The second exits 1
when a record has a missing field, a missing section, an invalid date or a
review that is due, so it can run in CI. The script only reads.

## Report

End with a short report:

- the record path and its status;
- the questions still open for the owner;
- the assumptions that carry the most risk;
- the next review date, or that none is set yet.
