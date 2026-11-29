import sys,os,re,json,subprocess
sys.path.insert(0,os.path.dirname(__file__))
from pw import *
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'..'))
fails=[];checks=[0]
def ck(n,c,d=''):
    checks[0]+=1
    if not c: fails.append(n+' '+str(d)); print('FAIL',n,str(d)[:300])
G=['how-much-house-can-i-afford','fha-vs-conventional-loan','is-refinancing-worth-it','what-is-house-hacking','methodology']
CALC={'how-much-house-can-i-afford':'index-affordability','fha-vs-conventional-loan':'index-affordability','is-refinancing-worth-it':'index-refinance','what-is-house-hacking':'index-househack'}
EX=json.loads(subprocess.check_output(['node','build/examples.js'],cwd=ROOT)); A=EX['A']
f=lambda x:'{:,.0f}'.format(round(x))
# 1. the saved pages equal a fresh build (guides cannot be stale vs. the engine / assumptions)
sys.path.insert(0,os.path.join(ROOT,'build'))
import guides
fresh=guides.build()
for n in G: ck(n+' is up to date with engine+assumptions',open(os.path.join(ROOT,n+'.html')).read()==fresh[n+'.html'])
allhtml=[x for x in os.listdir(ROOT) if x.endswith('.html')]
slugs={x[:-5] for x in allhtml}
sm=open(os.path.join(ROOT,'sitemap.xml')).read()
with sync_playwright() as pw:
    b=pw.chromium.launch()
    for n in G:
        s=open(os.path.join(ROOT,n+'.html')).read()
        ck(n+' canonical',f'<link rel="canonical" href="https://reproforma.com/{n}">' in s)
        ck(n+' in sitemap',f'<loc>https://reproforma.com/{n}</loc>' in sm)
        m=re.search(r'name="description" content="([^"]+)"',s); ck(n+' meta description length',m and 80<=len(m.group(1))<=175,m and len(m.group(1)))
        ld=re.search(r'<script type="application/ld\+json">\s*(\{.*?\})\s*</script>',s,re.S); j=json.loads(ld.group(1)) if ld else {}
        ck(n+' Article JSON-LD',j.get('@type')=='Article' and j.get('author',{}).get('name')=='Dhruv Pratapagiri' and j.get('datePublished')=='2026-11-28',j)
        ck(n+' one h1',s.count('<h1')==1)
        ck(n+' linked from Learn menu + footer + mobile',s.count(f'href="{n}"')>=3,s.count(f'href="{n}"'))
        # links: every internal href resolves (page + glossary-style #anchor)
        for h in set(re.findall(r'href="([^"#?]+)(#[^"?]*)?',s)):
            page,anc=h
            if page.startswith('http') or page.startswith('mailto') or page in('/',''): continue
            ck(n+' link target exists '+page,page in slugs or os.path.exists(os.path.join(ROOT,page)),page)
            if anc and anc!='#in':
                t=open(os.path.join(ROOT,page+'.html')).read() if page in slugs else ''
                ck(n+' anchor '+page+anc,('id="%s"'%anc[1:]) in t,anc)
        pg=b.new_page(viewport={'width':1280,'height':900}); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e))); cdn(pg)
        pg.goto(W+n+'.html',wait_until='load'); pg.wait_for_timeout(400)
        txt=re.sub(r'\s+',' ',pg.evaluate('document.body.innerText'))
        ck(n+' no page errors',not errs,errs)
        ck(n+' assumptions stamp filled','Assumptions as of '+A['asOf'] in txt,txt[-300:])
        ck(n+' Learn button highlighted',pg.evaluate("document.getElementById('ddLb').classList.contains('on')"))
        ck(n+' current page marked in menu',pg.evaluate(f"!!document.querySelector('#ddLm a.cur[href=\"{n}\"]')"))
        ck(n+' no NaN/undefined/None',not re.search(r'NaN|undefined|None|\{\{|\}\}',txt),re.findall(r'.{20}(?:NaN|undefined|None).{20}',txt)[:2])
        if n in CALC:
            ck(n+' has CTA to its calculator',pg.evaluate(f"!!document.querySelector('a.btn-primary[data-cta=\"{CALC[n]}\"]')"))
            ck(n+' has a not-advice note','not quotes or advice' in txt)
        # no overflow on a phone
        pg.set_viewport_size({'width':390,'height':800}); pg.wait_for_timeout(200)
        ow=pg.evaluate('document.documentElement.scrollWidth-document.documentElement.clientWidth'); ck(n+' no horizontal overflow @390',ow<=0,ow)
        pg.close()
    # 2. figures printed in each guide equal the engine's
    def has(n,*vals):
        t=re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' ',open(os.path.join(ROOT,n+'.html')).read()))
        for v in vals: ck(n+' contains '+v,v in t)
    a=EX['afford']; has('how-much-house-can-i-afford','$'+f(a['conv']['price']),'$'+f(a['fha']['price']),'$'+f(a['comfort']['price']),'$'+f(a['conv']['pay']['total']))
    x=EX['fhaconv']; has('fha-vs-conventional-loan','$'+f(x['fha']['pay']['total']),'$'+f(x['conv']['pay']['total']),'$'+f(x['conv20']['pay']['total']),'$'+f(x['fha']['pay']['upfront']))
    r=EX['refi']; has('is-refinancing-worth-it','$'+f(r['r30']['monthlySavings']),'$'+f(r['r30']['lifeInt']),'$'+f(r['r20']['lifeInt']))
    h=EX['hack']; has('what-is-house-hacking','$'+f(h['d']['netCost']),'$'+f(h['t']['netCost']),'$'+f(h['t']['pay']['total']))
    L=A['limits']; has('methodology','$'+f(L['conforming']),'$'+f(L['fhaFloor']),'$'+f(L['fhaMultiFloor']['2']),'$'+f(L['fhaMultiFloor']['4']),'$'+f(A['fha']['premiumLoanThreshold']))
    # 3. independent check of the headline guide figures (own amortization, not the engine)
    def pmt(L,r,n): return L*r/(1-(1+r)**-n)
    B,r0,n0=320000,.0725/12,324; p0=pmt(B,r0,n0); p1=pmt(B,.0625/12,360)
    ck('refi guide: current payment independently',abs(p0-r['r30']['pay0'])<0.01,(p0,r['r30']['pay0']))
    ck('refi guide: new payment independently',abs(p1-r['r30']['pay1'])<0.01)
    ck('refi guide: simple break-even sanity (8000 / 283 ~ 28 mo, true break-even later because of the longer term)',27<=8000/(p0-p1)<=29 and r['r30']['be']>=28,(8000/(p0-p1),r['r30']['be']))
    # methodology TOC anchors all exist
    s=open(os.path.join(ROOT,'methodology.html')).read()
    for a_ in re.findall(r'<a href="#([a-z]+)"',s): ck('methodology toc #'+a_,f'id="{a_}"' in s,a_)
    # homepage links to all 4 guides + methodology
    ix=open(os.path.join(ROOT,'index.html')).read()
    for n in G: ck('homepage links '+n,f'href="{n}"' in ix)
    b.close()
print('guides tests:',checks[0],'checks,',len(fails),'failures')
sys.exit(1 if fails else 0)
