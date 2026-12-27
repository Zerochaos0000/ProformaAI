# Counts form fields with no accessible name (label[for], wrapping label, aria-label, aria-labelledby, title)
import sys, glob, os
sys.path.insert(0, os.path.dirname(__file__))
from pw import *
pages = sorted(os.path.basename(p) for p in glob.glob(os.path.join(os.path.dirname(__file__), '..', '*.html')) if 'backup' not in p)
JS = r"""()=>{const out=[];document.querySelectorAll('input:not([type=hidden]):not([type=button]):not([type=submit]),select,textarea').forEach(e=>{
 const r=e.getBoundingClientRect(); 
 const lab=(e.labels&&e.labels.length&&[...e.labels].some(l=>l.textContent.trim()))||e.getAttribute('aria-label')||e.getAttribute('aria-labelledby')||e.getAttribute('title');
 if(!lab) out.push((e.id||e.name||e.type)+(e.placeholder?' ['+e.placeholder.slice(0,18)+']':''));});return out}"""
tot = 0
with sync_playwright() as pw:
    b = pw.chromium.launch(); pg = b.new_page(viewport={'width':1200,'height':900})
    for p in pages:
        cdn(pg); pg.route('**/cdn.tailwindcss.com/**', lambda r: r.abort()); pg.goto(W + p, wait_until='load'); pg.wait_for_timeout(250)
        r = pg.evaluate(JS); tot += len(r)
        if r: print(f'{p:34} {len(r):3} unnamed: ' + ', '.join(r[:8]))
print('FIELDS WITHOUT ACCESSIBLE NAME:', tot)
