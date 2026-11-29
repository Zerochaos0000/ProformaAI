import sys,os
sys.path.insert(0,os.path.dirname(__file__))
from shell import page, ROOT

COMMON_JS = r'''
const E=window.REPRO_ENGINE, AS=window.REPRO_ASSUMPTIONS;
const $=id=>document.getElementById(id);
const raw=id=>{const e=$(id);return e?String(e.value).trim():''};
const blank=id=>raw(id)==='';
const num=id=>{const v=parseFloat(raw(id).replace(/,/g,''));return isNaN(v)?0:v};
const fmt=n=>(n<0?'-':'')+'$'+Math.round(Math.abs(n)).toLocaleString('en-US');
const pct=(n,d=1)=>n.toFixed(d).replace(/\.0+$/,'')+'%';
const yrsMo=m=>{const y=Math.floor(m/12),r=m%12;return (y?y+(y===1?' year':' years'):'')+(y&&r?' ':'')+(r||!y?r+(r===1?' month':' months'):'')};
const dateIn=m=>{const d=new Date();d.setMonth(d.getMonth()+m);return d.toLocaleDateString('en-US',{month:'long',year:'numeric'})};
const row=(l,v,c,b)=>`<div class="sr"${b?' style="font-weight:700;background:#f8fafc;"':''}><span>${l}</span><span style="font-weight:${b?800:600};color:${c||'#1e293b'}">${v}</span></div>`;
const flag=(lvl,t)=>`<div class="flag ${lvl}">${t}</div>`;
'''

# ------------------------------------------------------------------ HOUSE HACK
HH_BODY = r'''
<div class="wrap" style="padding:22px 16px 40px;">
  <div class="calc-grid">
    <div>
      <div class="card" style="margin-bottom:16px;">
        <div class="ch"><div class="ci" style="background:#dbeafe;">🏠</div><span class="ct">The Property &amp; Loan</span></div>
        <div class="g2">
          <div class="f"><label class="lb">Purchase Price</label><div class="p"><span>$</span><input class="inp" id="hp" type="number" placeholder="520,000" oninput="upd()"></div></div>
          <div class="f"><label class="lb">Number of Units</label><select class="inp" id="un" onchange="upd()"><option value="2">2 units (duplex)</option><option value="3">3 units</option><option value="4">4 units</option></select></div>
        </div>
        <div class="g2">
          <div class="f"><label class="lb">Loan Type</label><select class="inp" id="pg" onchange="pgmChange()"><option value="fha">FHA (3.5% down)</option><option value="conv">Conventional</option></select></div>
          <div class="f"><label class="lb">Down Payment (%)</label><div class="s"><input class="inp" id="dn" type="number" step="0.5" placeholder="3.5" oninput="upd()"><span>%</span></div></div>
        </div>
        <p class="hint" id="dnHint" style="margin:-4px 0 8px;">Blank = the program minimum. Conventional loans on 2–4 unit homes often require more down than single-family homes — ask your lender.</p>
        <div class="g2">
          <div class="f"><label class="lb">Credit Score</label><select class="inp" id="fi" onchange="upd()"><option value="780">760+</option><option value="750" selected>740–759</option><option value="720">720–739</option><option value="700">700–719</option><option value="680">680–699</option><option value="660">660–679</option><option value="640">640–659</option><option value="620">620–639</option><option value="600">580–619</option><option value="560">500–579</option></select></div>
          <div class="f"><label class="lb">Interest Rate</label><div class="s"><input class="inp" id="ir" type="number" step="0.01" placeholder="6.75" oninput="upd()"><span>%</span></div></div>
        </div>
        <div class="g2">
          <div class="f"><label class="lb">Loan Term</label><select class="inp" id="tm" onchange="upd()"><option value="30">30 years</option><option value="20">20 years</option><option value="15">15 years</option></select></div>
          <div class="f"><label class="lb">Property Tax (% / yr)</label><div class="s"><input class="inp" id="tx" type="number" step="0.01" placeholder="1.0" oninput="upd()"><span>%</span></div></div>
        </div>
        <div class="g2">
          <div class="f"><label class="lb">Insurance ($ / yr)</label><div class="p"><span>$</span><input class="inp" id="hi" type="number" placeholder="2,400" oninput="upd()"></div><p class="hint">Landlord-style policies on multi-unit homes often cost more.</p></div>
          <div class="f"><label class="lb">HOA ($ / mo)</label><div class="p"><span>$</span><input class="inp" id="ho" type="number" placeholder="0" oninput="upd()"></div></div>
        </div>
      </div>

      <div class="card">
        <div class="ch"><div class="ci" style="background:#dcfce7;">💵</div><span class="ct">Rent &amp; Running Costs</span></div>
        <div class="g2">
          <div class="f"><label class="lb">Rent per Rented Unit ($/mo)</label><div class="p"><span>$</span><input class="inp" id="ro" type="number" placeholder="2,100" oninput="upd()"></div><p class="hint">What each unit you'll rent out should bring in. Check local listings.</p></div>
          <div class="f"><label class="lb">Your Unit's Market Rent ($/mo)</label><div class="p"><span>$</span><input class="inp" id="ou" type="number" placeholder="same as above" oninput="upd()"></div><p class="hint">Only used for the FHA 3–4 unit test.</p></div>
        </div>
        <div class="g2">
          <div class="f"><label class="lb">Vacancy &amp; Bad Debt (%)</label><div class="s"><input class="inp" id="vc" type="number" step="0.5" placeholder="5" oninput="upd()"><span>%</span></div><p class="hint">Share of rent you won't collect. 5–8% is common.</p></div>
          <div class="f"><label class="lb">Repairs (% of price / yr)</label><div class="s"><input class="inp" id="mt" type="number" step="0.1" placeholder="1.0" oninput="upd()"><span>%</span></div><p class="hint">1% is a common rule of thumb; older buildings need more.</p></div>
        </div>
        <div class="g2">
          <div class="f"><label class="lb">Utilities You Pay ($/mo)</label><div class="p"><span>$</span><input class="inp" id="ut" type="number" placeholder="0" oninput="upd()"></div><p class="hint">Water, trash, shared electric — whatever you cover for the building.</p></div>
          <div class="f"><label class="lb">Rent You Pay Today ($/mo)</label><div class="p"><span>$</span><input class="inp" id="cr" type="number" placeholder="optional" oninput="upd()"></div><p class="hint">For a side-by-side comparison.</p></div>
        </div>
        <div class="f" style="max-width:260px;"><label class="lb">Closing Costs (% of price)</label><div class="s"><input class="inp" id="cc" type="number" step="0.1" placeholder="3.0" oninput="upd()"><span>%</span></div></div>
      </div>
    </div>

    <div class="card res-card" id="resCard">
      <div id="out"><p style="font-size:13px;color:#64748b;line-height:1.6;">Enter a price, rate and the rent for the other unit(s) to see what it would really cost to live there — plus cash needed at closing and how a lender would look at the rent.</p><p class="hint" style="margin-top:8px;">Tip: press <strong>📋 Demo</strong> to see an example.</p></div>
    </div>
  </div>

  <div class="card" style="margin-top:18px;">
    <p style="font-size:13px;font-weight:600;margin-bottom:8px;">How house hacking works</p>
    <p style="font-size:13px;color:#475569;line-height:1.7;">You buy a 2–4 unit building, live in one unit and rent the others. With an owner-occupied loan you can often put down far less than on an investment property (FHA: 3.5%). Lenders usually count about <strong>75% of the other units' rent</strong> as income, and for FHA <strong>3–4 unit</strong> homes the building must also pass a <strong>self-sufficiency test</strong>: 75% of the market rent from <em>all</em> units has to cover the full monthly payment. FHA generally requires that you live there as your main home (typically for at least a year). Being a landlord means vacancies, repairs and tenant responsibilities — this calculator shows the numbers, not whether it suits you.</p>
    <div data-asof-block style="font-size:11px;color:#94a3b8;line-height:1.6;margin:12px 0 4px;"></div>
    <div class="next-links no-print"><a href="index-affordability">What can I afford? →</a><a href="index-rentvsbuy">Rent vs. own →</a><a href="index-savedown">Save for the down payment →</a><a href="first-time-buyer-checklist">First-time buyer checklist →</a></div>
  </div>
</div>
'''

HH_JS = '<script src="site-assumptions.js"></script>\n<script src="repro-engine.js"></script>\n<script>\n' + COMMON_JS + r'''
let _hh=null;
function pgmChange(){const f=$('pg').value==='fha';$('dn').placeholder=f?'3.5':'5';
  $('dnHint').textContent=f?'Blank = FHA minimum (3.5% with a 580+ score, 10% for 500–579). Down payment assistance programs may help — see the first-time buyer checklist.':'Blank = 5%. Conventional loans on 2–4 unit homes often require more down than single-family homes (commonly 15–25%) — ask your lender.';upd();}
function read(){
  const f=$('pg').value, score=+$('fi').value;
  const minD=E.minDownPct(f,score)*100;
  const dn=blank('dn')?(f==='fha'?minD:5):num('dn');
  const ro=num('ro');
  return {price:num('hp'),units:+$('un').value,pgm:f,downPct:dn,score:score,rate:num('ir')/100,term:+$('tm').value,
    txRate:(blank('tx')?1.0:num('tx'))/100,insAnn:blank('hi')?2400:num('hi'),hoa:num('ho'),rentOther:ro,ownerUnitRent:blank('ou')?ro:num('ou'),
    vacancyPct:blank('vc')?AS.househack.vacancyPct:num('vc'),maintPct:blank('mt')?AS.househack.maintPct:num('mt'),utilities:num('ut'),
    currentRent:num('cr'),closingPct:blank('cc')?AS.planning.closingCostPct:num('cc')};
}
function upd(){
  const o=read(), out=$('out');
  if(!(o.price>0)||!(o.rate>0)||!(o.rentOther>=0)||blank('ro')){_hh=null;return;}
  const R=E.houseHack(o); _hh={o:o,R:R};
  const net=R.netCost, p=R.pay;
  let head;
  if(net<=0) head=`<p style="font-size:11px;font-weight:700;letter-spacing:.06em;text-transform:uppercase;color:#166534;">Estimated monthly result</p><div class="big-n" style="color:#15803d;">+${fmt(-net)}<span style="font-size:15px;font-weight:600;"> / mo</span></div><p style="font-size:13px;color:#166534;margin-top:4px;">Rent covers the whole payment and costs, with about ${fmt(-net)} a month left over — before big repairs and vacancies beyond what you entered.</p>`;
  else head=`<p style="font-size:11px;font-weight:700;letter-spacing:.06em;text-transform:uppercase;color:#1d4ed8;">Your estimated cost to live there</p><div class="big-n" style="color:#0043ce;">${fmt(net)}<span style="font-size:15px;font-weight:600;"> / mo</span></div>`;
  if(o.currentRent>0){const d=R.vsRent; head+=`<p style="font-size:13px;margin-top:6px;color:${d>=0?'#166534':'#991b1b'};font-weight:600;">${d>=0?'That is '+fmt(d)+' a month LESS than':'That is '+fmt(-d)+' a month MORE than'} the ${fmt(o.currentRent)} rent you pay now.</p>`;}
  let rows='';
  rows+=row('Mortgage principal &amp; interest',fmt(p.pi));
  rows+=row('Property tax',fmt(p.tax)); rows+=row('Homeowners insurance',fmt(p.ins));
  if(p.hoa>0) rows+=row('HOA',fmt(p.hoa));
  if(p.mip>0) rows+=row('FHA mortgage insurance (MIP)',fmt(p.mip)); if(p.pmi>0) rows+=row('Private mortgage insurance (PMI)',fmt(p.pmi));
  rows+=row('Total mortgage payment',fmt(p.total),'#1e293b',true);
  rows+=row('Repairs &amp; upkeep reserve',fmt(R.maint)); if(R.utilities>0) rows+=row('Utilities you pay',fmt(R.utilities));
  rows+=row(`Rent collected (${R.units-1} unit${R.units>2?'s':''}, after ${pct(o.vacancyPct)} vacancy)`,'−'+fmt(R.effRent),'#15803d');
  rows+=row(net<=0?'Left over each month':'Your net monthly cost',(net<=0?'+':'')+fmt(Math.abs(net)),net<=0?'#15803d':'#0043ce',true);
  let cash=`<div class="sec-t">Cash needed at closing (estimate)</div>`+row('Down payment ('+pct(o.downPct)+')',fmt(R.dp))+row('Closing costs ('+pct(o.closingPct)+')',fmt(R.cash.closing))+row('Prepaid insurance &amp; tax cushion',fmt(R.cash.prepaidIns+R.cash.prepaidTax))+row('Total to close',fmt(R.cash.toClose),'#1e293b',true);
  let lender=`<div class="sec-t">How a lender may see it</div>`+row('Rent lenders typically count (75%)',fmt(R.lenderRent))+row('Payment after that rent credit',fmt(Math.max(0,R.payAfterLenderRent)));
  if(R.selfSufficiency){const s=R.selfSufficiency; lender+=row('FHA self-sufficiency test (3–4 units)',s.passes?'✓ Passes':'✗ Fails',s.passes?'#15803d':'#b91c1c')+`<p class="hint" style="padding:0 12px;">75% of all units' market rent (${fmt(s.credit)}) vs. full payment (${fmt(s.payment)}): ${s.margin>=0?'cushion':'short by'} ${fmt(Math.abs(s.margin))}/mo.</p>`;}
  else if(o.pgm==='fha') lender+=`<p class="hint" style="padding:0 12px;">The self-sufficiency test only applies to FHA 3–4 unit homes, not duplexes.</p>`;
  let flags=R.flags.map(f=>flag(f.level,f.text)).join('');
  if(!R.flags.length) flags+=flag('info','Numbers are estimates. Property tax, insurance and rents vary a lot by location — verify each with local sources and a lender.');
  out.innerHTML=head+`<div style="margin-top:12px;">${rows}</div>`+cash+lender+flags;
}
function loadDemo(){
  const s=(i,v)=>{$(i).value=v};
  s('hp','520000');s('un','2');s('pg','fha');s('dn','');s('fi','750');s('ir','6.75');s('tm','30');s('tx','1.1');s('hi','2400');s('ho','0');
  s('ro','2100');s('ou','');s('vc','5');s('mt','1.0');s('ut','150');s('cr','2400');s('cc','3.0'); pgmChange();
}
function resetAll(){['hp','dn','ir','tx','hi','ho','ro','ou','vc','mt','ut','cr','cc'].forEach(i=>$(i).value='');$('un').value='2';$('pg').value='fha';$('fi').value='750';$('tm').value='30';pgmChange();
  $('out').innerHTML='<p style="font-size:13px;color:#64748b;line-height:1.6;">Enter a price, rate and the rent for the other unit(s) to see what it would really cost to live there.</p>';_hh=null;}
</script>
'''

# ------------------------------------------------------------------ REFINANCE
RF_BODY = r'''
<div class="wrap" style="padding:22px 16px 40px;">
  <div class="calc-grid">
    <div>
      <div class="card" style="margin-bottom:16px;">
        <div class="ch"><div class="ci" style="background:#fee2e2;">📄</div><span class="ct">Your Current Loan</span></div>
        <div class="g2">
          <div class="f"><label class="lb">Balance Left ($)</label><div class="p"><span>$</span><input class="inp" id="rb" type="number" placeholder="320,000" oninput="upd()"></div><p class="hint">From your latest mortgage statement.</p></div>
          <div class="f"><label class="lb">Current Interest Rate</label><div class="s"><input class="inp" id="cr" type="number" step="0.01" placeholder="7.25" oninput="upd()"><span>%</span></div></div>
        </div>
        <div class="g2">
          <div class="f"><label class="lb">Years Left on Loan</label><input class="inp" id="yl" type="number" step="0.5" placeholder="27" oninput="upd()"><p class="hint">e.g. 27.5 for 27 years 6 months.</p></div>
          <div class="f"><label class="lb">Current Payment ($/mo)</label><div class="p"><span>$</span><input class="inp" id="cp" type="number" placeholder="blank = calculate" oninput="upd()"></div><p class="hint">Principal &amp; interest only (no taxes or insurance).</p></div>
        </div>
      </div>
      <div class="card">
        <div class="ch"><div class="ci" style="background:#dcfce7;">🔁</div><span class="ct">The New Loan</span></div>
        <div class="g2">
          <div class="f"><label class="lb">New Interest Rate</label><div class="s"><input class="inp" id="nr" type="number" step="0.01" placeholder="6.25" oninput="upd()"><span>%</span></div></div>
          <div class="f"><label class="lb">New Loan Term</label><select class="inp" id="nt" onchange="upd()"><option value="30">30 years</option><option value="25">25 years</option><option value="20">20 years</option><option value="15">15 years</option><option value="10">10 years</option><option value="same">Same as years left</option></select></div>
        </div>
        <div class="g2">
          <div class="f"><label class="lb">Closing Costs ($)</label><div class="p"><span>$</span><input class="inp" id="cc" type="number" placeholder="blank = estimate 2.5%" oninput="upd()"></div><p class="hint">Lender, title and appraisal fees; usually 2–5% of the loan. Use your lender's Loan Estimate if you have one.</p></div>
          <div class="f"><label class="lb">Years You'll Stay</label><input class="inp" id="sy" type="number" step="0.5" placeholder="5" oninput="upd()"><p class="hint">Be honest — this decides whether it pays off.</p></div>
        </div>
        <label style="display:flex;gap:8px;align-items:flex-start;font-size:12px;color:#475569;cursor:pointer;margin-top:4px;"><input type="checkbox" id="ri" onchange="upd()" style="margin-top:2px;"> <span>Roll the closing costs into the new loan (no cash up front, but you borrow and pay interest on them).</span></label>
      </div>
    </div>
    <div class="card res-card"><div id="out"><p style="font-size:13px;color:#64748b;line-height:1.6;">Enter your current loan and the new offer to see your monthly savings, how many months until the refinance pays for itself, and what happens if you stay a few years.</p><p class="hint" style="margin-top:8px;">Tip: press <strong>📋 Demo</strong> to see an example.</p></div></div>
  </div>
  <div class="card" style="margin-top:18px;">
    <p style="font-size:13px;font-weight:600;margin-bottom:8px;">How the break-even is figured</p>
    <p style="font-size:13px;color:#475569;line-height:1.7;">We follow both loans month by month and add up what you would have <em>paid plus still owe</em> under each choice. The break-even is the first month the refinance comes out ahead after its closing costs. That is more accurate than "costs ÷ monthly payment drop", because a lower rate also means less interest every month — and because starting a new 30-year loan can push your payoff date out and raise your lifetime interest even when the payment falls.</p>
    <p style="font-size:12px;color:#64748b;line-height:1.7;margin-top:8px;">Not included: cash-out refinances, mortgage insurance changes, tax effects, and any prepayment penalty on your current loan. Ask your lender for a Loan Estimate and compare at least three offers.</p>
    <div data-asof-block style="font-size:11px;color:#94a3b8;line-height:1.6;margin:12px 0 4px;"></div>
    <div class="next-links no-print"><a href="index-mortgage-payoff">Pay off faster instead →</a><a href="index-affordability">What can I afford? →</a><a href="glossary">Glossary →</a></div>
  </div>
</div>
'''

RF_JS = '<script src="site-assumptions.js"></script>\n<script src="repro-engine.js"></script>\n<script>\n' + COMMON_JS + r'''
function read(){
  const yl=num('yl'), n0=Math.round(yl*12), same=$('nt').value==='same';
  const B=num('rb'), nt=same?n0:+$('nt').value*12;
  const costs=blank('cc')?B*0.025:num('cc');
  return {balance:B,curRate:num('cr')/100,curRemainingMonths:n0,curPayment:num('cp'),newRate:num('nr')/100,newTermMonths:nt,costs:costs,costsEstimated:blank('cc'),rollIn:$('ri').checked,horizonMonths:Math.round((blank('sy')?5:num('sy'))*12)};
}
function upd(){
  const o=read(), out=$('out');
  if(!(o.balance>0)||!(o.curRate>0)||!(o.curRemainingMonths>0)||!(o.newRate>0)||!(o.newTermMonths>0)) return;
  const R=E.refiAnalysis(o), H=R.horizon, adv=R.advantageAtHorizon, be=R.breakEvenMonth;
  const stayM=Math.round((blank('sy')?5:num('sy'))*12);
  let verdict, color;
  if(be===null){verdict='This refinance does not pay for itself';color='#b91c1c';}
  else if(stayM>=be){verdict='Looks worthwhile if you stay '+yrsMo(be)+' or more';color='#15803d';}
  else {verdict='Probably not worth it if you move before '+yrsMo(be);color='#b45309';}
  let h=`<p style="font-size:11px;font-weight:700;letter-spacing:.06em;text-transform:uppercase;color:#64748b;">Break-even</p>
  <div class="big-n" style="color:${color};">${be===null?'Never':yrsMo(be)}</div>
  <p style="font-size:13px;font-weight:600;color:${color};margin-top:4px;">${verdict}</p>${be!==null?`<p class="hint">You'd be ahead from about ${dateIn(be)}.</p>`:''}`;
  let rows=row('Payment now (principal &amp; interest)',fmt(R.pay0))+row('Payment after refinancing',fmt(R.pay1))+
    row('Monthly payment change',(R.monthlySavings>=0?'−':'+')+fmt(Math.abs(R.monthlySavings)),R.monthlySavings>=0?'#15803d':'#b91c1c',true)+
    row('Closing costs'+(o.costsEstimated?' (estimated 2.5%)':''),fmt(o.costs))+(o.rollIn?row('New loan amount (costs rolled in)',fmt(R.loan1)):row('Cash due at closing',fmt(R.upfront)));
  const stayTxt=yrsMo(H);
  let comp=`<div class="sec-t">If you stay ${stayTxt}</div>`+row(adv>=0?'You come out ahead by':'You come out behind by',fmt(Math.abs(adv)),adv>=0?'#15803d':'#b91c1c',true)+`<p class="hint" style="padding:0 12px;">Money paid plus balance still owed, refinance vs. keeping your current loan.</p>`;
  const life=`<div class="sec-t">Over the full life of the loans</div>`+row('Interest if you keep your loan',fmt(R.interestKeep))+row('Interest on the new loan',fmt(R.interestRefi))+row('Interest difference (before closing costs)',(R.lifetimeInterestSavings>=0?'−':'+')+fmt(Math.abs(R.lifetimeInterestSavings)),R.lifetimeInterestSavings>=0?'#15803d':'#b91c1c');
  let flags='';
  if(R.termReset) flags+=flag('warn',`The new loan runs ${yrsMo(R.extraMonths)} longer than your current one. That can lower the payment but add interest over time — consider a shorter term, or keep paying your old payment amount to stay on schedule.`);
  if(R.monthlySavings<=0) flags+=flag('bad','The new payment is not lower than today\'s. A refinance like this only makes sense if there is another goal (shorter term, switching from an adjustable rate, cash out).');
  if(o.newRate>=o.curRate) flags+=flag('warn','The new rate is not lower than your current rate.');
  flags+=flag('info','Estimates only. Ask lenders for a Loan Estimate — rate, points and fees all change the answer.');
  // table
  const pts=[1,2,3,5,7,10,15].filter(y=>y*12<R.advantage.length);
  let tb=`<div class="sec-t">Net result by years kept</div><table class="tbl"><thead><tr><th>Years you keep it</th><th class="r">Refinance vs. keeping</th></tr></thead><tbody>`+pts.map(y=>{const v=R.advantage[y*12];return `<tr><td>${y}</td><td class="r" style="font-weight:600;color:${v>=0?'#15803d':'#b91c1c'}">${v>=0?'+':'−'}${fmt(Math.abs(v))}</td></tr>`}).join('')+`</tbody></table>`;
  out.innerHTML=h+`<div style="margin-top:12px;">${rows}</div>`+comp+life+tb+flags;
}
function loadDemo(){const s=(i,v)=>{$(i).value=v};s('rb','320000');s('cr','7.25');s('yl','27');s('cp','');s('nr','6.25');s('nt','30');s('cc','');s('sy','6');$('ri').checked=false;upd();}
function resetAll(){['rb','cr','yl','cp','nr','cc','sy'].forEach(i=>$(i).value='');$('nt').value='30';$('ri').checked=false;$('out').innerHTML='<p style="font-size:13px;color:#64748b;line-height:1.6;">Enter your current loan and the new offer to see your monthly savings and break-even.</p>';}
</script>
'''

# ------------------------------------------------------------------ SAVE FOR DOWN PAYMENT
SD_BODY = r'''
<div class="wrap" style="padding:22px 16px 40px;">
  <div class="calc-grid">
    <div>
      <div class="card" style="margin-bottom:16px;">
        <div class="ch"><div class="ci" style="background:#dbeafe;">🎯</div><span class="ct">Your Goal</span></div>
        <div class="g2">
          <div class="f"><label class="lb">Home Price You Want ($)</label><div class="p"><span>$</span><input class="inp" id="pr" type="number" placeholder="400,000" oninput="upd()"></div></div>
          <div class="f"><label class="lb">Down Payment (%)</label><div class="s"><input class="inp" id="dp" type="number" step="0.5" placeholder="5" oninput="upd()"><span>%</span></div></div>
        </div>
        <div style="margin:-4px 0 12px;display:flex;gap:6px;flex-wrap:wrap;align-items:center;"><span class="hint" style="margin:0 4px 0 0;">Down payment quick picks:</span><button type="button" class="chip" onclick="setDp(3.5)">3.5% (FHA)</button><button type="button" class="chip" onclick="setDp(5)">5%</button><button type="button" class="chip" onclick="setDp(10)">10%</button><button type="button" class="chip" onclick="setDp(20)">20%</button></div>
        <div class="g2">
          <div class="f"><label class="lb">Closing Costs (% of price)</label><div class="s"><input class="inp" id="cc" type="number" step="0.1" placeholder="3.0" oninput="upd()"><span>%</span></div><p class="hint">Typically 2–5%. We add it to your goal.</p></div>
          <div class="f"><label class="lb">Cash Saved So Far ($)</label><div class="p"><span>$</span><input class="inp" id="sv" type="number" placeholder="0" oninput="upd()"></div></div>
        </div>
      </div>
      <div class="card">
        <div class="ch"><div class="ci" style="background:#dcfce7;">📈</div><span class="ct">Your Savings Plan</span></div>
        <div class="f"><label class="lb">You Can Save Each Month ($)</label><div class="p"><span>$</span><input class="inp" id="mo" type="number" placeholder="1,000" oninput="upd()"></div></div>
        <div class="g2">
          <div class="f"><label class="lb">Savings Interest (% / yr)</label><div class="s"><input class="inp" id="rt" type="number" step="0.1" placeholder="4.0" oninput="upd()"><span>%</span></div><p class="hint">A high-yield savings account or CDs. Rates change — check yours. Use 0 if unsure.</p></div>
          <div class="f"><label class="lb">Price Growth (% / yr)</label><div class="s"><input class="inp" id="pg" type="number" step="0.1" placeholder="3.0" oninput="upd()"><span>%</span></div><p class="hint">Prices keep moving while you save. Long-run U.S. averages are roughly 3–4%, but local markets vary and can fall.</p></div>
        </div>
      </div>
    </div>
    <div class="card res-card"><div id="out"><p style="font-size:13px;color:#64748b;line-height:1.6;">Enter a home price and what you can save each month to see when you could have enough for the down payment and closing costs.</p><p class="hint" style="margin-top:8px;">Tip: press <strong>📋 Demo</strong> to see an example.</p></div></div>
  </div>
  <div class="card" style="margin-top:18px;">
    <p style="font-size:13px;font-weight:600;margin-bottom:8px;">Good to know</p>
    <ul style="font-size:13px;color:#475569;line-height:1.8;padding-left:18px;">
      <li>Keep an <strong>emergency fund</strong> separate from this goal — you'll want cash left after closing for repairs and surprises.</li>
      <li>You may not need 20% down. FHA allows 3.5%, and many conventional loans allow 3–5% (with mortgage insurance). State and local <strong>down payment assistance</strong> programs can help — see the <a href="first-time-buyer-checklist" style="color:#0043ce;font-weight:600;">first-time buyer checklist</a>.</li>
      <li>This assumes you deposit the same amount at the end of every month and that interest compounds monthly. Interest is before taxes.</li>
    </ul>
    <div data-asof-block style="font-size:11px;color:#94a3b8;line-height:1.6;margin:12px 0 4px;"></div>
    <div class="next-links no-print"><a href="index-affordability">What can I afford? →</a><a href="index-rentvsbuy">Rent vs. own →</a><a href="first-time-buyer-checklist">First-time buyer checklist →</a></div>
  </div>
</div>
'''

SD_JS = '<script src="site-assumptions.js"></script>\n<script src="repro-engine.js"></script>\n<script>\n' + COMMON_JS + r'''
function setDp(v){$('dp').value=v;upd();}
function read(){return {price:num('pr'),downPct:blank('dp')?5:num('dp'),closingPct:blank('cc')?AS.planning.closingCostPct:num('cc'),savings:num('sv'),monthly:num('mo'),
  annualReturn:(blank('rt')?4:num('rt'))/100,priceGrowth:(blank('pg')?3:num('pg'))/100,maxMonths:600};}
function upd(){
  const o=read(), out=$('out'); if(!(o.price>0)) return;
  const R=E.saveDown(o), flat=E.saveDown(Object.assign({},o,{priceGrowth:0}));
  const goalNow=o.price*(o.downPct+o.closingPct)/100;
  let h;
  if(R.months===0) h=`<p style="font-size:11px;font-weight:700;letter-spacing:.06em;text-transform:uppercase;color:#166534;">You're already there</p><div class="big-n" style="color:#15803d;">Ready now</div><p style="font-size:13px;color:#166534;margin-top:4px;">Your savings cover the down payment and closing costs. Keep an emergency fund on top of this.</p>`;
  else if(R.reached) h=`<p style="font-size:11px;font-weight:700;letter-spacing:.06em;text-transform:uppercase;color:#1d4ed8;">Time to your goal</p><div class="big-n" style="color:#0043ce;">${yrsMo(R.months)}</div><p style="font-size:13px;color:#475569;margin-top:4px;">Around <strong>${dateIn(R.months)}</strong> at ${fmt(o.monthly)} a month.</p>`;
  else h=`<p style="font-size:11px;font-weight:700;letter-spacing:.06em;text-transform:uppercase;color:#b91c1c;">Not reachable at this pace</p><div class="big-n" style="color:#b91c1c;">50+ years</div><p style="font-size:13px;color:#475569;margin-top:4px;">${o.monthly>0?'At this pace home prices rise faster than you save. Try a larger monthly amount, a smaller down payment, or a lower price.':'Enter how much you can save each month.'}</p>`;
  let rows=row('Down payment ('+pct(o.downPct)+') + closing costs ('+pct(o.closingPct)+') today',fmt(goalNow));
  if(R.reached&&R.months>0){
    rows+=row('Home price by then (+'+pct(o.priceGrowth*100)+'/yr)',fmt(R.price))+row('Cash you\'ll need by then',fmt(R.need),'#1e293b',true)+
     `<div class="sec-t">Where the money comes from</div>`+row('What you have today',fmt(o.savings))+row('Your monthly deposits',fmt(R.contributions))+row('Interest earned',fmt(R.growth),'#15803d')+row('Total saved',fmt(R.saved),'#1e293b',true);
    if(flat.months!==null&&R.months>flat.months) rows+=`<p class="hint" style="padding:0 12px;">Rising prices add about ${yrsMo(R.months-flat.months)} to your wait (vs. prices staying flat).</p>`;
  }
  // monthly needed table
  const yrs=[1,2,3,5,7]; let tb=`<div class="sec-t">Want it sooner? Monthly amount needed</div><table class="tbl"><thead><tr><th>Ready in</th><th class="r">Save per month</th></tr></thead><tbody>`+
    yrs.map(y=>{const m=E.requiredMonthly(o,y*12);return `<tr><td>${y} year${y>1?'s':''}</td><td class="r" style="font-weight:600;">${m<=0?'Already enough':fmt(m)}</td></tr>`}).join('')+`</tbody></table>`;
  // down payment options
  let tb2=`<div class="sec-t">Compare down payment sizes</div><table class="tbl"><thead><tr><th>Down</th><th class="r">Cash needed today</th><th class="r">Time at your pace</th></tr></thead><tbody>`+
    [3.5,5,10,20].map(d=>{const r2=E.saveDown(Object.assign({},o,{downPct:d}));const need=o.price*(d+o.closingPct)/100;return `<tr><td>${d}%</td><td class="r">${fmt(need)}</td><td class="r" style="font-weight:600;">${r2.months===null?'50+ yrs':r2.months===0?'Ready':yrsMo(r2.months)}</td></tr>`}).join('')+`</tbody></table><p class="hint">A smaller down payment gets you in sooner but means a bigger loan and (usually) mortgage insurance. Compare in <a href="index-affordability" style="color:#0043ce;">Home Affordability</a>.</p>`;
  out.innerHTML=h+`<div style="margin-top:12px;">${rows}</div>`+tb+tb2;
}
function loadDemo(){const s=(i,v)=>{$(i).value=v};s('pr','400000');s('dp','5');s('cc','3');s('sv','8000');s('mo','1000');s('rt','4');s('pg','3');upd();}
function resetAll(){['pr','dp','cc','sv','mo','rt','pg'].forEach(i=>$(i).value='');$('out').innerHTML='<p style="font-size:13px;color:#64748b;line-height:1.6;">Enter a home price and what you can save each month to see when you could be ready.</p>';}
</script>
'''

OTHER_HOME=('Other Home-Buyer Tools',[('index-affordability','🏠 Home Affordability'),('index-rentvsbuy','⚖️ Rent vs. Own'),('index-mortgage-payoff','📅 Mortgage Payoff'),('first-time-buyer-checklist','✅ First-Time Buyer Checklist'),('glossary','📖 Glossary')])

def build():
    out={}
    out['index-househack.html']=page(slug='index-househack',title='House Hack Calculator — Live Free in a Duplex, Triplex or Fourplex | REProforma',
      desc='Free house hacking calculator. See what it really costs to live in a 2–4 unit home with FHA or conventional financing, how rent offsets your payment, cash to close, and the FHA self-sufficiency test.',
      h1='House Hack Calculator',icon='🏘️',tagline='Buy a 2–4 unit home, live in one unit and rent the rest. See your real monthly cost, cash to close, and how lenders treat the rent.',
      body=HH_BODY,script=HH_JS,other=OTHER_HOME)
    out['index-refinance.html']=page(slug='index-refinance',title='Refinance Break-Even Calculator — Is Refinancing Worth It? | REProforma',
      desc='Free refinance calculator. Find out how many months until a refinance pays for its closing costs, what you save if you stay, and whether a longer term costs you more interest.',
      h1='Refinance Break-Even Calculator',icon='🔁',tagline='Will a refinance really pay off? See your break-even month, savings by years kept, and the effect of restarting the loan term.',
      body=RF_BODY,script=RF_JS,other=OTHER_HOME)
    out['index-savedown.html']=page(slug='index-savedown',title='Down Payment Savings Calculator — How Long to Save for a Home | REProforma',
      desc='Free down payment savings calculator. See how long it takes to save for a down payment and closing costs, including interest on savings and rising home prices, and what monthly amount gets you there sooner.',
      h1='Save for a Down Payment',icon='🎯',tagline='How long until you can buy? Includes closing costs, interest on your savings, and home prices that keep rising while you save.',
      body=SD_BODY,script=SD_JS,other=OTHER_HOME)
    return out

if __name__=='__main__':
    for n,h in build().items():
        open(os.path.join(ROOT,n),'w').write(h); print('wrote',n,len(h))
