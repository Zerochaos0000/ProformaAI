"""Browser tests: python3 tests/page-tests.py   (needs playwright + local copies of chart.js / xlsx in /tmp/cdn)"""
import sys,os; sys.path.insert(0,os.path.dirname(__file__))
from pw import *
PAGES=['index','about','privacy','terms','green-impact','case-study-nnn-retail','land-development-checklist','how-to-underwrite-multifamily','how-to-analyze-commercial-retail','land-development-proforma-guide','index-multifamily','index-mixeduse','index-land','index-affordability','index-rentvsbuy','index-mortgage-payoff','index-househack','index-refinance','index-savedown','index-energy','first-time-buyer-checklist','glossary']
bad=0
def chk(c,m):
    global bad
    if not c: bad+=1; print('  FAIL',m)
with sync_playwright() as p:
    b=p.chromium.launch()
    for name in PAGES:
        for w in (1360,390):
            pg=b.new_page(viewport={'width':w,'height':900}); cdn(pg)
            errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)[:150]))
            pg.on('console',lambda m:errs.append('C:'+m.text[:120]) if m.type=='error' and 'Failed to load' not in m.text and 'ERR_' not in m.text else None)
            pg.goto(W+name+'.html',wait_until='domcontentloaded'); pg.wait_for_timeout(500)
            ov=pg.evaluate('document.documentElement.scrollWidth-document.documentElement.clientWidth')
            news=pg.evaluate("()=>document.querySelectorAll('input[type=email]').length")
            stale=pg.evaluate("()=>/Mar 2025|2025 Tax|2025 Lender|Stay updated/.test(document.body.innerText)")
            chk(not errs,f'{name}@{w} errors {errs}'); chk(ov<=1,f'{name}@{w} overflow {ov}'); chk(news==0 or name=='about','email input '+name); chk(not stale,f'{name} stale text')
            pg.close()
    # affordability scenarios through the UI
    pg=b.new_page(viewport={'width':1360,'height':900}); cdn(pg); errs=[]
    pg.on('pageerror',lambda e:errs.append(str(e)[:150])); pg.on('dialog',lambda d:(errs.append('DIALOG '+d.message),d.dismiss()))
    pg.goto(W+'index-affordability.html',wait_until='domcontentloaded'); pg.wait_for_timeout(600)
    sc=[('conv',20000,780,'first',150000,600),('conv',500000,750,'first',400000,0),('fha',15000,700,'first',90000,500),('fha',15000,540,'first',90000,500),('va',0,700,'first',90000,500),('va',40000,700,'subsequent',90000,500),('fha',60000,700,'first',260000,300)]
    for pgm,dp,fico,use,inc,debts in sc:
        pg.evaluate("""([pgm,dp,fico,use,inc,debts])=>{const s=(i,v)=>{const e=document.getElementById(i);if(e)e.value=v};
          s('ai',inc);s('ci2',0);s('oi',0);s('car',debts);s('sl',0);s('cc',0);s('cs',0);s('od',0);s('dp',dp);s('ir',6.75);s('lt',30);s('tr2',1.2);s('ins',1800);s('hoa',0);s('fico',fico);s('loanPgm',pgm);onPgmChange();s('vaFirstUse',use);calc()}""",[pgm,dp,fico,use,inc,debts])
        r=pg.evaluate("()=>({max:_result.maxP,cmf:_result.comfort,str:_result.stretch,f:_result.fDTI,b:_result.bDTI,lim:_result.flags.map(x=>x.code),cash:_result.cash&&_result.cash.totalNeeded})")
        lim={'conv':(28,43),'fha':(31,43),'va':(None,41)}[pgm]
        ok=(r['f'] is None or r['f']<=lim[0]+0.01) and r['b']<=lim[1]+0.01 and r['cmf']<=r['max']+1 and r['max']<=r['str']+1
        chk(ok,f'{pgm} dp{dp}: {r}'); print(pgm,dp,fico,'max',round(r['max']),'comfort',round(r['cmf']),'front',r['f'] and round(r['f'],1),'back',round(r['b'],1),r['lim'])
    # jumbo / FHA ceiling warning
    pg.evaluate("()=>{const s=(i,v)=>document.getElementById(i).value=v;s('ai',400000);s('dp',300000);s('car',0);s('loanPgm','conv');onPgmChange();calc()}")
    codes=pg.evaluate("()=>_result.flags.map(x=>x.code)"); print('jumbo case flags',codes); chk('jumbo' in codes or 'highcost' in codes,'jumbo warning')
    # cash tiers + excel
    pg.evaluate("()=>{document.getElementById('cashFor').value='stretch';renderCash()}"); print('cash stretch',pg.evaluate("()=>Math.round(_result.cash.totalNeeded)"))
    with pg.expect_download(timeout=8000) as d: pg.evaluate("exportXLS()")
    d.value.save_as('/tmp/aff.xlsx'); print('xlsx',d.value.suggested_filename)
    chk(not errs,f'affordability errors {errs}')
    b.close()
print('PAGE TESTS',('FAILED %d'%bad) if bad else 'ALL PASSED'); sys.exit(1 if bad else 0)
