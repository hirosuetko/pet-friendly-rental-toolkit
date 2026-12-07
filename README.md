# Multi-Agent Operations: Verification Harness, Field Reports, and a Worked Example

[![tests](https://github.com/hirosuetko/pet-friendly-rental-toolkit/actions/workflows/tests.yml/badge.svg)](https://github.com/hirosuetko/pet-friendly-rental-toolkit/actions/workflows/tests.yml)

**Core thesis: deterministic core, probabilistic shell.** Production
AI systems fail when LLMs do deterministic math, or run without
quota guardrails. This repository proves both halves: (1) a
zero-hallucination deterministic rule-and-yield engine (the live
simulator below), and (2) quota-governed multi-agent orchestration
patterns — including a working reference implementation — derived
from Grok Bot field operations.

This repository publishes the inspectable parts of a real multi-agent
operations system: one operator, 145 scheduled jobs, three business
and household domains, running for months. The models are
probabilistic. The discipline around them is not: figures are checked
against primary sources by deterministic code, state is written down
between sessions, and a human approves anything that leaves the
house.

**Start with the field report:**
[Running Grok Bot as the orchestrator](docs/grok-bot-operations-report.md) —
in November 2026 Grok Bot held the orchestrator seat of this system.
At 97.6% of the weekly shared token pool, the operator paused the
fleet in a controlled handover and moved the role to Claude. What
happened, in what order, and what the Ultra tier would change.

### ▶ Live Demo: [Pet-Friendly Rental — Basic Yield & Restoration-Risk Simulator](https://hirosuetko.github.io/pet-friendly-rental-toolkit/simulator/)

The simulator is the worked example and test dataset for the
verification approach: a deterministic condition-and-yield engine for
pet-friendly detached rentals in Japan, grounded in a real lease
(corporate tenant, two medium dogs, rent ¥150,000 → ¥165,000 at
renewal, +10%). Every assumption is a visible constant in
`simulator/engine.js`. Zero external dependencies.

**November, in numbers** (from Grok Bot's own usage ledger, 30
days): the Nov 17 build-out day alone was 42% of the month's Bot
usage; interactive commander sessions were ~39%; the steady-state
routines were only ~6%.

**The key finding of the 69-hour hub run (Nov 24–27):** the
bottleneck is not steady-state volume — it is *burst contention
inside a shared pool*. One-off build bursts and interactive
sessions starve the cheap steady-state routines that must not
miss. That contention does not disappear on a larger tier; it has
to be governed. So the Ultra ask is specific: headroom to
stress-test the 50/70/85/95% throttle-and-handoff governor —
specified in `docs/grok-bot-reentry-spec.md`, implemented in
`governor/` — across multi-week build-plus-operations cycles,
without starving background execution.

**If Ultra is granted, the first week is already planned**
(`docs/architecture.md`): Day 1–2 rebuild the simulator in Grok
Build from the same written spec, as a controlled comparison
against the shipped version; Day 3–4 delegate instrumented
routines to Grok Bot under the governor; Day 5–6 run the frozen
benchmark on the Grok API (Grok currently scores 29–30/30 on web
Fast mode; the API run tests whether that gap closes); Day 7
publish the results either way. The governor itself already ships
in this repository (`governor/`, MIT) as a working reference
implementation; the week puts it under a real soak and publishes
what breaks.

## Repository layout

```
.
├── README.md                  # this file
├── LICENSE                    # MIT
├── docs/
│   ├── grok-bot-operations-report.md  # field report: Grok Bot as
│   │                                  # orchestrator, the managed pause
│   │                                  # at 97.6%, and the migration
│   ├── grok-bot-critique.md   # Grok Bot's own critique of that report,
│   │                          # from its own records (2026-12-06)
│   ├── grok-bot-reentry-spec.md  # the self-monitoring & handoff spec
│   │                          # Grok Bot wrote for its Ultra re-run
│   ├── grok-bot-product-brief.md # Grok Bot's one-page brief to its
│                              # own product team
│   ├── failure-taxonomy.md    # real failure incidents (F1-F6) and
│   │                          # the countermeasure for each
│   ├── ops-overview.md        # aggregate shape of the running system
│   ├── architecture.md        # multi-agent operations architecture,
│   │                          # role split, state management, prompt design
│   └── benchmark-rubric.md    # how Claude / Gemini / Grok are compared:
│                              # task categories, criteria, scoring method
├── governor/
│   ├── quota_governor.py      # reference implementation of the
│   │                          # re-entry spec: threshold ladder,
│   │                          # session shed triggers, idempotent
│   │                          # write cycles, handoff package
│   └── test_quota_governor.py # unit tests (run in CI)
├── examples/
│   ├── verify.js              # primary-source checker for agent figures
│   ├── sample-case.json       # synthetic case the checker flags
│   └── verification-trace.md  # the propose → verify → decide loop, worked
├── benchmarks/
│   ├── prompts.md             # frozen benchmark prompts (T1/T2/T3)
│   ├── results-2026-12-06.md  # round 1: scored baseline runs
│   └── results-round-2-2026-12-06.md  # round 2: three models × three
│                              # runs each, reproducibility scored
└── simulator/
    ├── index.html             # single-page demo (no external libraries)
    └── engine.js              # pure-function calculation engine
                               # (runs in the browser and under Node.js)
```

## The verification loop

1. A model proposes: a draft, a set of figures, an extraction.
2. Deterministic code checks the figures against the source record
   (`examples/verify.js`). A mismatch rejects the proposal before a
   human sees it.
3. A second model cross-checks the draft against its brief
   (required elements present, prohibited content absent).
4. The operator approves, edits, or rejects. Only then does anything
   leave the house.

`examples/verification-trace.md` shows one full pass, including the
two errors the checker caught. `docs/failure-taxonomy.md` explains
where the loop came from: six failure patterns observed in real
operation, each with its countermeasure.

## The benchmark

Frozen Japanese business tasks (extraction, condition-design
arithmetic, negotiation drafting), fixed correct answers, mechanical
checkpoint scoring plus a rubric. Baseline results for Claude and
Gemini are in `benchmarks/results-2026-12-06.md`. Round 2
(`benchmarks/results-round-2-2026-12-06.md`) runs all three models
three times each on the same frozen tasks and scores reproducibility:
extraction and arithmetic are saturated across all 18 runs; the
differences appear in the drafting task's tail — and one model
imported the operator's Gmail writing style, unasked, from its
connected workspace (failure pattern F7). A harder task set
(conflicting sources, multi-constraint logistics, state
reconstruction) is frozen in `benchmarks/prompts-round2.md`.

## Production use case (the worked example)

The simulator's method comes from a real lease the author operates: a
detached house rented as corporate housing, where accepting two
medium-sized dogs under designed conditions supported a 10% rent
increase at renewal (¥150,000 → ¥165,000). The method is commercially
released in Japan as a paid toolkit and book for individual landlords
(operational guide, spreadsheet condition-design simulator, lease
clause templates). The commercial version's core logic, templates,
and case data are not reproduced here.

## Author

Takao Hirosue — Enterprise IT Architect (SAP infrastructure), Japan.
GitHub and developer X accounts created 2026-12-06 as a real-name
home for this work; Grok Bot in production use since 2026-11-17.

## License

MIT — see [LICENSE](LICENSE). The license covers this repository's
code and documentation; the commercial products mentioned above are
distributed under their own terms.
