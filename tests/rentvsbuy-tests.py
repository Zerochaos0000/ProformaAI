# Rent vs Own: PMI by credit score and selling-cost input
import sys, re
sys.path.insert(0, __import__('os').path.dirname(__file__))
from pw import *
bad=0
def chk(c,m):
    global bad
    if not c: bad+=1; print('FAIL',m)
# independent MGIC lookups (site-assumptions.js values)
R={'ltv95':{780:.37,750:.44,720:.52,700:.60,680:.74,660:1.05,640:1.15,620:1.30},'ltv90':{780:.25,750:.29,720:.35,700:.41,680:.50,660:.72,640:.80,620:.90}}
def pmi_months(loan,price,r,n):
    i=r/12; pm=loan*i/(1-(1+i)**-n); b=loan; mo=0
    for y in range(1,31):
        for m in range(12):
            if b/price>0.80: mo+=1
            if b>0: ip=b*i; b-=min(pm-ip,b)
    return mo,pm
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={'width':1360,'height':900}); cdn(pg); errs=[]
    pg.on('pageerror',lambda e:errs.append(str(e)[:150])); pg.on('dialog',lambda d:(errs.append('DIALOG '+d.message),d.dismiss()))
    pg.goto(W+'index-rentvsbuy.html',wait_until='domcontentloaded'); pg.wait_for_timeout(600)
    def run(hp,dp,fico,scp,hold=10):
        pg.evaluate("""([hp,dp,fico,scp,hold])=>{const s=(i,v)=>document.getElementById(i).value=v;
          s('rent',2400);s('ri',3);s('rins',25);s('inv',7);s('hp',hp);s('dpv',dp);s('mr',6.75);s('mt',30);s('ptax',1.0);s('hins',2000);s('hoav',0);s('mnt',1);s('cc',3);s('app',3.5);
          s('fico',fico);s('scp',scp);s('hold',hold);calc()}""",[hp,dp,fico,scp,hold])
        return pg.evaluate("()=>{const d=_data[+document.getElementById('hold').value-1];return {pmi:d.cumPMI,net:d.netOwn,own:d.cumOwn,txt:document.body.innerText}}")
    # PMI differs by credit score and matches independent model
    res={}
    for fico in (780,680,620):
        r=run(450000,22500,fico,5.5); res[fico]=r['pmi']
        loan=450000-22500; ltv=loan/450000; row=R['ltv95'] if ltv>.90 else R['ltv90']
        mo,pm=pmi_months(loan,450000,.0675,360); exp=loan*row[fico]/100/12*min(mo,120)  # hold = 10 years
        chk(abs(r['pmi']-exp)<2,f'PMI fico{fico}: page {r["pmi"]} vs expected {exp:.0f} ({mo} months)')
        print('fico',fico,'cum PMI',r['pmi'],'expected',round(exp),'months',mo)
    chk(res[780]<res[680]<res[620],'PMI should rise as score falls')
    # 20% down → no PMI
    r=run(450000,90000,620,5.5); chk(r['pmi']==0,'no PMI at 20% down')
    # selling cost % flows through to result text and net figure
    a=run(450000,90000,750,3); b_=run(450000,90000,750,8)
    chk('~3%' in a['txt'] and '~8%' in b_['txt'],'selling % label')
    pg.evaluate("()=>{const s=(i,v)=>document.getElementById(i).value=v;s('scp','');calc()}"); t=pg.evaluate("document.body.innerText"); chk('~5.5%' in t,'blank selling cost defaults to 5.5%')
    chk(not errs,f'errors {errs}')
    b.close()
print('RENT VS OWN TESTS',('FAILED %d'%bad) if bad else 'ALL PASSED'); sys.exit(1 if bad else 0)
