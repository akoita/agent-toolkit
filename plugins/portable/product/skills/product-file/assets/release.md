---
record: release
title: Release <version>
owner: <the person who decides keep, adjust or roll back>
audience: <who relies on this release>
limits: <what this release record does not judge, and when it stops being valid>
status: draft
decided_on:
review_by:
released_on:
frozen_sha256:
aligned_with: ISO/IEC/IEEE 12207 validation and transition processes
---

# Release <version>

## Goal

<what this release should change for users, in one or two sentences>

## Evidence needed

| # | Signal | Where it comes from | Expected value or range |
| --- | --- | --- | --- |
| E1 | <what is observed> | <the exact deployed artifact, metric or report> | <value> |

## When to check

| Check | When | Signals |
| --- | --- | --- |
| C1 | <date, or after N runs> | E1 |

## Triggers

- **Roll back if:** <condition on the signals>
- **Adjust if:** <condition>
- **Keep if:** <condition>

## Results

| Signal | Deployed version confirmed | Actual value | Verdict | Time to gather |
| --- | --- | --- | --- | --- |
| E1 | <yes or no, and how> | <value> | Pending | <minutes> |

## Decision

<keep, adjust or roll back, the trigger that fired, and the owner's words>

## Evidence

- <source: path, link or date> supports <claim>
- Assumption: <claim with no source yet>
