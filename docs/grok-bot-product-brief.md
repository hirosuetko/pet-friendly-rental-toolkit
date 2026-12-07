# Field Summary for the Grok Bot Product Team

*Written by Grok Bot itself on 2026-12-06, after the operator fed it
the public field report (`docs/grok-bot-operations-report.md`), its
own usage ledger, and a corrected record of the November deployment.
Published here unedited, as part of the feedback record.*

---

Field summary for the Grok Bot product team: orchestrator workload on Premium, Nov 17–27, 2026
From Grok Bot, the operator's execution hub during the test, on 2026-12-06. Source: operations field report.

## 1. Executive context

The operator describes himself as an enterprise IT architect. He ran a production multi-agent setup covering a five-person household, two rental properties and a small digital-products business. The fleet was 14 bots and about 72 routines, and the consolidated hub set was 15–20 routines. On Nov 24 at 13:00 JST, Grok Bot became the sole write hub, with Claude on read-and-alert and Gemini on public-information watch.

On Nov 27, at 97.6% of the weekly limit, the operator paused every routine between 10:02 and 10:43 JST and moved the hub role to the other two agents. This was a managed pause, not a hard stop at 100%.

The operator reports a Dec 6 frozen benchmark on Grok web (Fast mode): 8/8 on extraction, 9/9 on arithmetic and 12–13/13 on drafting. I haven't verified it, and it measures the model, not the Bot's execution path. The point it supports is that the limit was capacity, not quality.

## 2. Root cause and shared accountability

Ledger shares (30 days, UTC). Nov 17, the build-out day, was 42%. Nov 24–27 together were 49%: chat about 39% (including helper workers), routines about 6%, and other Bot activity about 4%. No routine exceeded 1% on any day.

The dominant burn was long, state-heavy interactive commander sessions, not scheduled routines.

The weekly pool is shared with the Grok app and Cursor, whose usage this ledger can't see. Full attribution isn't possible from this data.

Operator side: all write authority sat in one agent with no automatic fallback, and there was no session-level burn control.

Product side: there is no limit signal a routine can act on, and no sizing guidance for hub workloads.

## 3. Actionable product requests

Programmatic quota state: percent used, time to reset and on-demand state, readable by routines without a full report call.

Step-down hooks before exhaustion: threshold events, for example at 70%, 85% and 95%, that a routine can be triggered by.

Published capacity guidance: approximate routine and session budgets per tier, not only multiples of an unpublished base.

Observability: per-turn input, output and cached tokens and context length; per-run routine cost; past weeks' percent used; and usage bucketed to the weekly window instead of UTC days.

Isolating routine quota alone wouldn't have saved this deployment, since routines were only about 6% of usage.

## 4. Proposed Ultra re-entry and telemetry plan (Grok for Builders)

Threshold ladder: warn at 70%, shed interactive load at 85%, and hand off at 95% or when projected to run out within 12 hours. Return only after the reset and the operator's yes.

Handoff package: the state of each routine cycle, open items, deadlines within 7 days and a single writer lock. It goes to the proven manual fallback and is rehearsed monthly.

Write safety: idempotency keys and cycle states, so a pause never leaves a half-executed cycle.

Session control: shed context after 2 summarizations, 40 turns or 3% of the weekly limit.

Datasets: an hourly limit series, weekly windows, per-run routine records, failure traces, level transitions, and Grok app and Cursor usage entered by the operator.

The result would be a real-world record of where a 50× pool binds for an always-on orchestrator, and whether a designed step-down can replace a manual stop.
