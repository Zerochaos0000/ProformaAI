import sys,os
sys.path.insert(0,os.path.dirname(__file__))
from pw import *
fails=[];checks=[0]
def ck(n,c,d=''):
    checks[0]+=1
    if not c: fails.append(n+' '+str(d)); print('FAIL',n,d)
STUB="window.__ev=[];window.gtag=function(){var a=[].slice.call(arguments);if(a[0]==='event')window.__ev.push([a[1],a[2]]);};"
def ev(p): return p.evaluate('window.__ev')
CASES={'index-househack':('house_hack',[('hp','520000'),('ir','6.75'),('ro','2100')]),
       'index-refinance':('refinance',[('rb','320000'),('cr','7.25'),('yl','27'),('nr','6.25')]),
       'index-savedown':('save_down_payment',[('pr','400000')]),
       'index-energy':('home_energy_upgrades',[('u1c','9000'),('u1s','700')])}
with sync_playwright() as pw:
    b=pw.chromium.launch()
    for name,(tool,fields) in CASES.items():
        pg=b.new_page(viewport={'width':1280,'height':900}); errs=[]
        pg.on('pageerror',lambda e:errs.append(str(e))); cdn(pg)
        pg.goto(W+name+'.html',wait_until='domcontentloaded'); pg.wait_for_timeout(300)
        pg.evaluate(STUB)
        # demo -> demo_loaded + calculate(method=demo), once each
        pg.click('[onclick="loadDemo()"]'); pg.wait_for_timeout(200)
        e=ev(pg); names=[x[0] for x in e]
        ck(name+' demo_loaded once',names.count('demo_loaded')==1,e)
        ck(name+' demo_loaded param',['demo_loaded',{'tool':tool}] in [list(x) for x in e],e)
        ck(name+' calculate demo',['calculate',{'tool':tool,'method':'demo'}] in [list(x) for x in e],e)
        # no extra manual calc fires from demo after the debounce window
        pg.wait_for_timeout(1900); ck(name+' demo no stray manual calc',not any(x[1].get('method')=='manual' for x in ev(pg)),ev(pg))
        # reset, then partial input must NOT fire (no valid result)
        pg.evaluate('resetAll()'); pg.evaluate('window.__ev=[]')
        pg.fill('#'+fields[0][0],fields[0][1]); pg.wait_for_timeout(1900)
        if len(fields)>1: ck(name+' invalid input no calc',ev(pg)==[],ev(pg))
        # typing a full valid set fires exactly one debounced manual calc
        pg.evaluate('window.__ev=[]')
        for i,v in fields: pg.fill('#'+i,v); pg.wait_for_timeout(120)
        pg.wait_for_timeout(1900); e=[list(x) for x in ev(pg)]
        ck(name+' manual calc once',e==[['calculate',{'tool':tool,'method':'manual'}]],e)
        ck(name+' no page errors',not errs,errs)
        # works with gtag missing
        pg.evaluate('window.gtag=undefined'); errs.clear()
        pg.click('[onclick="loadDemo()"]'); pg.wait_for_timeout(200); pg.fill('#'+fields[0][0],fields[0][1]); pg.wait_for_timeout(1800)
        ck(name+' safe without gtag',not errs,errs)
        pg.close()
    # affordability: lender summary event
    pg=b.new_page(viewport={'width':1280,'height':900}); errs=[]
    pg.on('pageerror',lambda e:errs.append(str(e))); cdn(pg)
    pg.goto(W+'index-affordability.html',wait_until='domcontentloaded'); pg.wait_for_timeout(300)
    pg.evaluate(STUB); pg.evaluate('window.print=function(){}'); pg.evaluate('loadDemo()'); pg.wait_for_timeout(300)
    pg.evaluate('window.__ev=[]'); pg.click('text=One-page summary'); pg.wait_for_timeout(500)
    e=[list(x) for x in ev(pg)]; ck('afford summary_printed',['summary_printed',{'tool':'affordability'}] in e,e)
    ck('afford no errors',not errs,errs)
    b.close()
print('ga-tests:',checks[0],'checks,',len(fails),'failures'); sys.exit(1 if fails else 0)
