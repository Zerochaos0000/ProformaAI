import sys,os,re
sys.path.insert(0,os.path.dirname(__file__))
from pw import *
fails=[];n=[0]
def ck(m,c,d=''):
    n[0]+=1
    if not c: fails.append(m); print('FAIL',m,d)
with sync_playwright() as p:
    b=p.chromium.launch()
    ctx=b.new_context(viewport={'width':1280,'height':900})
    pg=ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));cdn(pg)
    pg.goto(W+'first-time-buyer-checklist.html',wait_until='domcontentloaded');pg.wait_for_timeout(300)
    total=pg.evaluate("document.querySelectorAll('.ck input').length")
    ck('checklist has items',total>=30,total)
    ck('starts 0',pg.inner_text('#pgl').startswith('0 of '))
    pg.click('label[for=c-pull-credit] .ckb');pg.click('label[for=c-budget] .ckb')
    ck('2 done','2 of' in pg.inner_text('#pgl'),pg.inner_text('#pgl'))
    ck('pct',pg.inner_text('#pgp')==f'{round(2/total*100)}%',pg.inner_text('#pgp'))
    ck('phase counter',pg.inner_text('#phc1')=='2/6',pg.inner_text('#phc1'))
    pg.reload(wait_until='domcontentloaded');pg.wait_for_timeout(200)
    ck('persists after reload','2 of' in pg.inner_text('#pgl'))
    pg.evaluate('resetAll()');ck('reset',pg.inner_text('#pgl').startswith('0 of'))
    # all links in the checklist
    links=pg.evaluate("[...document.querySelectorAll('.ckt a')].map(a=>a.getAttribute('href'))")
    for need in ['annualcreditreport.com','consumerfinance.gov/find-a-housing-counselor','ncsha.org','dpaone.freddiemac.com','consumerfinance.gov/owning-a-home']:
        ck('link '+need,any(need in l for l in links),links)
    for l in links:
        if not l.startswith('http'): ck('internal link exists '+l,os.path.exists(os.path.join(os.path.dirname(__file__),'..',l+'.html')),l)
    ck('closing disclosure 3 days','3 business days' in pg.content())
    ck('wire fraud','Wire fraud' in pg.content())
    ck('no errors checklist',not errs,errs)
    # print: nav hidden
    pg.emulate_media(media='print');ck('print hides nav',pg.evaluate("getComputedStyle(document.querySelector('.repro-nav')).display")=='none')
    pg.emulate_media(media='screen')
    # mobile
    m=b.new_page(viewport={'width':390,'height':800});cdn(m);m.goto(W+'first-time-buyer-checklist.html',wait_until='domcontentloaded')
    ck('checklist no hscroll mobile',not m.evaluate('document.documentElement.scrollWidth>innerWidth'))
    # glossary
    g=ctx.new_page();errs=[];g.on('pageerror',lambda e:errs.append(str(e)));cdn(g)
    g.goto(W+'glossary.html',wait_until='domcontentloaded');g.wait_for_timeout(300)
    cnt=g.evaluate("document.querySelectorAll('.gt').length");ck('glossary terms',cnt>=40,cnt)
    ids=g.evaluate("[...document.querySelectorAll('.gt')].map(e=>e.id)");ck('unique ids',len(ids)==len(set(ids)))
    ck('conforming filled','$832,750' in g.inner_text('#conforming-loan') ,g.inner_text('#conforming-loan'))
    g.fill('#q','escrow');vis=g.evaluate("[...document.querySelectorAll('.gt')].filter(e=>e.style.display!=='none').map(e=>e.id)")
    ck('search escrow','escrow' in vis and len(vis)<8,vis)
    g.fill('#q','zzzz');ck('no match msg',g.is_visible('#none'))
    g.fill('#q','');g.evaluate("setCat('Investing')");vis=g.evaluate("[...document.querySelectorAll('.gt')].filter(e=>e.style.display!=='none').map(e=>e.dataset.cat)")
    ck('category filter',set(vis)=={'Investing'},set(vis))
    # alphabetical
    names=g.evaluate("[...document.querySelectorAll('.gt dt')].map(e=>e.firstChild.textContent.trim().toLowerCase())");ck('alphabetical',names==sorted(names),[ (a,b_) for a,b_ in zip(names,sorted(names)) if a!=b_][:3])
    # internal links resolve
    gl=g.evaluate("[...document.querySelectorAll('.gtl')].map(a=>a.getAttribute('href'))")
    for l in set(gl): ck('glossary link '+l,os.path.exists(os.path.join(os.path.dirname(__file__),'..',l+'.html')))
    ck('no errors glossary',not errs,errs)
    b.close()
print('checks',n[0],'fails',len(fails));sys.exit(1 if fails else 0)
