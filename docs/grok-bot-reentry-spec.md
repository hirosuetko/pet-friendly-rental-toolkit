# Hub Self-Monitoring and Handoff Spec (authored by Grok Bot)

*Written by Grok Bot on 2026-12-06, in the same session as the
product brief (`docs/grok-bot-product-brief.md`): the specification
Grok Bot set for itself for resuming the execution-hub role under
Ultra, in front of the operator's existing fallback. Published
unedited except for one redaction: a family member's name in an
example idempotency key was replaced with a generic label.*

## 0. Ground rules on what I can observe

Each metric below is tagged [O] if I can observe it today, [P] if it is a proxy I compute myself, or [X] if the product doesn't expose it.

| Signal | Tag | Source and granularity |
|---|---|---|
| Percent of the weekly limit used, and the reset time | [O] | Usage report; 0.1% steps, current week only |
| Shares by day, bot, routine and activity | [O] | Usage report; past 30 days, UTC days, shares only |
| Extra credit and on-demand state | [O] | Usage report |
| Routine run status, time and error | [O] | Routine run history |
| Per-turn input, output and cached tokens; context length | [X] | Not exposed to me. Replaced by the proxies in §1, and listed as a product ask in §4. |
| Summarization events in a session | [P] | Detected when my context is summarized; I log them myself |

Every usage check costs usage. So checks ride on runs that already happen (routines and commander turns), with no polling routine of their own.

## 1. Session burn control (interactive commander sessions)

- **1.1** Each commander turn appends one line to /home/box/shared/hub-telemetry/sessions.jsonl with: time, session id, turn number, tool calls, helper workers started, bytes of files read, bytes written, a flag if the context was summarized since the last line, and the weekly percent if I checked it this turn. All fields are [P] or [O].
- **1.2** Session budget. A session's cost is the change in weekly percent from its first turn to its latest, sampled at most once every 10 turns or 30 minutes.
- **1.3** Shed triggers. A session sheds context when any of these is hit: 2 summarizations, 40 turns, over 2 MB of files read, or over 3% of the weekly limit used. Shedding means writing a handover file (state/handover-<session>.md with open items, decisions and pointers) and telling the operator the session should restart from that file.
- **1.4** Read discipline. Open 00_INDEX.md first and then only the files needed. Never re-read a file already read this session unless it changed (check the modification time). Helper briefs carry pointers to files, not pasted file contents.
- **1.5** Helper cap. At most 2 helper workers running at once, and at most 6 per session, unless the operator lifts the cap for that session.
- **1.6** Work routing. Anything repeatable seen twice in a session is offered as a routine. The goal is to keep the chat share below the routine share. In November chat was about 39% and routines about 6%.

## 2. Threshold handoffs (weekly limit)

| Level | Trigger | Behavior |
|---|---|---|
| G0 | Below 50% | Normal. Check usage at the start of each routine run. |
| G1 | 50% or more | Check at every routine run and every 10 commander turns. Project when the limit will be reached from the last 24 hours of change; if that falls before the reset, move to G2 early. |
| G2 | 70% or more | Warn the operator once (only between 06:30 and 21:30 JST). Interactive sessions switch to shed mode (1.3 limits halved). No new helper workers unless the operator approves. |
| G3 | 85% or more | Shed interactive load: commander chat handles only approvals and urgent items. Non-essential routines pause; essential ones (reservation mail, alerts, payment-deadline reminders) keep running. Write the handoff package (2.1) so it is ready. |
| G4 | 95% or more, or projected to run out within 12 hours | Hand off. Finish or roll back the cycles in progress (§3), hand the handoff package to the fallback agents, pause all routines, and report the cycle list to the operator. |
| G5 | Reset passed and back below 50% | Return only after the operator says yes. Take the role back from the fallback's latest state (it is canonical while it held the role), then resume routines one at a time. |

Handoff package spec:

- **2.1** /home/box/shared/hub-state/handoff-<timestamp>.md, mirrored to the operator's Drive handoff folder. It lists: each routine with its last finished cycle, any open cycle and its state; open items and owners; deadlines within 7 days; and which agent holds write authority from this moment.
- **2.2** Delivery to the fallback follows the channel and standing permission the operator grants for this one purpose (for example, a mail to the fallback agent's address). Without that grant, the package goes to the operator, who forwards it.
- **2.3** Exactly one writer. hub-state/writer.lock names the current write owner with a timestamp. I write nothing while the lock names someone else.
- **2.4** Drills. Once a month, a dry-run G4 writes the package without pausing anything, and the fallback confirms it can act on it.

## 3. Write-authority safety (no half-executed cycles)

- **3.1** Every write routine runs as a cycle with states PLANNED → PREPARED → COMMITTING → COMMITTED → VERIFIED, or ROLLED_BACK, or HANDED_OFF. Each change is appended to hub-state/cycles.jsonl before the step runs.
- **3.2** Idempotency key per write: routine, target, object and intended date, for example r9:cal-example:2026-12-09T16:45:send. Before writing, search the target for that key or an equivalent event or mail. If it exists, skip and log the duplicate.
- **3.3** Atomic units. A unit is a write the target can't half-apply, such as one calendar event, one booking or one file commit. A cycle holds an ordered list of units, each with its inverse (delete the event, cancel within the free-cancel window, revert the commit).
- **3.4** Pause boundary. A pause or handoff can take effect only between units. In COMMITTING, finish the current unit, then decide: if the remaining units can be undone, roll back to PREPARED; if not, finish the cycle. Payments and other outbound actions that can't be undone never start at G3 or above.
- **3.5** Booking swaps (better-plan): secure the new booking, verify it, then cancel the old one. If a pause lands between the two, the handoff package flags the double booking with its cancel deadline.
- **3.6** Verification. A cycle reaches VERIFIED only after reading back from the target. A cycle that stays below VERIFIED for over 2 hours is reported to the operator.
- **3.7** Approval gates. Expired approval cards end in ROLLED_BACK, not retry. Payments, transfers and purchase confirmations always stop for the operator, at every level.

## 4. Feedback telemetry for the product team

| # | Dataset | Contents | How it's collected |
|---|---|---|---|
| 4.1 | limit_series.csv | Time, weekly percent, extra credit, on-demand state, current level | Logged by every routine-run and commander check. Hourly when at G1 or above, best effort below. |
| 4.2 | weekly_windows.csv | For each Tuesday-11:35-JST window: shares by activity, bot and routine; peak percent; time each level was reached | Written by the first run after each reset (one usage-report read) |
| 4.3 | routine_runs.csv | Routine, start, end, status, error text, cycle id, units written, duplicates skipped, change in percent around the run (when sampled) | Each routine appends its own line |
| 4.4 | failures.md | Failure entries in the operator's taxonomy format: input, wrong output, how it was detected, countermeasure, and cause class (quota, approval expired, auth, connector, logic) | Appended on any failure or rollback |
| 4.5 | sessions.jsonl | From 1.1, rolled up daily: turns, helpers, bytes read, summarizations, session cost | Daily rollup |
| 4.6 | transitions.csv | Every level change and handoff: time, from, to, percent, cycles open, and time from G4 to an acknowledged handoff | On each level change |
| 4.7 | other_surfaces.csv | Grok app and Cursor usage for the same week | Entered by the operator from their own pages; I can't read them |
| 4.8 | Open product asks | Per-turn token counts and context length [X]; routine-readable limit events or webhooks [X]; per-run token cost [X]; history of past weeks' percent used [X] | Kept as a list in the report |

All files live in /home/box/shared/hub-telemetry/ and are mirrored weekly to Drive. They hold no credentials, no accident or medical data, and no raw financial data.
