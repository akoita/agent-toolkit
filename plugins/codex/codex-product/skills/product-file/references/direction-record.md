# The Direction record

The Direction record answers one question: **why does this product exist, for
whom, and what would make us stop?** Every later decision (what to build
next, which architecture, whether a release worked) points back to it.

It is a one-page form of the Architecture Vision that TOGAF produces in ADM
Phase A: stakeholders, business goals and drivers, constraints, and the scope
of the work. The Statement of Architecture Work, capability assessments and
the communications plan are left out on purpose. A team small enough to fit
in one conversation does not need them.

## Sections

| Section | Write | A good answer | A weak answer |
| --- | --- | --- | --- |
| Who it is for | The people who use or pay, and who is deliberately not served | "Freelance translators who invoice fewer than 20 clients" | "Developers" |
| Problem | What they cannot do today, and how you know | A quoted request, a support thread, a measured failure | A feature description |
| Goals | Two to four outcomes, each with a measure, a target and a date | "30 weekly active users by 2030-06-30" | "Grow adoption" |
| Non-goals | What this product will not do, even if asked | "No team accounts" | Empty |
| Constraints | Money, time, people, law, technology that bound the choices | "One maintainer, five hours a week, no paid infrastructure" | "Limited resources" |
| Horizon | What must be true now, in about six months and in about eighteen months | Three short lines | A feature roadmap |
| Stop conditions | Observable conditions that would make the owner stop or change course | "Fewer than 5 weekly users at the review date" | "If it does not work" |
| Opposite case | The strongest reasons this direction is wrong, then the owner's answer | Reasons with evidence, including one to stop entirely | "No objections" |
| Evidence | Each source used, and each claim that is only an assumption | A list with paths, links or dates | Empty |

## Writing goals

A goal names an outcome for a person, not an output of the team. "Ship the
importer" is an output. "A new user imports their first file in under five
minutes" is an outcome. If no measure exists yet, say so and make the first
goal "be able to measure X by a date".

## Writing stop conditions

Write them before the work, while stopping is still cheap to imagine. Each
condition names a measure, a threshold and the review at which it is read.
A product with no stop condition has already decided never to stop.

## Writing the opposite case

Argue as someone who wants the project cancelled or redirected and who has
read the same evidence. Useful angles:

- The people named do not have this problem, or already solve it another way.
- The goals can be met without building this.
- The constraints make the horizon unreachable.
- The cost of maintaining it exceeds its value to the owner.

The owner's answer follows each point. "Accepted, direction changed" is a
valid answer and the most valuable one.

## When the review comes

Compare each goal's measure with its target and read each stop condition.
Report **not enough evidence** when a measure was never collected. That is a
finding about the product, not a gap in the review.
