---
name: product-file
description: >-
  Prepare and maintain the decision records that surround implementation for
  a solo developer or small team, starting with the Direction record: who a
  product is for, the problem, measurable goals, non-goals, constraints,
  horizon and stop conditions. Use when asked to clarify or challenge product
  direction, vision or strategy, to write down why a product or feature
  exists, to review whether a project should continue, change course or
  stop, to plan a release's success signals and later decide whether to
  keep, adjust or roll it back, to triage which legal, regulatory and security duties apply and
  who decides each one, to plan or replay the retirement of a product, service, deployment
  or feature, to check whether the architecture fits the direction now, in
  six months and in eighteen months, to turn an issue into a change spec with
  acceptance checks, or to check decision records for missing fields and due
  reviews.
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

## Prepare a Release record

Use this before every release that changes what users get, then at each
planned check after it.

1. **Before the tag,** draft from [the template](assets/release.md),
   following [the Release guide](references/release-record.md): the goal for
   users, the signals with expected values, when to check, and the triggers
   for roll back, adjust and keep. Read signals from the **exact published
   artifact** (the package, image or deployment users get), not the checkout.
2. **Freeze it:** run `python3 scripts/records_check.py --digest <file>`,
   put the value in `frozen_sha256`, and set `released_on`. Never edit the
   frozen sections afterwards; note late ideas under `Evidence`.
3. **At each check,** fill `Results`: confirm the deployed version, write the
   actual value, the verdict and the minutes it took. Missing evidence is
   **Not enough evidence**, never a pass.
4. **Propose** keep, adjust or roll back by naming the trigger that fired.
   The owner decides; record their words in `Decision`.

## Prepare an Obligations record

Use this before a change of exposure (the first paid sale, a new country, a
new kind of user, data or supplier) and at each Direction review.

1. **Read the product,** not only its legal pages: what it stores, generates
   and ships, who pays, and which suppliers' terms it accepts. Read the
   existing legal documents and open legal issues; list them under
   `Already handled`.
2. **Draft** from [the template](assets/obligations.md), following
   [the Obligations guide](references/obligations-triage.md).
3. **Check every date against a source** and write the day you read it in
   `Checked on`. Never fill a date from memory: grace periods end and laws
   get amended.
4. **Give every row product evidence and one person who decides.** Turn what
   needs a specialist into one question in `Questions for specialists`.
5. **Never write that the product is compliant.** Hand over the rows that
   apply or are unclear, most urgent first. The owner decides what to do
   and where to track it.

## Prepare a Retire record

Use this before stopping a product, a hosted service, a deployment, a
feature or a supported version, and after an unplanned stop (a suspended
account, an expired contract) to replay what was missed.

1. **Read first.** Find everything the retired thing touched: deploy
   workflows, infrastructure code, secret names, environments, docs, feature
   catalogs, status pages and benchmark claims. Note each source.
2. **Draft** from [the template](assets/retire.md). Follow
   [the Retire guide](references/retire-plan.md). Give every checklist row a
   verdict and its evidence.
3. **Separate what you checked from what only the owner can check.** A
   console, a contract or an account you cannot read is **Owner to confirm**,
   with a row in `Owner confirmations`. Never guess it as met.
4. **Fix what you can and the owner allows,** such as a document that still
   calls the thing live, and cite the change as evidence.
5. **Hand over** the missed rows and the owner questions, most important
   first. The owner decides the end state and the date.

## Prepare an architecture note

Use this after a Direction record is decided or reviewed, before a change of
exposure, and when a money source starts or ends.

1. **Read the Direction record,** then the deploy docs, the cost sources and
   the open issues and roadmap for each horizon.
2. **Draft** from [the template](assets/architecture.md), following
   [the architecture note guide](references/architecture-note.md).
3. **Compute the runway:** each money source divided by its spend rate gives
   the date it runs out. Compare it with the first goal or stop condition
   that needs it.
4. **Check each horizon against what exists:** the issues, the roadmap and
   the record's own goal text, not a description. What you could not check
   is **Not enough evidence**, never a fit.
5. **Hand over each gap as one owner decision** with options. Correct the
   Direction record when the note finds an error in it.

## Prepare a change spec

Use this before someone else, often an agent, builds a change whose result a
weak check could let through. Skip it for trivial changes.

1. **Read first.** Read the issue and its comments, the code it touches, the
   tests that cover it today and the project's instructions.
2. **Draft** from [the template](assets/spec.md), following
   [the change spec guide](references/change-spec.md). Turn each acceptance
   criterion into one observable behaviour with one command. Record what the
   issue leaves open as an assumption.
3. **Run each command before the change** and record `Fails` or `Passes`. If
   every check already passes, the spec does not test the change.
4. **List every file that decides a result** under `Check files`, with digests
   from `python3 scripts/records_check.py --hash <file>...`.
5. **Argue the opposite case,** starting with the laziest change that passes
   every check and still misses the goal. Add the check that would catch it.
6. **Hand over for approval.** After the owner approves, put the value from
   `--digest` in `frozen_sha256` and record their decision. Never edit a
   frozen section or a check file afterwards; propose a new spec instead.

## Check the records

From this skill's directory:

```bash
python3 scripts/records_check.py /path/to/records
python3 scripts/records_check.py /path/to/records --check
```

The first prints one row per record with its problems. The second exits 1
when a record has a missing field, a missing section, an invalid date or a
review that is due, so it can run in CI. Add `--root /path/to/repository` to
compare a spec's check files with their digests. The script only reads.

## Report

End with a short report:

- the record path and its status;
- the questions still open for the owner;
- the assumptions that carry the most risk;
- the next review date, or that none is set yet.
