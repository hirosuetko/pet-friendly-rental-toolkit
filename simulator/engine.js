/*
 * Pet-Friendly Rental — Basic Simulation Engine (simplified public version)
 *
 * A deliberately simplified, transparent model for estimating:
 *   - gross yield (annual rent / property price)
 *   - a pet-condition rent premium (by pet size class and count)
 *   - restoration-cost coverage (premium income + extra deposit vs. expected
 *     restoration cost)
 *   - vacancy loss avoided by accepting pets
 *
 * This is an introductory model with all assumptions visible in the code.
 * It is NOT the calculation logic of the commercial toolkit; the commercial
 * version derives its parameters from market comparables and case-specific
 * cost build-ups.
 *
 * Pure functions only: no DOM access, so the same file runs in the browser
 * (index.html) and under Node.js (verification).
 */
(function (global) {
  "use strict";

  // Illustrative premium rates by pet size class (fraction of monthly rent).
  var PREMIUM_RATE_BY_SIZE = {
    small: 0.03, // small dog / cat, under ~10 kg
    medium: 0.05, // medium dog, ~10-25 kg
    large: 0.08 // large dog, over ~25 kg
  };
  // Added per additional pet beyond the first.
  var EXTRA_PET_RATE = 0.01;
  // Indoor keeping slightly raises expected wear; modeled as a flat uplift
  // on the premium rate when pets are kept indoors.
  var INDOOR_UPLIFT = 0.01;

  function premiumRate(petSize, petCount, indoorKeeping) {
    var base = PREMIUM_RATE_BY_SIZE[petSize];
    if (base === undefined) {
      throw new Error("unknown pet size class: " + petSize);
    }
    var rate = base + EXTRA_PET_RATE * Math.max(0, petCount - 1);
    if (indoorKeeping) {
      rate += INDOOR_UPLIFT;
    }
    return rate;
  }

  function coverageVerdict(ratio) {
    if (ratio >= 1.0) return "Covered";
    if (ratio >= 0.7) return "Tight";
    return "Short";
  }

  /*
   * input = {
   *   propertyPrice:          yen (used only for the gross yield)
   *   monthlyRent:            yen/month, base rent (pet-prohibited market level)
   *   depositMonths:          months of rent held as deposit (standard)
   *   keyMoneyMonths:         months of rent as key money (non-refundable)
   *   petType:                "dog" | "cat" | "other" (label only)
   *   petSize:                "small" | "medium" | "large"
   *   petCount:               integer >= 1
   *   indoorKeeping:          boolean
   *   expectedRestorationCost: yen, expected pet-related restoration at move-out
   *   extraDepositMonths:     additional deposit months charged for the pet
   *   expectedTenancyYears:   years
   *   expectedVacancyMonths:  months the unit would likely sit vacant if pets
   *                           were refused (opportunity loss)
   * }
   */
  function computeSimulation(input) {
    var annualRent = input.monthlyRent * 12;
    var grossYieldPct =
      input.propertyPrice > 0 ? (annualRent / input.propertyPrice) * 100 : 0;

    var rate = premiumRate(input.petSize, input.petCount, input.indoorKeeping);
    var premiumMonthly = Math.round(input.monthlyRent * rate);
    var premiumOverTenancy = premiumMonthly * 12 * input.expectedTenancyYears;

    var standardDeposit = input.monthlyRent * input.depositMonths;
    var keyMoney = input.monthlyRent * input.keyMoneyMonths;
    var extraDeposit = input.monthlyRent * input.extraDepositMonths;

    // What the pet conditions are expected to bring in / protect against the
    // restoration bill: premium collected over the tenancy + extra deposit held.
    var totalCover = premiumOverTenancy + extraDeposit;
    var coverageRatio =
      input.expectedRestorationCost > 0
        ? totalCover / input.expectedRestorationCost
        : Infinity;

    var vacancyLossAvoided = input.monthlyRent * input.expectedVacancyMonths;

    var netPosition =
      premiumOverTenancy + vacancyLossAvoided - input.expectedRestorationCost;

    return {
      annualRent: annualRent,
      grossYieldPct: grossYieldPct,
      premiumRatePct: rate * 100,
      premiumMonthly: premiumMonthly,
      premiumAnnual: premiumMonthly * 12,
      premiumOverTenancy: premiumOverTenancy,
      rentWithPremium: input.monthlyRent + premiumMonthly,
      standardDeposit: standardDeposit,
      keyMoney: keyMoney,
      extraDeposit: extraDeposit,
      totalCover: totalCover,
      coverageRatio: coverageRatio,
      coverageVerdict: coverageVerdict(coverageRatio),
      vacancyLossAvoided: vacancyLossAvoided,
      netPosition: netPosition
    };
  }

  var api = {
    PREMIUM_RATE_BY_SIZE: PREMIUM_RATE_BY_SIZE,
    premiumRate: premiumRate,
    computeSimulation: computeSimulation
  };

  if (typeof module !== "undefined" && module.exports) {
    module.exports = api; // Node.js (verification)
  }
  global.RentalSimulator = api; // browser
})(typeof window !== "undefined" ? window : globalThis);
