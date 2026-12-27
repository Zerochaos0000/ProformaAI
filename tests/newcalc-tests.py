import sys,os,math
sys.path.insert(0,os.path.dirname(__file__))
from pw import *
fails=[];checks=[0]
def ck(n,c,d=''):
    checks[0]+=1
    if not c: fails.append(n+' '+str(d)); print('FAIL',n,d)
def pmt(P,r,n): 
    i=r/12; return P/n if i==0 else P*i/(1-(1+i)**-n)
def text(p): return p.inner_text('#out')
with sync_playwright() as pw:
    b=pw.chromium.launch(); 
    for name in ['index-househack','index-refinance','index-savedown','index-energy']:
        pg=b.new_page(viewport={'width':1280,'height':900}); errs=[]
        pg.on('pageerror',lambda e:errs.append(str(e))); cdn(pg)
        pg.goto(W+name+'.html',wait_until='domcontentloaded'); pg.wait_for_timeout(300)
        ck(name+' no load errors',not errs,errs)
        pg.evaluate('loadDemo()'); pg.wait_for_timeout(200)
        t=text(pg); ck(name+' demo renders',len(t)>200 and 'NaN' not in t and 'Infinity' not in t and 'undefined' not in t,t[:200])
        ck(name+' asof stamp', ('Assumptions as of' in pg.inner_text('[data-asof-block]') if name!='index-energy' else True))
        pg.evaluate('resetAll()'); ck(name+' reset', 'NaN' not in text(pg))
        ck(name+' errs after',not errs,errs)
        if name=='index-refinance':
            pg.evaluate('loadDemo()'); t=text(pg)
            # independent: 320k @7.25 27y -> 6.25 30y, costs 2.5%=8000, stay 6y
            B=320000;n0=324;p0=pmt(B,.0725,n0);p1=pmt(B,.0625,360)
            ck('refi pay now',f'${round(p0):,}' in t,(p0,t[:400])); ck('refi pay new',f'${round(p1):,}' in t,p1)
            # break even brute force
            bal0=bal1=B;c0=c1=8000;be=None
            for m in range(1,361):
                i0=bal0*.0725/12;i1=bal1*.0625/12
                if m<=n0: bal0-=p0-i0;c0+=p0
                bal1-=p1-i1;c1+=p1
                if be is None and c1+bal1<c0+max(bal0,0)-0: pass
            # cost compare incl. closing: refi cost = 8000+sum p1 + bal1 ; keep = sum p0 + bal0
            bal0=bal1=B;s0=0;s1=8000;be=None
            for m in range(1,361):
                i0=bal0*.0725/12;i1=bal1*.0625/12
                if m<=n0: s0+=p0;bal0-=p0-i0
                s1+=p1;bal1-=p1-i1
                if be is None and s1+bal1<s0+max(bal0,0): be=m
            from_ui=pg.inner_text('#out').split('\n')
            ck('refi breakeven present',be is not None); 
            y,r=divmod(be,12); lab=(f'{y} year'+('s' if y!=1 else '') if y else '')+(' ' if y and r else '')+((f'{r} month'+('s' if r!=1 else '')) if r or not y else '')
            ck('refi breakeven matches brute force',lab in t,(lab,t[:300]))
        if name=='index-savedown':
            pg.evaluate('loadDemo()'); t=text(pg)
            # brute force: price 400k,5%+3%, saved 8000, 1000/mo, 4% , growth 3%
            m=0;bal=8000
            while m<600:
                need=400000*(1.03**(m/12))*.08
                if bal>=need: break
                m+=1; bal=bal*(1+.04/12)+1000
            y,r=divmod(m,12); lab=(f'{y} year'+('s' if y!=1 else '') if y else '')+(' ' if y and r else '')+((f'{r} month'+('s' if r!=1 else '')) if r or not y else '')
            ck('savedown time matches',lab in t,(lab,m,t[:250]))
            # unreachable
            pg.fill('#mo','1'); pg.wait_for_timeout(100); ck('savedown unreachable msg','Not reachable' in text(pg) or '50+' in text(pg),text(pg)[:200])
        if name=='index-househack':
            pg.evaluate('loadDemo()'); t=text(pg)
            P=520000;dp=.035;loan=P*.965;base=loan;fin=base*1.0175
            pi=pmt(fin,.0675,360);tax=P*.011/12;ins=200;mip=base*.0055/12
            tot=pi+tax+ins+mip
            net=tot+P*.01/12+150-2100*.95
            ck('hh total payment',f'${round(tot):,}' in t,(tot,t[:600]))
            ck('hh net cost',f'${round(net):,}' in t,(net,t[:300]))
            ck('hh vs rent more', 'MORE than' in t and '$407' in t, t[:200])
            pg.select_option('#un','3'); pg.wait_for_timeout(100); t3=text(pg); ck('hh 3-unit selfsuff shown','self-sufficiency' in t3.lower(),t3[:300])
            pg.select_option('#un','2'); pg.fill('#hp','900000'); pg.wait_for_timeout(100); ck('hh limit flag','limit' in text(pg).lower(),text(pg)[-400:])
        pg.close()
    b.close()
print('checks',checks[0],'fails',len(fails))
sys.exit(1 if fails else 0)
