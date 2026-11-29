# Mortgage Payoff page: browser results vs an independent Python model
import sys, re, math
sys.path.insert(0, __import__('os').path.dirname(__file__))
from pw import *
bad=0
def chk(c,m):
    global bad
    if not c: bad+=1; print('FAIL',m)

def bal_after(la,r,n,k):
    i=r/12; pm=la*i/(1-(1+i)**-n); return la*(1+i)**k-pm*((1+i)**k-1)/i

def amort(bal,r,term,extra,ann,lump,lm,orig,origN):
    mr=r/12; basis=orig if orig>bal else bal; n=origN if orig>bal else term
    std=basis*mr/(1-(1+mr)**-n); ti=0; m=0; sched=[]
    while bal>0.01 and m<term+240:
        m+=1; ip=bal*mr; pp=min(std-ip,bal); ex=extra+(ann if m%12==0 else 0)+(lump if m==lm else 0); ex=min(ex,bal-pp)
        bal-=pp+ex; ti+=ip; sched.append((pp+ex+ip) if bal<=0 else std+ex)
    return m,ti,std,sched

def invest(orig,accel,std,extra,ann,lump,lm,invr):
    mi=invr/12; A=B=0
    for m in range(1,orig[0]+1):
        A*=1+mi; B*=1+mi; ex=extra+(ann if m%12==0 else 0)+(lump if m==lm else 0); B+=ex
        if m==accel[0]: A+=max(0,std+ex-accel[3][-1])
        elif m>accel[0]: A+=std+extra+(ann if m%12==0 else 0)
    return A,B

with sync_playwright() as p:
    b=p.chromium.launch()
    pg=b.new_page(viewport={'width':1360,'height':900}); cdn(pg); errs=[]
    pg.on('pageerror',lambda e:errs.append(str(e)[:150])); pg.on('dialog',lambda d:(errs.append('DIALOG '+d.message),d.dismiss()))
    pg.goto(W+'index-mortgage-payoff.html',wait_until='domcontentloaded'); pg.wait_for_timeout(600)
    cases=[(380000,'',6.75,30,24,300,2000,0,1,7),(300000,'',6.0,30,0,200,0,0,1,7),(450000,380000,5.5,30,36,0,0,25000,13,5),(250000,'',7.2,15,60,500,0,0,1,9),(400000,'',6.5,30,0,100,0,0,1,4)]
    for la,bal,ir,lt,mp,em,ea,ls,lm,ivr in cases:
        pg.evaluate("""([la,bal,ir,lt,mp,em,ea,ls,lm,ivr])=>{const s=(i,v)=>document.getElementById(i).value=v;
          s('la',la);s('bal',bal);s('ir',ir);s('lt',lt);s('mp',mp);s('em',em);s('ea',ea);s('ls',ls);s('lm',lm);s('invR',ivr);calc()}""",[la,bal,ir,lt,mp,em,ea,ls,lm,ivr])
        r=pg.evaluate("()=>({om:_orig.months,oi:_orig.totInt,am:_accel.months,ai:_accel.totInt,std:_orig.std,txt:document.getElementById('investComp').innerText})")
        r_=ir/100; start=bal if bal!='' else bal_after(la,r_,lt*12,mp)
        o=amort(start,r_,lt*12-mp,0,0,0,1,la,lt*12); a=amort(start,r_,lt*12-mp,em,ea,ls,lm,la,lt*12)
        chk(r['om']==o[0] and abs(r['oi']-o[1])<1,f'orig {la,bal} {r["om"]} vs {o[0]}')
        chk(r['am']==a[0] and abs(r['ai']-a[1])<1,f'accel {la,bal} {r["am"]} vs {a[0]}')
        A,B=invest(o,a,o[2],em,ea,ls,lm,ivr/100)
        nums=[int(x.replace(',','')) for x in re.findall(r'\$([\d,]+)',r['txt'])]
        chk(round(A) in nums and round(B) in nums,f'invest {la,bal}: expected {round(A)},{round(B)} in {nums[:6]}')
        print(la,bal or 'est',f'orig {o[0]}m accel {a[0]}m  A={round(A)} B={round(B)}')
    # blank balance estimate uses months paid
    pg.evaluate("()=>{const s=(i,v)=>document.getElementById(i).value=v;s('la',380000);s('bal','');s('ir',6.75);s('lt',30);s('mp',24);s('em',0);s('ea',0);s('ls',0);calc()}")
    est=pg.evaluate("()=>_orig.sched[0].bal+_orig.sched[0].prin"); chk(abs(est-bal_after(380000,.0675,360,24))<1,f'estimated balance {est}')
    # goal mode: result must hit the goal and be minimal (to the dollar)
    for la,ir,lt,mp,yrs in [(380000,6.75,30,24,15),(300000,6.0,30,0,20),(250000,7.0,15,36,8),(500000,6.5,30,60,12)]:
        pg.evaluate("""([la,ir,lt,mp,yrs])=>{const s=(i,v)=>document.getElementById(i).value=v;s('la',la);s('bal','');s('ir',ir);s('lt',lt);s('mp',mp);s('goalYrs',yrs);findGoal()}""",[la,ir,lt,mp,yrs])
        txt=pg.evaluate("document.getElementById('goalOut').innerText")
        m=re.search(r'\$([\d,]+) extra per month',txt); chk(bool(m),f'goal text {txt}')
        if m:
            need=int(m.group(1).replace(',','')); st=bal_after(la,ir/100,lt*12,mp); rem=lt*12-mp
            hit=amort(st,ir/100,rem,need,0,0,1,la,lt*12)[0]; under=amort(st,ir/100,rem,need-1,0,0,1,la,lt*12)[0]
            chk(hit<=yrs*12,f'goal {yrs}y: {need} gives {hit}m'); chk(under>yrs*12,f'goal {yrs}y not minimal: {need-1} gives {under}m')
            print('goal',yrs,'yrs ->',need,'extra/mo ->',hit,'months')
    # goal already met
    pg.evaluate("()=>{document.getElementById('goalYrs').value=40;findGoal()}"); t=pg.evaluate("document.getElementById('goalOut').innerText"); chk('already on track' in t,'goal already on track: '+t)
    # regression: large one-time paydown (reported by a university finance professor, June 2026).
    # 30-yr $380k @6.5%, 234 (or 23) payments made, balance now $10,000 -> keep the ORIGINAL payment ($2,401.86), done in 5 payments.
    for made in (234,23):
        pg.evaluate("""(mp)=>{const s=(i,v)=>document.getElementById(i).value=v;s('la',380000);s('bal',10000);s('ir',6.5);s('lt',30);s('mp',mp);s('em',0);s('ea',0);s('ls',0);calc()}""",made)
        r=pg.evaluate("()=>({std:_orig.std,months:_orig.months,pays:_orig.months})")
        i_=.065/12; exp=380000*i_/(1-(1+i_)**-360)
        chk(abs(r['std']-exp)<0.01,f'paydown {made}: payment {r["std"]} vs {exp}')
        chk(r['months']==5,f'paydown {made}: months {r["months"]}')
    chk(not errs,f'errors {errs}')
    b.close()
print('PAYOFF TESTS',('FAILED %d'%bad) if bad else 'ALL PASSED'); sys.exit(1 if bad else 0)
