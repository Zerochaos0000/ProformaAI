/*  REProforma — yearly assumptions (single source of truth)
 *  ---------------------------------------------------------------
 *  Every number that changes from year to year lives HERE and nowhere else.
 *  Annual refresh checklist:
 *    • Oct/Nov  – IRS publishes next-year tax numbers (standard deduction, brackets, SALT cap)
 *    • late Nov – FHFA announces conforming loan limits; HUD announces FHA limits
 *    • any time – FHA mortgage-insurance premiums, VA funding fees, PMI rate cards
 *  After editing, change `asOf` / `taxYear` / `reviewed`, then run:  node tests/run-tests.js
 *  Every tool that shows an "Assumptions as of …" line reads it from this file.
 */
(function (root) {
  'use strict';
  var A = {
    asOf: 'November 2026',        // shown to users
    reviewed: '2026-11-28',       // ISO date someone last verified the numbers below
    taxYear: 2026,
    loanLimitYear: 2026,

    /* ── Federal tax (IRS, tax year 2026; One Big Beautiful Bill Act amendments) ───────── */
    tax: {
      std: { single: 16100, mfj: 32200, hoh: 24150 },
      /* 2026 taxable-income thresholds: the rate applies to income OVER this amount */
      brackets: {
        single: [[10, 0], [12, 12400], [22, 50400], [24, 105700], [32, 201775], [35, 256225], [37, 640600]],
        mfj:    [[10, 0], [12, 24800], [22, 100800], [24, 211400], [32, 403550], [35, 512450], [37, 768700]]
      },
      saltCap: 40400,             // state-and-local-tax deduction cap, 2026
      saltPhaseStart: 505000,     // cap shrinks 30¢ per $ of income above this (MAGI), floor below
      saltFloor: 10000,
      saltNote: 'OBBBA cap runs 2025–2029, rising about 1% a year, then reverts to $10,000 in 2030.',
      mortgageDebtLimit: 750000   // acquisition-debt limit for the interest deduction
    },

    /* ── Loan limits, one-unit property (FHFA / HUD, 2026) ────────────────────────────── */
    limits: {
      conforming: 832750,         // baseline conforming limit (most counties)
      highCostCeiling: 1249125,   // conforming ceiling in the highest-cost counties
      fhaFloor: 541287,           // FHA limit in low-cost counties
      fhaCeiling: 1249125,        // FHA limit in the highest-cost counties
      /* FHA limits for owner-occupied 2-, 3- and 4-unit homes (floor = most counties, ceiling = highest-cost counties) */
      fhaMultiFloor:   { 2: 693050, 3: 837700, 4: 1041125 },
      fhaMultiCeiling: { 2: 1599375, 3: 1933200, 4: 2402625 }
    },
    /* House-hack rules of thumb (FHA 2–4 unit owner-occupied) */
    househack: {
      rentCreditPct: 75,          // lenders usually count about 75% of the other units' rent as income
      selfSufficiencyPct: 75,     // FHA 3–4 unit test: 75% of ALL units' market rent must cover the full payment
      maintPct: 1.0,              // yearly upkeep as % of price
      vacancyPct: 5
    },

    /* ── FHA mortgage insurance (HUD, rates in effect since March 2023) ───────────────── */
    fha: {
      upfront: 0.0175,            // of base loan, usually financed
      minDown: 0.035,             // 580+ credit
      minDownLowScore: 0.10,      // 500–579 credit
      minScore: 580, floorScore: 500,
      premiumLoanThreshold: 726200,
      /* annual MIP % of base loan.  rows: [term>15yrs], [term<=15yrs]
         each: {small:[ltv<=90, 90<ltv<=95, ltv>95], large:[...]}   (term<=15 uses its own LTV cut-offs below) */
      annualLong:  { small: [0.50, 0.50, 0.55], large: [0.70, 0.70, 0.75] },
      annualShort: { small: { le90: 0.15, gt90: 0.40 }, large: { le78: 0.15, le90: 0.40, gt90: 0.65 } }
    },

    /* ── VA funding fee (unchanged since April 2023) ──────────────────────────────────── */
    va: { first: [0.0215, 0.015, 0.0125], subsequent: [0.033, 0.015, 0.0125] }, // <5%, 5–<10%, 10%+ down

    /* ── Conventional PMI: MGIC base monthly-premium rate card, 30-yr fixed, GSE standard coverage ──
       annual % of loan.  Columns = FICO 760+, 740, 720, 700, 680, 660, 640, 620.
       Real quotes vary by lender, state, loan size and occupancy — treat as a typical estimate. */
    pmi: {
      ficoBands: [760, 740, 720, 700, 680, 660, 640, 620],
      ltv97: [0.55, 0.69, 0.76, 0.90, 1.20, 1.65, 1.80, 1.95],  // 95.01–97% LTV
      ltv95: [0.37, 0.44, 0.52, 0.60, 0.74, 1.05, 1.15, 1.30],  // 90.01–95%
      ltv90: [0.25, 0.29, 0.35, 0.41, 0.50, 0.72, 0.80, 0.90],  // 85.01–90%
      ltv85: [0.18, 0.19, 0.22, 0.24, 0.27, 0.35, 0.39, 0.41],  // 80.01–85%
      minDown: 0.03,
      minScore: 620
    },

    /* ── Home energy upgrades calculator (planning assumptions the user can change) ────────
       Sources: see the energy page (EIA, ENERGY STAR, DOE, NREL, IRS). Federal credits 25C/25D ended 12/31/2025. */
    energy: {
      reviewed: '2026-12-27',
      priceGrowthPct: 2.0,        // yearly rise in what a unit of energy costs. EIA: US residential electricity rose ~3.5%/yr 2016–2025; we default lower
      solarDeclinePct: 0.5,       // NREL: median PV output decline ≈ 0.5% per year
      yearsOwned: 10,
      lifeYears: { solar: 20, heatpump: 15, insulation: 20, windows: 20, other: 15 },   // planning figures, not guarantees (heat pump ≈15 yrs per EnergySage)
      refSealInsulatePct: 15,     // ENERGY STAR: avg % of heating & cooling cost saved by air sealing + attic/crawl/basement insulation
      refWindowsPct: 12,          // ENERGY STAR: avg % of household energy bills saved replacing old, drafty windows with certified ones
      refSealRange: [7, 20],      // ENERGY STAR: range of heating & cooling savings from sealing + insulating, by climate zone
      refWindowSingle: [11, 12],  // ENERGY STAR (Oct 2023 table): % of whole-home energy cost saved replacing single-pane windows
      refWindowDouble: [6, 8],    // same table, replacing double-pane clear-glass windows
      loanTermYears: 10           // planning default only; the user enters their own loan rate (no rate is assumed)
    },

    /* ── Rules of thumb used in the planning tools (not law — adjustable assumptions) ───── */
    planning: {
      closingCostPct: 3.0,        // % of price (typical 2–5%)
      prepaidInsMonths: 12,       // homeowners insurance paid at closing
      prepaidTaxMonths: 3,        // property-tax escrow cushion
      movingRepairs: 3000,
      emergencyMonths: 3,
      takeHomeShare: 0.75         // used only when the user doesn't enter take-home pay
    },

    sources: [
      { label: 'IRS — 2026 inflation adjustments', url: 'https://www.irs.gov/newsroom/irs-releases-tax-inflation-adjustments-for-tax-year-2026-including-amendments-from-the-one-big-beautiful-bill' },
      { label: 'FHFA — 2026 conforming loan limits', url: 'https://www.fhfa.gov/news/news-release/fhfa-announces-conforming-loan-limit-values-for-2026' },
      { label: 'HUD — 2026 FHA loan limits', url: 'https://www.hud.gov/news/hud-no-25-145' },
      { label: 'MGIC PMI rate card', url: 'https://www.mgic.com/-/media/mi/rates/rate-cards/71-61286-rate-card-cu-bpmi-monthly.pdf?v=1' }
    ]
  };
  root.REPRO_ASSUMPTIONS = A;

  /* Fill any <span data-asof> / <div data-asof-block> with a standard "assumptions as of" line */
  function stamp() {
    if (typeof document === 'undefined') return;
    var els = document.querySelectorAll('[data-asof]');
    for (var i = 0; i < els.length; i++) els[i].textContent = A.asOf;
    var blk = document.querySelectorAll('[data-asof-block]');
    for (var j = 0; j < blk.length; j++) {
      var html = 'Assumptions as of <strong>' + A.asOf + '</strong> (tax year ' + A.taxYear + ', ' + A.loanLimitYear + ' loan limits). Sources: ';
      html += A.sources.map(function (s) { return '<a href="' + s.url + '" target="_blank" rel="noopener">' + s.label + '</a>'; }).join(' · ');
      html += '. Estimates only — rates, fees and rules change; confirm with your lender and a tax professional.';
      blk[j].innerHTML = html;
    }
  }
  if (typeof document !== 'undefined') {
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', stamp); else stamp();
  }
  if (typeof module !== 'undefined' && module.exports) module.exports = A;
})(typeof window !== 'undefined' ? window : globalThis);
