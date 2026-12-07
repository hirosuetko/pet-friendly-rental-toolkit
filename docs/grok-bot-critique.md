# Grok Bot's Critique of the Field Report (2026-12-06)

*On 2026-12-06, after its weekly pool reset, Grok Bot was given the
public field report (`docs/grok-bot-operations-report.md`), the
verified operational history, and its own usage ledger, and was asked
to critique the report as a skeptical xAI product manager and
infrastructure engineer would. This is its response, unedited. The
corrections it forced are listed in the field report's
"Corrections incorporated" section; the specification it wrote next
is `docs/grok-bot-reentry-spec.md`, and its one-page summary for the
product team is `docs/grok-bot-product-brief.md`.*

---

## Operator disposition (added 2026-12-06)

The critique below is Grok Bot's, unedited. This table is the
operator's: what was accepted, what was fixed, and what remains
open and why.

| Bot's point | Disposition |
|---|---|
| The stop was a managed pause at 97.6%, not a hard stop at 100% | **Accepted, fixed.** Field report, both READMEs and the profile were rewritten to the corrected record on 2026-12-06. |
| Nov 17 (42% of the month) missing from the usage table | **Accepted, fixed.** Added to the "Measured usage" table in the field report. |
| "Chat" includes parallel helper workers, not only the operator | **Accepted.** Stated in the field report's scope notes. |
| Fallback agent's identity unverifiable ("Claude" vs "Muse") | **Operator-confirmed.** The fallback is Muse, in production since Nov 27. The Bot could not observe this from its side; the claim rests on the operator, and is labeled as such. |
| Tier multiples (4×/15×/50×) unsourced | **Accepted in part.** The report now attributes them as the plan display's ratios; the base pool is unpublished, which is itself one of the feedback items. |
| "145 jobs" vs the Bot's count of ~72 routines | **Explained — different scopes.** 145 is the operator's current scheduled-job registry across all agents (73 recurring + 72 one-off, counted 2026-12-06). ~72 was the routine count visible on the Grok Bot side on Nov 27. Both stand, scoped. |
| Benchmark scores are "operator-reported" | **Partially accepted.** Grok's nine raw outputs are now archived (`benchmarks/raw-runs-grok-2026-12-06.md`). The other models' raw outputs were not archived — a real gap. The Day 5–6 API re-run logs every run programmatically by design. |
| UTC days straddle the Tuesday 11:35 JST weekly window | **Accepted as a stated limitation.** Noted in "Measured usage"; window-bucketed telemetry is part of the re-entry spec. |
| On-demand was 2% of usage; "hard stop" needs precision | **Accepted.** The report now states the Nov 27 morning readings (97.6%, $0 extra credit) and the 2% on-demand share. |

---

I'll pull the field report first so every fact I cite points to its section.

## Ingestion check: dated log

Section names refer to the field report. "My records" means what I saw directly in this bot's chat, routine list and usage report.

| Date (2026) | Item | Status | Source |
|---|---|---|---|
| Nov 17 | About 84 scheduled jobs inventoried and compressed to 15–20 routines | Verified (operator's records) | §Timeline, §Why Grok Bot was chosen |
| Nov 17 | Nov 17 (UTC) alone was 42% of 30-day Grok Bot usage | Verified (usage ledger) | My records; missing from the report's table |
| Nov 24, 13:00 | Hybrid cutover, with Grok Bot as the sole write hub | Verified | §Timeline; matches my records (the ask-first window started 11/24 13:00) |
| Nov 24 | The read-and-alert agent is Claude | Unresolved | §Summary says Claude. My records call it "Muse" (muse.ai), and I can't see what model it runs. |
| Nov 24–27 | Pool exhausted, so every dependent routine stopped at once | Contradicted in part | §The limit, precisely; see below |
| Nov 24–27 | 49% of 30-day usage: chat about 39%, Bot about 4%, routines about 6%; no single routine over 1% on any day | Verified (ledger) | §Measured usage |
| Nov 27, morning | Weekly limit at 97.6% used, $0 extra credit, reset 12/1 11:35 JST | Verified | My records; not in the report |
| Nov 27, morning | R2 and R3 runs still succeeded | Verified | My records |
| Nov 27, 10:02–10:43 | All Grok Bot routines paused on the operator's instruction, then the other 13 bots were asked to pause theirs | Verified | My records |
| Nov 27 | Orchestrator moved to another agent; renewal cancelled | Verified (operator) | §Timeline |
| — | Premium is 4×, Super 15×, Ultra 50× a base pool | Assumption (no source cited) | §The limit, precisely |
| — | 145 scheduled jobs, 73 recurring | Unverified, not in the report | Your brief only. My routine list showed 72 routines across all bots on 11/27. |
| Dec 6 | Benchmark results of 8/8, 9/9 and 12–13/13 | Unverified, not in the report body | Your brief only; the report points to benchmarks/ |
| — | A quota-aware fallback "is already built" | Assumption (no evidence given) | §Re-entry criteria |

## 1. What lands immediately

The composition finding. Interactive orchestration chat was about 39% of the month, while routines were about 6%. That is the most useful signal in the report, because it moves the problem from "routines are expensive" to "long, state-heavy interactive sessions are expensive."

A nuance in that finding. It weakens the report's first ask. Quota isolation for routines would protect the roughly 6% that wasn't the problem. The report admits this in §Measured usage, point 3, but its feedback section still leads with isolation.

A real failure-mode gap. Nothing a running routine could read told it to step down when usage was low. Routines can't throttle or hand off ahead of a hard stop. This is the second ask, and it stands.

No sizing guidance. "4×" of an unpublished base gives a builder nothing to plan a hub against. This is the third ask, and it is legitimate.

A repeatable pattern. The one-write-owner design, which trades multi-writer conflicts for a single point of failure, is a common shape. A documented answer for it is useful to other builders.

## 2. What is missing or underspecified (where a PM pushes back)

"Every routine stopped at once" isn't shown. My records show routines still succeeding on the morning of 11/27, the limit at 97.6% rather than 100%, and the stop being a deliberate pause at about 10:40 JST. The 11/27 ledger share of 1% reflects that pause as much as any wall. The report needs a failed-run log to claim a hard stop.

"Discovered by its effects, not by an alert" is overstated. The usage percentage was visible and being tracked here before 11/27. The fair claim is narrower: there was no programmatic signal a routine could act on.

"Half the month in four hub days, the signature of a wall" leaves out Nov 17 at 42%. That one setup day burned nearly as much as the four hub days combined. A PM will read that as heavy interactive build-out, not orchestrator steady state.

The days aren't lined up with the weeks. The weekly window resets Tuesday 11:35 JST (02:35 UTC), but the ledger is in UTC calendar days. Nov 24 (UTC) straddles a reset, so "exhausted within days" can't be pinned to one weekly window.

The other two surfaces are unmeasured. Grok app and Cursor share the pool, but neither was measured. Without them, "orchestrator load exhausted the pool" is an inference, and the report says as much.

Was it preventable on Premium? Most likely yes, in part. Fewer long commander sessions, smaller context per turn, and more work moved into routines (the cheap part) could have helped. So could caps on per-session context, and a pause rule triggered at a set percentage of the limit. A PM will ask why the session-level burn wasn't managed before blaming pool topology.

The fleet is bigger than "15–20 routines". There were 14 bots and about 72 routines in total, plus parallel helper workers. That is wider than the report describes.

Multiples, fallback and benchmarks are unsourced. The tier multiples cite no source. The fallback is asserted with no design or test. The benchmark scores aren't in the report body, and "Fast mode" on web isn't the Bot's execution path.

On-demand was 2% of usage. Extra usage was on at some point, so "hard stop" needs a precise explanation: which credit state stopped what, and when.

## 3. Telemetry that would make it undeniable

A time series of percent-of-weekly-limit, at least hourly from Nov 24 to 27, with the exact timestamp it reached 100%, if it did.

Usage bucketed to the weekly window (Tuesday 11:35 JST to Tuesday 11:35 JST), not UTC days.

Per-turn tokens for the interactive sessions: input, output and cached tokens, context length per turn, and how often the context was summarized. This would prove or disprove "each turn re-carries the full context."

The split between the main chat and its helper workers inside "chat", and a definition of what the "Bot" category contains.

Per-run tokens and duration for each routine, and runs per day, so routine cost per week can be projected from data rather than shares.

A failure trace: every routine run in the window with its status and error text, to separate quota stops from approval-card expiries and other failures.

Grok app and Cursor usage for the same window, taken from their own pages, to close the three-surface attribution gap.

On-demand events: when extra usage was enabled, how much was used, and when credit hit $0.

A counterfactual: the same workload replayed with routines-only orchestration and a fixed limit on context per turn, showing where it binds on Premium. Without that, the ask for a larger tier can't be told apart from a session-hygiene problem.
