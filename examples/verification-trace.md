# Verification Trace — How a Proposed Figure Gets Checked

This is a worked example, with synthetic data, of the decision loop
used in the author's multi-agent operations setup. It exists because
the setup's core claim — "agents never get to invent numbers" — should
be checkable, not just stated.

## The loop

1. **Propose.** An agent drafts a document (here: a rent-renewal
   proposal) and fills in the figures it believes are right.
2. **Verify mechanically.** Every figure is compared against the
   primary source (contract, estimate sheet) and against the
   deterministic rules, by [`verify.js`](verify.js). No figure passes
   on the agent's authority.
3. **Cross-check.** A second model reviews the draft for premise
   errors the mechanical check cannot see (wrong clause cited, stale
   market assumption, tone).
4. **Human decides.** The operator approves, edits, or rejects, with
   the reason logged. Nothing is sent before this step.

## The sample case

[`sample-case.json`](sample-case.json) is a synthetic renewal case.
The drafting agent made two typical mistakes:

- It dropped one restoration line item (deodorization, ¥40,000), so
  its restoration total was ¥210,000 instead of ¥250,000.
- It used a 6% pet premium instead of the 7% the published rules
  produce (medium 5% + 1% second pet + 1% indoors).

Actual output of `node examples/verify.js examples/sample-case.json`
(exit code 1):

```
PASS  monthlyRent: 150000 matches source
FLAG  restorationTotal: proposed 210000 != source 250000
PASS  tenancyMonths: 24 matches source
FLAG  premiumRate: proposed 0.06 != recomputed 0.07
FLAG  premiumMonthly: proposed 9000 != recomputed 10500
FLAG  premiumTotal: proposed 216000 != recomputed 252000
INFO  coverage vs restoration 250000: Covered (premium total 252000 + extra deposit 160500)

RESULT: FLAG — 4 figure(s) must not be used until resolved.
```

The draft was corrected to the source figures before it went anywhere
near the human approval step. In the real operation this same pattern
— mechanical check first, cross-model check second, human decision
last — applies to lease documents, household administration, and
content production alike. The failure modes it has caught in practice
include invented figures, silently dropped line items, and summaries
that presented a partial subtotal as the total.
