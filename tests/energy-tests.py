"""Home Energy Upgrades page: renders, numbers match an independent year-by-year calculation, labels, share round-trip, no NaN."""
import sys,os,re
sys.path.insert(0,os.path.dirname(__file__))
from pw import *
fails=[];checks=[0]
def ck(n,c,d=''):
    checks[0]+=1
    if not c: fails.append(n); print('FAIL',n,str(d)[:300])
def text(p): return p.inner_text('#out')
def money(n): return '$'+format(round(abs(n)),',')
def brute(ups,g,H):
    """independent: year by year, returns payback (years, linear within the year) and savings over H years"""
    net=sum(max(0,c-i) for c,i,s,l,d in ups); cum=0;pb=None;hold=0
    for t in range(1,61):
        s=0
        for c,i,sv,l,d in ups:
            f=min(1,max(0,l-(t-1)))
            s+=sv*(1+g)**(t-1)*(1-d)**(t-1)*f
        if pb is None and cum+s>=net: pb=(t-1)+(net-cum)/s
        cum+=s
        if t==H: hold=cum
    return pb,hold,net
with sync_playwright() as pw:
    b=pw.chromium.launch()
    pg=b.new_page(viewport={'width':1280,'height':900}); errs=[]
    pg.on('pageerror',lambda e:errs.append(str(e))); cdn(pg)
    pg.goto(W+'index-energy.html',wait_until='domcontentloaded'); pg.wait_for_timeout(300)
    ck('no load errors',not errs,errs)
    ck('review date shown','last reviewed' in pg.inner_text('body'))
    # empty state: nothing breaks
    pg.fill('#u1c','5000'); pg.wait_for_timeout(100); ck('cost only asks for savings','savings' in text(pg).lower() and 'NaN' not in text(pg),text(pg))
    pg.evaluate('resetAll()')
    # demo: labelled as example, numbers match brute force
    pg.evaluate('loadDemo()'); pg.wait_for_timeout(200); t=text(pg)
    ck('demo is labelled as made-up','Example numbers' in t and 'made up' in t,t[:200])
    ck('demo no NaN/undefined','NaN' not in t and 'undefined' not in t and 'Infinity' not in t,t[:300])
    pb,hold,net=brute([(3500,500,450,20,0),(9000,1000,700,15,0)],0.02,10)
    ck('demo net cost',money(net) in t,(net,t[:400])); ck('demo savings over 10y',money(hold) in t,(hold,t[:600]))
    y=f'{pb:.1f}'.rstrip('0').rstrip('.') ; ck('demo payback years',(y+' years') in t or (y+'.') in t,(pb,t[:300]))
    ck('demo net after hold sign',('+'+money(hold-net)) in t,(hold-net,t[:700]))
    ck('per-upgrade table when 2 upgrades','each upgrade on its own' in t.lower())
    ck('chart drawn','<svg' in pg.inner_html('#out'))
    # editing a value removes the example banner
    pg.fill('#u1c','4000'); pg.wait_for_timeout(100); ck('banner gone after edit','Example numbers' not in text(pg))
    # solar default decline (0.5%) applied from the preset; blank life uses preset
    pg.evaluate('resetAll()'); pg.select_option('#u1t','solar'); pg.fill('#u1c','20000'); pg.fill('#u1s','1800'); pg.fill('#pg','0'); pg.wait_for_timeout(150)
    ck('solar placeholder 0.5',pg.get_attribute('#u1d','placeholder')=='0.5',pg.get_attribute('#u1d','placeholder'))
    ck('solar placeholder life 20',pg.get_attribute('#u1l','placeholder')=='20')
    pb,hold,net=brute([(20000,0,1800,20,0.005)],0.0,10); t=text(pg)
    ck('solar 10y savings',money(hold) in t,(hold,t[:500]))
    # rising prices shorten payback vs flat
    flat=brute([(20000,0,1800,20,0.005)],0.0,10)[0]; up=brute([(20000,0,1800,20,0.005)],0.03,10)[0]; ck('growth shortens payback',up<flat)
    # never pays back inside life
    pg.evaluate('resetAll()'); pg.fill('#u1c','10000'); pg.fill('#u1s','500'); pg.fill('#u1l','5'); pg.fill('#pg','0'); pg.wait_for_timeout(150); t=text(pg)
    ck('not within its life',('Not within its life' in t),t[:300])
    # financing: payment matches closed form, rate required
    pg.evaluate('resetAll()'); pg.fill('#u1c','10000'); pg.fill('#u1s','1200'); pg.fill('#pg','0'); pg.select_option('#fin','loan'); pg.wait_for_timeout(150); t=text(pg)
    ck('loan without rate asks for it','Enter your loan rate' in t,t[:300]); ck('loan row visible',pg.is_visible('#lr'))
    pg.fill('#lr','8'); pg.fill('#lt','10'); pg.wait_for_timeout(150); t=text(pg)
    i=.08/12; p=10000*i/(1-(1+i)**-120)
    ck('loan payment shown',money(p) in t,(p,t[:600])); ck('monthly savings shown',money(1200/12) in t)
    ck('monthly cash flow',('+'+money(100-p) in t) or ('-'+money(p-100) in t),(100-p,t[:600]))
    # reference helper
    pg.fill('#refHC','2000'); pg.fill('#refAll','4000'); pg.wait_for_timeout(100); r=pg.inner_text('#refOut')
    ck('ref 15% of heating/cooling','$300' in r and '$140' in r and '$400' in r,r)
    ck('ref windows 12%','$480' in r,r)
    # labels: every field named
    unl=pg.evaluate("""()=>[...document.querySelectorAll('input,select')].filter(e=>!(e.labels&&e.labels.length)&&!e.getAttribute('aria-label')).map(e=>e.id)""")
    ck('all fields labelled',not unl,unl)
    ck('no federal credit claimed in page text','ended' in pg.inner_text('body') and 'December 31, 2025' in pg.inner_text('body'))
    ck('no page errors',not errs,errs)
    # share round trip
    pg.evaluate('loadDemo()'); pg.wait_for_timeout(200); before=re.sub(r'\s+',' ',pg.inner_text('#out'))
    url=pg.evaluate('REPRO_SHARE.build()'); ck('share link built','#in?' in url,url[:100])
    pg2=b.new_page(viewport={'width':1280,'height':900}); cdn(pg2); e2=[]; pg2.on('pageerror',lambda e:e2.append(str(e)))
    pg2.goto(url,wait_until='load'); pg2.wait_for_timeout(600); after=re.sub(r'\s+',' ',pg2.inner_text('#out'))
    ck('share round trip identical',before==after,(before[:200],after[:200])); ck('share no errors',not e2,e2)
    # a share link with the loan on re-opens the loan row
    pg.select_option('#fin','loan'); pg.fill('#lr','7'); pg.wait_for_timeout(200); url=pg.evaluate('REPRO_SHARE.build()')
    pg3=b.new_page(viewport={'width':1280,'height':900}); cdn(pg3); pg3.goto(url,wait_until='load'); pg3.wait_for_timeout(600)
    ck('loan share restores row',pg3.is_visible('#lr') and 'if you finance it' in pg3.inner_text('#out').lower(),pg3.inner_text('#out')[:200])
    # mobile: no sideways scroll
    for w in (360,390):
        pm=b.new_page(viewport={'width':w,'height':800}); cdn(pm); pm.goto(W+'index-energy.html',wait_until='domcontentloaded'); pm.evaluate('loadDemo()'); pm.wait_for_timeout(300)
        ck(f'no overflow at {w}',pm.evaluate('document.documentElement.scrollWidth<=window.innerWidth+1'),pm.evaluate('document.documentElement.scrollWidth'))
        pm.close()
    b.close()
print('checks',checks[0],'fails',len(fails))
sys.exit(1 if fails else 0)
