import sys,os,json,glob
sys.path.insert(0,os.path.dirname(__file__))
from pw import *
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'..'))
JS="""()=>{
 const cs=(el)=>{if(!el)return null;const s=getComputedStyle(el);return s.fontFamily.split(',')[0].replace(/["']/g,'').trim()+' '+s.fontSize+' '+s.fontWeight};
 const q=(sel)=>document.querySelector(sel);
 const out={};
 out.body=cs(document.body);
 out.nav_link=cs(q('.repro-nl,.nl'));
 out.nav_logo=cs(q('.repro-wm,.logo-wm'));
 out.nav_cta=cs(q('.repro-cta,.nav-cta'));
 out.h1=cs(q('h1'));
 out.h2=cs(q('h2'));
 out.p=cs(q('main p, article p, .g-card p, .page-body p, .card p, p'));
 out.input=cs(q('input.inp, .inp, input[type=number]'));
 out.label=cs(q('.lbl,.lb,label'));
 out.btn=cs(q('button.btn-o, .btn-o'));
 out.footer_link=cs(q('.repro-ft-links a,.ft-links a'));
 out.footer_lbl=cs(q('.repro-ft-lbl,.ft-lbl'));
 out.footer_note=cs(q('.repro-ft-note,.ft-note'));
 out.footer_bot=cs(q('.repro-ft-bot span,.ft-bot span'));
 out.tagline=cs(q('h1 ~ p'));
 out.badge=cs(q('h1')&&q('h1').parentElement.querySelector('span'));
 return out}"""
res={}
with sync_playwright() as pw:
    b=pw.chromium.launch()
    for f in sorted(glob.glob(ROOT+'/*.html')):
        n=os.path.basename(f)[:-5]
        if n=='index-previous-backup': continue
        pg=b.new_page(viewport={'width':1280,'height':900}); cdn(pg); pg.goto('file://'+f,wait_until='load'); pg.wait_for_timeout(400)
        res[n]=pg.evaluate(JS); pg.close()
json.dump(res,open('/tmp/claude-0/fonts.json','w'),indent=1)
keys=list(next(iter(res.values())).keys())
for k in keys:
    vals={}
    for n,r in res.items(): vals.setdefault(r[k],[]).append(n)
    print('\n##',k)
    for v,ns in sorted(vals.items(),key=lambda x:-len(x[1])): print('  ',str(v).ljust(34),len(ns),ns if len(ns)<=7 else '')
