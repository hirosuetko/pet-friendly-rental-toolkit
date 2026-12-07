# Operations Overview: The System Behind This Repository

*Aggregate figures only, counted from the running system on
2026-12-06. No personal data, no client data, no figures from the
commercial products.*

## Current operation (Claude-orchestrated, since 2026-11-27)

- **145 scheduled jobs** are registered in the current system:
  - 73 recurring — 49 daily, 10 weekly, 7 monthly, 7 interval-based
    (including a 6-hourly public-information watch and 2-hourly
    booking-slot watches)
  - 72 one-shot jobs tied to dated commitments (deadlines, renewals,
    travel, filings)
- **Domains covered:** family logistics (school and lesson runs for
  two children, health administration), residential leasing (two
  rental houses), household finance monitoring, a digital-products
  business (content production, sales operations), and standing
  research watches (local policy, prices, availability).
- **State discipline:** every job works from written state files and
  handover notes; a session that did not write its state down did not
  finish. Decisions and corrections are recorded in the same place
  the next session reads first.
- **Approval gates:** agents may read, draft, schedule, and monitor
  autonomously. Anything that leaves the house — a message, a
  purchase, an application, a filing — requires the operator's
  explicit approval. Cancellations and deletions are never
  autonomous.

## The Grok-orchestrated configuration (2026-11-17 to 2026-11-27)

- ~84 scheduled jobs inventoried for migration; Grok Bot routines
  compressed to 15–20 (email-triggered work, morning/evening
  briefings, deadline consolidation, logistics).
- Grok Bot acted as orchestrator and sole write hub from Nov 24;
  Claude was read-and-alert; Gemini ran public-information watches.
- Ended by the weekly shared-pool limit, not by output quality. See
  `docs/grok-bot-operations-report.md`.

## Why publish aggregates at all

A reviewer cannot inspect a private operations system, and should
not take its existence on faith. These counts are the smallest
verifiable shape of the claim: the system is large enough that its
failure modes (see `docs/failure-taxonomy.md`) are observed data,
not hypotheticals, and small enough that one operator still approves
every outbound action personally.
