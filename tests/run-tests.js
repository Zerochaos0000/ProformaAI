/*  REProforma math tests — run:  node tests/run-tests.js
 *  Checks the shared engine (repro-engine.js) against independent formulas / published tables.
 *  Run after ANY change to site-assumptions.js or repro-engine.js.                        */
const path = require('path');
const A = require(path.join(__dirname, '..', 'site-assumptions.js'));
const E = require(path.join(__dirname, '..', 'repro-engine.js'));
let pass = 0, fail = 0;
const ok = (c, m) => { if (c) pass++; else { fail++; console.log('  FAIL:', m); } };
const near = (a, b, tol, m) => ok(Math.abs(a - b) <= tol, `${m}  got ${a}  expected ${b}`);
const T = (name, fn) => { console.log(name); try { fn(); } catch (e) { fail++; console.log('  THREW', e.message); } };

T('assumptions sanity', () => {
  ok(A.tax.std.single === 16100 && A.tax.std.mfj === 32200 && A.tax.std.hoh === 24150, '2026 std deductions');
  ok(A.limits.conforming === 832750 && A.limits.fhaFloor === 541287 && A.limits.fhaCeiling === 1249125, '2026 loan limits');
  ok(A.limits.highCostCeiling === 1.5 * A.limits.conforming, 'high-cost ceiling = 150% of baseline');
  ok(A.fha.upfront === 0.0175, 'FHA upfront 1.75%');
  for (const k of ['single', 'mfj']) { const b = A.tax.brackets[k]; ok(b.every((x, i) => i === 0 || x[1] > b[i - 1][1]), k + ' brackets ascending'); }
  ['ltv97', 'ltv95', 'ltv90', 'ltv85'].forEach(k => ok(A.pmi[k].every((v, i, a) => i === 0 || v >= a[i - 1]), k + ' PMI rises as score falls'));
  ok(A.pmi.ltv97.every((v, i) => v > A.pmi.ltv95[i] && A.pmi.ltv95[i] > A.pmi.ltv90[i] && A.pmi.ltv90[i] > A.pmi.ltv85[i]), 'PMI rises with LTV');
});

T('amortisation', () => {
  near(E.pmt(400000, 0.065 / 12, 360), 2528.27, 0.01, '400k 6.5% 30y');
  near(E.pmt(300000, 0, 360), 833.33, 0.01, '0% rate');
});

T('FHA annual MIP table (HUD, since 2023)', () => {
  near(E.fhaMipPct(300000, 0.965, 30), 0.55, 1e-9, '<=726,200, >95% LTV, 30y');
  near(E.fhaMipPct(300000, 0.93, 30), 0.50, 1e-9, '90-95%');
  near(E.fhaMipPct(300000, 0.85, 30), 0.50, 1e-9, '<=90%');
  near(E.fhaMipPct(800000, 0.965, 30), 0.75, 1e-9, '>726,200, >95%');
  near(E.fhaMipPct(800000, 0.85, 30), 0.70, 1e-9, '>726,200, <=90%');
  near(E.fhaMipPct(300000, 0.95, 15), 0.40, 1e-9, '15y >90%');
  near(E.fhaMipPct(300000, 0.85, 15), 0.15, 1e-9, '15y <=90%');
  near(E.fhaMipPct(800000, 0.70, 15), 0.15, 1e-9, '15y large <=78%');
  near(E.fhaMipPct(800000, 0.85, 15), 0.40, 1e-9, '15y large 78-90%');
  near(E.fhaMipPct(800000, 0.95, 15), 0.65, 1e-9, '15y large >90%');
  ok(E.fhaMipYears(0.90) === 11 && E.fhaMipYears(0.965) === 'life', 'MIP duration');
});

T('PMI card lookups (MGIC)', () => {
  near(E.pmiPct(0.96, 760), 0.55, 1e-9, '97 LTV 760+');
  near(E.pmiPct(0.97, 620), 1.95, 1e-9, '97 LTV 620');
  near(E.pmiPct(0.92, 700), 0.60, 1e-9, '95 LTV 700');
  near(E.pmiPct(0.88, 680), 0.50, 1e-9, '90 LTV 680');
  near(E.pmiPct(0.82, 740), 0.19, 1e-9, '85 LTV 740');
  near(E.pmiPct(0.80, 740), 0, 1e-9, 'no PMI at 80%');
  near(E.pmiPct(0.95, 745), 0.44, 1e-9, '745 uses 740 band');
});

T('VA funding fee', () => {
  near(E.vaFeePct(0, 'first'), 0.0215, 1e-9, 'first, 0 down');
  near(E.vaFeePct(0.05, 'first'), 0.015, 1e-9, 'first, 5%');
  near(E.vaFeePct(0.10, 'first'), 0.0125, 1e-9, 'first, 10%');
  near(E.vaFeePct(0, 'subsequent'), 0.033, 1e-9, 'subsequent');
  near(E.vaFeePct(0, 'exempt'), 0, 1e-9, 'exempt');
});

const base = { dp: 60000, rate: 0.0675, term: 30, txRate: 0.012, insAnn: 1800, hoa: 0, score: 740, vaUse: 'first' };
T('payment() components (independent recompute)', () => {
  for (const pgm of ['conv', 'fha', 'va']) {
    const ctx = Object.assign({}, base, { pgm });
    const p = 400000, r = E.payment(p, ctx), loan = p - ctx.dp;
    let fin = loan, extra = 0;
    if (pgm === 'fha') { fin = loan * 1.0175; extra = loan * E.fhaMipPct(loan, loan / p, 30) / 100 / 12; }
    if (pgm === 'va') fin = loan * (1 + E.vaFeePct(ctx.dp / p, 'first'));
    if (pgm === 'conv') extra = loan * E.pmiPct(loan / p, 740) / 100 / 12;
    const exp = E.pmt(fin, 0.0675 / 12, 360) + p * 0.012 / 12 + 150 + extra;
    near(r.total, exp, 0.01, pgm + ' total payment');
  }
});

T('max price round-trip: DTI never exceeds the limit (the old FHA/VA bug)', () => {
  const cases = [];
  for (const pgm of ['conv', 'fha', 'va'])
    for (const dp of [15000, 40000, 100000, 250000])
      for (const inc of [60000, 120000, 220000])
        for (const debts of [0, 600, 1800])
          for (const score of [620, 700, 780])
            cases.push({ pgm, dp, inc, debts, score });
  let worst = 0, n = 0;
  for (const c of cases) {
    const ctx = Object.assign({}, base, { dp: c.dp, pgm: c.pgm, score: c.score });
    const d = E.DTI[c.pgm], moInc = c.inc / 12;
    const m = E.maxPrice(ctx, moInc, c.debts, d.front, d.back);
    if (m.price <= 0) continue;
    const pay = E.payment(m.price, ctx);
    const front = pay.total / moInc, back = (pay.total + c.debts) / moInc;
    n++;
    ok(back <= d.back + 1e-6, `back DTI ${back.toFixed(4)} > ${d.back} for ${JSON.stringify(c)}`);
    if (d.front != null) ok(front <= d.front + 1e-6, `front DTI ${front.toFixed(4)} > ${d.front} for ${JSON.stringify(c)}`);
    ok(m.price <= m.cap + 1e-6, 'respects minimum down payment');
    if (m.limitedBy !== 'downpayment') { // the budget is the binding constraint: price is the largest that fits
      const lim = Math.min(d.front == null ? Infinity : d.front * moInc, d.back * moInc - c.debts);
      ok(pay.total <= lim + 1e-6, 'payment within budget');
      ok(E.payment(m.price + 1, ctx).total > lim - 1e-9, 'one more dollar of price would bust the budget ' + JSON.stringify(c));
    }
    worst = Math.max(worst, back - d.back);
  }
  console.log(`  checked ${n} scenarios, worst back-DTI overshoot ${worst.toExponential(1)}`);
});

T('monotonic payment in price', () => {
  for (const pgm of ['conv', 'fha', 'va']) {
    const ctx = Object.assign({}, base, { pgm }); let prev = -1;
    for (let p = 10000; p <= 2.5e6; p += 7500) { const t = E.payment(p, ctx).total; ok(t >= prev - 1e-9, `${pgm} not monotonic at ${p}`); prev = t; }
  }
});

T('minimum down payment caps the price', () => {
  const ctx = Object.assign({}, base, { dp: 10000, pgm: 'fha', score: 700 });
  const m = E.maxPrice(ctx, 20000, 0, 0.31, 0.43);
  near(m.price, 10000 / 0.035, 1, 'FHA 3.5%'); ok(m.limitedBy === 'downpayment', 'flagged as down-payment limited');
  const lo = E.maxPrice(Object.assign({}, ctx, { score: 540 }), 20000, 0, 0.31, 0.43);
  near(lo.price, 100000, 1, 'FHA 500-579 needs 10%');
  const cv = E.maxPrice(Object.assign({}, ctx, { pgm: 'conv' }), 20000, 0, 0.28, 0.43);
  near(cv.price, 10000 / 0.03, 1, 'conv 3%');
  const va = E.maxPrice(Object.assign({}, ctx, { pgm: 'va', dp: 0 }), 15000, 0, null, 0.41);
  ok(va.price > 0 && va.cap === Infinity, 'VA zero-down allowed');
});

T('loan-limit flags (2026)', () => {
  const has = (f, c) => f.some(x => x.code === c);
  ok(has(E.limitFlags('conv', 900000, 740, 0, 0), 'highcost'), 'conv > 832,750');
  ok(has(E.limitFlags('conv', 1300000, 740, 0, 0), 'jumbo'), 'conv > 1,249,125');
  ok(!E.limitFlags('conv', 800000, 740, 0, 0).some(x => /limit|jumbo/.test(x.code)), 'conv under limit: no flag');
  ok(has(E.limitFlags('fha', 600000, 700, 0, 0), 'fhacounty'), 'fha > 541,287');
  ok(has(E.limitFlags('fha', 1300000, 700, 0, 0), 'fhaover'), 'fha > ceiling');
  ok(E.limitFlags('fha', 400000, 700, 0, 0).length === 0, 'fha ok');
  ok(has(E.limitFlags('fha', 300000, 540, 0, 0), 'fhalow') && has(E.limitFlags('fha', 300000, 480, 0, 0), 'fhascore'), 'fha score flags');
  ok(has(E.limitFlags('conv', 300000, 600, 0, 0), 'score'), 'conv <620');
});

T('cash to close', () => {
  const c = E.cashToClose({ price: 400000, dp: 80000, closingPct: 3, insAnn: 1800, txRate: 0.012, moving: 3000, emergencyMonths: 3, monthlyHousing: 2800, monthlyDebts: 700 });
  near(c.closing, 12000, 0.01, 'closing 3%'); near(c.prepaidIns, 1800, 0.01, '12 mo ins'); near(c.prepaidTax, 1200, 0.01, '3 mo tax');
  near(c.toClose, 80000 + 12000 + 1800 + 1200, 0.01, 'cash to close'); near(c.emergency, 10500, 0.01, '3 mo reserve');
  near(c.totalNeeded, c.toClose + 3000 + 10500, 0.01, 'total');
});

T('federal tax helpers (2026)', () => {
  near(E.stdDeduction('single'), 16100, 0, 'single'); near(E.stdDeduction('mfj'), 32200, 0, 'mfj'); near(E.stdDeduction('hoh'), 24150, 0, 'hoh');
  near(E.saltCap(0), 40400, 0, 'SALT cap'); near(E.saltCap(505000), 40400, 0, 'at threshold');
  near(E.saltCap(605000), 40400 - 30000, 0.01, '30% phase-down'); near(E.saltCap(2e6), 10000, 0, 'floor $10k');
  near(E.bracketFloor('mfj', 22), 100800, 0, 'MFJ 22% floor'); near(E.bracketFloor('single', 24), 105700, 0, 'single 24%');
  // standard deduction beats itemizing for a modest buyer
  let r = E.itemizingBenefit({ interest: 15000, loan: 300000, propTax: 3000, filing: 'mfj', bracketPct: 22 });
  near(r.benefit, 0, 0, 'itemizing worse than std deduction → $0');
  // big-interest buyer MFJ: 30k interest + 9k tax = 39k - 32.2k = 6.8k * 22%
  r = E.itemizingBenefit({ interest: 30000, loan: 500000, propTax: 9000, filing: 'mfj', bracketPct: 22 });
  near(r.benefit, 6800 * 0.22, 0.01, 'itemizing benefit');
  // $750k debt limit scales interest
  r = E.itemizingBenefit({ interest: 60000, loan: 1000000, propTax: 0, filing: 'single', bracketPct: 35 });
  near(r.itemized, 45000, 0.01, '750k limit');
  // 37% single bracket → implied MAGI > $505k → SALT phased down
  r = E.itemizingBenefit({ interest: 0, loan: 0, propTax: 40000, filing: 'single', bracketPct: 37 });
  near(r.saltUsed, 10000, 0.01, 'phase-down floor for top bracket');
});

T('refinance break-even (independent closed-form check)', () => {
  const bal = (L, r, n, k) => { const i = r / 12, pm = L * i / (1 - Math.pow(1 + i, -n)); return L * Math.pow(1 + i, k) - pm * (Math.pow(1 + i, k) - 1) / i; };
  const pm = (L, r, n) => L * (r / 12) / (1 - Math.pow(1 + r / 12, -n));
  [[300000, .07, 300, .06, 300, 4000, false], [300000, .07, 300, .06, 360, 5000, true], [250000, .065, 240, .05, 240, 6000, false], [180000, .0725, 200, .0575, 180, 3500, true]].forEach(c => {
    const [B, r0, n0, r1, n1, costs, roll] = c;
    const R = E.refiAnalysis({ balance: B, curRate: r0, curRemainingMonths: n0, newRate: r1, newTermMonths: n1, costs, rollIn: roll, horizonMonths: 60 });
    const L1 = B + (roll ? costs : 0), up = roll ? 0 : costs;
    near(R.pay0, pm(B, r0, n0), 0.01, 'current payment'); near(R.pay1, pm(L1, r1, n1), 0.01, 'new payment');
    near(R.upfront, up, 0, 'upfront cash'); near(R.loan1, L1, 0, 'new loan');
    // independent cost-of-keeping vs refinancing at several months
    [12, 36, 60, 120].forEach(k => {
      if (k > Math.max(n0, n1)) return;
      const keep = k >= n0 ? pm(B, r0, n0) * n0 : pm(B, r0, n0) * k + bal(B, r0, n0, k);
      const refi = up + (k >= n1 ? pm(L1, r1, n1) * n1 : pm(L1, r1, n1) * k + bal(L1, r1, n1, k));
      near(R.advantage[k], keep - refi, 0.5, `advantage at month ${k} for ${JSON.stringify(c)}`);
    });
    // break-even month: first month the advantage is positive, and the month before is not
    if (R.breakEvenMonth) { ok(R.advantage[R.breakEvenMonth] > 0, 'be positive'); ok(R.advantage[R.breakEvenMonth - 1] <= 0, 'be minimal'); }
    ok(R.termReset === (n1 > n0), 'term reset flag');
  });
  // plain rule of thumb: costs / (interest saved in month 1) — the exact method should land within a few months of it
  const R = E.refiAnalysis({ balance: 300000, curRate: .07, curRemainingMonths: 300, newRate: .06, newTermMonths: 300, costs: 4000, rollIn: false, horizonMonths: 60 });
  const ruleOfThumb = 4000 / (300000 * (0.07 - 0.06) / 12);
  ok(Math.abs(R.breakEvenMonth - ruleOfThumb) <= 3, `rule of thumb ${ruleOfThumb} vs ${R.breakEvenMonth}`);
  // worse rate → never breaks even
  const W = E.refiAnalysis({ balance: 300000, curRate: .05, curRemainingMonths: 300, newRate: .06, newTermMonths: 300, costs: 4000, rollIn: false });
  ok(W.breakEvenMonth === null, 'worse rate never breaks even');
});

T('home energy upgrades', () => {
  const base = { upgrades: [{ cost: 10000, incentive: 0, savings: 1000, life: 20, decline: 0 }], priceGrowth: 0, years: 10, financed: false };
  let R = E.energyUpgrades(base);
  near(R.net, 10000, 0.001, 'net'); near(R.simplePayback, 10, 1e-9, 'simple payback'); near(R.payback, 10, 1e-9, 'payback no growth');
  near(R.savingsHold, 10000, 0.001, 'savings over hold'); near(R.netAfterHold, 0, 0.001, 'break-even at exactly 10 yrs');
  // rebates reduce net cost but never below zero
  near(E.energyUpgrades({ ...base, upgrades: [{ cost: 10000, incentive: 2500, savings: 1000 }] }).net, 7500, 0.001, 'rebate');
  near(E.energyUpgrades({ ...base, upgrades: [{ cost: 1000, incentive: 5000, savings: 100 }] }).net, 0, 0, 'net floor at 0');
  // rising prices: closed-form geometric sum, faster payback
  const G = E.energyUpgrades({ ...base, priceGrowth: 0.03 });
  near(G.savingsHold, 1000 * (Math.pow(1.03, 10) - 1) / 0.03, 0.01, 'geometric savings'); ok(G.payback < 10 && G.payback > 8.5, 'payback shortens with price growth');
  // yearly decline (solar): output falls 0.5%/yr
  const D = E.energyUpgrades({ ...base, upgrades: [{ cost: 10000, savings: 1000, life: 20, decline: 0.005 }] });
  near(D.savingsHold, 1000 * (1 - Math.pow(0.995, 10)) / 0.005, 0.01, 'decline sum'); ok(D.payback > 10, 'decline lengthens payback');
  // savings stop when the life ends; fractional life counts a partial last year
  const S = E.energyUpgrades({ ...base, years: 30, upgrades: [{ cost: 10000, savings: 1000, life: 5.5 }] });
  near(S.ups[0].lifetimeSavings, 5500, 0.001, 'life 5.5'); ok(S.ups[0].payback === null && S.payback === null, 'never pays back inside its life');
  near(S.netAfterHold, 5500 - 10000, 0.001, 'net after hold when life ends early');
  // two upgrades add up
  const M = E.energyUpgrades({ ...base, upgrades: [{ cost: 10000, savings: 1000 }, { cost: 4000, savings: 800 }] });
  near(M.net, 14000, 0.001, 'two net'); near(M.y1, 1800, 0.001, 'two savings'); near(M.simplePayback, 14000 / 1800, 1e-9, 'combined simple payback'); ok(M.ups.length === 2, 'per-upgrade rows');
  // blank rows are ignored
  ok(E.energyUpgrades({ ...base, upgrades: [{ cost: 0, savings: 0 }, { cost: 5000, savings: 500 }] }).ups.length === 1, 'empty rows dropped');
  // financing: 0% loan → payment = net / months; independent amortisation check at 8%
  const F0 = E.energyUpgrades({ ...base, financed: true, rate: 0, term: 10 });
  near(F0.fin.payment, 10000 / 120, 0.001, '0% payment'); near(F0.fin.monthlyNet, 1000 / 12 - 10000 / 120, 0.001, 'monthly net'); near(F0.netAfterHold, 0, 0.01, '0% loan over 10y: same as cash');
  const F8 = E.energyUpgrades({ ...base, financed: true, rate: 0.08, term: 10 });
  near(F8.fin.payment, E.pmt(10000, 0.08 / 12, 120), 1e-9, '8% payment'); near(F8.fin.payment, 121.33, 0.01, '8% 10y payment on 10k = 121.33');
  near(F8.fin.totalInterest, 121.33 * 120 - 10000, 1, 'interest');
  // balance owed if you sell early: independent recursion
  let bal = 10000; for (let k = 0; k < 60; k++) bal = bal * (1 + 0.08 / 12) - F8.fin.payment;
  const F8h = E.energyUpgrades({ ...base, financed: true, rate: 0.08, term: 10, years: 5 }); near(F8h.fin.balanceAtHold, bal, 0.01, 'balance after 5 years');
  near(F8h.netAfterHold, 5000 - F8.fin.payment * 60 - bal, 0.01, 'financed net after 5y = savings − payments − payoff');
  // loan fully repaid before the hold ends → no balance
  near(E.energyUpgrades({ ...base, financed: true, rate: 0.08, term: 5, years: 10 }).fin.balanceAtHold, 0, 0, 'repaid');
  // assumptions sanity
  ok(A.energy && A.energy.priceGrowthPct >= 0 && A.energy.priceGrowthPct <= 3.5, 'default price growth is below the 2016–2025 EIA average (~3.5%)');
  near(Math.pow(17.2 / 12.55, 1 / 9) - 1, 0.0356, 0.001, 'EIA residential electricity 12.55¢ (2016) → 17.2¢ (2025) ≈ 3.6%/yr');
});

T('time to save for a home', () => {
  // no growth, no return: months = ceil((need - savings) / monthly)
  let o = { price: 400000, downPct: 5, closingPct: 3, savings: 10000, monthly: 1500, annualReturn: 0, priceGrowth: 0 };
  let R = E.saveDown(o); near(R.months, Math.ceil((400000 * 0.08 - 10000) / 1500), 0, 'simple months'); near(R.need, 32000, 0.001, 'need');
  // already enough
  near(E.saveDown({ ...o, savings: 40000 }).months, 0, 0, 'already there');
  // growth moves the target: slower than flat
  const G = E.saveDown({ ...o, priceGrowth: 0.04 }); ok(G.months > R.months, 'price growth takes longer');
  // return helps
  const Y = E.saveDown({ ...o, annualReturn: 0.04 }); ok(Y.months <= R.months, 'return never hurts');
  // required monthly really gets there in N months, and a little less does not
  [{ ...o, annualReturn: 0.04, priceGrowth: 0.03 }, { ...o, annualReturn: 0, priceGrowth: 0 }, { ...o, savings: 0, annualReturn: 0.05, priceGrowth: 0.02, downPct: 20 }].forEach(c => {
    [12, 24, 60].forEach(N => {
      const mo = E.requiredMonthly(c, N), hit = E.saveDown({ ...c, monthly: mo }), miss = E.saveDown({ ...c, monthly: mo * 0.97, maxMonths: N });
      ok(hit.months !== null && hit.months <= N, `required monthly ${mo} reaches within ${N} (got ${hit.months})`);
      ok(mo === 0 || miss.months === null || miss.months >= N, `3% less misses ${N}`);
    });
  });
  // never: nothing saved
  ok(E.saveDown({ ...o, monthly: 0, savings: 0, maxMonths: 120 }).months === null, 'no saving never gets there');
  // accounting: saved = savings*growth + contributions + growth
  near(Y.saved, o.savings + Y.contributions + Y.growth, 0.01, 'accounting');
});

T('house hack (FHA owner-occupied 2–4 units)', () => {
  const H = { price: 500000, units: 2, rentOther: 2200, ownerUnitRent: 2200, vacancyPct: 5, pgm: 'fha', downPct: 3.5, rate: 0.065, term: 30, txRate: 0.01, insAnn: 2400, hoa: 0, maintPct: 1, utilities: 150, score: 740, currentRent: 2600, closingPct: 3 };
  const R = E.houseHack(H);
  // independent payment
  const base = 500000 * 0.965, fin = base * 1.0175, i = 0.065 / 12, pi = fin * i / (1 - Math.pow(1 + i, -360));
  const mip = base * 0.0055 / 12, tot = pi + 500000 * 0.01 / 12 + 2400 / 12 + mip;   // LTV 96.5% → 0.55% annual (loan <= $726,200, term > 15 yrs)
  near(R.pay.total, tot, 0.01, 'FHA payment'); near(R.pay.mip, mip, 0.01, 'MIP');
  near(R.effRent, 2200 * 0.95, 0.001, 'rent after vacancy'); near(R.lenderRent, 2200 * 0.75, 0.001, 'rent lenders count');
  near(R.netCost, tot + 500000 * 0.01 / 12 + 150 - 2200 * 0.95, 0.01, 'net monthly cost');
  near(R.vsRent, 2600 - R.netCost, 0.001, 'vs current rent'); ok(R.selfSufficiency === null, '2-unit: no self-sufficiency test');
  near(R.cash.toClose, R.dp + 15000 + 2400 + 500000 * 0.01 / 12 * 3, 0.01, 'cash to close'); near(R.dp, 17500, 0.001, 'down payment');
  // 4 units: rent from three other units, self-sufficiency uses ALL units at 75%
  const Q = E.houseHack({ ...H, units: 4, price: 700000, rentOther: 1800, ownerUnitRent: 1800 });
  near(Q.grossRent, 5400, 0.001, 'three rented units'); ok(Q.selfSufficiency.applies, '4-unit test applies');
  near(Q.selfSufficiency.credit, 0.75 * (5400 + 1800), 0.001, '75% of all four units');
  ok(Q.selfSufficiency.passes === (Q.selfSufficiency.credit >= Q.pay.total), 'pass flag consistent');
  // failing test raises a flag
  const F = E.houseHack({ ...H, units: 3, rentOther: 900, ownerUnitRent: 900 }); ok(!F.selfSufficiency.passes && F.flags.some(f => f.code === 'selfsuff'), 'self-sufficiency fail flagged');
  // below FHA minimum down
  ok(E.houseHack({ ...H, downPct: 2 }).flags.some(f => f.code === 'mindown'), 'min down flagged');
  ok(E.houseHack({ ...H, score: 560, downPct: 5 }).flags.some(f => f.code === 'mindown'), '10% down needed under 580');
  // FHA multi-unit limit
  ok(E.houseHack({ ...H, price: 760000 }).flags.some(f => f.code === 'limit' && f.level === 'warn'), 'over 2-unit floor warns');
  ok(!E.houseHack({ ...H, price: 600000 }).flags.some(f => f.code === 'limit'), 'under floor: no limit flag');
  ok(E.houseHack({ ...H, price: 1800000 }).flags.some(f => f.code === 'limit' && f.level === 'bad'), 'over ceiling is a hard flag');
  // conventional uses PMI by credit score
  const C = E.houseHack({ ...H, pgm: 'conv', downPct: 10 }); ok(C.pay.pmi > 0 && C.pay.mip === 0, 'conventional PMI, no MIP');
  // more rent never raises cost
  ok(E.houseHack({ ...H, rentOther: 3000 }).netCost < R.netCost, 'more rent lowers net cost');
});

console.log(`\n${pass} passed, ${fail} failed`);
process.exit(fail ? 1 : 0);
