# The Obligations record

The Obligations record answers one question: **which legal, regulatory,
contractual and security duties apply to this product now, and who decides
each one?** It routes questions to the right person. It never says a product
is compliant, and it is not legal advice.

It is a just-enough form of the requirements inventory in ISO/IEC 27001:2022
control 5.31 and NIST SSDF practice PO.1, with a one-column delegation
matrix. Formal registers, control mappings and RACI charts are left out.

## When to use it

- Before a change of exposure: the first paid sale, a new country, a new kind
  of user (minors, businesses), a new kind of data, a new supplier.
- At each Direction review.
- When a law's dates move. Rules change on fixed dates and by amendment, so
  a list from memory goes stale.

## Sections

| Section | Write | A good answer | A weak answer |
| --- | --- | --- | --- |
| Scope | What the product does, where, for whom, with what data and suppliers, and what changes soon | "EU web service, users 16+, CVs stored, paid plans in Q1" | "A SaaS" |
| Already handled | Duties the project already covers, and where | "Privacy policy: /legal/privacy, lawyer review in issue 9" | Empty |
| Obligations | One row per duty, with its source, the date you checked it, whether it applies, the product evidence, who decides, the due date and the tracker | Rows with links, dates and file paths | A list of law names |
| Questions for specialists | What a lawyer, accountant or security reviewer must answer, and why now | One question each, with the date that makes it urgent | "Ask a lawyer" |
| Not applicable | Duties considered and ruled out, with the fact that rules them out | "EAA: microenterprise exemption, size confirmed by the accountant" | Empty |
| Evidence | Each source used, and each claim that is only an assumption | A list with paths, links or dates | Empty |

## The Obligations table

| Column | Rule |
| --- | --- |
| Source | The primary text, or a dated official or professional source. Not memory. |
| Checked on | The date you read the source, as `YYYY-MM-DD`. |
| Applies | One of the verdicts below. |
| Evidence in the product | The file, setting or fact that makes it apply or not. Read the product; do not guess. |
| Decides | One role or person. A row with two deciders has none. |
| Due | A date, or the event that makes it due ("before the first paid sale"). |
| Tracked in | The issue or document that holds the follow-up, or "not yet". |

## Verdicts

| Verdict | Meaning |
| --- | --- |
| Applies | The source and the product evidence both say so. |
| Probably | It applies unless an exemption holds; the row names the exemption. |
| Unclear | Needs a specialist; add a question. |
| Not applicable | Ruled out by a fact; move it to Not applicable when settled. |

`records_check.py` rejects any other verdict and any `Checked on` value
that is not a date.

## Procedure

1. **Read the product,** not only its legal pages: what it stores, what it
   generates, what it ships to users' machines, who pays, which suppliers'
   terms it accepts.
2. **List candidate duties** across data protection, consumer law, AI rules,
   product security, platform and supplier policies, tax and invoicing,
   accessibility, and the terms of each supplier and sign-in provider.
3. **Check each date against a source.** This is the step a plain list
   skips. In the first trial, a good plain list named the right law but
   missed a duty in it whose grace period had already ended.
4. **Find the product evidence** for each row, and route it to one person.
5. **Ask only what specialists must answer.** Most rows need the owner.

## When the review comes

Redo the dates first: grace periods end and laws get amended. Then re-read
the scope: a paid plan, a new country or a new feature changes which rows
apply.
