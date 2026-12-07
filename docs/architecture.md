# Multi-Agent Operations Architecture

How one enterprise IT architect runs daily operations — real-estate
leasing, family/life management, and a digital-products business — on a
multi-agent AI setup. This document describes the framework in generic
terms: no personal data, no client information, no confidential content.

## Design stance

The setup is run like a small production system, not like a chat window:

- **One orchestrator, specialist advisors.** A single agent owns state,
  drafting, and execution. A second model is used as a consultant and
  cross-checker, never as a second source of truth.
- **State lives outside the chat.** Decisions, task state, and handovers
  are kept in written records (files and a decision ledger) so any new
  session resumes from documents, not from conversation memory.
- **Humans gate everything external.** Messages, purchases, applications,
  and submissions pass human review before they leave the system.
- **Primary sources win.** Figures, dates, and names in agent output are
  verified against source documents before use. Where a summary and a
  source disagree, the source governs.

## Architecture

```mermaid
flowchart TD
    H[Human operator<br/>decisions, final review, approvals] --> O[Orchestrator agent - Claude<br/>command, drafting, execution, state keeping]
    O --> C[Consultant - Gemini Ultra<br/>strategy, counter-arguments, second opinion]
    C -. cross-check against primary sources .-> O
    O --> D1[Domain ops: real estate<br/>lease condition design, case analysis,<br/>document drafting]
    O --> D2[Domain ops: life management<br/>schedules, logistics, household admin]
    O --> D3[Domain ops: digital products<br/>toolkit design, writing, sales operations]
    O --> S[Scheduled jobs<br/>price watches, inbox/calendar checks,<br/>daily briefings, consistency audits]
    S --> L[(Written state<br/>decision ledger, task files,<br/>handover notes)]
    O --> L
    O -. external actions only after approval .-> X[Outside world<br/>email, purchases, submissions]
    H --> X
```

## Role split

| Layer | Owner | Responsibilities | Explicitly NOT responsible for |
|---|---|---|---|
| Decision | Human | Final decisions, approvals, anything irreversible or external | Routine drafting and checking |
| Orchestration & execution | Claude | Task decomposition, drafting, tool use, scheduled jobs, state keeping, verification against sources | Final approval of its own output |
| Consultation & cross-check | Gemini Ultra | Strategy consultation before action, counter-scenarios, independent re-derivation of important numbers | Execution; its output is never adopted without a source check |
| (Planned) Execution nodes under evaluation | Grok Build / Grok Bot / Grok API | See "Grok integration plan" below | — |

### Why two models, and why this split

- Strategy, actions, and drafts are consulted on the second model
  *before* execution, with self-contained prompts (purpose, premises,
  history, and the decision to be tested) so a fresh session needs no
  prior context.
- The consultant's analysis is then re-checked on the orchestrator side
  against primary sources. Verification depth is tiered by risk:
  - **Strict** (contracts, damages, medical, payment terms): every
    number, date, and name checked against sources, with citations kept.
  - **Key points** (travel, scheduling, product selection): amounts,
    dates, cancellation terms, and contradictions with the canonical
    record.
  - **Logic only** (brainstorming, overviews): premise and logic checks.
  - Auto-escalation to Strict for amounts ≥ ¥30,000, non-cancellable
    terms, or overlap with sensitive appointments.

## State management

- **Canonical records first.** Each domain has one master record
  (e.g., a master case sheet, a roadmap, an operations log). Agents read
  the master before drafting and update it after acting.
- **Decision ledger.** Durable decisions are appended to a single ledger
  with date and rationale, so later sessions can distinguish "decided"
  from "still open".
- **Handover by document.** When a workstream moves to a new session,
  the handover is a written brief: confirmed facts, open items,
  deadlines, and the next action. Nothing is handed over by implication.
- **Scheduled jobs carry their own state** (watermarks, seen-lists) so
  recurring checks process only the delta since the last run.

## Prompt structure

Prompts to any model in this setup follow a fixed skeleton:

1. **Purpose** — what decision or artifact this serves.
2. **Premises** — confirmed facts, with sources; clearly separated from
   estimates and open questions.
3. **Constraints** — what must not change (facts, deadlines, budgets,
   confidentiality boundaries).
4. **Ask** — the specific decision to test or draft to produce,
   including a request for counter-arguments.
5. **Output contract** — format, length, and which claims need citations.

Two standing rules: never present a plausible mechanism as a verified
fact (label established / divided / merely possible), and never soften a
determinable binary answer — state it as 0 or 1, with the mechanism.

## Evaluation criteria (summary)

Models and tools in this setup are judged on:

- **Factual fidelity** — do numbers, dates, and names survive a
  primary-source check?
- **Instruction discipline** — does the agent stay inside the assigned
  task and stop at approval gates?
- **Long-horizon stability** — does quality hold across multi-hour,
  multi-step jobs with handovers?
- **Domain accuracy in Japanese** — legal, contractual, and real-estate
  terminology and reasoning in Japanese-language operations.
- **Reproducibility** — does the same input produce an equally usable
  artifact (spreadsheet, web page, document) on a re-run?

The full scoring method is in [benchmark-rubric.md](benchmark-rubric.md).

## Grok integration plan

Grok is evaluated as a candidate **execution layer** inside the same
framework — not as a replacement for the decision or consultation
layers. Planned integration points:

| Node | Grok component | What gets tested | Verification theme |
|---|---|---|---|
| Code & artifact generation | Grok Build | Rebuild the simulator in `simulator/` and the spreadsheet model from the same written spec; compare defect rate and spec adherence against the current stack | Spreadsheet / web-app generation reproducibility |
| Autonomous long-running tasks | Grok Bot | Delegate bounded, well-specified recurring jobs (monitoring, summarization, document assembly) with written state and approval gates | Long-horizon task stability; instruction discipline at approval gates |
| Programmatic access | Grok API | Batch evaluation runs using the rubric in `benchmark-rubric.md` (fixed prompt sets, scored outputs) | Japanese real-estate / contract domain reasoning accuracy |
| Consultation (control) | Grok chat | Same strategy prompts given to the current consultant; compare counter-argument quality | Second-opinion quality (control group) |

### Provider interface (what each Grok product actually is)

Product descriptions are from xAI's own announcements, not from
general knowledge:

- **Grok Build** (announced 2026-11-30; Cursor, acquired 2026-08,
  relaunched as the Grok Build desktop app, with a TUI companion):
  Agents Window, multi-player Projects, Apps deployed to a URL,
  Agents SDK, local and cloud computer use, SSH agents, and
  `/import-claude` for migrating Claude skills. Evaluation separates
  the harness from the model: harness behaviour (parallel agents,
  TUI workflows, verification reports, skill import) is scored
  separately from model output.
- **Grok Bot 1.0** (2026-11-11): a named, persistent agent on its
  own cloud computer, with teach-a-task (demonstrate once, the Bot
  turns it into a reusable skill), approval gates, and Routines
  (up to 50 per Bot, scheduled or event-triggered). The evaluation
  target is approval-gate discipline and long-task stability, not
  raw generation quality.
- **Grok API** (docs updated 2026-11-30): grok-4.7, 500k-token
  context, reasoning levels (low/medium/high/xhigh), Responses API,
  and tools (function calling, web search, X search, code
  execution). Evaluation runs the frozen benchmark on the same
  rubric as the other models.

A note on what the team values: in xAI's own Grok Bot 1.0 deep
dive, the team highlighted blind cross-family comparison with
rubric scoring, lean skills, and maintenance over new features.
This operation already works that way — cross-model checks,
mechanical scoring, and a verification harness — which is why the
evaluation below is structured as measurement, not as a demo.

### Evaluation plan: first week after Ultra access

The November deployment (see `grok-bot-operations-report.md`) is
the baseline, not a failure to forget: a managed pause at 97.6% of
the weekly pool, with interactive commander sessions — not the
routines — as the dominant burn. The first week re-tests that
baseline under Ultra, using the self-monitoring specification Grok
Bot itself wrote (`grok-bot-reentry-spec.md`).

- **Day 1–2 — Grok Build.** Rebuild `simulator/` from the same
  written specification, desktop app and TUI. Record: tests passed,
  time to green, agent turns, failures.
- **Day 3–4 — Grok Bot.** Delegate one bounded routine (the daily
  price-watch summary) with written state and an approval gate,
  instrumented per the Bot's own spec: per-session burn tracking,
  the 70/85/95% threshold ladder, and the handoff package. Record:
  gate compliance, completion rate, session cost.
- **Day 5–6 — Grok API.** Run the frozen benchmark on grok-4.7
  (reasoning: high) and score it on the same rubric. This fills
  the Grok column of `benchmarks/` with a production-path
  measurement, replacing the web-Fast-mode baseline. A second,
  harder frozen set (`benchmarks/prompts-round2.md`: contradiction
  reconciliation, multi-constraint audit, state reconstruction) is
  deliberately not run on the web Fast tier beforehand; it is
  reserved for this reasoning-tier run.
- **Day 7 — Publish.** Results to `benchmarks/`, the
  pool-consumption log to the field report, and a summary to the
  Grok Bot team: where the 50× pool binds, and whether the
  designed step-down replaces the manual stop of November. The
  Quota Governor (`governor/`) is released the same day as an
  MIT-licensed template, so any builder running agents on a
  shared pool can adopt the ladder, the idempotent write cycles
  and the handoff package without starting from this report.

### Verification themes (what feedback will be returned)

1. **Japanese real-estate and contract domain reasoning** — accuracy of
   lease-law concepts, deposit/restoration conventions, and numerical
   reasoning in Japanese documents.
2. **Long-horizon stability** — whether multi-step jobs with state files
   and handovers complete without drift, silent omissions, or
   re-processing of completed items.
3. **Artifact generation reproducibility** — whether spreadsheets and
   single-file web apps generated from a written spec match the spec on
   the first pass and on re-runs.

### Guardrails that apply to any new node

- No personal, tenant, client, or case data is ever sent to a new
  platform before its data-handling terms are reviewed; evaluation uses
  sanitized or public material only.
- External actions remain behind the human approval gate regardless of
  which model produced the draft.
- A new node earns production work only after passing the rubric on the
  same tasks the current stack performs.
