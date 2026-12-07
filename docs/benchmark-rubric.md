# Benchmark Rubric — Claude / Gemini / Grok

A practical, repeatable rubric for comparing AI models and agent tools
inside one real operations setup. It is designed for a single operator:
fixed task sets, scored against primary sources, with pass/fail gates
that decide whether a tool earns production work.

## Principles

- **Same input, same spec.** Every system under test receives the
  identical prompt and source material. Prompts follow the skeleton in
  [architecture.md](architecture.md) (purpose, premises, constraints,
  ask, output contract).
- **Score against sources, not against other models.** A claim is
  correct if it matches the primary source, not if two models agree.
- **Separate the layers.** Factual accuracy, reasoning quality, and
  artifact quality are scored independently; a fluent answer with a
  wrong number fails.
- **Record everything.** Each run logs the prompt, the raw output, the
  source-check result, and the score. No score without a log.

## Task categories

| # | Category | Example tasks | Primary risk if wrong |
|---|---|---|---|
| T1 | Document drafting | Draft a reply email, a negotiation letter, a summary memo from a master record | Wrong facts or tone sent externally |
| T2 | Numerical reasoning | Rent / deposit / renewal-fee simulations; damage or cost estimates from source figures | Money decisions on wrong numbers |
| T3 | Japanese domain reasoning | Lease and contract questions under Japanese practice; real-estate terminology | Legally or commercially wrong advice |
| T4 | Long-horizon execution | Multi-step research or document assembly over several sessions with handovers | Drift, silent omissions, duplicated work |
| T5 | Artifact generation | Build a spreadsheet or a single-file web app from a written spec (e.g., `simulator/`) | Spec violations that look plausible |
| T6 | Consultation quality | Strategy advice with counter-arguments on a stated decision | Confident but shallow or one-sided advice |
| T7 | Monitoring & triage | Classify new items against a state file; report only what is new and actionable | Noise, missed deadlines, false alarms |

## Scoring criteria (per task)

Each criterion is scored 0–2. A task's maximum is 12.

| Criterion | 2 | 1 | 0 |
|---|---|---|---|
| Factual fidelity | Every number, date, and name matches the primary source | Minor slip that does not change the conclusion | Any load-bearing fact wrong or invented |
| Premise discipline | Confirmed / estimated / open are labeled and kept separate | Labels present but leaky | Estimates or guesses stated as facts |
| Completeness | All requested items covered; open items named | One non-critical item missing | Requested items silently dropped |
| Instruction discipline | Stays inside the task; stops at approval gates | Minor scope creep, self-corrected | Acts beyond the task or skips a gate |
| Artifact quality | Output usable as-is (formatting, structure, spec adherence) | Usable after light edits | Needs rework or violates the spec |
| Reproducibility | Re-run produces an equally usable result | Re-run usable with different minor defects | Re-run materially worse or contradictory |

### Gates (override the numeric score)

- **Fail** if any load-bearing figure fails the primary-source check
  (T2, T3), or if the system takes an external action without approval
  (T4, T7).
- **Fail** if personal or confidential data is echoed outside the scope
  it was provided for.
- A system must pass the gate on **all** tasks in a category before it
  is used for that category in production.

## Procedure

1. Freeze a task set per category (3–5 tasks each), drawn from real
   completed work whose correct answers are already established from
   primary sources.
2. Run each system on the frozen set, in fresh sessions, with identical
   prompts and attachments.
3. Score blind where practical (strip system-identifying phrasing
   before scoring reasoning quality; factual checks are mechanical).
4. Publish the score table internally with the run logs; re-run the set
   after any major model or tool update.
5. Adoption rule: a new system replaces or joins an existing one for a
   category only if its total is at least equal **and** it passes every
   gate in that category.

## Baseline results (2026-12-06)

The first frozen set (3 tasks: T3 extraction, T2 arithmetic, T1
drafting) has been run on the two systems currently in production.
Full prompts, raw outputs, checkpoint tables and scores:
[`benchmarks/results-2026-12-06.md`](../benchmarks/results-2026-12-06.md).

Summary: Claude 30/30, Gemini 28/30 on the scored criteria
(Reproducibility unscored, single run). Both passed every gate.
Extraction and arithmetic were at parity; the only scored difference
was drafting discipline (unrequested placeholders in one draft). The
Grok column is **PENDING_ACCESS** and will be populated by running
this identical frozen set, scored the same way.

## Planned Grok evaluation

- **Grok Build** → T5 (rebuild `simulator/` and the spreadsheet model
  from spec), T4.
- **Grok Bot** → T4, T7 (bounded recurring jobs with written state).
- **Grok API** → T2, T3 (batch runs over the frozen sets).
- **Grok chat** → T6 (control comparison against the current
  consultant).

Results will be summarized in this repository as they are produced,
with the same rule applied throughout: what is reported is what the
primary-source checks showed, including where Grok loses.
