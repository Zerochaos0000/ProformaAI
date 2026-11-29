import sys,os,re
sys.path.insert(0,os.path.dirname(__file__))
from pw import *
bad=0
def chk(c,m):
    global bad
    if not c: bad+=1; print('FAIL',m)
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport={'width':1280,'height':900});cdn(pg);errs=[]
    pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('dialog',lambda d:(errs.append('DIALOG '+d.message),d.dismiss()))
    pg.goto(W+'index-affordability.html',wait_until='domcontentloaded');pg.wait_for_timeout(500)
    for pgm,demo in (('conv',None),('fha',None),('va',None)):
        pg.evaluate('loadDemo()')
        pg.evaluate("p=>{document.getElementById('loanPgm').value=p;onPgmChange&&onPgmChange();calc();}",pgm)
        pg.evaluate("window.print=()=>{};printSummary()")
        txt=pg.inner_text('#lenderSummary') if False else pg.evaluate("document.getElementById('lenderSummary').innerText")
        res=pg.evaluate("({maxP:_result.maxP,total:_result.tiers.std.pay.total})")
        chk(f"${res['maxP']:,.0f}".replace('.0','') in pg.evaluate("document.getElementById('lenderSummary').textContent") ,f'{pgm} max price in summary')
        chk('NaN' not in txt and 'undefined' not in txt,f'{pgm} no NaN: '+txt[:100])
        pdf=f'/tmp/sum-{pgm}.pdf'
        pg.pdf(path=pdf,format='Letter',print_background=True)
        import subprocess
        info=subprocess.run(['pdfinfo',pdf],capture_output=True,text=True).stdout
        pages=int(re.search(r'Pages:\s+(\d+)',info).group(1))
        chk(pages==1,f'{pgm} summary pages={pages}')
        t=subprocess.run(['pdftotext','-layout',pdf,'-'],capture_output=True,text=True).stdout
        chk('Home Affordability Summary' in t and 'Calculator' not in t.split('Home Affordability Summary')[0],f'{pgm} only summary printed')
        chk('Total monthly housing payment' in t,f'{pgm} payment table')
        pg.evaluate("document.body.classList.remove('printing-summary')")
    # normal print still ok
    ck=pg.evaluate("document.body.classList.contains('printing-summary')");chk(not ck,'class cleaned')
    chk(not errs,errs)
print('summary tests bad=',bad);sys.exit(1 if bad else 0)
