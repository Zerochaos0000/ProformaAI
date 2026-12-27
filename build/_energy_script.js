<script src="site-assumptions.js"></script>
<script src="repro-engine.js"></script>
<script>

const E=window.REPRO_ENGINE, AS=window.REPRO_ASSUMPTIONS, EN=AS.energy;
const $=id=>document.getElementById(id);
const raw=id=>{const e=$(id);return e?String(e.value).trim():''};
const blank=id=>raw(id)==='';
const num=id=>{const v=parseFloat(raw(id).replace(/,/g,''));return isNaN(v)?0:v};
const fmt=n=>(n<0?'-':'')+'$'+Math.round(Math.abs(n)).toLocaleString('en-US');
const fy=x=>x===null?'never':x<1?'under 1 year':(Math.round(x*10)/10).toFixed(1).replace(/\.0$/,'')+' years';
const row=(l,v,c,b)=>`<div class="sr"${b?' style="font-weight:700;background:#f8fafc;"':''}><span>${l}</span><span style="font-weight:${b?800:600};color:${c||'#1e293b'}">${v}</span></div>`;
const flag=(lvl,t)=>`<div class="flag ${lvl}">${t}</div>`;
const PRESETS={solar:{name:'Rooftop solar',life:EN.lifeYears.solar,decline:EN.solarDeclinePct},heatpump:{name:'Heat pump',life:EN.lifeYears.heatpump,decline:0},
  insulation:{name:'Insulation & air sealing',life:EN.lifeYears.insulation,decline:0},windows:{name:'Windows',life:EN.lifeYears.windows,decline:0},other:{name:'Other upgrade',life:EN.lifeYears.other,decline:0}};
const DEMO={u1t:'insulation',u1c:'3500',u1i:'500',u1s:'450',u2t:'heatpump',u2c:'9000',u2i:'1000',u2s:'700',yrs:'10',pg:'2',fin:'cash'};

function presetChange(n){const p=PRESETS[$('u'+n+'t').value];$('u'+n+'l').placeholder=p?p.life:EN.lifeYears.other;$('u'+n+'d').placeholder=p?p.decline:0;}
function read(){
  const ups=[];
  for(let n=1;n<=4;n++){
    const p=PRESETS[$('u'+n+'t').value]||{name:'Upgrade',life:EN.lifeYears.other,decline:0};
    const cost=num('u'+n+'c'),inc=num('u'+n+'i'),sav=num('u'+n+'s');
    if(!(cost>0||sav>0))continue;
    ups.push({label:n+'. '+p.name,cost:cost,incentive:inc,savings:sav,life:blank('u'+n+'l')?p.life:Math.max(0,num('u'+n+'l')),decline:(blank('u'+n+'d')?p.decline:num('u'+n+'d'))/100});
  }
  const loan=$('fin').value==='loan';
  return {upgrades:ups,priceGrowth:(blank('pg')?EN.priceGrowthPct:num('pg'))/100,years:blank('yrs')?EN.yearsOwned:Math.max(1,num('yrs')),
    loan:loan,financed:loan&&!blank('lr'),rate:num('lr')/100,term:blank('lt')?EN.loanTermYears:Math.max(1,num('lt'))};
}
function isDemo(){return Object.keys(DEMO).every(k=>raw(k)===DEMO[k])&&['u1l','u1d','u2l','u2d','u3c','u3s','u4c','u4s','lr','lt'].every(k=>raw(k)==='');}
function ref(){
  const hc=num('refHC'),all=num('refAll');let h='';
  if(hc>0)h+=`<div>Air sealing + insulation: about <strong>${fmt(hc*EN.refSealInsulatePct/100)}</strong> a year on average (${fmt(hc*EN.refSealRange[0]/100)}–${fmt(hc*EN.refSealRange[1]/100)} depending on climate zone).</div>`;
  if(all>0)h+=`<div>Replacing poor windows: about <strong>${fmt(all*EN.refWindowsPct/100)}</strong> a year on average. Single-pane: ${fmt(all*EN.refWindowSingle[0]/100)}–${fmt(all*EN.refWindowSingle[1]/100)}. Double-pane clear glass: ${fmt(all*EN.refWindowDouble[0]/100)}–${fmt(all*EN.refWindowDouble[1]/100)}.</div>`;
  $('refOut').innerHTML=h;
}
function chart(R,hold,loan){
  const pts=[{t:0,v:loan?0:-R.net}].concat(R.yearly.map(y=>({t:y.t,v:loan?y.cumFin:y.cum})));
  const W=420,H=190,L=50,Rr=10,T=12,B=26,xs=t=>L+(W-L-Rr)*t/pts[pts.length-1].t;
  let mn=Math.min(0,...pts.map(p=>p.v)),mx=Math.max(0,...pts.map(p=>p.v));if(mx===mn)mx=mn+1;
  const ys=v=>T+(H-T-B)*(1-(v-mn)/(mx-mn));
  const path=pts.map((p,i)=>(i?'L':'M')+xs(p.t).toFixed(1)+' '+ys(p.v).toFixed(1)).join(' ');
  const last=pts[pts.length-1].t,step=last>20?5:last>10?2:1;let ticks='';
  for(let t=0;t<=last;t+=step)ticks+=`<text x="${xs(t).toFixed(1)}" y="${H-8}" font-size="10" fill="#64748b" text-anchor="middle">${t}</text>`;
  const fmtK=v=>(v<0?'-':'')+'$'+(Math.abs(v)>=1000?(Math.abs(v)/1000).toFixed(Math.abs(v)>=10000?0:1).replace(/\.0$/,'')+'k':Math.round(Math.abs(v)));
  const end=pts[pts.length-1].v;
  const desc=`Running total after year ${last}: ${fmt(end)}.`;
  return `<div class="sec-t">${loan?'Savings minus loan payments, year by year':'Running total: savings minus what you paid'}</div>
  <svg viewBox="0 0 ${W} ${H}" width="100%" role="img" aria-label="${desc}" style="max-width:520px;display:block;">
   <line x1="${L}" x2="${W-Rr}" y1="${ys(0).toFixed(1)}" y2="${ys(0).toFixed(1)}" stroke="#94a3b8" stroke-width="1"/>
   <text x="${L-6}" y="${ys(mx)+4}" font-size="10" fill="#64748b" text-anchor="end">${fmtK(mx)}</text>
   <text x="${L-6}" y="${ys(mn)+4}" font-size="10" fill="#64748b" text-anchor="end">${fmtK(mn)}</text>
   ${mn<0&&mx>0?`<text x="${L-6}" y="${ys(0)+4}" font-size="10" fill="#64748b" text-anchor="end">$0</text>`:''}
   ${hold<=last?`<line x1="${xs(hold).toFixed(1)}" x2="${xs(hold).toFixed(1)}" y1="${T}" y2="${H-B}" stroke="#cbd5e1" stroke-dasharray="4 3"/><text x="${xs(hold).toFixed(1)}" y="${T+9}" font-size="10" fill="#64748b" text-anchor="${hold>last*0.8?'end':'start'}" dx="${hold>last*0.8?-4:4}">you move out</text>`:''}
   <path d="${path}" fill="none" stroke="#0043ce" stroke-width="2.2"/>
   ${ticks}<text x="${(L+W-Rr)/2}" y="${H}" font-size="10" fill="#64748b" text-anchor="middle" dy="0"></text>
  </svg><p class="hint">Horizontal axis: years from today.${loan?'':' Starts below zero by your net cost.'}</p>`;
}
function upd(){
  $('loanRow').style.display=$('fin').value==='loan'?'':'none';
  [3,4].forEach(n=>{if(raw('u'+n+'c')||raw('u'+n+'s'))$('more').open=true;});
  [1,2,3,4].forEach(presetChange);
  const o=read(), out=$('out');
  if(!o.upgrades.length) return;
  const R=E.energyUpgrades(o);
  const ready=o.upgrades.some(u=>u.cost>0&&u.savings>0);
  if(!ready){out.innerHTML=`<p style="font-size:13px;color:#64748b;line-height:1.6;">Enter both the cost and the yearly savings for at least one upgrade to see the payback.</p>`;return;}
  const hold=R.hold;let h='';
  if(isDemo())h+=flag('warn','<strong>Example numbers.</strong> These are made up to show how the tool works. They are not quotes or typical prices. Replace them with yours.');
  if(R.payback===null) h+=`<p style="font-size:11px;font-weight:700;letter-spacing:.06em;text-transform:uppercase;color:#b91c1c;margin-top:10px;">Payback</p><div class="big-n" style="color:#b91c1c;">Not within its life</div><p style="font-size:13px;color:#475569;margin-top:4px;">At these numbers the savings don't add up to the net cost of ${fmt(R.net)} before the upgrade wears out.</p>`;
  else h+=`<p style="font-size:11px;font-weight:700;letter-spacing:.06em;text-transform:uppercase;color:#1d4ed8;margin-top:10px;">Pays for itself in</p><div class="big-n" style="color:#0043ce;">${fy(R.payback)}</div><p style="font-size:13px;color:#475569;margin-top:4px;">Net cost <strong>${fmt(R.net)}</strong> after ${fmt(R.incentive)} in rebates, and about <strong>${fmt(R.y1)}</strong> saved in year 1${o.priceGrowth>0?', growing as prices rise':''}.</p>`;
  const sign=R.netAfterHold>=0;
  let rows=row('Total cost',fmt(R.cost))+row('Rebates &amp; incentives',R.incentive?'-'+fmt(R.incentive):'$0','#15803d')+row('Your net cost',fmt(R.net),'#1e293b',true)+
    row('Savings in year 1',fmt(R.y1))+row('Payback at today\'s prices',fy(R.simplePayback))+row('Payback with your assumptions',fy(R.payback))+
    row('Savings over '+hold+' year'+(hold>1?'s':'')+' of ownership',fmt(R.savingsHold),'#15803d');
  if(R.financed){
    rows+=row('Loan payments over those years','-'+fmt(R.fin.payment*Math.min(Math.round(o.term*12),hold*12)))+row('Loan balance still owed when you move out',R.fin.balanceAtHold>0?'-'+fmt(R.fin.balanceAtHold):'$0')+
      row('Net after '+hold+' year'+(hold>1?'s':''),(sign?'+':'')+fmt(R.netAfterHold),sign?'#15803d':'#b91c1c',true);
  } else rows+=row('Net after '+hold+' year'+(hold>1?'s':'')+' (savings − net cost)',(sign?'+':'')+fmt(R.netAfterHold),sign?'#15803d':'#b91c1c',true);
  h+=`<div style="margin-top:12px;">${rows}</div>`;
  if(R.financed){
    const f=R.fin;
    h+=`<div class="sec-t">If you finance it</div>`+row('Monthly loan payment',fmt(f.payment))+row('Monthly savings, year 1',fmt(R.y1/12))+
      row('Cash flow each month in year 1',(f.monthlyNet>=0?'+':'')+fmt(f.monthlyNet),f.monthlyNet>=0?'#15803d':'#b91c1c',true)+row('Total interest over the loan',fmt(f.totalInterest));
    if(f.monthlyNet<0)h+=flag('warn','The payment is higher than the savings at first, so this costs you money each month until prices rise or the loan ends. That can still be fine, but plan for it.');
    else h+=flag('ok','The yearly savings cover the loan payment from the start. Check the loan for fees, and whether the rate is fixed.');
  } else if(o.loan){
    h+=flag('info','Enter your loan rate on the left to see the monthly payment and total interest. Until then, these results assume you pay cash.');
  }
  if(R.payback!==null&&R.payback>hold)h+=flag('warn',`This pays back in ${fy(R.payback)}, but you plan to own the home for ${hold}. You would only come out ahead if the next buyer pays more for the home because of the upgrade. That's not counted here.`);
  if(R.ups.some(u=>u.net>0&&u.life<hold&&u.savings>0))h+=flag('info','At least one upgrade wears out before you move. Its savings stop at the end of its life, and replacement cost is not counted.');
  if(R.ups.length>1){
    h+=`<div class="sec-t">Each upgrade on its own</div><table class="tbl"><thead><tr><th>Upgrade</th><th class="r">Net cost</th><th class="r">Year 1</th><th class="r">Payback</th><th class="r">Net over life</th></tr></thead><tbody>`+
      R.ups.map(u=>`<tr><td>${u.label}</td><td class="r">${fmt(u.net)}</td><td class="r">${fmt(u.savings)}</td><td class="r" style="font-weight:600;">${u.payback===null?'never':fy(u.payback)}</td><td class="r" style="font-weight:600;color:${u.lifetimeNet>=0?'#15803d':'#b91c1c'}">${u.lifetimeNet>=0?'+':''}${fmt(u.lifetimeNet)}</td></tr>`).join('')+`</tbody></table>
      <p class="hint">"Net over life" adds up the savings until the upgrade wears out and subtracts its net cost. It ignores loans.</p>`;
  }
  h+=chart(R,hold,R.financed);
  out.innerHTML=h;
}
function loadDemo(){resetFields();Object.keys(DEMO).forEach(k=>{$(k).value=DEMO[k];});upd();}
function resetFields(){['u1c','u1i','u1s','u1l','u1d','u2c','u2i','u2s','u2l','u2d','u3c','u3i','u3s','u3l','u3d','u4c','u4i','u4s','u4l','u4d','yrs','pg','lr','lt','refHC','refAll'].forEach(i=>$(i).value='');
  ['u1t','u2t','u3t','u4t'].forEach(i=>$(i).value='');$('fin').value='cash';$('refOut').innerHTML='';$('loanRow').style.display='none';}
function resetAll(){resetFields();[1,2,3,4].forEach(presetChange);$('out').innerHTML='<p style="font-size:13px;color:#64748b;line-height:1.6;">Enter at least one upgrade\'s cost and the yearly savings you expect to see how long it takes to pay back.</p>';}
</script>
