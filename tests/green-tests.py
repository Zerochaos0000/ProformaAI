import sys,os
sys.path.insert(0,os.path.dirname(__file__))
from pw import *
fails=[];checks=[0]
def ck(n,c,d=''):
    checks[0]+=1
    if not c: fails.append(n+' '+str(d)); print('FAIL',n,d)
def pmt(P,r,n):
    i=r/12; return P/n if i==0 else P*i/(1-(1+i)**-n)
STUB="window.__ev=[];window.gtag=function(){var a=[].slice.call(arguments);if(a[0]==='event')window.__ev.push([a[1],a[2]]);};"
def base(pg,pgm='fha'):
    pg.evaluate("resetAll()")
    for i,v in [('ai','60000'),('car','400'),('dp','20000'),('ir','6.5'),('tr2','1.2'),('ins','1800')]: F(pg,'#'+i,v)
    S(pg,'#loanPgm',pgm); pg.evaluate("onPgmChange()"); S(pg,'#fico','710')
def box(pg): return pg.inner_text('#greenBox')
def _ti(pg): pg.evaluate("sw('ti')")
def F(pg,*a): _ti(pg); return pg.fill(*a)
def S(pg,*a): _ti(pg); return pg.select_option(*a)
def C(pg,*a): _ti(pg); return pg.check(*a)
def CALC(pg): _ti(pg); pg.click('text=Calculate Affordability'); pg.wait_for_timeout(300)
def _unused(pg): return pg.inner_text('#greenBox')
with sync_playwright() as pw:
    b=pw.chromium.launch(); pg=b.new_page(viewport={'width':1280,'height':900}); errs=[]
    pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('dialog',lambda d:d.dismiss()); cdn(pg)
    pg.goto(W+'index-affordability.html',wait_until='domcontentloaded'); pg.wait_for_timeout(300); pg.evaluate(STUB)
    # 1. nothing entered -> no green box, no green_calc, calculate fires
    base(pg); pg.evaluate('window.__ev=[]'); CALC(pg)
    ck('no energy inputs -> empty box',box(pg).strip()=='',box(pg))
    ev=[list(x) for x in pg.evaluate('window.__ev')]
    ck('calculate fires',['calculate',{'tool':'affordability','method':'manual'}] in ev,ev)
    ck('no green_calc when unused',not any(e[0]=='green_calc' for e in ev),ev)
    maxP0=pg.evaluate('_result.maxP'); bd0=pg.inner_text('#summaryCards')
    ck('default FHA back-end limit 43%','Limit: 43%' in bd0,bd0)
    # 2. savings math
    F(pg,'#gbill','300'); F(pg,'#gpct','12'); pg.evaluate('window.__ev=[]'); CALC(pg)
    t=box(pg); ck('savings $36/mo','$36 / mo' in t,t); ck('savings $432/yr','$432' in t,t); ck('savings 10yr $4,320','$4,320' in t,t)
    ev=[list(x) for x in pg.evaluate('window.__ev')]
    ck('green_calc params',['green_calc',{'tool':'affordability','method':'manual','eem_used':False,'utility_savings_mo':36,'green_boost':0}] in ev,ev)
    ck('maxP unchanged by savings only',pg.evaluate('_result.maxP')==maxP0)
    # 3. EEM financing math (FHA)
    F(pg,'#gcost','6000'); CALC(pg); t=box(pg)
    add=pmt(6000,.065,360); net=36-add
    ck('added payment',f'${round(add):,}' in t,(add,t)); ck('net savings sign/val',(('+' if net>=0 else '−')+f'${abs(round(net)):,}') in t,(net,t))
    ck('payback',f'{6000/(36*12):.1f} years' in t,t); ck('FHA cap text','5% of your maximum price' in t,t)
    ck('maxP unchanged by financing',pg.evaluate('_result.maxP')==maxP0)
    ev=[list(x) for x in pg.evaluate('window.__ev')]
    ck('eem_used true',any(e[0]=='green_calc' and e[1].get('eem_used') is True for e in ev),ev)
    # 4. FHA stretch
    C(pg,'#gstretch'); CALC(pg)
    maxP1=pg.evaluate('_result.maxP'); t=box(pg); sc=pg.inner_text('#summaryCards')
    ck('stretch lifts max price',maxP1>maxP0,(maxP0,maxP1)); ck('limit shows 45%','Limit: 45%' in sc,sc); ck('ratios 33% / 45%','33% / 45%' in t,t)
    boost=round(maxP1-maxP0); ck('boost shown',f'+${boost:,}' in t,(boost,t))
    # stretched price satisfies the stretched ratios and is the largest that does
    r=pg.evaluate('''(function(){const c=_result.ctx,inc=_result.moInc,d=_result.moDebts;const p=E.payment(_result.maxP,c).total,p2=E.payment(_result.maxP*1.01,c).total;
      return {ok:p<=Math.min(inc*.33,inc*.45-d)+1,over:p2>Math.min(inc*.33,inc*.45-d)}})()''')
    ck('stretched max within 33/45',r['ok'],r); ck('1% higher breaks 33/45',r['over'],r)
    ev=[list(x) for x in pg.evaluate('window.__ev')]
    ck('green_boost reported',any(e[0]=='green_calc' and e[1].get('green_boost')==boost for e in ev),(boost,ev[-2:]))
    # 5. stretch ignored on conventional + note
    S(pg,'#loanPgm','conv'); pg.evaluate('onPgmChange()'); CALC(pg)
    t=box(pg); ck('conv: stretch note','FHA loans only' in t,t); ck('conv: ratios unchanged','Limit: 43%' in pg.inner_text('#summaryCards'))
    ck('conv: EEM note','Conventional lenders have their own' in t,t)
    # 6. VA warnings
    S(pg,'#loanPgm','va'); pg.evaluate('onPgmChange()'); F(pg,'#gcost','9000'); CALC(pg)
    ck('VA over $6,000 warning','above $6,000' in box(pg),box(pg))
    F(pg,'#gcost','4000'); CALC(pg); ck('VA under $6,000 no warning','above $6,000' not in box(pg))
    # 7. FHA cap warning
    S(pg,'#loanPgm','fha'); pg.evaluate('onPgmChange()'); F(pg,'#gcost','90000'); CALC(pg)
    ck('FHA over-cap warning','above that' in box(pg),box(pg))
    # 8. demo + reset + tracking
    pg.evaluate('window.__ev=[]'); (_ti(pg),pg.click('[onclick="loadDemo()"]')); pg.wait_for_timeout(400)
    ev=[list(x) for x in pg.evaluate('window.__ev')]; names=[e[0] for e in ev]
    ck('demo events',names.count('demo_loaded')==1 and ['calculate',{'tool':'affordability','method':'demo'}] in ev,ev)
    ck('demo green_calc marked demo',any(e[0]=='green_calc' and e[1]['method']=='demo' for e in ev),ev)
    pg.evaluate('resetAll()'); ck('reset clears energy',pg.input_value('#gbill')=='' and not pg.is_checked('#gstretch') and box(pg).strip()=='')
    # 9. deal_saved
    pg.evaluate('loadDemo()'); pg.evaluate('window.__ev=[]'); pg.evaluate("saveDeal()"); F(pg,'#dealName','T'); pg.evaluate('confirmSave()'); pg.wait_for_timeout(200)
    ck('deal_saved',['deal_saved',{'tool':'affordability'}] in [list(x) for x in pg.evaluate('window.__ev')])
    # 10. safe without gtag; lender summary still works with stretch
    pg.evaluate('window.gtag=undefined'); pg.evaluate('loadDemo()'); C(pg,'#gstretch'); S(pg,'#loanPgm','fha'); pg.evaluate("window.print=function(){}"); pg.click('text=One-page summary'); pg.wait_for_timeout(300)
    ck('no page errors',not errs,errs)
    b.close()
print('green-tests:',checks[0],'checks,',len(fails),'failures'); sys.exit(1 if fails else 0)
