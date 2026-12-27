# Finds input boxes that sit at different heights inside the same grid row (uneven boxes)
import sys
sys.path.insert(0, __import__('os').path.dirname(__file__))
from pw import *
JS="""()=>{
  const out=[];
  const grids=[...document.querySelectorAll('*')].filter(e=>{const d=getComputedStyle(e).display;return (d==='grid'||d==='inline-grid')&&e.offsetParent!==null});
  for(const g of grids){
    const kids=[...g.children].filter(k=>k.offsetParent!==null);
    const rows={};
    for(const k of kids){
      if(k.querySelectorAll('input:not([type=checkbox]):not([type=radio]):not([type=range]):not([type=hidden]),select,textarea').length!==1)continue;
      const inp=k.querySelector('input:not([type=checkbox]):not([type=radio]):not([type=range]):not([type=hidden]),select,textarea');
      if(!inp||inp.offsetParent===null)continue;
      const kr=k.getBoundingClientRect(),ir=inp.closest('.inp-prefix,.inp-suffix,.p,.s,.sw,.inp-wrap')||inp;
      const r=ir.getBoundingClientRect();
      const key=Math.round(kr.top/4);
      (rows[key]=rows[key]||[]).push({id:inp.id||inp.name||'?',top:Math.round(r.top),bot:Math.round(r.bottom)});
    }
    for(const k in rows){const a=rows[k];if(a.length<2)continue;
      const tops=a.map(x=>x.top),bots=a.map(x=>x.bot);
      if(Math.max(...tops)-Math.min(...tops)>1||Math.max(...bots)-Math.min(...bots)>1)out.push(a.map(x=>x.id+'@'+x.top+'-'+x.bot).join(' | '));}
  }
  return out;}"""
PAGES={'index-mixeduse':[('btn','NNN'),('btn','Multi'),('btn','Office')],'index-multifamily':[None],'index-land':[None],'index-affordability':[None],'index-rentvsbuy':[None],'index-househack':[None],'index-refinance':[None],'index-savedown':[None],'index-energy':[None],'index-mortgage-payoff':[None]}
tot=0
with sync_playwright() as p:
    b=p.chromium.launch()
    for name,modes in PAGES.items():
        for w in (1360,390):
            pg=b.new_page(viewport={'width':w,'height':900}); cdn(pg); pg.on('dialog',lambda d:d.dismiss())
            pg.goto(W+name+'.html',wait_until='domcontentloaded'); pg.wait_for_timeout(600)
            variants=[None]
            if name=='index-mixeduse': variants=['NNN','Multi','Office']
            for v in variants:
                if v:
                    pg.evaluate("(v)=>{const b=[...document.querySelectorAll('button,.seg-btn')].find(x=>x.innerText.trim().startsWith(v));if(b)b.click()}",v); pg.wait_for_timeout(200)
                res=pg.evaluate(JS)
                if res: tot+=len(res); print(f'{name} @{w} {v or ""}: {len(res)} uneven rows'); [print('   ',r) for r in res[:8]]
            pg.close()
    b.close()
print('UNEVEN ROWS TOTAL',tot); sys.exit(1 if tot else 0)
