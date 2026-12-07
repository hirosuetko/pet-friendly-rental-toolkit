#!/usr/bin/env node
/**
 * verify.js — primary-source checker for agent-proposed figures.
 *
 * The rule in this operations setup: agents never get to invent numbers.
 * Any figure an agent proposes for a decision (rent, premium, costs)
 * must trace back to a source value or to a deterministic rule.
 * This script is the mechanical half of that check:
 *
 *   node examples/verify.js examples/sample-case.json
 *
 * Input JSON:
 *   {
 *     "source":   { ... figures taken from primary documents ... },
 *     "proposed": { ... figures an agent put into a draft ... },
 *     "case":     { baseRent, sizeClass, petCount, keptIndoors,
 *                   tenancyMonths, restorationTotal }
 *   }
 *
 * For every key present in both source and proposed, the values must
 * match exactly. The premium block is additionally recomputed from the
 * published rules (same constants as simulator/engine.js) and compared
 * against the proposed premium figures.
 *
 * Exit code 0 = all checks pass, 1 = at least one FLAG.
 * No external dependencies. Runs under Node.js >= 18.
 */

'use strict';

const fs = require('fs');

// Premium rules — kept in sync with simulator/engine.js.
// Base rate by size class; +1% per additional pet; +1% if kept indoors.
const BASE_RATE = { small: 0.03, medium: 0.05, large: 0.08 };

function premiumRate({ sizeClass, petCount, keptIndoors }) {
  let rate = BASE_RATE[sizeClass];
  if (rate === undefined) throw new Error(`unknown sizeClass: ${sizeClass}`);
  rate += 0.01 * Math.max(0, petCount - 1);
  if (keptIndoors) rate += 0.01;
  return rate;
}

function main() {
  const path = process.argv[2];
  if (!path) {
    console.error('usage: node verify.js <case.json>');
    process.exit(2);
  }
  const input = JSON.parse(fs.readFileSync(path, 'utf8'));
  const { source = {}, proposed = {}, case: c } = input;

  let flags = 0;
  const line = (status, msg) => {
    if (status === 'FLAG') flags += 1;
    console.log(`${status.padEnd(4)}  ${msg}`);
  };

  // 1. Direct source checks: proposed figure must equal the source figure.
  for (const key of Object.keys(proposed)) {
    if (!(key in source)) continue;
    if (proposed[key] === source[key]) {
      line('PASS', `${key}: ${proposed[key]} matches source`);
    } else {
      line('FLAG', `${key}: proposed ${proposed[key]} != source ${source[key]}`);
    }
  }

  // 2. Rule recomputation: premium figures must follow the published rules.
  if (c && proposed.premiumRate !== undefined) {
    const expectedRate = premiumRate(c);
    if (Math.abs(proposed.premiumRate - expectedRate) < 1e-9) {
      line('PASS', `premiumRate: ${proposed.premiumRate} matches rule recomputation`);
    } else {
      line('FLAG', `premiumRate: proposed ${proposed.premiumRate} != recomputed ${expectedRate}`);
    }
    const monthly = Math.round(c.baseRent * expectedRate);
    if (proposed.premiumMonthly !== undefined && proposed.premiumMonthly !== monthly) {
      line('FLAG', `premiumMonthly: proposed ${proposed.premiumMonthly} != recomputed ${monthly}`);
    }
    const total = monthly * c.tenancyMonths;
    if (proposed.premiumTotal !== undefined && proposed.premiumTotal !== total) {
      line('FLAG', `premiumTotal: proposed ${proposed.premiumTotal} != recomputed ${total}`);
    }
    const covered = total + Math.round((c.baseRent + monthly) * 1) >= c.restorationTotal;
    line('INFO', `coverage vs restoration ${c.restorationTotal}: ${covered ? 'Covered' : 'Short'} (premium total ${total} + extra deposit ${c.baseRent + monthly})`);
  }

  console.log(flags === 0 ? '\nRESULT: PASS — every figure traces to a source or a rule.' : `\nRESULT: FLAG — ${flags} figure(s) must not be used until resolved.`);
  process.exit(flags === 0 ? 0 : 1);
}

main();
