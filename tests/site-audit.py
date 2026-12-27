# Whole-site audit: links, assets, every tool's Demo + Excel export, NaN/undefined scan, tabs, mobile overflow
import sys, os, re, glob, html
sys.path.insert(0, os.path.dirname(__file__))
from pw import *
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'..'))
bad=0
def chk(c,m):
    global bad
    if not c: bad+=1; print('FAIL',m)
pages=sorted(glob.glob(ROOT+'/*.html'))
names={os.path.basename(p)[:-5] for p in pages}
# 1. internal links + local assets
for p in pages:
    s=open(p).read(); n=os.path.basename(p)
    for h in re.findall(r'(?:href|src)="([^"#?][^"]*)"',s):
        if re.match(r'(https?:|mailto:|tel:|data:|javascript:|//)',h): continue
        t=h.split('#')[0].split('?')[0]
        if t=='' : continue
        ok=os.path.exists(os.path.join(ROOT,t)) or os.path.exists(os.path.join(ROOT,t+'.html')) or t in names or t.rstrip('/')==''
        chk(ok,f'{n}: broken link/asset {h}')
    for a in re.findall(r'href="(about#[^"]+)"',s):
        chk('id="'+a.split('#')[1]+'"' in open(ROOT+'/about.html').read(),f'{n}: missing anchor {a}')
# sitemap lists real pages
sm=open(ROOT+'/sitemap.xml').read()
for u in re.findall(r'<loc>https?://[^/]+/([^<]*)</loc>',sm):
    u=u.strip('/'); 
    if u: chk(u in names or os.path.exists(os.path.join(ROOT,u)),f'sitemap entry without page: {u}')
TOOLS={'index-multifamily':'exportXLS','index-mixeduse':'exportExcel','index-land':'exportXLS','index-affordability':'exportXLS','index-rentvsbuy':'exportXLS','index-mortgage-payoff':'exportXLS','index-househack':None,'index-refinance':None,'index-savedown':None,'index-energy':None,'first-time-buyer-checklist':None,'glossary':None}
BADTXT=re.compile(r'\bNaN\b|undefined|Infinity|\[object')
with sync_playwright() as p:
    b=p.chromium.launch()
    for name,exp in TOOLS.items():
        for w in (1360,390):
            pg=b.new_page(viewport={'width':w,'height':900}); cdn(pg); errs=[]
            pg.on('pageerror',lambda e:errs.append(str(e)[:140])); pg.on('dialog',lambda d:(errs.append('DIALOG '+d.message[:60]),d.dismiss()))
            pg.on('console',lambda m:errs.append('C:'+m.text[:100]) if m.type=='error' and 'Failed to load' not in m.text and 'ERR_' not in m.text and 'tailwind' not in m.text.lower() else None)
            pg.goto(W+name+'.html',wait_until='domcontentloaded'); pg.wait_for_timeout(600)
            chk('deal saved' not in pg.evaluate("document.body.innerText").lower(),f'{name}@{w}: a "saved" toast is visible on page load')
            pg.evaluate('loadDemo()'); pg.wait_for_timeout(500)
            tabs=pg.evaluate("()=>[...document.querySelectorAll('.tab-btn,.tb,[data-t],[role=tab]')].filter(e=>e.offsetParent&&!/Investor|Home buyer/.test(e.innerText)).length")
            # visit every tab and scan visible text for bad values
            seen=0
            for i in range(tabs):
                pg.evaluate("(i)=>{const t=[...document.querySelectorAll('.tab-btn,.tb,[data-t],[role=tab]')].filter(e=>e.offsetParent)[i];t&&t.click()}",i); pg.wait_for_timeout(250)
                txt=pg.evaluate("document.body.innerText").replace('Returns NaN if no solution exists','');  m=BADTXT.search(txt)
                chk(not m,f'{name}@{w} tab{i}: bad value "{txt[max(0,m.start()-40):m.end()+20] if m else ""}"'); seen+=1
            if name=='index-mixeduse':
                for v in ('Multi','Office','NNN'):
                    pg.evaluate("(v)=>{const b=[...document.querySelectorAll('button,.seg-btn')].find(x=>x.innerText.trim().startsWith(v));if(b)b.click()}",v); pg.wait_for_timeout(150)
                    pg.evaluate('loadDemo()'); pg.wait_for_timeout(400)
                    for i in range(4):
                        pg.evaluate("(i)=>{const t=[...document.querySelectorAll('.tab-btn')].filter(e=>e.offsetParent)[i];t&&t.click()}",i); pg.wait_for_timeout(200)
                        txt=pg.evaluate("document.body.innerText"); m=BADTXT.search(txt); chk(not m,f'mixeduse {v} tab{i}@{w}: bad value')
            ov=pg.evaluate('document.documentElement.scrollWidth-document.documentElement.clientWidth'); chk(ov<=1,f'{name}@{w} overflow {ov}')
            if w==1360 and exp:
                try:
                    with pg.expect_download(timeout=9000) as d: pg.evaluate(exp+'()')
                    d.value.save_as('/tmp/_x.xlsx'); chk(os.path.getsize('/tmp/_x.xlsx')>3000,f'{name} excel too small')
                    print(f'{name}: tabs visited {seen}, excel {d.value.suggested_filename} ok')
                except Exception as e: chk(False,f'{name} excel export failed: {str(e)[:100]}')
            chk(not errs,f'{name}@{w} errors {errs}')
            pg.close()
    b.close()
print('SITE AUDIT',('FAILED %d'%bad) if bad else 'ALL PASSED'); sys.exit(1 if bad else 0)
