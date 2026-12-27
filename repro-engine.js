/*  REProforma — shared calculation engine (home-buying tools)
 *  Pure functions, no DOM.  Used by the pages AND by tests/run-tests.js so the
 *  numbers users see are the numbers the tests check.
 *  Yearly numbers come from site-assumptions.js (window.REPRO_ASSUMPTIONS).
 */
(function (root) {
  'use strict';
  function AS() { return root.REPRO_ASSUMPTIONS; }

  /* level-payment amortisation */
  function pmt(L, r, n) {
    if (!(L > 0)) return 0;
    if (!r) return L / n;
    return L * r / (1 - Math.pow(1 + r, -n));
  }

  var DTI = {
    conv: { front: 0.28, back: 0.43 },
    fha:  { front: 0.31, back: 0.43 },
    va:   { front: null, back: 0.41 }
  };

  /* ── Insurance / fee tables ───────────────────────────────────────────────── */
  function ficoCol(score) {
    var b = AS().pmi.ficoBands;
    for (var i = 0; i < b.length; i++) if (score >= b[i]) return i;
    return b.length - 1;                       // below 620: use the lowest band (flagged elsewhere)
  }
  /* conventional PMI, annual % of base loan */
  function pmiPct(ltv, score) {
    if (ltv <= 0.80) return 0;
    var P = AS().pmi, row = ltv > 0.95 ? P.ltv97 : ltv > 0.90 ? P.ltv95 : ltv > 0.85 ? P.ltv90 : P.ltv85;
    return row[ficoCol(score)];
  }
  /* FHA annual MIP, % of base loan */
  function fhaMipPct(baseLoan, ltv, termYears) {
    var F = AS().fha, large = baseLoan > F.premiumLoanThreshold;
    if (termYears > 15) {
      var r = large ? F.annualLong.large : F.annualLong.small;
      return ltv > 0.95 ? r[2] : ltv > 0.90 ? r[1] : r[0];
    }
    if (!large) return ltv > 0.90 ? F.annualShort.small.gt90 : F.annualShort.small.le90;
    return ltv > 0.90 ? F.annualShort.large.gt90 : ltv > 0.78 ? F.annualShort.large.le90 : F.annualShort.large.le78;
  }
  /* years FHA MIP is paid: 11 if LTV <= 90% at origination, else life of loan */
  function fhaMipYears(ltv) { return ltv <= 0.90 ? 11 : 'life'; }
  /* VA funding fee as a fraction of base loan */
  function vaFeePct(downPct, use) {
    if (use === 'exempt') return 0;
    var t = use === 'subsequent' ? AS().va.subsequent : AS().va.first;
    return downPct >= 0.10 ? t[2] : downPct >= 0.05 ? t[1] : t[0];
  }
  function minDownPct(pgm, score) {
    if (pgm === 'va') return 0;
    if (pgm === 'fha') return score < AS().fha.minScore ? AS().fha.minDownLowScore : AS().fha.minDown;
    return AS().pmi.minDown;
  }

  /* ── Monthly housing payment at a given price ─────────────────────────────── */
  /* ctx: {dp, rate (annual decimal), term (yrs), txRate (decimal), insAnn, hoa, pgm, score, vaUse} */
  function payment(p, ctx) {
    var n = ctx.term * 12, r = ctx.rate / 12;
    var base = Math.max(0, p - ctx.dp);
    var ltv = p > 0 ? base / p : 0;
    var upfront = 0, pmiA = 0, mipA = 0, vaPct = 0;
    if (ctx.pgm === 'fha') {
      upfront = base * AS().fha.upfront;
      mipA = base * fhaMipPct(base, ltv, ctx.term) / 100;
    } else if (ctx.pgm === 'va') {
      vaPct = vaFeePct(p > 0 ? ctx.dp / p : 1, ctx.vaUse || 'first');
      upfront = base * vaPct;
    } else {
      pmiA = base * pmiPct(ltv, ctx.score == null ? 740 : ctx.score) / 100;
    }
    var financed = base + upfront;
    var pi = pmt(financed, r, n);
    var tax = p * ctx.txRate / 12, ins = ctx.insAnn / 12, hoa = ctx.hoa;
    var pmi = pmiA / 12, mip = mipA / 12;
    return {
      price: p, base: base, ltv: ltv, upfront: upfront, vaPct: vaPct, financed: financed,
      pi: pi, tax: tax, ins: ins, hoa: hoa, pmi: pmi, mip: mip,
      total: pi + tax + ins + hoa + pmi + mip,
      pmiPct: base > 0 && ctx.pgm === 'conv' ? pmiPct(ltv, ctx.score == null ? 740 : ctx.score) : 0,
      mipPct: ctx.pgm === 'fha' ? fhaMipPct(base, ltv, ctx.term) : 0
    };
  }

  /* Largest price whose total monthly housing payment fits the budget.
     payment() never decreases as price rises, so bisection is exact. */
  function priceForBudget(budget, ctx) {
    if (!(budget > 0)) return 0;
    if (payment(0, ctx).total > budget) return 0;
    var lo = 0, hi = Math.max(ctx.dp, 1) + 50e6;
    for (var i = 0; i < 90; i++) {
      var mid = (lo + hi) / 2;
      if (payment(mid, ctx).total <= budget) lo = mid; else hi = mid;
    }
    return lo;
  }

  /* DTI budget for total housing payment */
  function dtiBudget(moInc, moDebts, front, back) {
    var b = moInc * back - moDebts;
    if (front != null) b = Math.min(b, moInc * front);
    return Math.max(0, b);
  }

  /* Max price at a front/back DTI, also capped by program minimum down payment */
  function maxPrice(ctx, moInc, moDebts, front, back) {
    var budget = dtiBudget(moInc, moDebts, front, back);
    var byDti = priceForBudget(budget, ctx);
    var md = minDownPct(ctx.pgm, ctx.score == null ? 740 : ctx.score);
    var cap = md > 0 ? ctx.dp / md : Infinity;
    var price = Math.min(byDti, cap);
    var limitedBy = cap < byDti ? 'downpayment'
      : (front != null && moInc * front <= moInc * back - moDebts) ? 'front' : 'back';
    return { price: price, byDti: byDti, cap: cap, limitedBy: limitedBy, budget: budget, minDown: md };
  }

  /* ── Loan-limit / eligibility flags ───────────────────────────────────────── */
  function limitFlags(pgm, baseLoan, score, dp, price) {
    var L = AS().limits, F = AS().fha, f = [];
    var ys = AS().loanLimitYear;
    if (pgm === 'conv') {
      if (baseLoan > L.highCostCeiling)
        f.push({ level: 'bad', code: 'jumbo', text: 'This loan (' + money(baseLoan) + ') is above even the highest-cost-area ' + ys + ' conforming limit (' + money(L.highCostCeiling) + '). It would be a jumbo loan: stricter credit, bigger down payment and reserves, and this tool\'s PMI/DTI assumptions will not apply.' });
      else if (baseLoan > L.conforming)
        f.push({ level: 'warn', code: 'highcost', text: 'This loan (' + money(baseLoan) + ') is above the standard ' + ys + ' conforming limit (' + money(L.conforming) + '). It only stays conforming in designated high-cost counties; elsewhere it is a jumbo loan with different rules and rates.' });
      if (score < AS().pmi.minScore)
        f.push({ level: 'warn', code: 'score', text: 'Most conventional lenders require a credit score of ' + AS().pmi.minScore + '+. Below that, FHA is usually the realistic route.' });
    }
    if (pgm === 'fha') {
      if (baseLoan > L.fhaCeiling)
        f.push({ level: 'bad', code: 'fhaover', text: 'This loan (' + money(baseLoan) + ') is above the highest ' + ys + ' FHA limit (' + money(L.fhaCeiling) + '). FHA cannot finance it in any county.' });
      else if (baseLoan > L.fhaFloor)
        f.push({ level: 'warn', code: 'fhacounty', text: 'FHA limits are set by county: ' + money(L.fhaFloor) + ' in most areas, up to ' + money(L.fhaCeiling) + ' in the highest-cost counties. Check your county on HUD\'s site — this loan (' + money(baseLoan) + ') only fits where the limit is high enough.' });
      if (score < F.floorScore)
        f.push({ level: 'bad', code: 'fhascore', text: 'FHA generally requires a credit score of ' + F.floorScore + ' or higher.' });
      else if (score < F.minScore)
        f.push({ level: 'warn', code: 'fhalow', text: 'With a score of ' + F.floorScore + '–' + (F.minScore - 1) + ', FHA requires at least 10% down (not 3.5%).' });
    }
    if (pgm === 'va' && score < 620)
      f.push({ level: 'warn', code: 'vascore', text: 'VA sets no minimum score, but most lenders want 580–620+. Shop several VA lenders.' });
    if (pgm === 'va' && baseLoan > L.conforming)
      f.push({ level: 'info', code: 'vabig', text: 'VA loans have no set limit with full entitlement, but lenders cap loans using their own rules, and a loan over ' + money(L.conforming) + ' may need a down payment if you have partial entitlement.' });
    return f;
  }
  function money(v) { return '$' + Math.round(v).toLocaleString('en-US'); }

  /* ── Cash you need in the bank ────────────────────────────────────────────── */
  /* o: {price, dp, closingPct, insAnn, txRate, moving, emergencyMonths, monthlyHousing, monthlyDebts} */
  function cashToClose(o) {
    var P = AS().planning;
    var closing = o.price * o.closingPct / 100;
    var prepaidIns = o.insAnn / 12 * P.prepaidInsMonths;
    var prepaidTax = o.price * o.txRate / 12 * P.prepaidTaxMonths;
    var emergency = (o.monthlyHousing + o.monthlyDebts) * o.emergencyMonths;
    var toClose = o.dp + closing + prepaidIns + prepaidTax;
    return {
      downPayment: o.dp, closing: closing, prepaidIns: prepaidIns, prepaidTax: prepaidTax,
      toClose: toClose, moving: o.moving, emergency: emergency,
      totalNeeded: toClose + o.moving + emergency
    };
  }

  /* ── Federal tax helpers (Rent vs Own) ────────────────────────────────────── */
  function stdDeduction(filing) { return AS().tax.std[filing] || AS().tax.std.single; }
  function bracketFloor(filing, ratePct) {
    var t = AS().tax.brackets[filing === 'mfj' ? 'mfj' : 'single'];
    for (var i = 0; i < t.length; i++) if (t[i][0] === ratePct) return t[i][1];
    return 0;
  }
  /* SALT cap after the high-income phase-down; magi optional (0 = no phase-down) */
  function saltCap(magi) {
    var T = AS().tax;
    return Math.max(T.saltFloor, T.saltCap - 0.30 * Math.max(0, (magi || 0) - T.saltPhaseStart));
  }
  /* Rough MAGI implied by the chosen bracket: bottom of the bracket + standard deduction */
  function magiFromBracket(filing, ratePct) { return bracketFloor(filing, ratePct) + stdDeduction(filing); }
  /* Federal tax saved in one year by itemizing mortgage interest + property tax vs the standard deduction */
  function itemizingBenefit(o) { // {interest, loan, propTax, filing, bracketPct}
    var T = AS().tax;
    var ded = o.loan > T.mortgageDebtLimit ? o.interest * (T.mortgageDebtLimit / o.loan) : o.interest;
    var salt = Math.min(o.propTax, saltCap(magiFromBracket(o.filing, o.bracketPct)));
    var itemized = ded + salt, std = stdDeduction(o.filing);
    return { benefit: Math.max(0, itemized - std) * o.bracketPct / 100, itemized: itemized, std: std, saltUsed: salt };
  }

  /* ── Refinance: month-by-month cost of keeping the current loan vs refinancing ────────
     o: {balance, curRate (decimal), curRemainingMonths, curPayment (optional), newRate (decimal),
         newTermMonths, costs ($), rollIn (bool: finance the costs), horizonMonths}
     "cost" = money paid so far + balance still owed, so both choices end up on the same footing. */
  function refiAnalysis(o) {
    var n0 = o.curRemainingMonths, r0 = o.curRate / 12, r1 = o.newRate / 12;
    var pay0 = o.curPayment > 0 ? o.curPayment : pmt(o.balance, r0, n0);
    var loan1 = o.balance + (o.rollIn ? o.costs : 0);
    var pay1 = pmt(loan1, r1, o.newTermMonths);
    var upfront = o.rollIn ? 0 : o.costs;
    var b0 = o.balance, b1 = loan1, paid0 = 0, paid1 = upfront, int0 = 0, int1 = 0;
    var maxM = Math.max(n0, o.newTermMonths), adv = [0 - upfront + 0], be = null, m, i, p;
    for (m = 1; m <= maxM; m++) {
      if (b0 > 0.005) { i = b0 * r0; p = Math.min(pay0, b0 + i); b0 = b0 + i - p; paid0 += p; int0 += i; }
      if (b1 > 0.005) { i = b1 * r1; p = Math.min(pay1, b1 + i); b1 = b1 + i - p; paid1 += p; int1 += i; }
      adv.push((paid0 + b0) - (paid1 + b1));
      if (be === null && adv[m] > 0) be = m;
    }
    var H = Math.min(Math.max(1, Math.round(o.horizonMonths || 60)), maxM);
    return {
      pay0: pay0, pay1: pay1, loan1: loan1, upfront: upfront, monthlySavings: pay0 - pay1,
      breakEvenMonth: be, advantage: adv, horizon: H, advantageAtHorizon: adv[H],
      interestKeep: int0, interestRefi: int1, lifetimeInterestSavings: int0 - int1,
      termReset: o.newTermMonths > n0, extraMonths: Math.max(0, o.newTermMonths - n0)
    };
  }

  /* ── Time to save for a purchase ──────────────────────────────────────────────────────
     o: {price, downPct (percent), closingPct (percent), savings, monthly, annualReturn (decimal),
         priceGrowth (decimal per year), maxMonths}   — the price (target) can drift upward over time */
  function saveDown(o) {
    var maxM = o.maxMonths || 600, rm = (o.annualReturn || 0) / 12, gm = Math.pow(1 + (o.priceGrowth || 0), 1 / 12) - 1;
    var s = o.savings || 0, price = o.price, m = 0, contrib = 0;
    function need(pr) { return pr * (o.downPct + o.closingPct) / 100; }
    while (m < maxM && s < need(price)) {
      m++; s = s * (1 + rm) + (o.monthly || 0); contrib += (o.monthly || 0); price *= (1 + gm);
    }
    var reached = s >= need(price);
    return { months: reached ? m : null, price: price, need: need(price), saved: s, contributions: contrib,
             growth: s - (o.savings || 0) - contrib, reached: reached };
  }
  /* monthly amount needed to reach the target in exactly `months` months */
  function requiredMonthly(o, months) {
    var rm = (o.annualReturn || 0) / 12, gm = Math.pow(1 + (o.priceGrowth || 0), 1 / 12) - 1;
    var target = o.price * Math.pow(1 + gm, months) * (o.downPct + o.closingPct) / 100;
    var fvSav = (o.savings || 0) * Math.pow(1 + rm, months);
    if (fvSav >= target) return 0;
    var fvFactor = rm ? (Math.pow(1 + rm, months) - 1) / rm : months;
    return Math.ceil((target - fvSav) / fvFactor * 100) / 100;   // rounded up to the cent so it really gets there
  }

  /* ── House hack: owner-occupied 2–4 units, other units rented out ───────────────────── */
  /* o: {price, units (2-4), rentOther (rent per rented unit/mo), ownerUnitRent (market rent of the unit you live in),
         vacancyPct, pgm ('fha'|'conv'), downPct (percent), rate (decimal), term (yrs), txRate (decimal), insAnn, hoa,
         maintPct (percent of price per yr), utilities ($/mo you pay), score, currentRent, closingPct (percent)} */
  function houseHack(o) {
    var H = AS().househack, units = Math.max(2, Math.min(4, o.units | 0)), others = units - 1;
    var dp = o.price * o.downPct / 100;
    var pay = payment(o.price, { dp: dp, rate: o.rate, term: o.term, txRate: o.txRate, insAnn: o.insAnn, hoa: o.hoa || 0, pgm: o.pgm, score: o.score });
    var gross = o.rentOther * others, eff = gross * (1 - o.vacancyPct / 100);
    var maint = o.price * o.maintPct / 100 / 12, util = o.utilities || 0;
    var netCost = pay.total + maint + util - eff;
    var lenderRent = gross * H.rentCreditPct / 100;
    var marketAll = gross + (o.ownerUnitRent || 0);
    var ss = null;
    if (o.pgm === 'fha' && units >= 3) {
      var credit = marketAll * H.selfSufficiencyPct / 100;
      ss = { applies: true, credit: credit, payment: pay.total, passes: credit >= pay.total, margin: credit - pay.total };
    }
    var minDown = minDownPct(o.pgm, o.score == null ? 740 : o.score);
    var flags = [];
    if (o.downPct / 100 + 1e-9 < minDown)
      flags.push({ level: 'bad', code: 'mindown', text: 'Below the ' + (minDown * 100).toFixed(1).replace(/\.0$/, '') + '% minimum down payment for this loan type.' });
    if (o.pgm === 'fha') {
      var fl = AS().limits.fhaMultiFloor[units], ce = AS().limits.fhaMultiCeiling[units];
      if (pay.base > ce) flags.push({ level: 'bad', code: 'limit', text: 'This loan is above even the highest-cost-area FHA limit for ' + units + ' units.' });
      else if (pay.base > fl) flags.push({ level: 'warn', code: 'limit', text: 'This loan is above the standard FHA limit for ' + units + ' units; it only works in higher-cost counties.' });
    }
    if (ss && !ss.passes) flags.push({ level: 'warn', code: 'selfsuff', text: 'Fails the FHA 3–4 unit self-sufficiency test: 75% of all units\' market rent must cover the full payment.' });
    var cash = cashToClose({ price: o.price, dp: dp, closingPct: o.closingPct, insAnn: o.insAnn, txRate: o.txRate,
                             monthlyHousing: pay.total, monthlyDebts: 0, emergencyMonths: 0, moving: 0 });
    return { units: units, dp: dp, pay: pay, grossRent: gross, effRent: eff, maint: maint, utilities: util, netCost: netCost,
             lenderRent: lenderRent, payAfterLenderRent: pay.total - lenderRent, selfSufficiency: ss, minDown: minDown,
             flags: flags, cash: cash, vsRent: (o.currentRent > 0 ? o.currentRent - netCost : null) };
  }


  /* ── Home energy upgrades: payback, savings over the years you own, and paying cash vs. financing ──────
     o: { upgrades:[{cost, incentive, savings (year-1 $), life (years), decline (decimal per year)}],
          priceGrowth (decimal per year), years (years you will own), financed (bool), rate (decimal APR), term (years) }
     Savings in year t = savings × (1+priceGrowth)^(t-1) × (1−decline)^(t-1), and stop when the upgrade's life ends.
     Nothing here counts tax credits, resale value or comfort. */
  function energyUpgrades(o) {
    var g = o.priceGrowth || 0, H = Math.max(1, Math.round(o.years || 10));
    var ups = (o.upgrades || []).map(function (u) {
      var cost = u.cost || 0, inc = u.incentive || 0;
      return { cost: cost, incentive: inc, net: Math.max(0, cost - inc), savings: u.savings || 0,
               life: u.life != null ? Math.max(0, u.life) : 20, decline: u.decline || 0, label: u.label || '' };
    }).filter(function (u) { return u.cost > 0 || u.savings > 0; });
    function sav(u, t) {
      var f = Math.min(1, Math.max(0, u.life - (t - 1)));
      return u.savings * Math.pow(1 + g, t - 1) * Math.pow(1 - u.decline, t - 1) * f;
    }
    function paybackOf(net, fn, maxT) {
      if (net <= 0) return 0;
      var cum = 0;
      for (var t = 1; t <= maxT; t++) {
        var s = fn(t);
        if (cum + s >= net) return (t - 1) + (s > 0 ? (net - cum) / s : 0);
        cum += s;
      }
      return null;
    }
    var maxLife = 0; ups.forEach(function (u) { if (u.life > maxLife) maxLife = u.life; });
    var Y = Math.min(60, Math.max(H, Math.ceil(maxLife)));
    var per = ups.map(function (u) {
      var life = Math.ceil(u.life), tot = 0;
      for (var t = 1; t <= life; t++) tot += sav(u, t);
      return { label: u.label, cost: u.cost, incentive: u.incentive, net: u.net, savings: u.savings, life: u.life,
               simplePayback: u.savings > 0 ? u.net / u.savings : (u.net > 0 ? null : 0),
               payback: paybackOf(u.net, function (t) { return sav(u, t); }, life),
               lifetimeSavings: tot, lifetimeNet: tot - u.net };
    });
    var cost = 0, inc = 0, net = 0, y1 = 0;
    ups.forEach(function (u) { cost += u.cost; inc += u.incentive; net += u.net; y1 += u.savings; });
    var yearly = [], cum = -net, savHold = 0;
    var L = net, r = (o.rate || 0) / 12, n = Math.round((o.term || 10) * 12), pay = o.financed ? pmt(L, r, n) : 0;
    var cumFin = 0, fin = { payment: pay, monthlyNet: y1 / 12 - pay, totalInterest: o.financed ? Math.max(0, pay * n - L) : 0, balanceAtHold: 0 };
    function balAfter(k) { if (k >= n) return 0; return r ? L * Math.pow(1 + r, k) - pay * (Math.pow(1 + r, k) - 1) / r : L - pay * k; }
    for (var t = 1; t <= Y; t++) {
      var s = 0; ups.forEach(function (u) { s += sav(u, t); });
      var payYr = o.financed ? pay * Math.max(0, Math.min(12, n - 12 * (t - 1))) : 0;
      cum += s; cumFin += s - payYr;
      if (t <= H) savHold += s;
      yearly.push({ t: t, savings: s, cum: cum, cumFin: cumFin, payments: payYr });
    }
    fin.balanceAtHold = o.financed ? Math.max(0, balAfter(12 * H)) : 0;
    var paidHold = o.financed ? pay * Math.min(n, 12 * H) : 0;
    var netAfterHold = o.financed ? savHold - paidHold - fin.balanceAtHold : savHold - net;
    return { ups: per, cost: cost, incentive: inc, net: net, y1: y1, simplePayback: y1 > 0 ? net / y1 : (net > 0 ? null : 0),
             payback: paybackOf(net, function (t) { var s2 = 0; ups.forEach(function (u) { s2 += sav(u, t); }); return s2; }, Y),
             savingsHold: savHold, netAfterHold: netAfterHold, yearly: yearly, hold: H, financed: !!o.financed, fin: fin };
  }

  var E = {
    pmt: pmt, DTI: DTI, pmiPct: pmiPct, fhaMipPct: fhaMipPct, fhaMipYears: fhaMipYears, vaFeePct: vaFeePct,
    minDownPct: minDownPct, payment: payment, priceForBudget: priceForBudget, dtiBudget: dtiBudget,
    maxPrice: maxPrice, limitFlags: limitFlags, cashToClose: cashToClose,
    stdDeduction: stdDeduction, saltCap: saltCap, bracketFloor: bracketFloor, magiFromBracket: magiFromBracket,
    itemizingBenefit: itemizingBenefit,
    refiAnalysis: refiAnalysis, saveDown: saveDown, requiredMonthly: requiredMonthly, houseHack: houseHack,
    energyUpgrades: energyUpgrades
  };
  root.REPRO_ENGINE = E;
  if (typeof module !== 'undefined' && module.exports) module.exports = E;
})(typeof window !== 'undefined' ? window : globalThis);
