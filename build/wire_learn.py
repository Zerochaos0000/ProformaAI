"""Add a 'Learn more' chip row to each calculator, and the 5 new URLs to sitemap.xml. Idempotent."""
import os,re
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'..'))
G={'how-much-house-can-i-afford':'How much house can I afford?','fha-vs-conventional-loan':'FHA vs. conventional','is-refinancing-worth-it':'Is refinancing worth it?',
   'what-is-house-hacking':'What is house hacking?','first-time-buyer-checklist':'Buyer checklist','methodology':'How the math works','glossary':'Glossary',
   'how-to-underwrite-multifamily':'Multifamily underwriting guide','how-to-analyze-commercial-retail':'Commercial analysis guide','land-development-proforma-guide':'Land development guide'}
MAP={'index-affordability':['how-much-house-can-i-afford','fha-vs-conventional-loan','first-time-buyer-checklist','methodology'],
 'index-rentvsbuy':['how-much-house-can-i-afford','first-time-buyer-checklist','glossary','methodology'],
 'index-mortgage-payoff':['is-refinancing-worth-it','glossary','methodology'],
 'index-househack':['what-is-house-hacking','fha-vs-conventional-loan','methodology'],
 'index-refinance':['is-refinancing-worth-it','glossary','methodology'],
 'index-savedown':['how-much-house-can-i-afford','first-time-buyer-checklist','methodology'],
 'index-multifamily':['how-to-underwrite-multifamily','glossary','methodology'],
 'index-mixeduse':['how-to-analyze-commercial-retail','glossary','methodology'],
 'index-land':['land-development-proforma-guide','glossary','methodology']}
CH='display:inline-block;font-size:12px;font-weight:600;color:#0043ce;background:#eff6ff;border:1px solid #bfdbfe;border-radius:99px;padding:6px 12px;text-decoration:none;margin:0 8px 8px 0;'
for slug,items in MAP.items():
    p=os.path.join(ROOT,slug+'.html'); s=open(p).read()
    if 'id="learn-more"' in s: print(slug,'skip'); continue
    chips=''.join(f'<a href="{h}" style="{CH}">{G[h]}</a>' for h in items)
    blk=f'<div id="learn-more" class="no-print" style="max-width:1280px;margin:0 auto;padding:6px 20px 14px;"><div style="font-size:11px;font-weight:700;text-transform:uppercase;letter-spacing:.06em;color:#94a3b8;margin-bottom:8px;">Learn more</div>{chips}</div>\n'
    i=s.index('<div class="repro-other-tools'); s=s[:i]+blk+s[i:]; open(p,'w').write(s); print(slug,'ok')
sm=open(os.path.join(ROOT,'sitemap.xml')).read()
if 'what-is-house-hacking' not in sm:
    add='  <!-- Home buyer guides and methodology -->\n'+''.join(f'  <url>\n    <loc>https://reproforma.com/{u}</loc>\n    <lastmod>2026-11-28</lastmod>\n    <changefreq>monthly</changefreq>\n    <priority>{pr}</priority>\n  </url>\n' for u,pr in [('how-much-house-can-i-afford','0.8'),('fha-vs-conventional-loan','0.8'),('is-refinancing-worth-it','0.8'),('what-is-house-hacking','0.8'),('methodology','0.6')])
    sm=sm.replace('</urlset>',add+'</urlset>'); open(os.path.join(ROOT,'sitemap.xml'),'w').write(sm); print('sitemap ok')
