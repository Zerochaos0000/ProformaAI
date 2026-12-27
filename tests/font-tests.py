import sys,os,glob,json
sys.path.insert(0,os.path.dirname(__file__))
from pw import *
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'..'))
fails=[];checks=[0]
def ck(n,c,d=''):
    checks[0]+=1
    if not c: fails.append(n+' '+str(d)); print('FAIL',n,str(d)[:200])
TOOLS=['index-multifamily','index-mixeduse','index-land','index-affordability','index-rentvsbuy','index-mortgage-payoff','index-househack','index-refinance','index-savedown','index-energy']
SHELL=['first-time-buyer-checklist','glossary']
READ=['about','privacy','terms','green-impact','case-study-nnn-retail','how-to-analyze-commercial-retail','how-to-underwrite-multifamily','land-development-proforma-guide','how-much-house-can-i-afford','fha-vs-conventional-loan','is-refinancing-worth-it','what-is-house-hacking','methodology']
ALL=[os.path.basename(f)[:-5] for f in glob.glob(ROOT+'/*.html') if 'backup' not in f]
JS="""(sel)=>{const el=document.querySelector(sel);if(!el)return null;const s=getComputedStyle(el);return {f:s.fontFamily.split(',')[0].replace(/["']/g,'').trim(),sz:parseFloat(s.fontSize),w:parseInt(s.fontWeight)}}"""
with sync_playwright() as pw:
    b=pw.chromium.launch()
    for n in sorted(ALL):
        pg=b.new_page(viewport={'width':1280,'height':900}); cdn(pg); pg.goto(W+n+'.html',wait_until='load'); pg.wait_for_timeout(250)
        g=lambda sel:pg.evaluate(JS,sel)
        # every page: one family, same footer
        for sel in ['body','.repro-nl,.nl','.repro-ft-links a,.ft-links a']:
            r=g(sel); ck(n+' family '+sel,r and r['f']=='Geist',r)
        r=g('.repro-ft-lbl,.ft-lbl'); ck(n+' footer label 10px',r and r['sz']==10,r)
        r=g('.repro-ft-note,.ft-note'); ck(n+' footer note 12px',r and r['sz']==12,r)
        r=g('.repro-ft-links a,.ft-links a'); ck(n+' footer links 13px',r and r['sz']==13,r)
        r=g('.repro-ft-bot span,.ft-bot span'); ck(n+' footer bottom 12px',r and r['sz']==12,r)
        r=g('.repro-nl,.nl'); ck(n+' nav link 14px',r and r['sz']==14,r)
        if n in TOOLS+SHELL:
            r=g('h1'); ck(n+' tool h1 24/700',r and r['sz']==24 and r['w']==700,r)
            r=g('h1 ~ p'); ck(n+' tool tagline 13px',r and r['sz']==13,r)
            r=g('h1') ; 
        if n in TOOLS:
            r=g('.lbl,.lb'); ck(n+' field label 11px',r and r['sz']==11,r)
            r=g('.hint'); ck(n+' hint 11px',r is None or r['sz']==11,r)
            r=g('.inp'); ck(n+' input 13px',r and r['sz']==13,r)
            r=g('.badge,h1 ~ * , h1')  # presence only
        if n in TOOLS:
            r=pg.evaluate("()=>{const h=document.querySelector('h1');const e=document.querySelector('.badge')||h.parentElement.querySelector('span');const s=getComputedStyle(e);return {sz:parseFloat(s.fontSize),w:parseInt(s.fontWeight)}}"); ck(n+' badge 11px/700',r and r['sz']==11 and r['w']==700,r)
        if n in READ:
            r=g('h1'); ck(n+' reading h1 40px/800',r and r['sz']==40 and r['w']==800,r)
            r=g('h1 ~ p'); ck(n+' reading tagline 14px',r and r['sz']==14,r)
            r=g('.article h2,.page-body h2,.article-wrap h2'); ck(n+' reading h2 24px',r and r['sz']==24,r)
        pg.close()
    b.close()
print('font tests:',checks[0],'checks,',len(fails),'failures')
sys.exit(1 if fails else 0)
