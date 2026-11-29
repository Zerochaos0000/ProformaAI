"""One-time/idempotent wiring of the 5 new pages into every existing page's Learn menu, mobile menu and footer."""
import re,os,glob,sys
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'..'))
NEW=['how-much-house-can-i-afford','fha-vs-conventional-loan','is-refinancing-worth-it','what-is-house-hacking','methodology']
COLS=[('Home Buyer Guides',[('how-much-house-can-i-afford','How Much House Can I Afford?'),('fha-vs-conventional-loan','FHA vs. Conventional Loan'),('is-refinancing-worth-it','Is Refinancing Worth It?'),('what-is-house-hacking','What Is House Hacking?'),('first-time-buyer-checklist','First-Time Buyer Checklist')]),
      ('Investor Guides',[('how-to-underwrite-multifamily','Multifamily Underwriting Guide'),('how-to-analyze-commercial-retail','Commercial Analysis Guide'),('land-development-proforma-guide','Land Development Guide'),('land-development-checklist','Land Development Checklist')]),
      ('Reference',[('glossary','Real Estate Glossary'),('methodology','Methodology'),('case-study-nnn-retail','Case Study: NNN Retail'),('green-impact','Green &amp; Community Impact'),('CBRE','CBRE Cap Rates H1 2026 ↗')])]
CBRE='https://www.cbre.com/insights/reports/us-cap-rate-survey-h1-2026'
def dd(p,cur):
    out=f'<div class="{p}ddcols">\n'
    for t,items in COLS:
        out+=f'            <div class="{p}ddc">\n              <div class="{p}dds">{t}</div>\n'
        for h,l in items:
            if h=='CBRE': out+=f'              <a class="{p}ddi" href="{CBRE}" target="_blank" rel="noopener">{l}</a>\n'
            else: out+=f'              <a class="{p}ddi{" cur" if h==cur else ""}" href="{h}">{l}</a>\n'
        out+='            </div>\n'
    return out+'          </div>'
def wire(path):
    s=open(path).read(); slug=os.path.basename(path)[:-5]
    if 'what-is-house-hacking' in s and slug not in NEW and 'Home Buyer Guides' in s: return 'skip'
    # 1 desktop dropdown
    m=re.search(r'(id="(r?)ddLm"[^>]*>\s*)<div class="((?:repro-)?)ddcols">.*?</div>\s*</div>(\s*</div>\s*</div>\s*)(?=<a href="about")',s,re.S)
    if not m: return 'NO-DD'
    p=m.group(3)
    s=s[:m.start()]+m.group(1)+dd(p,slug)+m.group(4)+s[m.end():]
    # 2 mobile menu: clone the multifamily-guide line (after the 'Learn' section label) for the new items
    k=s.index('Learn</div>',s.index('id="rddLm"') if 'id="rddLm"' in s else s.index('id="ddLm"'))
    mm=re.search(r'^([ \t]*)(<a href="how-to-underwrite-multifamily"[^>]*>)Multifamily Underwriting Guide</a>\n',s[k:],re.M)
    gl=re.search(r'^[ \t]*<a href="glossary"[^>]*>[^<]*</a>\n',s[k:],re.M)
    if not mm or not gl: return 'NO-MOB'
    tag=mm.group(2)
    mk=lambda h,l: mm.group(1)+tag.replace('how-to-underwrite-multifamily',h)+l+'</a>\n'
    new4=''.join(mk(h,l) for h,l in [('how-much-house-can-i-afford','How Much House Can I Afford?'),('fha-vs-conventional-loan','FHA vs. Conventional'),('is-refinancing-worth-it','Is Refinancing Worth It?'),('what-is-house-hacking','What Is House Hacking?')])
    a=k+mm.start(); s=s[:a]+new4+s[a:]
    gl=re.search(r'^[ \t]*<a href="glossary"[^>]*>[^<]*</a>\n',s[k:],re.M); b=k+gl.end()
    s=s[:b]+mk('methodology','Methodology')+s[b:]
    # 3 footer
    fi=s.index('<footer'); fl=re.search(r'^([ \t]*)<a href="how-to-underwrite-multifamily">Multifamily Guide</a>\n',s[fi:],re.M)
    if not fl: return 'NO-FOOT'
    ind=fl.group(1); ins=''.join(f'{ind}<a href="{h}">{l}</a>\n' for h,l in [('how-much-house-can-i-afford','How Much House?'),('fha-vs-conventional-loan','FHA vs. Conventional'),('is-refinancing-worth-it','Refinance Worth It?'),('what-is-house-hacking','House Hacking')])
    a=fi+fl.start(); s=s[:a]+ins+s[a:]
    g=re.search(r'^[ \t]*<a href="glossary">Glossary</a>\n',s[fi:],re.M); b=fi+g.end()
    s=s[:b]+f'{ind}<a href="methodology">Methodology</a>\n'+s[b:]
    open(path,'w').write(s); return 'ok'
if __name__=='__main__':
    for f in sorted(glob.glob(os.path.join(ROOT,'*.html'))):
        n=os.path.basename(f)[:-5]
        if n in NEW: continue
        print(f'{n:42s}',wire(f))
