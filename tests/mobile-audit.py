import sys, glob, os, json
sys.path.insert(0, os.path.dirname(__file__))
from pw import *
pages = sorted(os.path.basename(p) for p in glob.glob(os.path.join(os.path.dirname(__file__), '..', '*.html')) if 'backup' not in p)
JS = r"""
()=>{
 const vw=document.documentElement.clientWidth, out={over:[],small:[],tap:[],clip:[]};
 out.scrollW=document.documentElement.scrollWidth; out.vw=vw;
 const vis=e=>{const r=e.getBoundingClientRect(),s=getComputedStyle(e);return r.width>0&&r.height>0&&s.visibility!=='hidden'&&s.display!=='none'};
 // elements poking past the right edge (not inside a scroll container)
 const scrollAnc=e=>{let p=e.parentElement;while(p&&p!==document.body){const o=getComputedStyle(p).overflowX;if(o==='auto'||o==='scroll'||o==='hidden')return true;p=p.parentElement}return false};
 document.querySelectorAll('body *').forEach(e=>{
  if(!vis(e))return; const r=e.getBoundingClientRect();
  if(r.right>vw+1&&!scrollAnc(e)&&getComputedStyle(e).position!=='fixed'&&getComputedStyle(e).position!=='absolute')out.over.push((e.tagName+'.'+(e.className||'').toString().slice(0,30)+'#'+e.id).slice(0,60)+' r='+Math.round(r.right));
 });
 // tiny text (<11px) that is real text
 const seen=new Set();
 document.querySelectorAll('body *').forEach(e=>{
  if(!vis(e))return; const t=[...e.childNodes].filter(n=>n.nodeType===3&&n.textContent.trim().length>2).length; if(!t)return;
  const fs=parseFloat(getComputedStyle(e).fontSize); if(fs<10){const k=fs+e.className;if(!seen.has(k)){seen.add(k);out.small.push(fs+'px '+e.tagName+'.'+(e.className||'').toString().slice(0,30))}}
 });
 // tap targets: visible links/buttons/inputs smaller than 24px in height (WCAG min) 
 const ts=new Set();
 document.querySelectorAll('a,button,input:not([type=hidden]),select,textarea').forEach(e=>{
  if(!vis(e))return; const r=e.getBoundingClientRect(); 
  if(e.tagName==='A'&&getComputedStyle(e).display==='inline'&&e.closest('p,li,td,span,.related-box'))return; // inline text links
  if(r.height<24||r.width<24){const k=e.tagName+(e.className||'')+Math.round(r.height);if(!ts.has(k)){ts.add(k);out.tap.push(e.tagName+'.'+(e.className||'').toString().slice(0,25)+'#'+e.id+' '+Math.round(r.width)+'x'+Math.round(r.height))}}
 });
 return out;
}
"""
widths=[(360,740),(390,844),(430,932),(768,1024)]
bad=0
with sync_playwright() as pw:
    b=pw.chromium.launch()
    for w,h in widths:
        ctx=b.new_context(viewport={'width':w,'height':h},is_mobile=True,has_touch=True,device_scale_factor=1)
        for p in pages:
            pg=ctx.new_page(); cdn(pg)
            pg.route('**/cdn.tailwindcss.com/**',lambda r:r.abort())
            pg.goto(W+p,wait_until='load'); pg.wait_for_timeout(500)
            pg.evaluate("document.querySelectorAll('.fu,.reveal,[class*=fade]').forEach(e=>e.classList.add('in','vis','show','visible'))")
            r=pg.evaluate(JS); pg.close()
            flag = r['scrollW']>r['vw']+1 or r['over']
            if flag: bad+=1
            print(f"{w:4} {p:38} scrollW={r['scrollW']:4} {'OVERFLOW' if flag else 'ok'}", ('| '+'; '.join(r['over'][:4])) if r['over'] else '', ('| small: '+'; '.join(r['small'][:3])) if r['small'] else '', ('| tap: '+'; '.join(r['tap'][:3])) if r['tap'] else '')
        ctx.close()
print('PAGES WITH OVERFLOW:',bad)
