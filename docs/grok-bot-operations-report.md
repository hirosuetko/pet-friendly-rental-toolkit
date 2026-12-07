# Field Report: Running Grok Bot as the Orchestrator of a Multi-Agent Operation

*A first-hand operations report, written for the Grok for Builders
application. Dates and figures are from the author's own records.
Company and family names are omitted.*

*Note on provenance: the production environment is private and this
repository was created on 2026-12-06, so the records published here
are sanitized operator exports — including the usage figures Grok
Bot read back from its own ledger on 2026-12-06 — not third-party
audits. Claims are stated only where a record supports them, and
the limits of each record are stated with it.*

## Summary

In November 2026 I built a multi-agent operations system for my real
workloads — family logistics for a household of five, two rental
houses, and a small digital-products business — and put **Grok Bot in
the orchestrator seat**: the single write hub and high-reasoning layer,
with Claude in a read-and-alert role and Gemini on public-information
research. The architecture worked. The usage economics did not: Grok
Bot's weekly shared token pool (shared across Grok Bot, the Grok app,
and Cursor) reached 97.6% within four days under orchestrator load,
which made the orchestrator a single point of failure for the whole
operation. On 2026-11-27 I paused the Bot's routines deliberately,
ahead of the wall, and migrated the orchestrator role to Claude.

I am applying to Grok for Builders to re-run the same architecture on
the Ultra tier (a materially larger shared pool) and publish the
comparison: where the pool binds, how the products behave as an
always-on operations layer, and what breaks in Japanese-language,
multi-turn, state-heavy work.

## Timeline

| Date (2026) | Event |
|---|---|
| Nov 17 | Migration project starts: inventory of ~84 scheduled jobs; Grok Bot routines designed and compressed to 15–20 |
| Nov 24, 13:00 | Hybrid operation goes live: Grok Bot = orchestrator and sole write hub; Claude = read & alert; Gemini = public-information watch |
| Nov 24–27 | Pool approached its limit under orchestrator load (97.6% of the weekly limit by Nov 27 morning, $0 extra credit remaining) |
| Nov 27 | 10:02–10:43 JST: all Grok Bot routines paused on my instruction; orchestrator role migrated to Claude; Grok subscription not renewed (access continues through its paid validity period and remains in use for evaluation) |

## Why Grok Bot was chosen for the hub role

The consolidation was deliberate. Running three models with write
access had produced the classic multi-writer problems: overlapping
schedules, state drift between agents, and no single owner for an
outbound action. Grok Bot offered a named, persistent agent with its
own computer, routines, and approval gates: one execution owner,
with Claude demoted to read-and-alert and Gemini to research. The
coordination benefits were real while it ran. The blocker turned out
to be quota topology, not the execution concept.

One point of intent, for the record: the three-way split was not my
first-choice architecture. The design goal in November was to put
the whole operation on Grok Bot. The split was itself the first
concession to the pool: research moved to Gemini and read/alert to
Claude because the shared pool visibly could not carry all three
roles. Even the reduced, hub-only load brought the pool to 97.6%
within days of the cutover.

The consolidation pattern itself, for other builders attempting the
same shape: inventory every recurring job first (mine came to ~84);
group by trigger (time, mail, state change) and by write target;
merge jobs that share a target and a cadence; cap the routine count
at what one operator can audit (mine compressed to 15–20); give each
routine a written state file and a single approval gate for outbound
actions.

## My own design error, stated plainly

Centralizing all write authority in one hub, on a consumer-tier
shared pool, **without a quota-aware fallback**, amplified the blast
radius. That trade-off was mine: I accepted a single point of failure
in exchange for eliminating multi-writer conflicts, and I did not
build the automatic failover that the design required. The shared
pool is xAI's product decision; the missing fallback was my
architecture decision. Both are documented here because both are
needed to reproduce or avoid the outcome.

## The limit, precisely

- Grok's usage cap is a **weekly shared pool** spanning Grok Bot, the
  Grok app, and Cursor. No absolute token figure is published; tiers
  are expressed as multiples of a base (Premium 4×, Super 15×,
  Ultra 50× — multiples as displayed in the plan materials).
- An orchestrator is the worst possible tenant for a shared pool: it
  touches every workflow, holds the longest contexts, and cannot pause
  without pausing everything downstream.
- The failure mode is not graceful degradation. When the pool binds,
  the write hub stops, and with it every routine that depends on it.
  In my case the stop was managed rather than sudden — I intervened
  at 97.6% and paused the fleet myself — but that was operator
  vigilance, not a product mechanism: nothing in the system offered
  to step the hub down ahead of the wall.

## Actionable product feedback for xAI

Grounded only in what this deployment actually hit:

Ordered by what the measured data (below) says actually burned the
pool:

1. **Programmatic quota state and burn visibility.** The dominant
   consumer was long, state-heavy interactive orchestration sessions
   (~39% of the month), not the routines (~6%). A hub operator needs
   quota state that software can read — current utilization, burn
   rate, per-session and per-routine attribution — not only a
   percentage in a settings page. Usage was visible to me as a
   human; nothing a routine, or the hub itself, could react to
   existed.
2. **Pre-exhaustion signals and a step-down hook.** A utilization
   threshold, a webhook, a "shed load now" state a hub can enter
   before the hard stop — so failover is a designed transition, not
   an operator noticing in time.
3. **Published capacity guidance for hub workloads.** Tier sizes are
   expressed as multiples of an unpublished base. A builder sizing a
   15–20 routine architecture cannot capacity-plan against "4×".
   Even approximate routine budgets per tier would change design
   decisions before cutover.
4. **Quota isolation for routines.** Scheduled routines draw from
   the same pool as interactive use. The measured data demotes this
   from first to fourth: isolation would have protected the cheap
   steady state (~6%) from interactive bursts, which is worth
   having, but it would not by itself have saved this deployment.

## Re-entry criteria

Grok Bot returns to the execution-hub role in my operation when:

- the pool available to it (Ultra tier, or an isolated routine
  quota) can sustain 15–20 routines alongside normal interactive
  use, verified by running the same architecture and logging
  consumption per workload class; and
- my side has the missing piece from November: a quota-aware
  fallback that fails the hub role over automatically instead of
  halting dependent routines.

The first criterion is what this application asks to test. The
second exists in manual form: the fallback is the Claude + Gemini
setup that has carried this operation in production since Nov 27.
What is not built is the automatic, quota-aware handoff between the
two — the transition in November was executed by hand.

## Measured usage (retrieved from Grok Bot, 2026-12-06)

After the weekly pool reset, I asked Grok Bot for its own usage
ledger. It retains 30 days (Nov 6 – Dec 6, 2026, UTC). The figures
below are each day's share of the **total Grok Bot usage in that
30-day window** — not shares of the weekly cap.

| Day (UTC) | Total | User chat | Bot | Scheduled routines |
|---|---|---|---|---|
| Nov 17 | 42% | (build-out day; split not retrieved) | | |
| Nov 24 | 21% | 16% | 2% | 3% |
| Nov 25 | 20% | 17% | 1% | 2% |
| Nov 26 | 7% | 6% | 0% | 1% |
| Nov 27 | 1% | <1% | 1% | <1% |
| **Nov 24–27** | **49%** | **≈39%** | **≈4%** | **≈6%** |

The itemised days account for 91% of the 30-day total; the
remaining ~9% is spread across the other days of the window.

Two scope notes. The weekly window resets Tuesday 11:35 JST, so UTC
calendar days straddle two windows (Nov 24 UTC spans a reset); the
table is a consumption ledger, not a per-window cap reading. And the
fleet was wider than the hub: the Bot's records show 14 bots and
~72 routines in total on Nov 27 — the 15–20 figure is the
consolidated hub set this report is about — and the "chat" category
includes parallel helper workers, not only my own typing.

On Nov 27 specifically, the Bot's records show the weekly limit at
**97.6%** that morning with $0 extra credit, routine runs still
succeeding early that morning, and the full pause executed on my
instruction between 10:02 and 10:43 JST. The stop was deliberate.

Three things this data establishes, and one it cannot:

1. **Half of the month's Grok Bot consumption happened in the four
   hub days** — and nearly as much again (42%) on the single build-out
   day, Nov 17. Both spikes are interactive-session-shaped, not
   routine-shaped. The burn across Nov 24–27 (21 → 20 → 7 → 1)
   reflects the approach to the limit and the managed pause, not a
   workload winding down on its own.
2. **Inside the Bot's own ledger, the routines were not the
   problem.** Scheduled routines were ~6% of the month in total; no
   single routine exceeded 1% on any day. The dominant consumer was
   interactive orchestration chat (~39%): the commander work itself,
   done conversationally, session by session, each turn re-carrying
   the full context of a state-heavy operation. My earlier framing
   ("orchestrator load") was right in aggregate and wrong in
   composition, and this table corrects it.
3. **The product implication sharpens.** A hub whose commander
   sessions re-read a large accumulated context every turn burns a
   shared pool far faster than its scheduled routines do. Quota
   isolation for routines (feedback item 4) would not by itself have
   saved this deployment; burn-rate visibility on long interactive
   sessions (feedback item 1) matters more.
4. **What the ledger cannot show:** Grok app standalone usage and
   Cursor usage are not in it (Cursor keeps its own usage page), and
   past weeks' cap utilization is not visible. Full attribution of
   the exhaustion across the three pool-sharing surfaces is therefore
   impossible from this data alone. I state this rather than guess.

## Corrections incorporated from Grok Bot's own review (2026-12-06)

Once the pool reset, I fed this report back to Grok Bot and asked it
to critique the report as the product team would. It pushed back,
using its own records, and it was right often enough that the
corrections are part of the report rather than a footnote:

- "Every routine stopped at once" was wrong. The limit stood at
  97.6%, morning runs still succeeded, and the pause was my
  deliberate instruction. The text above now says so.
- "Discovered by its effects, not by an alert" was overstated.
  Usage was visible and tracked; the real gap is the absence of a
  programmatic signal.
- The Nov 17 build-out day (42% of the month) was missing from the
  usage table. It is in, and it weakens any "steady-state
  orchestrator" reading — the burn was session-shaped from day one.
- The feedback list led with routine isolation, which the measured
  data demotes to fourth. The list is reordered.
- "The fallback is already built" claimed more than the evidence
  supports. It now states precisely what exists (a proven manual
  fallback) and what does not (the automatic handoff).

The full critique, including the telemetry it says would make this
undeniable (hourly limit series, per-turn token and context stats, a
failed-run trace, the other two surfaces' usage), is published
alongside this report (`docs/grok-bot-critique.md`), together with
the self-monitoring and handoff specification Grok Bot then wrote
for its own re-run (`docs/grok-bot-reentry-spec.md`) and its
one-page brief to the Grok Bot product team
(`docs/grok-bot-product-brief.md`).

## What I could not test on the current tier

- Whether the architecture is stable at the Ultra pool size (50×)
  over weeks, not days.
- Long-horizon, multi-turn state handling in Grok Bot routines
  against written handover files (my operation runs on explicit
  state files passed between sessions).
- Grok Build as an execution node inside the same workflows
  (connected to my account since Nov 18, evaluated only lightly so
  far).
- The frozen benchmark in `benchmarks/` run on Grok models at
  production-like context lengths. (The Grok column of the current
  baseline was run on my existing paid tier; see the results file.)

## What I will publish if accepted

1. The same frozen benchmark set, run on Grok under Ultra, scored
   identically to the Claude/Gemini baselines, including failures.
2. A pool-consumption log for the orchestrator configuration: which
   workload classes consume the shared pool fastest, and where the
   50× tier binds in practice.
3. Failure reports in the format of `docs/failure-taxonomy.md`:
   minimal failing input, wrong output, detection method, and the
   countermeasure that caught it.

## Why this is feedback, not a complaint

The shared-pool design is a legitimate product choice, and for
interactive use it is probably the right one. My data point is narrow
and specific: **an always-on orchestrator workload has a consumption
profile that interactive tiers are not sized for**, and the failure
mode (total stoppage of dependent routines) deserves a documented
answer — whether that answer is a bigger pool, per-product pools,
orchestrator-aware budgeting, or simply published guidance. I would
rather produce that data than speculate about it.
