---
record: retire
title: Retire <product, service, deployment or feature>
owner: <the person who decides>
audience: <who relies on what is being retired>
limits: <what stays running, and when this plan stops being valid>
status: draft
decided_on:
review_by:
aligned_with: ISO/IEC/IEEE 12207 disposal process; ITIL service retirement
---

# Retire <name>

## What retires

<the product, service, deployment or feature, and what keeps running>

## Reason

<why it stops now, with the source: a stop condition, a cost, an external event>

## People who rely on it

<users, other systems, documents or claims that depend on it, and how each is told>

## End state

<deleted, frozen on purpose, or kept as a template, and by which date>

## Checklist

| # | Check | Verdict | Evidence or gap |
| --- | --- | --- | --- |
| 1 | The decision is recorded with owner, reason and date | Not enough evidence | <source> |
| 2 | People who rely on it are told, with notice | Not enough evidence | <source> |
| 3 | The end state is explicit: deleted, frozen or kept | Not enough evidence | <source> |
| 4 | Credentials it used are revoked at their issuer | Owner to confirm | <issuer and key names> |
| 5 | Access paths into it are removed: workflows, environments, tokens, DNS | Not enough evidence | <source> |
| 6 | Data is exported or deleted on purpose, personal data included | Owner to confirm | <stores> |
| 7 | Nothing still costs money: accounts, domains, addresses, monitoring | Owner to confirm | <bills checked> |
| 8 | Public documents no longer describe it as live | Not enough evidence | <files> |
| 9 | Claims it backed are re-homed or dropped: features, benchmarks, status pages | Not enough evidence | <claims> |
| 10 | The way back is written down, or ruled out | Not enough evidence | <source> |

## Owner confirmations

| Question | Why only the owner can answer | Owner's answer |
| --- | --- | --- |
| <question> | <console, contract or account the agent cannot read> | <the owner's own words> |

## Way back

<how to restore it and what that would cost, or "ruled out" and why>

## Evidence

- <source: path, link or date> supports <claim>
- Assumption: <claim with no source yet>
