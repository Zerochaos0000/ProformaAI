import sys,os,json,re
sys.path.insert(0,os.path.dirname(__file__))
from pw import *
fails=[];checks=[0]
def ck(n,c,d=''):
    checks[0]+=1
    if not c: fails.append(n+' '+str(d)); print('FAIL',n,str(d)[:300])
STUB="window.__evf=function(){return (window.dataLayer||[]).filter(function(a){return a[0]==='event'}).map(function(a){return [a[1],a[2]]});};"
PAGES={'index-affordability':'affordability','index-rentvsbuy':'rent_vs_buy','index-mortgage-payoff':'mortgage_payoff','index-househack':'house_hack','index-refinance':'refinance','index-savedown':'save_down_payment','index-energy':'home_energy_upgrades'}
def norm(t): return re.sub(r'\s+',' ',t).strip()
def newpage(b,url):
    pg=b.new_page(viewport={'width':1280,'height':900}); errs=[]
    pg.on('pageerror',lambda e:errs.append(str(e))); cdn(pg); pg.add_init_script(STUB)
    pg.goto(url,wait_until='load'); pg.wait_for_timeout(600); return pg,errs
with sync_playwright() as pw:
    b=pw.chromium.launch()
    for name,tool in PAGES.items():
        pg,errs=newpage(b,W+name+'.html')
        pg.click('[onclick="loadDemo()"]'); pg.wait_for_timeout(500)
        before=norm(pg.evaluate('document.body.innerText'))
        url=pg.evaluate('REPRO_SHARE.build()')
        ck(name+' url has hash payload',('#in?' in url) and len(url.split('#in?')[1])>20,url[:120])
        ck(name+' no deal-name fields in link','dealName' not in url and 'dealAddress' not in url)
        ck(name+' not sent as query string','?' not in url.split('#')[0])
        # copy button
        pg.evaluate('window.dataLayer.length=0'); pg.click('#shareBtn'); pg.wait_for_timeout(300)
        ck(name+' copy fires share_link_copied',['share_link_copied',{'tool':tool}] in [list(x) for x in pg.evaluate('window.__evf()')],pg.evaluate('window.__evf()'))
        ck(name+' copy shows privacy note','contains the numbers' in pg.evaluate("document.getElementById('shareNote').textContent") or 'Copy this link' in pg.evaluate("document.getElementById('shareNote').textContent"))
        ck(name+' no page errors (1)',not errs,errs); pg.close()
        # open the link in a fresh page: same results
        pg2,errs2=newpage(b,url); pg2.wait_for_timeout(500)
        after=norm(pg2.evaluate('document.body.innerText'))
        # share note / button label may differ; compare after stripping them
        strip=lambda t:t.replace('🔗 Copy link','')
        ck(name+' round trip: same results',strip(before)==strip(after),(len(before),len(after),[ (i,before[i-30:i+60],after[i-30:i+60]) for i in range(min(len(before),len(after))) if before[i]!=after[i]][:1]))
        ck(name+' hash removed after restore',pg2.evaluate('location.hash')=='')
        ev=[list(x) for x in pg2.evaluate('window.__evf()')]
        ck(name+' share_link_opened fired',['share_link_opened',{'tool':tool}] in ev,ev)
        ck(name+' opening a link is not a manual calculate',not any(x[0]=='calculate' and x[1].get('method')=='manual' for x in ev),ev)
        ck(name+' no page errors (2)',not errs2,errs2); pg2.close()
        # junk / hostile hash does nothing harmful
        pg3,errs3=newpage(b,W+name+'.html#in?zzz=1&ai=<script>alert(1)</script>&lt=999999&nope')
        ck(name+' junk hash no errors',not errs3,errs3); pg3.close()
    # deep links from the guides reproduce the guide numbers
    def deep(page,hashq,needles,label,wait=800):
        pg,errs=newpage(b,W+page+'.html'+hashq); pg.wait_for_timeout(wait)
        t=norm(pg.evaluate('document.body.innerText'))
        for n in needles: ck(label+' shows '+n,n in t,t[:200])
        ck(label+' no errors',not errs,errs); pg.close()
    P=json.load(open(os.path.join(os.path.dirname(__file__),'..','build','share_params.json')))
    EX=json.loads(__import__('subprocess').check_output(['node','build/examples.js'],cwd=os.path.join(os.path.dirname(__file__),'..')))
    f=lambda x:'{:,.0f}'.format(round(x))
    a=EX['afford']; deep('index-affordability',P['afford'],[f(a['conv']['price']),f(a['comfort']['price'])],'guide afford link')
    deep('index-affordability',P['fha'],[f(a['fha']['price'])],'guide fha link')
    r=EX['refi']['r30']; deep('index-refinance',P['refi'],[f(r['pay1']),f(r['monthlySavings']),'%d years %d months'%divmod(r['be'],12),f(r['adv'])],'guide refi link')
    h=EX['hack']; deep('index-househack',P['hack'],[f(h['d']['netCost']),f(h['d']['pay']['total'])],'guide duplex link')
    deep('index-househack',P['hack3'],[f(h['t']['netCost']),f(h['t']['pay']['total'])],'guide triplex link')
    b.close()
print('share tests:',checks[0],'checks,',len(fails),'failures')
sys.exit(1 if fails else 0)
