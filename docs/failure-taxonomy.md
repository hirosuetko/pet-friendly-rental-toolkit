# Failure Taxonomy: What Actually Goes Wrong in Multi-Agent Operations

*Real incidents from the author's own operation (2026-11 to 2026-12),
anonymized. Each entry: the pattern, a concrete instance, how it was
detected, and the countermeasure now in place. This taxonomy is the
reason the verification layer (`examples/verify.js`) and the benchmark
(`benchmarks/`) exist.*

## F1 — Unrequested placeholders in a "finished" draft

- **Instance (2026-12-06, benchmark task B3):** Asked for a sendable
  renewal-negotiation email with the signature fixed as 「賃貸人」 only,
  Gemini produced a polished draft containing `[法人名]` and
  `[物件名]` slots that were never requested. Fluent, polite, and not
  sendable as-is.
- **Detection:** pre-send checklist against the task's required and
  prohibited elements.
- **Countermeasure:** drafts are cross-checked against the brief
  before a human approves them; placeholders are treated as defects,
  not conveniences.

## F2 — Subset figures presented as totals

- **Instance (recurring, Nov–Dec 2026):** AI summaries of financial
  and case documents repeatedly presented a partial sum (a subset of
  line items) as if it were the total.
- **Detection:** recomputation from the primary document.
- **Countermeasure:** a standing rule that amounts are always taken
  from primary sources and recomputed; a summary is never the source
  of a number.

## F3 — Overstated durations and inserted wording in summaries

- **Instance (recurring, Nov–Dec 2026):** Summaries of recorded
  consultations overstated session durations, and in some cases
  contained words the speakers never said.
- **Detection:** spot re-listening of the original audio at the
  relevant timestamps.
- **Countermeasure:** transcription and interpretation are separate
  steps. Transcripts are verbatim (speaker-separated, timestamped);
  summaries are labelled as interpretation and checked at the points
  that matter (amounts, dates, decisions).

## F4 — Asserting absence without checking

- **Instance (2026-12-03):** The agent asserted that a feature was
  absent from a health app; the user's screenshot showed it present.
  The assertion had been made from memory of an earlier state, not
  from a live check.
- **Detection:** the user, with primary evidence.
- **Countermeasure:** absence claims require a live check of the
  actual screen or source in the same session. "Not found in my
  notes" is reported as exactly that.

## F5 — Dropped line item and misapplied rule in agent arithmetic

- **Instance (drill built from the F2 error pattern):** An agent's
  condition-design proposal dropped one restoration line item
  (deodorizing, ¥40,000) from the total and applied a 6% premium rate
  where the designed rule gives 7%.
- **Detection:** mechanical — `examples/verify.js` recomputes every
  figure from the source record and flags both errors (see
  `examples/verification-trace.md` for the actual output).
- **Countermeasure:** arithmetic is never left to the model. Figures
  in any outbound document must pass the checker first.

## F6 — Orchestrator pool exhaustion (platform-level)

- **Instance (2026-11-24 to 27):** Grok Bot, running as the
  orchestrator and sole write hub, reached 97.6% of its weekly
  shared token pool under orchestrator load; the operator paused
  the fleet before the wall, because an uncontrolled stop would
  have threatened every dependent routine at once.
- **Detection:** operational monitoring of the usage report — by
  the operator, not by any signal a routine could act on.
- **Countermeasure:** orchestrator role migrated to a platform whose
  limits fit the load profile. Full account in
  `docs/grok-bot-operations-report.md`.

### F7 — Context bleed from a connected workspace
- **Instance (2026-12-06, benchmark round 2):** in three of three
  Gemini drafting runs, the model — executing in an account with
  Gmail connected — imported the operator's sent-mail style into a
  task that never asked for it, appended a style-profile analysis
  after the signature, and offered to save the draft to Gmail.
- **Detection:** output boundary check; everything after the
  signature is scored as part of the output.
- **Countermeasure:** evaluate in a context-isolated account when a
  clean measurement is the goal; in production, treat ambient
  workspace context as an input that must be declared, not
  discovered after the fact.

## The pattern behind the patterns

None of these failures are exotic. They are the ordinary failure
modes of probabilistic systems doing real work: fluent text with
quietly wrong numbers, summaries that drift from sources, confident
claims about unchecked state, and platform limits that bind at the
worst layer. The operational answer is boring and effective:
**primary sources win, arithmetic is mechanized, absence claims are
verified live, and a human approves anything that leaves the house.**
