# Homepage hero: home-buyer row, tab toggle, and sample-card math vs an independent model
import sys
sys.path.insert(0, __import__('os').path.dirname(__file__))
from pw import *
bad=0
def chk(c,m):
    global bad
    if not c: bad+=1; print('FAIL',m)
PMI={'97':{780:.55,740:.69,620:1.95},'95':{780:.37,740:.44,620:1.30},'90':{780:.25,740:.29,620:.90},'85':{780:.18,740:.19,620:.41}}
def ref(price,dpp,rate,fico):
    dp=price*dpp/100; loan=price-dp; ltv=loan/price; i=rate/1200; n=360
    pi=loan*i/(1-(1+i)**-n); band='97' if ltv>.95 else '95' if ltv>.9 else '90' if ltv>.85 else '85'
    pm=0 if ltv<=.8 else loan*PMI[band][fico]/100/12
    tot=pi+price*.01/12+1800/12+pm; cash=dp+price*.03+1800+price*.01/12*3
    return tot,pi,pm,cash
with sync_playwright() as p:
    b=p.chromium.launch()
    for w in (1360,390):
        pg=b.new_page(viewport={'width':w,'height':900}); cdn(pg); errs=[]
        pg.on('pageerror',lambda e:errs.append(str(e)[:150])); pg.on('console',lambda m:errs.append(m.text[:120]) if m.type=='error' and 'Failed' not in m.text and 'ERR_' not in m.text else None)
        pg.goto(W+'index.html',wait_until='domcontentloaded'); pg.wait_for_timeout(600)
        chk(pg.is_visible('.hb-start'),f'start row visible @{w}')
        hrefs=pg.evaluate("()=>[...document.querySelectorAll('.hb-pills a')].map(a=>a.getAttribute('href'))")
        chk(hrefs==['index-affordability','index-rentvsbuy','index-mortgage-payoff'],f'pill links {hrefs}')
        chk(pg.is_visible('#mc-inv') and not pg.is_visible('#mc-home'),'investor panel is default')
        pg.click('#mct-home'); pg.wait_for_timeout(150)
        chk(pg.is_visible('#mc-home') and not pg.is_visible('#mc-inv'),'toggle to home')
        ov=pg.evaluate('document.documentElement.scrollWidth-document.documentElement.clientWidth'); chk(ov<=1,f'overflow {ov} @{w}')
        if w==1360:
            for price,dpp,rate,fico in [(400000,10,6.75,740),(400000,10,6.75,780),(650000,5,7.25,620),(300000,20,6.0,740),(250000,3,6.5,780),(800000,25,5.5,740)]:
                pg.evaluate("""([a,b,c,d])=>{const s=(i,v)=>{const e=document.getElementById(i);e.value=v;e.dispatchEvent(new Event('input'))};s('mh-price',a);s('mh-down',b);s('mh-rate',c);s('mh-fico',d)}""",[price,dpp,rate,fico])
                g=lambda i:int(pg.inner_text('#'+i).replace('$','').replace(',','').replace('/yr','') or 0) if pg.inner_text('#'+i)!='None' else 0
                tot,pi,pm,cash=ref(price,dpp,rate,fico); inc=tot*12/.28
                got=(g('mh-pay'),g('mh-pi'),g('mh-pmi'),g('mh-cash'),g('mh-inc'))
                ok=abs(got[0]-tot)<=1 and abs(got[1]-pi)<=1 and abs(got[2]-pm)<=1 and abs(got[3]-cash)<=1 and abs(got[4]-inc)<=2
                chk(ok,f'{price,dpp,rate,fico}: page {got} expected {round(tot),round(pi),round(pm),round(cash),round(inc)}')
            pg.click('#mct-inv'); chk(pg.is_visible('#mc-inv'),'back to investor')
        chk('Beats ChatGPT' not in pg.inner_text('.hero') and 'No Argus' not in pg.inner_text('.hero'),'old claims gone from hero')
        chk(not errs,f'errors @{w}: {errs}')
        pg.screenshot(path=f'/tmp/hero_{w}.png'); pg.close()

    # first screen: hero + stats bar must be fully visible on common laptop sizes (both card views)
    for w,h in [(1288,679),(1288,690),(1366,768),(1440,800),(1280,720),(1536,730),(1920,1080),(2560,1300)]:
        pg=b.new_page(viewport={'width':w,'height':h}); cdn(pg); pg.goto(W+'index.html',wait_until='domcontentloaded'); pg.wait_for_timeout(500)
        for tabid in ('mct-inv','mct-home'):
            pg.click('#'+tabid); pg.wait_for_timeout(100)
            sb=pg.evaluate("()=>Math.round(document.querySelector('.stats-row').getBoundingClientRect().bottom)")
            cb=pg.evaluate("()=>Math.round(document.querySelector('.mc').getBoundingClientRect().bottom)")
            wt=pg.evaluate("()=>Math.round(document.querySelector('#why .sec-lbl').getBoundingClientRect().top)")
            chk(wt>=h,f'Why REProforma peeks into first screen at {w}x{h}: label top {wt}')
            chk(sb<=h and cb<=h,f'first screen cut at {w}x{h} ({tabid}): stats bottom {sb}, card bottom {cb}')
        pg.close()

    # recommendation cards: equal height, author rows aligned, quotes at most 6 lines on laptop/desktop widths
    for w in (1288,1440,1920):
        pg=b.new_page(viewport={'width':w,'height':900}); cdn(pg); pg.goto(W+'index.html',wait_until='domcontentloaded'); pg.wait_for_timeout(400)
        r=pg.evaluate("""()=>[...document.querySelectorAll('.tc2')].map(c=>{const q=c.querySelector('.tc2-q'),a=c.querySelector('.tc2-a');const rg=document.createRange();rg.selectNodeContents(q);const lines=new Set([...rg.getClientRects()].map(x=>Math.round(x.top))).size;return {h:Math.round(c.getBoundingClientRect().height),at:Math.round(a.getBoundingClientRect().top),lines}})""")
        chk(len({x['h'] for x in r})==1,f'recommendation cards unequal height @{w}: {r}')
        chk(len({x['at'] for x in r})==1,f'recommendation author rows not aligned @{w}: {r}')
        chk(max(x['lines'] for x in r)<=6,f'recommendation quote over 6 lines @{w}: {r}')
        pg.close()
    b.close()
print('HERO TESTS',('FAILED %d'%bad) if bad else 'ALL PASSED'); sys.exit(1 if bad else 0)
