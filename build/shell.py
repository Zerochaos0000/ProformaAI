"""Shared page shell for the newer REProforma pages (head/nav/footer are copied from index-mortgage-payoff.html,
so any nav/footer change made there flows through when pages are rebuilt)."""
import re, os, html
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'..'))
SRC=open(os.path.join(ROOT,'index-mortgage-payoff.html')).read()

def _between(s,a,b,incl_b=True):
    i=s.index(a); j=s.index(b,i)+(len(b) if incl_b else 0); return s[i:j]

HEAD_CSS=_between(SRC,'<style>\n*{box-sizing','</head>',False)      # styles + GA, up to </head>
NAV=_between(SRC,'<nav class="repro-nav">','</nav>')
FOOT=_between(SRC,'<footer class="repro-footer">','</footer>')
NAVJS=SRC[SRC.index('</footer>'):]
NAVJS=NAVJS[NAVJS.index('<script>'):NAVJS.index('</script>')+9]

def nav_for(cur_href, section):
    n=re.sub(r'(class="repro-ddi)\s+cur"',r'\1"',NAV)
    n=n.replace('class="repro-nl on" id="rddTb"','class="repro-nl" id="rddTb"')
    n=n.replace(f'<a class="repro-ddi" href="{cur_href}">',f'<a class="repro-ddi cur" href="{cur_href}">')
    btn='rddTb' if section=='tools' else 'rddLb'
    n=n.replace(f'class="repro-nl" id="{btn}"',f'class="repro-nl on" id="{btn}"')
    return n

EXTRA_CSS='''<style>
/* shared styles for the newer calculators and content pages */
.g2,.g3{align-items:start!important;}
.f{justify-content:flex-start!important;}
/* label / input / hint rows line up across each pair, even when a label or hint wraps */
@supports (grid-template-rows:subgrid){
 .g2{row-gap:0!important;}
 .g2>.f{display:grid!important;grid-row:span 3;grid-template-rows:subgrid;grid-template-columns:minmax(0,1fr);justify-content:stretch!important;row-gap:0;align-content:start;margin-bottom:12px;}
 .g2>.f>.hint{margin-top:3px;}
 .g2{grid-template-columns:repeat(2,minmax(0,1fr))!important;}
 .g2>.f>*{width:100%!important;min-width:0;box-sizing:border-box;}
 .g2>.f>select,.g2>.f>.inp{width:100%!important;}
}
.inp{height:38px;box-sizing:border-box;}
select.inp{height:38px;}
.calc-grid{display:grid;grid-template-columns:minmax(0,5fr) minmax(0,6fr);gap:18px;align-items:start;}
.res-card{position:sticky;top:78px;}
@media(max-width:900px){.calc-grid{grid-template-columns:1fr;}.res-card{position:static;}}
.hint{font-size:11px;color:#94a3b8;margin-top:3px;line-height:1.45;}
.big-n{font-size:34px;font-weight:800;letter-spacing:-.03em;line-height:1.1;}
.flag{border-radius:8px;padding:10px 12px;font-size:12px;line-height:1.5;margin-top:8px;}
.flag.warn{background:#fffbeb;border:1px solid #fde68a;color:#92400e;}
.flag.bad{background:#fef2f2;border:1px solid #fecaca;color:#991b1b;}
.flag.ok{background:#f0fdf4;border:1px solid #bbf7d0;color:#166534;}
.flag.info{background:#eff6ff;border:1px solid #bfdbfe;color:#1e40af;}
.tbl{width:100%;border-collapse:collapse;font-size:12px;}
.tbl th{text-align:left;padding:7px 8px;font-size:10px;font-weight:700;text-transform:uppercase;letter-spacing:.04em;color:#475569;border-bottom:2px solid #e2e8f0;}
.tbl th.r,.tbl td.r{text-align:right;}
.tbl td{padding:7px 8px;border-bottom:1px solid #f1f5f9;}
.chip{display:inline-block;border:1px solid #cbd5e1;background:#fff;border-radius:99px;padding:3px 10px;font-size:11px;font-weight:600;color:#475569;cursor:pointer;margin:0 4px 0 0;font-family:inherit;}
.chip:hover{border-color:#0043ce;color:#0043ce;}
.sec-t{font-size:11px;font-weight:700;text-transform:uppercase;letter-spacing:.06em;color:#94a3b8;margin:14px 0 6px;}
.next-links{display:flex;flex-wrap:wrap;gap:8px;margin-top:10px;}
.next-links a{font-size:12px;font-weight:600;color:#0043ce;background:#eff6ff;border:1px solid #bfdbfe;border-radius:99px;padding:6px 12px;}
.next-links a:hover{background:#dbeafe;}
@media print{
  .calc-grid{display:block!important;}
  .res-card{position:static!important;}
  .repro-nav,.repro-footer,.repro-other-tools,.no-print{display:none!important;}
  .card{break-inside:avoid;margin-bottom:12px;}
}
</style>'''

def page(*, slug, title, desc, h1, icon, tagline, badge='Free · No Sign-Up', section='tools', buttons=True, body, script='', other=None, extra_head='', jsonld_type='WebApplication', band='linear-gradient(to right,#f0fdf4,white)'):
    nav=nav_for(slug,section)
    btns=''
    if buttons:
        btns='''<div style="display:flex;gap:8px;flex-wrap:wrap;" class="no-print">
      <button class="btn-o" onclick="loadDemo()">📋 Demo</button>
      <button class="btn-o" onclick="resetAll()">↺ Reset</button>
      <button style="background:#1e293b;color:white;border:none;border-radius:8px;padding:8px 15px;font-size:13px;font-weight:600;cursor:pointer;" onclick="window.print()">🖨 Print/PDF</button>
    </div>'''
    other_html=''
    if other:
        other_html='<div class="repro-other-tools no-print">\n  <div class="repro-other-lbl">'+other[0]+'</div>\n  <div class="repro-other-grid">\n'+'\n'.join(f'    <a href="{h}" class="repro-tool-link">{t}</a>' for h,t in other[1])+'\n  </div>\n</div>\n'
    ld=f'''<script type="application/ld+json">
{{
  "@context": "https://schema.org",
  "@type": "{jsonld_type}",
  "name": "{html.escape(h1)}",
  "url": "https://reproforma.com/{slug}",
  "description": "{html.escape(desc)}",
  "applicationCategory": "FinanceApplication",
  "operatingSystem": "Web",
  "offers": {{ "@type": "Offer", "price": "0", "priceCurrency": "USD" }}
}}
</script>''' if jsonld_type=='WebApplication' else ''
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1.0">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Geist:wght@300..800&family=Geist+Mono:wght@400;500;600&display=swap" rel="stylesheet">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
<link rel="canonical" href="https://reproforma.com/{slug}">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:url" content="https://reproforma.com/{slug}">
<meta property="og:type" content="website">
<meta property="og:image" content="https://reproforma.com/favicon.png">
<link rel="icon" href="favicon.ico" sizes="any">
<link rel="icon" type="image/png" sizes="512x512" href="favicon.png">
<link rel="apple-touch-icon" href="favicon.png">
{ld}
{HEAD_CSS}
{EXTRA_CSS}
{extra_head}
</head>
<body>

{nav}

<div style="background:{band};border-bottom:1px solid #e2e8f0;padding:24px 0;">
  <div class="wrap" style="display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:12px;">
    <div>
      <span style="background:#dcfce7;color:#15803d;font-size:11px;font-weight:700;padding:2px 10px;border-radius:99px;display:inline-block;margin-bottom:6px;">{badge}</span>
      <span aria-hidden="true" style="font-size:24px;">{icon}</span>
      <h1 style="font-size:24px;font-weight:700;color:#0043ce;">{h1}</h1>
      <p style="font-size:13px;color:#64748b;margin-top:3px;max-width:640px;">{tagline}</p>
    </div>
    {btns}
  </div>
</div>

{body}

{other_html}
{FOOT}

{NAVJS}
{script}
</body>
</html>
'''
