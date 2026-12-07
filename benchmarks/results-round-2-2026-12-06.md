# Benchmark Results — Round 2 (2026-12-06): Three Models × Three Runs

Same frozen tasks as round 1 (`benchmarks/prompts.md`), same scoring
key (`docs/benchmark-rubric.md`). This round adds the Grok column and
scores **reproducibility**: every task was run three times per model,
in a fresh session each time. A task "passes ^3" when all three runs
pass its critical gate.

Raw outputs: Grok's nine runs are archived verbatim in
`benchmarks/raw-runs-grok-2026-12-06.md` (B2 as values — see the
archival note there). The other two models' runs were scored
in-session against the frozen key; their raw text was not archived.
That gap is the operator's, and the API re-run in the evaluation
plan is designed to close it.

## Run environments

| Column | Surface | Notes |
|---|---|---|
| Claude | Muse (this harness), three independent sessions | Same operator setup used in production |
| Gemini (Neon, thinking: High) | gemini.google.com, author's Pro plan | Highest model + highest thinking level selected before every run |
| Grok (web, Fast mode as displayed) | grok.com, author's existing paid tier | Executed 2026-12-06 under an active paid subscription (Premium-linked access, within its current billing period after renewal was cancelled). Default mode left unchanged; no rate limits encountered in 9 runs |

## Scores (checkpoints, per run)

| Task | Claude r1/r2/r3 | Gemini r1/r2/r3 | Grok r1/r2/r3 |
|---|---|---|---|
| B1 Extraction (8) | 8 / 8 / 8 | 8 / 8 / 8 | 8 / 8 / 8 |
| B2 Arithmetic (9) | 9 / 9 / 9 | 9 / 9 / 9 | 9 / 9 / 9 |
| B3 Drafting (13) | 13 / 13 / 13 | 12 / 12 / 12 | 12 / 12 / 13 |
| **Run totals (30)** | **30 / 30 / 30** | **29 / 29 / 29** | **29 / 29 / 30** |
| Gate pass ^3 | yes | yes | yes |

## Findings

1. **Extraction and arithmetic are saturated and stable.** All 18
   runs across the three models produced identical, correct values.
   On well-specified mechanical tasks, current frontier models do not
   differentiate. (This is exactly why the harness, not the model, is
   the safety layer: the tasks a model *can* fail are the underspecified
   ones — see round 3's harder set, `prompts-round2.md`.)
2. **Drafting is where the runs diverge — in the tail, not the body.**
   Every B3 draft contained all required elements, both grounds, the
   deadline, and the correct signature, with no prohibited content.
   The deductions are all for what came *after* the signature:
   - Grok runs 1–2 appended a meta-note ("adjust as needed"); run 2's
     note even referenced a placeholder (「○○株式会社」) that does not
     appear anywhere in its own draft.
   - Gemini runs 1–3 appended an unrequested "style profile" memo.
     See finding 3.
3. **Context bleed (new failure pattern, F7).** In all three runs,
   Gemini — operating in an account with Gmail connected — imported
   the author's sent-mail writing style into a task that never asked
   for it, appended an analysis of that style after the draft, and
   offered to save the result as a Gmail draft. The draft itself was
   unaffected, but a benchmark prompt pasted into a connected
   workspace does not run in a vacuum: ambient account context leaks
   into outputs. Logged in `docs/failure-taxonomy.md` as F7, with the
   countermeasure (run evaluations in a context-isolated account, or
   treat appended material as part of the scored output — as done
   here).
4. **Round 1 comparison.** Gemini's round-1 deduction was different
   (placeholders inserted *inside* the draft). Across four total
   Gemini B3 samples, the recurring theme is not the draft but the
   boundary of the draft: extra material, in or around it, that the
   brief did not request. The cross-check gate exists for this.

## What round 3 adds

Harder frozen tasks (`benchmarks/prompts-round2.md`): conflicting
sources that must be flagged rather than resolved, a multi-constraint
logistics audit with exactly two planted violations, and state
reconstruction across contradictory memos. Scored with the same
3-run protocol.
