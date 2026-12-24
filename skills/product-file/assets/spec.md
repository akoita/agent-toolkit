---
record: spec
title: <change, in one line>
owner: <the person who approves the checks>
audience: <who builds the change and who reviews it>
limits: <what this spec does not cover, and when it stops being valid>
status: draft
decided_on:
review_by:
frozen_sha256:
aligned_with: ISO/IEC/IEEE 29148 requirements and verification criteria
---

# <change, in one line>

## Goal

<what is true for a user after this change that is not true today, and the issue it comes from>

## Non-goals

- <what this change must not do, even if it looks related>

## Acceptance checks

| # | What must be true | Command | Before the change |
| --- | --- | --- | --- |
| A1 | <observable behaviour> | <one command from the repository root, or "By hand: who looks at what"> | Not run |

## Check files

| File | Used by | SHA-256 |
| --- | --- | --- |
| <path from the repository root> | A1 | <digest> |

## Opposite case

| Reason the spec or its checks are wrong | Evidence | Owner's answer |
| --- | --- | --- |
| <a change that passes every check and still misses the goal> | <source> | <the owner's own words> |

## Evidence

- <source: path, link or date> supports <claim>
- Assumption: <claim with no source yet>
