# Record format

Every record is a Markdown file that starts with a header between two `---`
lines. The header holds simple `key: value` pairs.

```markdown
---
record: direction
title: Example product direction
owner: Jane Doe
audience: Contributors and early users
limits: Covers the hosted service only, valid while usage stays under 100 accounts
status: draft
decided_on:
review_by:
aligned_with: TOGAF ADM Phase A (Architecture Vision)
---
```

## Header fields

| Field | Required | Meaning |
| --- | --- | --- |
| `record` | Always | The record type. Supported: `direction`, `release`, `obligations`, `retire`, `architecture`, `spec`. |
| `title` | Always | A short name for the decision. |
| `owner` | Always | The person who decides and answers for the decision. One name. |
| `audience` | Always | Who relies on this decision. |
| `limits` | Always | What the decision does not cover, and the conditions under which it stops being valid. |
| `status` | Always | One of the statuses below. |
| `decided_on` | When decided | The date the owner decided, as `YYYY-MM-DD`. |
| `review_by` | When decided | The date by which the owner reviews the decision, as `YYYY-MM-DD`. |
| `released_on` | Release records, when frozen | The release date, as `YYYY-MM-DD`. |
| `frozen_sha256` | Release records, at release. Specs, at approval | The digest of the record's frozen sections, from `records_check.py --digest`. |
| `aligned_with` | Optional | The standard and clause the record takes its vocabulary from. |

## Statuses

```mermaid
stateDiagram-v2
    [*] --> draft
    draft --> decided: owner decides
    decided --> decided: review, continue
    decided --> superseded: review, change course
    decided --> retired: review, stop
    superseded --> [*]
    retired --> [*]
```

| Status | Meaning | Set by |
| --- | --- | --- |
| `draft` | Being prepared. Nobody should rely on it. | Anyone |
| `decided` | The owner took the decision. It is in force until `review_by`. | The owner |
| `superseded` | Replaced by a newer record. Kept for history. | The owner |
| `retired` | The product or initiative stopped, or the change a spec describes was merged or dropped. | The owner |

## What the checker reports

| Problem | Applies to |
| --- | --- |
| A required header field is missing or empty | Every record |
| `status` or `record` has an unknown value | Every record |
| A date is not `YYYY-MM-DD` | Every record |
| `decided_on` or `review_by` is missing | `decided` records |
| `review_by` is before `decided_on` | `decided` records |
| The review is due (`review_by` is today or earlier) | `decided` records |
| A required section is missing or empty | `draft` and `decided` records |
| A table verdict is not one of the allowed verdicts | `draft` and `decided` Release, Retire, Obligations, architecture and spec records |
| A frozen section changed after it was frozen | Release records and specs with `frozen_sha256` |
| `frozen_sha256` is set without `released_on` | Release records |
| A decided record was never frozen | `decided` Release records and specs |
| A check file's path leaves the repository, or its digest is not a SHA-256 | `draft` and `decided` specs (a template placeholder is allowed in a draft) |
| A check file is missing or differs from its digest | `draft` and `decided` specs, only with `--root` |
| A `Checked on` or `Lasts until` cell is not a `YYYY-MM-DD` date | `draft` and `decided` Obligations and architecture records (a template placeholder is allowed in a draft) |
| A template placeholder (`<...>`) is still present | `decided` records |

## How the frozen digest is computed

Another tool can recompute `frozen_sha256` without this script:

1. Convert line endings to `\n` and drop the header.
2. Take each frozen section in the order below. Its text runs to the next
   level-two heading outside a code fence, with surrounding whitespace removed.
3. Join them as `## <name>\n<text>\n`, encode as UTF-8 and take the SHA-256.

| Record | Frozen sections, in order |
| --- | --- |
| `release` | Goal, Evidence needed, When to check, Triggers |
| `spec` | Goal, Non-goals, Acceptance checks, Check files |
