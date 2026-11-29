"""Idempotent: injects phone-friendly rules into every page (scrollable mobile menu, roomier footer links)."""
import glob, os, re
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
import sys; sys.path.insert(0, os.path.dirname(__file__))
from mobile_fix_block import BLOCK
n = 0
for p in sorted(glob.glob(os.path.join(ROOT, '*.html'))):
    if 'backup' in p: continue
    s = open(p).read()
    s = re.sub(r'<style id="mobile-fix">.*?</style>\n', '', s, flags=re.S)
    assert '</head>' in s, p
    s = s.replace('</head>', BLOCK + '</head>', 1)
    open(p, 'w').write(s); n += 1
print('mobile-fix applied to', n, 'pages')
