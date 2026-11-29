"""One-time, idempotent typography normalisation (run from repo root: python3 build/normalize_type.py).
Standards:  tool page h1 24/700, tagline 13, badge 11/700, field label 11/600 caps, hint 11, buttons 13;
            reading page h1 clamp(1.7rem,4vw,2.5rem)/800, tagline 14, h2 1.5rem;  footer label 10 / note 12;  nav link 500."""
import re,os,sys
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'..'))
def edit(name,pairs,regex=False):
    p=os.path.join(ROOT,name+'.html'); s=open(p).read(); o=s
    for a,b in pairs:
        if regex:
            s2=re.sub(a,b,s,count=1,flags=re.S)
            if s2==s and not re.search(re.escape(b) if False else a,s): print('  MISS',name,a[:60])
            s=s2
        else:
            if a in s: s=s.replace(a,b,1)
            elif b not in s: print('  MISS',name,a[:70])
    if s!=o: open(p,'w').write(s); print('edited',name)
# ---- tool pages
edit('index-multifamily',[
 (".lbl{font-size:10px;font-weight:700;color:#64748b;letter-spacing:.04em;",".lbl{font-size:11px;font-weight:600;color:#64748b;letter-spacing:.03em;"),
 (".hint{font-size:10px;color:#94a3b8;margin-top:2px;line-height:1.3;}",".hint{font-size:11px;color:#94a3b8;margin-top:2px;line-height:1.3;}"),
 ("padding:7px 14px;font-size:12px;cursor:pointer;font-family:'Geist',sans-serif;}","padding:8px 15px;font-size:13px;cursor:pointer;font-family:'Geist',sans-serif;}"),
 (".btn-g{background:#15803d;color:white;border:none;border-radius:8px;padding:7px 14px;font-size:12px;",".btn-g{background:#15803d;color:white;border:none;border-radius:8px;padding:8px 15px;font-size:13px;"),
 (".btn-d{background:#1e293b;color:white;border:none;border-radius:8px;padding:7px 14px;font-size:12px;",".btn-d{background:#1e293b;color:white;border:none;border-radius:8px;padding:8px 15px;font-size:13px;"),
 (".badge{display:inline-flex;align-items:center;padding:2px 9px;border-radius:99px;font-size:11px;font-weight:600;}",".badge{display:inline-flex;align-items:center;padding:2px 9px;border-radius:99px;font-size:11px;font-weight:700;}"),
 ('<h1 style="font-size:22px;font-weight:700;','<h1 style="font-size:24px;font-weight:700;'),
 ("border-radius:8px;padding:9px 14px;font-size:12px;font-weight:600;cursor:pointer;\" onclick=\"saveDeal()\"","border-radius:8px;padding:8px 15px;font-size:13px;font-weight:600;cursor:pointer;\" onclick=\"saveDeal()\"")])
edit('index-land',[
 (".lbl{font-size:10px;font-weight:700;color:#64748b;letter-spacing:.04em;",".lbl{font-size:11px;font-weight:600;color:#64748b;letter-spacing:.03em;"),
 (".hint{font-size:10px;color:#94a3b8;margin-top:2px;line-height:1.3;}",".hint{font-size:11px;color:#94a3b8;margin-top:2px;line-height:1.3;}"),
 ("padding:8px 14px;font-size:12px;cursor:pointer;font-family:'Geist',sans-serif;}","padding:8px 15px;font-size:13px;cursor:pointer;font-family:'Geist',sans-serif;}"),
 (".btn-success{background:#15803d;color:white;border:none;border-radius:8px;padding:8px 14px;font-size:12px;",".btn-success{background:#15803d;color:white;border:none;border-radius:8px;padding:8px 15px;font-size:13px;"),
 (".btn-dark{background:#1e293b;color:white;border:none;border-radius:8px;padding:8px 14px;font-size:12px;",".btn-dark{background:#1e293b;color:white;border:none;border-radius:8px;padding:8px 15px;font-size:13px;"),
 ("padding:3px 10px;border-radius:99px;font-size:10px;font-weight:700;letter-spacing:.03em;}","padding:3px 10px;border-radius:99px;font-size:11px;font-weight:700;letter-spacing:.03em;}"),
 ('<h1 style="font-size:22px;font-weight:700;','<h1 style="font-size:24px;font-weight:700;'),
 ("border-radius:8px;padding:8px 14px;font-size:12px;font-weight:600;cursor:pointer;","border-radius:8px;padding:8px 15px;font-size:13px;font-weight:600;cursor:pointer;")])
edit('index-mixeduse',[
 ('<h1 class="text-xl font-bold" style="color:var(--slate);line-height:1.2;">','<h1 class="text-xl font-bold" style="font-size:24px;font-weight:700;color:var(--slate);line-height:1.2;">'),
 ('<p class="text-xs mt-0.5" style="color:var(--muted)">','<p class="text-xs mt-0.5" style="font-size:13px;color:var(--muted)">'),
 (".badge{display:inline-flex;align-items:center;padding:2px 8px;border-radius:99px;font-size:11px;font-weight:600;}",".badge{display:inline-flex;align-items:center;padding:2px 8px;border-radius:99px;font-size:11px;font-weight:700;}\n.btn-outline.text-xs,.btn-green.text-xs,.btn-dark.text-xs{font-size:13px!important;}")])
edit('index-affordability',[(".hint{font-size:10px;color:#94a3b8;margin-top:2px;line-height:1.3;}",".hint{font-size:11px;color:#94a3b8;margin-top:2px;line-height:1.3;}")])
# ---- reading pages
for n in ['about','privacy','terms']:
    edit(n,[(".page-h1{font-family:var(--sans);font-size:clamp(1.8rem,4vw,2.8rem);font-weight:800;letter-spacing:-.05em;",".page-h1{font-family:var(--sans);font-size:clamp(1.7rem,4vw,2.5rem);font-weight:800;letter-spacing:-.04em;"),
            (".page-sub{font-size:15px;",".page-sub{font-size:14px;"),
            (".page-body h2{font-family:var(--sans);font-size:1.35rem;",".page-body h2{font-family:var(--sans);font-size:1.5rem;")])
edit('green-impact',[("font-size:clamp(1.8rem,4.2vw,2.6rem);font-weight:800;color:white;letter-spacing:-.04em;","font-size:clamp(1.7rem,4vw,2.5rem);font-weight:800;color:white;letter-spacing:-.04em;")])
# ---- footers + nav weight, every page
import glob
for p in sorted(glob.glob(os.path.join(ROOT,'*.html'))):
    n=os.path.basename(p)[:-5]; s=open(p).read(); o=s
    if '.repro-ft-note{' in s and 'p.repro-ft-note' not in s:
        s=s.replace('.repro-ft-note{font-size:11px;color:rgba(255,255,255,.34);margin-top:8px;line-height:1.5;}','.repro-ft-note{font-size:12px;color:rgba(255,255,255,.34);margin-top:8px;line-height:1.5;}\n.repro-ft-brand p.repro-ft-note{font-size:12px;margin-top:8px;line-height:1.5;color:rgba(255,255,255,.34);}',1)
    s=re.sub(r'(\.ft-lbl\{font-family:var\(--mono\);font-size:)9px',r'\g<1>10px',s)
    s=re.sub(r'(\.ft-note\{font-size:)11px',r'\g<1>12px',s)
    if s!=o: open(p,'w').write(s); print('footer',n)

# h1 colour on the three investor tools = the home-buyer tools' blue
for n,a,b in [('index-multifamily','<h1 style="font-size:24px;font-weight:700;color:#1e293b;','<h1 style="font-size:24px;font-weight:700;color:#0043ce;'),
              ('index-land','<h1 style="font-size:24px;font-weight:700;color:#1e293b;','<h1 style="font-size:24px;font-weight:700;color:#0043ce;'),
              ('index-mixeduse','style="font-size:24px;font-weight:700;color:var(--slate);line-height:1.2;">','style="font-size:24px;font-weight:700;color:#0043ce;line-height:1.2;">')]:
    edit(n,[(a,b)])
