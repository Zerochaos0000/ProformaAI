// Computes the worked examples used in the guides, from the same engine the calculators use.
const A=require('../site-assumptions.js'); global.REPRO_ASSUMPTIONS=A; globalThis.REPRO_ASSUMPTIONS=A;
const E=require('../repro-engine.js');
const out={};
// 1. affordability
{ const inc=95000, moInc=inc/12, debts=500, dp=30000;
  const base={dp,rate:.0675,term:30,txRate:.011,insAnn:1800,hoa:0,score:740};
  const conv=Object.assign({pgm:'conv'},base), fha=Object.assign({pgm:'fha',score:740},base);
  const mc=E.maxPrice(conv,moInc,debts,E.DTI.conv.front,E.DTI.conv.back), mf=E.maxPrice(fha,moInc,debts,E.DTI.fha.front,E.DTI.fha.back);
  const th=moInc*A.planning.takeHomeShare, byTH=E.priceForBudget(th*.35,conv);
  const comfort=Math.min(byTH,E.maxPrice(conv,moInc,debts,.28,.36).price,mc.price);
  out.afford={inc,debts,dp,rate:6.75,moInc,conv:{price:mc.price,pay:E.payment(mc.price,conv),limitedBy:mc.limitedBy},fha:{price:mf.price,pay:E.payment(mf.price,fha),limitedBy:mf.limitedBy},
    comfort:{price:comfort,pay:E.payment(comfort,conv),takeHome:th},dti:E.DTI};
}
// 2. FHA vs conventional, same price, same rate
{ const price=350000, b={rate:.0675,term:30,txRate:.011,insAnn:1800,hoa:0,score:700};
  const f=Object.assign({pgm:'fha',dp:price*.035},b), c=Object.assign({pgm:'conv',dp:price*.05},b), c2=Object.assign({pgm:'conv',dp:price*.20},b);
  out.fhaconv={price,fha:{dp:f.dp,pay:E.payment(price,f),mipYears:E.fhaMipYears((price-f.dp)/price)},conv:{dp:c.dp,pay:E.payment(price,c)},conv20:{dp:c2.dp,pay:E.payment(price,c2)}};
}
// 3. refinance
{ const B=320000,costs=B*.025;
  const mk=(nt)=>E.refiAnalysis({balance:B,curRate:.0725,curRemainingMonths:324,curPayment:0,newRate:.0625,newTermMonths:nt,costs,rollIn:false,horizonMonths:72});
  const r30=mk(360), r20=mk(240);
  const pick=r=>({pay0:r.pay0,pay1:r.pay1,monthlySavings:r.monthlySavings,be:r.breakEvenMonth,adv:r.advantageAtHorizon,lifeInt:r.lifetimeInterestSavings,termReset:r.termReset,extra:r.extraMonths,upfront:r.upfront,interestKeep:r.interestKeep,interestRefi:r.interestRefi});
  out.refi={B,costs,r30:pick(r30),r20:pick(r20)};
}
// 4. house hack
{ const base={pgm:'fha',downPct:3.5,rate:.0675,term:30,txRate:.011,insAnn:2400,hoa:0,maintPct:1,vacancyPct:5,utilities:150,score:740,closingPct:3};
  const d=E.houseHack(Object.assign({price:450000,units:2,rentOther:2000,ownerUnitRent:2000,currentRent:2000},base));
  const t=E.houseHack(Object.assign({price:400000,units:3,rentOther:1800,ownerUnitRent:1800,currentRent:2000},base));
  out.hack={d,t}; }
// 5. conservative 28/36
{ const base={dp:30000,rate:.0675,term:30,txRate:.011,insAnn:1800,hoa:0,score:740,pgm:'conv'};
  out.afford.cons=E.maxPrice(base,95000/12,500,.28,.36).price; }
{ const sens=[];[.0575,.0675,.0775].forEach(r=>{const c={dp:30000,rate:r,term:30,txRate:.011,insAnn:1800,hoa:0,score:740,pgm:'conv'};sens.push({rate:r*100,price:E.maxPrice(c,95000/12,500,.28,.43).price});});out.afford.sens=sens; }
out.A={fha:A.fha,pmi:A.pmi,limits:A.limits,househack:A.househack,asOf:A.asOf,va:A.va,planning:A.planning,reviewed:A.reviewed};
console.log(JSON.stringify(out));
