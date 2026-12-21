# The three-horizon architecture note

The architecture note answers one question: **does what is built fit where
the product is going now, in about six months and in about eighteen
months?** It reads the Direction record and the architecture as built, and
hands the owner each mismatch as a decision.

It is a one-page form of TOGAF transition architectures: a baseline, the
next transition and a target. Viewpoints, building blocks and the
architecture repository are left out.

## When to use it

- After a Direction record is decided or reviewed.
- Before a change of exposure: the first invites, the first paid sale, a
  new market.
- When a money source starts or ends: a trial, a credit, a grant.

## Sections

| Section | Write | A good answer | A weak answer |
| --- | --- | --- | --- |
| Direction it serves | The Direction record read, with its date, and the goals, constraints and stop conditions that apply | "Direction decided in May: 20 active users by September; freeze if costs exceed the budget" | "Grow the product" |
| Horizons | One row per horizon: what the Direction asks, what is built or planned, whether it fits, and the evidence | Component names, issue numbers and doc paths | "We may need to scale" |
| Runway | Each money source, its spend rate, the date it runs out and the goal it must reach | "A 300 credit at 10 a day lasts 30 days; the user goal is 4 months away" | "Costs are fine" |
| Gaps | Each mismatch, why it matters and its evidence | "The credit ends before the goal it pays for" | A list of best practices |
| Owner decisions | One question per gap, with options and the date it is needed by | "Cut hosting to the budget, raise the budget, or accept the freeze" | "Consider optimizing" |
| Evidence | Each source used, and each claim that is only an assumption | A list with paths, links or dates | Empty |

## Verdicts

| Verdict | Meaning |
| --- | --- |
| Fits | The architecture or an open issue covers what the horizon asks, within its budget. |
| Gap | Something the horizon needs is missing, or costs more than the Direction allows. Add it to `Gaps`. |
| Not enough evidence | You could not check it. **Never a pass.** |

`records_check.py` rejects any other verdict in the `Fits` column, and any
`Lasts until` value that is not a date.

## Procedure

1. **Read the Direction record first,** then the deploy docs, the cost
   sources and the open issues and roadmap for each horizon.
2. **Compute the runway.** Divide each money source by its spend rate and
   write the date it runs out. Compare that date with the first goal or stop
   condition that needs it. In the first trial, this was the step a plain
   chat skipped, and it changed a decision already on record.
3. **Check each horizon against what exists,** not against a description:
   the issues, the roadmap and the record's own goal text. A plain chat
   called designed work "not designed" and a sold product "missing".
4. **Write each gap as one owner decision** with options. Do not decide it.
5. **Correct the Direction record** when the note finds an error in it, and
   say so in both records.

## When the review comes

Redo the runway first: spend rates change after every deploy. Then re-read
the Direction record: a new goal or constraint changes which rows fit.
