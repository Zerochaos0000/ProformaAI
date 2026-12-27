"""Adds the Home Energy Upgrades link after 'Mortgage Payoff' in every Tools menu / mobile menu / footer. Idempotent."""
import re,glob
n=0
for f in sorted(glob.glob('*.html')):
    s=open(f).read(); lines=s.split('\n'); out=[]; ch=0
    for i,l in enumerate(lines):
        out.append(l)
        m=re.match(r'^(\s*)(<a [^>]*href="index-mortgage-payoff"[^>]*>Mortgage Payoff</a>)\s*$',l)
        if m and f!='index-energy.html' or (m and f=='index-energy.html'):
            nxt=lines[i+1] if i+1<len(lines) else ''
            if 'index-energy' in nxt: continue
            t=m.group(2).replace('index-mortgage-payoff','index-energy').replace('Mortgage Payoff','Home Energy Upgrades').replace(' cur"','"').replace('class="repro-ddi cur"','class="repro-ddi"')
            out.append(m.group(1)+t); ch+=1
    if ch: open(f,'w').write('\n'.join(out)); n+=ch; print(f,ch)
print('total',n)
