"""Home-buyer guides + Methodology page.
Every dollar figure in the worked examples is computed by build/examples.js using the SAME engine
(repro-engine.js) and assumptions file (site-assumptions.js) that the calculators run, so the guides
cannot drift from the tools. Re-run `python3 build/guides.py` after changing assumptions."""
import sys as _s, os as _o
_s.path.insert(0,_o.path.dirname(_o.path.abspath(__file__)))
from mobile_fix_block import BLOCK as MOBILE_FIX
import sys,os,json,subprocess,html
sys.path.insert(0,os.path.dirname(__file__))
from shell import page, ROOT

DATE='2026-11-28'
EX=json.loads(subprocess.check_output(['node',os.path.join(ROOT,'build','examples.js')],cwd=ROOT))
A=EX['A']

def d(x): return '${:,.0f}'.format(round(x))
def pc(x,n=2):
    t=('{:.%df}'%n).format(x)
    if '.' in t: t=t.rstrip('0').rstrip('.')
    return t+'%'
def yrs(m): return '{} years'.format(m//12) if m%12==0 else '{} years {} months'.format(m//12,m%12)
def mo_phrase(m):
    y,r=divmod(m,12)
    return (f'{y} year{"s" if y!=1 else ""}'+(f' {r} month{"s" if r!=1 else ""}' if r else '')) if y else f'{r} months'

CSS='''<style>
/* only what the investor guides do not already define; everything else comes from the page's own guide styles + site-theme.css */
.g-note{font-size:12.5px!important;color:var(--muted)!important;line-height:1.6!important;}
.g-by{font-size:13px!important;color:var(--muted)!important;margin:0 0 6px!important;}
.g-asof{font-size:12px!important;color:var(--muted)!important;line-height:1.6!important;margin-top:18px!important;}
.g-asof a{color:var(--blue);}
.tbl-wrap{overflow-x:auto;-webkit-overflow-scrolling:touch;margin:14px 0 8px;border-radius:10px;}
.tbl-wrap table.bench{margin:0;min-width:430px;}
.tbl-wrap table.bench.w5{min-width:620px;}
.tbl-wrap .bench td.r,.tbl-wrap .bench th.r{text-align:right;white-space:nowrap;font-variant-numeric:tabular-nums;}
.tbl-wrap table.bench.tx{min-width:560px;}
.tbl-wrap .bench.tx td{vertical-align:top;line-height:1.55;}
.tbl-wrap .bench td.b{font-weight:700;color:var(--ink);}
.tbl-wrap .bench td:first-child{min-width:150px;}
.tbl-cap{font-size:13px!important;font-weight:700!important;color:var(--ink)!important;margin:22px 0 0!important;}
.article code{font-family:var(--mono);font-size:13px;background:var(--off);border-radius:4px;padding:1px 6px;color:var(--ink);}
.g-toc{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 22px;}
.g-toc a{font-family:var(--mono);font-size:11px;font-weight:600;color:var(--blue);background:var(--blue-bg);border:1px solid var(--blue-bdr);border-radius:99px;padding:5px 12px;text-decoration:none!important;}
.cta-box a.btn-primary{text-decoration:none!important;}
.related-link{text-decoration:none!important;}
@media print{.g-toc,.cta-box,.related-box{display:none!important;}}
</style>'''

ASOF='<p class="g-asof" data-asof-block></p>'
JS='<script src="site-assumptions.js"></script>'
DISC=('Examples are illustrations, not quotes or advice. The interest rate used is a round number chosen for the example, not a current market rate. '
      'Check real figures with a lender, and use a HUD-approved housing counselor or a licensed professional for decisions about your own situation.')

def ex(title,rows,head=None,note=None,text=False):
    h=''
    if head: h='<thead><tr>'+''.join(f'<th class="{"r" if (i and not text) else ""}">{c}</th>' for i,c in enumerate(head))+'</tr></thead>'
    bold=lambda r: r and r[0].startswith('*')
    body='<tbody>'+''.join('<tr>'+''.join(f'<td class="{"r" if (i and not text) else ""}{" b" if bold(r) else ""}">{c.lstrip("*") if i==0 else c}</td>' for i,c in enumerate(r))+'</tr>' for r in rows)+'</tbody>'
    wide=' w5' if head and len(head)>=5 else (' tx' if text else '')
    n=f'<p class="g-note">{note}</p>' if note else ''
    return f'<p class="tbl-cap">{title}</p><div class="tbl-wrap"><table class="bench{wide}">{h}{body}</table></div>{n}'

def cta(tool_href,label,sub,param_key=None):
    href=tool_href+(CTA_PARAMS.get(param_key,'') if param_key else '')
    return f'<div class="cta-box no-print"><div class="cta-kicker">Free calculator</div><h3>{label}</h3><p>{sub}</p><a class="btn-primary" href="{href}" data-cta="{tool_href}">Open the calculator →</a></div>'

_pp=os.path.join(ROOT,'build','share_params.json')
CTA_PARAMS={k:v.replace('&','&amp;') for k,v in json.load(open(_pp)).items()} if os.path.exists(_pp) else {}

REL_SUB={'index-savedown':'Down payment timeline','fha-vs-conventional-loan':'Loan types compared','first-time-buyer-checklist':'Step by step','methodology':'Formulas and sources',
 'how-much-house-can-i-afford':'Lender limit vs. comfortable','index-mortgage-payoff':'Extra payments and payoff date','glossary#fha-loan':'Plain-English definition','glossary#conventional-loan':'Plain-English definition',
 'glossary#refinance':'Plain-English definition','glossary#house-hacking':'Plain-English definition','is-refinancing-worth-it':'Break-even explained','what-is-house-hacking':'Live in one unit, rent the rest',
 'index-rentvsbuy':'Rent vs. own over time','index-affordability':'What you can afford','index-househack':'Net cost and the FHA test','index-refinance':'Break-even month'}
def rel(items):
    return '<div class="related-box no-print"><div class="related-lbl">Keep going</div><div class="related-grid">'+''.join(f'<a class="related-link" href="{h}">{t}<small>{REL_SUB.get(h,"")}</small></a>' for h,t in items)+'</div></div>'

# the page frame is the investor guides' own template (same hero, article typography, dark mode, nav and footer)
import re as _re
_TPL=open(os.path.join(ROOT,'how-to-underwrite-multifamily.html')).read()
def article(slug,title,desc,h1,icon,tagline,body,section='learn',extra='',kicker='Home Buying',read='6 min read'):
    T=_TPL
    hs=T.index('<section class="guide-hero">'); fs=T.index('<footer')
    head,tail=T[:hs],T[fs:]
    e=html.escape
    head=_re.sub(r'<title>.*?</title>',lambda m:f'<title>{e(title)}</title>',head,flags=_re.S)
    head=_re.sub(r'(name="description" content=")[^"]*"',lambda m:m.group(1)+e(desc)+'"',head)
    head=_re.sub(r'(rel="canonical" href=")[^"]*"',lambda m:m.group(1)+f'https://reproforma.com/{slug}"',head)
    head=_re.sub(r'(property="og:title" content=")[^"]*"',lambda m:m.group(1)+e(title)+'"',head)
    head=_re.sub(r'(property="og:description" content=")[^"]*"',lambda m:m.group(1)+e(desc)+'"',head)
    head=_re.sub(r'(property="og:url" content=")[^"]*"',lambda m:m.group(1)+f'https://reproforma.com/{slug}"',head)
    head=_re.sub(r'<script type="application/ld\+json">.*?</script>\s*','',head,flags=_re.S)
    ld=json.dumps({"@context":"https://schema.org","@type":"Article","headline":h1,"description":desc,
        "author":{"@type":"Person","name":"Dhruv Pratapagiri"},"publisher":{"@type":"Organization","name":"REProforma","url":"https://reproforma.com"},
        "datePublished":DATE,"dateModified":DATE,"mainEntityOfPage":f"https://reproforma.com/{slug}"},indent=1)
    head=__import__('re').sub(r'<style id="mobile-fix">.*?</style>\n','',head,flags=__import__('re').S)
    head=head.replace('</head>',CSS+f'\n<script type="application/ld+json">\n{ld}\n</script>'+extra+'\n'+MOBILE_FIX+'</head>',1)
    head=_re.sub(r'(class="ddi) cur"',r'\1"',head)
    head=head.replace(f'<a class="ddi" href="{slug}">',f'<a class="ddi cur" href="{slug}">')
    hero=f'''<section class="guide-hero">
  <div class="wrap" style="position:relative;z-index:1;">
    <div style="display:flex;gap:8px;margin-bottom:14px;">
      <span style="background:rgba(37,99,235,.15);color:#3b82f6;font-family:var(--mono);font-size:10px;font-weight:500;padding:3px 9px;border-radius:4px;letter-spacing:.06em;text-transform:uppercase;">{kicker}</span>
      <span style="background:rgba(34,197,94,.12);color:#22c55e;font-family:var(--mono);font-size:10px;font-weight:500;padding:3px 9px;border-radius:4px;letter-spacing:.06em;text-transform:uppercase;">Updated Nov 2026</span>
      <span style="background:rgba(255,255,255,.07);color:rgba(255,255,255,.5);font-family:var(--mono);font-size:10px;font-weight:500;padding:3px 9px;border-radius:4px;">{read}</span>
    </div>
    <h1 style="font-family:var(--sans);font-size:clamp(1.7rem,4vw,2.5rem);font-weight:800;color:white;letter-spacing:-.04em;line-height:1.15;margin-bottom:14px;max-width:700px;">{e(h1)}</h1>
    <p style="font-size:14px;color:rgba(255,255,255,.5);max-width:560px;line-height:1.7;">{e(tagline)}</p>
  </div>
</section>

<div class="guide-article">
<div class="article">
{body}
</div>
</div>

'''
    out=head+hero+tail
    out=out.replace('</body>',JS+'\n</body>',1)
    return out

BYLINE='<p class="g-by">By Dhruv Pratapagiri · Updated November 2026 · About 6 minutes</p>'

# =========================================================== 1. HOW MUCH HOUSE
def g_afford():
    a=EX['afford']; s=a['sens']; D=A['planning']
    conv,fha,cm=a['conv'],a['fha'],a['comfort']
    body=BYLINE+f'''
<div class="callout"><p><strong>In short:</strong> lenders cap your payment as a share of your income, and that cap is usually higher than what feels comfortable. Work out your own comfortable payment first, then check it against the lender's limit and your cash for closing.</p></div>

<h2>What lenders actually look at</h2>
<p>Lenders compare your monthly costs with your <em>gross</em> (before-tax) monthly income using two ratios. These are the standard guideline figures this site uses; a lender can allow more or less depending on your credit, savings and the loan program.</p>
<ul>
<li><strong>Front-end ratio:</strong> your total housing payment divided by gross income. Guideline: {pc(A_DTI('conv','front'),0)} for conventional loans and {pc(A_DTI('fha','front'),0)} for FHA.</li>
<li><strong>Back-end ratio (<a href="glossary#debt-to-income-ratio--dti">debt-to-income</a>):</strong> housing payment <em>plus</em> your other monthly debts (car, student loans, credit-card minimums) divided by gross income. Guideline: {pc(A_DTI('conv','back'),0)} conventional, {pc(A_DTI('fha','back'),0)} FHA, and {pc(A_DTI('va','back'),0)} for VA loans.</li>
</ul>
<p>"Housing payment" is more than the loan payment. It includes principal and interest, <a href="glossary#property-tax">property taxes</a>, homeowners insurance, <a href="glossary#hoa--homeowners-association">HOA dues</a> if any, and <a href="glossary#mortgage-insurance--pmi-or-mip">mortgage insurance</a> when your down payment is small.</p>

<h2>A worked example</h2>
<p>Take a household earning {d(a['inc'])} a year ({d(a['moInc'])} a month), with {d(a['debts'])} a month in other debts, {d(a['dp'])} saved for a down payment, a 740 credit score, a 30-year loan at an example rate of {pc(a['rate'],2)}, property tax of 1.1% of the price and {d(1800)} a year for insurance.</p>
{ex('What this household might qualify for (estimates)',[
 ['*Conventional loan, lender limit',d(conv['price']),d(conv['pay']['total'])],
 ['FHA loan, lender limit',d(fha['price']),d(fha['pay']['total'])],
 ['Comfortable price (35% of estimated take-home pay)',d(cm['price']),d(cm['pay']['total'])]],
 head=['Scenario','Home price','Monthly payment'],
 note=f'Take-home pay is estimated at {pc(D["takeHomeShare"]*100,0)} of gross income unless you enter your own. FHA reaches a higher price because its guideline ratios are looser, but FHA mortgage insurance is part of that payment.')}
<p>The gap between the lender's number and the comfortable number is the point. Approval tells you the most a lender is willing to lend. It does not know about your child-care bill, your commute or how much you want left over each month. Many buyers choose to stay below the lender's maximum.</p>

<h2>Interest rates move the answer a lot</h2>
<p>Same household, same savings, only the rate changes:</p>
{ex('Highest conventional price by rate',[[pc(x['rate'],2),d(x['price'])] for x in s],head=['Interest rate','Lender-limit price'],note='Each full percentage point changes the price by roughly $20,000 here. That is why it is worth testing a few rates instead of trusting one number.')}

<h2>Don't forget cash for closing</h2>
<p>The down payment is not the only upfront cost. Plan for closing costs (this site assumes about {pc(D['closingCostPct'],0)} of the price), prepaid insurance and tax deposits, moving and first repairs, and an emergency cushion afterward (the tools default to {D['emergencyMonths']} months of housing costs). The Home Affordability calculator adds these up for you. See the <a href="first-time-buyer-checklist">first-time buyer checklist</a> for the whole sequence.</p>

<h2>Five steps to a number you can trust</h2>
<ol>
<li>List your real monthly income after taxes and your fixed debts.</li>
<li>Decide the payment you would be comfortable with, even in a tight month.</li>
<li>Run the calculator at two or three interest rates, not just today's.</li>
<li>Check the total cash needed, not only the down payment.</li>
<li>Talk to two or three lenders. A written <a href="glossary#pre-approval">pre-approval</a> uses your documents and carries more weight than any online estimate.</li>
</ol>
{cta('index-affordability','Try it with your own numbers','Enter your income, debts and savings to see the lender limit and a comfortable price side by side.','afford')}
{rel([('index-savedown','🎯 Save for a down payment'),('fha-vs-conventional-loan','FHA vs. conventional'),('first-time-buyer-checklist','✅ Buyer checklist'),('methodology','🔬 How the math works')])}
<p class="g-note">{DISC}</p>
{ASOF}'''
    return article('how-much-house-can-i-afford','How Much House Can I Afford? A Plain-English Guide | REProforma',
        'How lenders decide what you can borrow, why that is not the same as what you can comfortably pay, and a worked example with real numbers. Free calculator included.',
        'How Much House Can I Afford?','🏠','What lenders look at, how to find your own comfortable number, and a worked example.',body)

def A_DTI(p,k):
    v=EX['afford']['dti'][p][k]
    return v*100

# =========================================================== 2. FHA vs CONVENTIONAL
def g_fha():
    f=EX['fhaconv']; F=A['fha']; P=A['pmi']; L=A['limits']
    fp,cp,c20=f['fha']['pay'],f['conv']['pay'],f['conv20']['pay']
    body=BYLINE+f'''
<div class="callout"><p><strong>In short:</strong> FHA loans are easier to qualify for, while conventional loans usually cost less each month once you have good credit and a bigger down payment. The biggest difference is how mortgage insurance works.</p></div>

<h2>The two loan types side by side</h2>
{ex('Key rules this site uses (2026)',[
 ['Smallest down payment',f'{pc(F["minDown"]*100,1)} (credit score {F["minScore"]}+); {pc(F["minDownLowScore"]*100,0)} for scores {F["floorScore"]}–{F["minScore"]-1}',f'{pc(P["minDown"]*100,0)} on some programs (score {P["minScore"]}+); more common at 5%'],
 ['Mortgage insurance','Upfront fee of '+pc(F['upfront']*100,2)+' of the loan, plus a yearly premium paid monthly','Private mortgage insurance (PMI) only if you put down less than 20%'],
 ['How long insurance lasts',f'Life of the loan if you put down less than 10%; {int(11)} years if you put down 10% or more',"Can be removed once your loan balance reaches 80% of the home's value"],
 ['Loan limit (one home)',f'{d(L["fhaFloor"])} in most counties, up to {d(L["fhaCeiling"])} in high-cost areas',f'{d(L["conforming"])} for conforming loans (higher in some counties)'],
 ['Guideline debt-to-income',f'{pc(A_DTI("fha","front"),0)} housing / {pc(A_DTI("fha","back"),0)} total',f'{pc(A_DTI("conv","front"),0)} housing / {pc(A_DTI("conv","back"),0)} total']],
 head=['','FHA','Conventional'],text=True,note='Programs and lender overlays vary. These are the figures built into the calculators; confirm them with your lender.')}

<h2>Mortgage insurance is where they differ most</h2>
<p><strong>FHA</strong> charges two things. An upfront premium of {pc(F['upfront']*100,2)} is usually added to your loan, and an annual premium (about {pc(F['annualLong']['small'][0],2)}–{pc(F['annualLong']['small'][2],2)} a year on a standard 30-year loan) is added to your monthly payment. With under 10% down it stays for the life of the loan. The usual way out is to refinance.</p>
<p><strong>Conventional</strong> loans charge private mortgage insurance, which depends on your credit score and down payment. A high score can make it very cheap; a low score can make it expensive. When you have paid the balance down to 80% of the home's value you can ask to cancel it. At 20% down there is none.</p>

<h2>A worked example</h2>
<p>A {d(f['price'])} home, a 700 credit score, a 30-year loan, and the same example interest rate of 6.75% for every option so the comparison is fair. (In real life lenders often price FHA and conventional loans at different rates, so always compare actual quotes.)</p>
{ex('Estimated monthly payment, including taxes and insurance',[
 ['FHA, 3.5% down',d(f['fha']['dp']),d(fp['pi']),d(fp['mip']),d(fp['total'])],
 ['Conventional, 5% down',d(f['conv']['dp']),d(cp['pi']),d(cp['pmi']),d(cp['total'])],
 ['*Conventional, 20% down',d(f['conv20']['dp']),d(c20['pi']),'$0',d(c20['total'])]],
 head=['Loan','Down payment','Principal & interest','Mortgage insurance','Total monthly'],
 note=f'Total includes property tax (1.1% of price) and {d(1800)} a year for homeowners insurance. The FHA loan amount includes the {pc(F["upfront"]*100,2)} upfront premium ({d(fp["upfront"])}), financed into the loan.')}
<p>With a 700 score, the conventional loan with 5% down comes out slightly cheaper each month, and the 20%-down loan is the cheapest. With a lower score, PMI gets more expensive and FHA tends to win. That is why the answer depends on your score, your down payment and the rates you are actually offered.</p>

<h2>How to choose</h2>
<ul>
<li><strong>FHA often fits</strong> if your credit score is on the lower side, your debt load is high, or you are saving a small down payment.</li>
<li><strong>Conventional often fits</strong> if your score is strong, you can put down 5–20%, or you want mortgage insurance that can go away on its own.</li>
<li><strong>Also look at:</strong> <a href="glossary#va-loan">VA loans</a> for eligible veterans and service members (no monthly mortgage insurance, but a one-time funding fee), and state down payment assistance programs, which sometimes work with only certain loan types.</li>
</ul>
<p>Ask each lender for a Loan Estimate for both loan types on the same day, then compare the total monthly payment and cash to close.</p>
{cta('index-affordability','Compare both on your numbers','Switch the loan type in the Home Affordability calculator and watch the payment, insurance and price limit change.','fha')}
{rel([('how-much-house-can-i-afford','How much house can I afford?'),('glossary#fha-loan','FHA loan (glossary)'),('glossary#conventional-loan','Conventional loan (glossary)'),('methodology','🔬 How the math works')])}
<p class="g-note">{DISC}</p>
{ASOF}'''
    return article('fha-vs-conventional-loan','FHA vs. Conventional Loan: Which Is Better for You? | REProforma',
        'Compare FHA and conventional mortgages: down payment, credit score, mortgage insurance, loan limits and monthly cost, with a worked example. Free calculator included.',
        'FHA vs. Conventional Loan','⚖️','Down payment, credit, mortgage insurance and monthly cost, compared with real numbers.',body)

# =========================================================== 3. REFINANCE
def g_refi():
    r=EX['refi']; a,b=r['r30'],r['r20']
    body=BYLINE+f'''
<div class="callout"><p><strong>In short:</strong> a refinance is worth it if you will keep the loan long enough to earn back what it costs. Find your break-even month, then compare it with how long you expect to stay. Watch out for restarting a 30-year clock.</p></div>

<h2>The break-even idea</h2>
<p>A new loan comes with <a href="glossary#closing-costs">closing costs</a>, whether you pay them upfront or roll them into the loan. Your lower payment slowly pays that back. The <strong>break-even point</strong> is the month when what you have saved overtakes what you paid to refinance. If you sell or refinance again before then, you lose money.</p>
<p>A simple version is: <code>closing costs ÷ monthly savings = months to break even</code>. The Refinance Break-Even calculator goes further and tracks both loans month by month, counting interest and the balance still owed, which is more accurate when the loan terms differ.</p>

<h2>A worked example</h2>
<p>You owe {d(r['B'])} at 7.25% with 27 years (324 months) left. You can refinance to 6.25% for {d(r['costs'])} in costs (2.5% of the loan), paid out of pocket. Rates are examples, not quotes.</p>
{ex('Two ways to refinance the same loan',[
 ['Monthly payment now',d(a['pay0']),d(b['pay0'])],
 ['Monthly payment after',d(a['pay1']),d(b['pay1'])],
 ['*Change in monthly payment',(f'{d(a["monthlySavings"])} lower' if a['monthlySavings']>=0 else f'{d(-a["monthlySavings"])} higher'),(f'{d(b["monthlySavings"])} lower' if b['monthlySavings']>=0 else f'{d(-b["monthlySavings"])} higher')],
 ['Closing costs paid',d(a['upfront']),d(b['upfront'])],
 ['Break-even',f'month {a["be"]} ({mo_phrase(a["be"])})',f'month {b["be"]} ({mo_phrase(b["be"])})'],
 ['Total interest over the life of each loan, saved',d(a['lifeInt']),d(b['lifeInt'])],
 ['Time added or removed',f'{a["extra"]} months added',f'{324-240} months removed']],
 head=['','New 30-year loan','New 20-year loan'],
 note='Break-even counts both the money you have paid and the balance you still owe, so a loan with a higher payment can still break even. Total interest saved compares what you would pay keeping the current loan with the new loan, including everything through the final payment, before counting the closing costs.')}
<p>The 30-year option cuts the payment by {d(a['monthlySavings'])} and breaks even in about {mo_phrase(a['be'])}. But it also restarts the clock: you would pay for {a['extra']} more months than you have left today. The 20-year option makes your payment {d(-b['monthlySavings'])} <em>higher</em>, yet it removes seven years of payments and saves far more interest. Neither is "right". They answer different goals: lower payment now, or less total cost.</p>

<h2>Things that change the answer</h2>
<ul>
<li><strong>How long you will stay.</strong> If you may move within a couple of years, a long break-even is a bad bet.</li>
<li><strong>Restarting the term.</strong> Refinancing a loan with 20 years left into a new 30-year loan lowers the payment partly just by spreading it out.</li>
<li><strong>Rolling in the costs.</strong> That avoids cash upfront but you pay interest on the costs.</li>
<li><strong>Mortgage insurance.</strong> Refinancing can remove PMI if your home value has risen, or you can pick up a new cost. Include it in your comparison.</li>
<li><strong>Cash-out refinances</strong> are a different decision (borrowing against your equity) and are not what this calculator models.</li>
</ul>
<p>Rules of thumb like "refinance when rates drop a full point" are only starting points. Your balance, costs, time horizon and the new term decide the answer.</p>
{cta('index-refinance','Find your break-even month','Enter your balance, current rate, new rate and costs. See the break-even and the total over a time frame you choose.','refi')}
{rel([('index-mortgage-payoff','🏁 Mortgage payoff tool'),('glossary#refinance','Refinance (glossary)'),('first-time-buyer-checklist','✅ Buyer checklist'),('methodology','🔬 How the math works')])}
<p class="g-note">{DISC}</p>
{ASOF}'''
    return article('is-refinancing-worth-it','Is Refinancing Worth It? How to Find Your Break-Even | REProforma',
        'Learn how to tell whether a mortgage refinance pays off: break-even month, closing costs, term resets and a worked example with real numbers. Free calculator included.',
        'Is Refinancing Worth It?','🔁','Find your break-even month and avoid the common traps, with a worked example.',body)

# =========================================================== 4. HOUSE HACKING
def g_hack():
    H=A['househack']; L=A['limits']; F=A['fha']
    dd,tt=EX['hack']['d'],EX['hack']['t']
    body=BYLINE+f'''
<div class="callout"><p><strong>In short:</strong> house hacking means buying a home with two to four units, living in one, and renting out the others so the tenants help pay your mortgage. It can cut your housing cost a lot, and it comes with real work and real risk.</p></div>

<h2>Why people do it</h2>
<p>Because you live in the building, you can use home-buyer financing instead of an investor loan. An FHA loan, for example, allows as little as {pc(F['minDown']*100,1)} down on a property with up to four units, as long as you live in one of them. The rent from the other units then offsets your payment. Many first-time buyers use this as a way into real estate.</p>

<h2>How lenders count the rent</h2>
<p>Lenders do not count every dollar of expected rent. This site follows a common approach:</p>
<ul>
<li><strong>Rent credit:</strong> about {H['rentCreditPct']}% of the rent from the units you do not live in can be counted as income toward qualifying. The rest is a cushion for vacancies and costs.</li>
<li><strong>The FHA self-sufficiency test (3–4 units):</strong> for three- and four-unit homes, {H['selfSufficiencyPct']}% of the market rent from <em>all</em> units must cover the full monthly payment, including the one you live in. Two-unit homes do not have this test. See the <a href="glossary#self-sufficiency-test">glossary</a>.</li>
<li><strong>Loan limits:</strong> FHA limits are higher for multi-unit homes. For 2026 the standard limits are {d(L['fhaMultiFloor']['2'])} for two units, {d(L['fhaMultiFloor']['3'])} for three and {d(L['fhaMultiFloor']['4'])} for four (more in high-cost counties).</li>
</ul>

<h2 id="estimate-rent">How to estimate the rent</h2>
<p>The rent you expect is the number the whole calculation leans on, so it is worth a few minutes of checking. No single source is perfect, so use more than one:</p>
<ul>
<li><strong>Look at similar units nearby.</strong> Search current listings for places with the same number of bedrooms, a similar condition and the same part of town. Listing sites such as Zillow and Apartments.com are a good start. Those are asking rents, so watch how long a listing stays up. A unit that sits for weeks is probably priced too high.</li>
<li><strong>Try a rent-estimate tool, but only as a starting point.</strong> Many listing and rent-data sites give an estimate, and some limit how many you can run for free. They can be far off for a specific building, so compare more than one.</li>
<li><strong>Ask a local property manager.</strong> They know what units like yours actually rent for, and many will give a rough number if you ask.</li>
<li><strong>Remember what the lender will use.</strong> For two- to four-unit loans, the appraisal includes the appraiser's own market-rent estimate, and the lender relies on that, not on your number. Treat yours as a planning figure.</li>
<li><strong>Plan with the low end.</strong> If a deal only works at the top of the range, it is risky. Try a lower rent in the calculator and see what happens to your net cost.</li>
</ul>
<p>REProforma is not paid by, and does not endorse, any of these sites or tools.</p>

<h2>Two worked examples</h2>
<p>Both use FHA with 3.5% down, an example rate of 6.75%, a 740 credit score, {d(2400)} a year for insurance, 1.1% property tax, {pc(H['vacancyPct'],0)} vacancy, {pc(H['maintPct'],0)} of the price a year for maintenance, and $150 a month of utilities you pay.</p>
{ex('What it costs to live there',[
 ['Price',d(450000),d(400000)],
 ['Down payment (3.5%)',d(dd['dp']),d(tt['dp'])],
 ['Monthly payment (loan, taxes, insurance, mortgage insurance)',d(dd['pay']['total']),d(tt['pay']['total'])],
 ['Rent you collect, after vacancy',d(dd['effRent']),d(tt['effRent'])],
 ['Maintenance and utilities you cover',d(dd['maint']+dd['utilities']),d(tt['maint']+tt['utilities'])],
 ['*Your net monthly cost',d(dd['netCost']),d(tt['netCost'])],
 ['Compared with renting a similar unit for '+d(2000),(f'{d(-dd["vsRent"])} more' if dd['vsRent']<0 else f'{d(dd["vsRent"])} less'),(f'{d(-tt["vsRent"])} more' if tt['vsRent']<0 else f'{d(tt["vsRent"])} less')],
 ['FHA self-sufficiency test','Not required',f'Pass: {d(tt["selfSufficiency"]["credit"])} of rent credit vs. {d(tt["selfSufficiency"]["payment"])} payment']],
 head=['','Duplex (2 units)','Triplex (3 units)'],
 note='Duplex: one unit rents for $2,000. Triplex: two units rent for $1,800 each and the unit you live in has a market rent of $1,800. Rents and prices are illustrative. Open the example in the calculator: <a href="index-househack'+CTA_PARAMS.get('hack','')+'">duplex</a> · <a href="index-househack'+CTA_PARAMS.get('hack3','')+'">triplex</a>.')}
<p>The triplex nearly covers its own cost, but needs more money to buy and more to manage. The duplex costs a bit more than renting but you are building equity. House hacking is not automatically cheaper than renting, so run your own numbers.</p>

<h2>What to think about before you try it</h2>
<ul>
<li><strong>You must live there.</strong> Owner-occupied financing generally requires you to move in within a set time and stay for a period, often a year. Ask your lender for the rules.</li>
<li><strong>Vacancies and repairs are yours.</strong> Keep a reserve for months with no rent and for big repairs.</li>
<li><strong>You become a landlord.</strong> Local landlord-tenant laws apply, including notice, deposits and fair-housing rules.</li>
<li><strong>Your neighbors are your tenants.</strong> Screening and managing them takes time.</li>
<li><strong>Taxes.</strong> Rental income and deductions are treated differently from owning only your home. Ask a tax professional.</li>
</ul>
{cta('index-househack','Run the numbers on a property','Enter the price, the rents and your loan. See your net monthly cost and whether a 3–4 unit passes the FHA test.','hack')}
{rel([('index-rentvsbuy','⚖️ Rent vs. Own'),('index-affordability','🏠 Home affordability'),('glossary#house-hacking','House hacking (glossary)'),('methodology','🔬 How the math works')])}
<p class="g-note">{DISC}</p>
{ASOF}'''
    return article('what-is-house-hacking','What Is House Hacking? How It Works, With Real Numbers | REProforma',
        'House hacking explained: buy a 2-4 unit home, live in one unit, rent the rest. How lenders count rent, the FHA self-sufficiency test, and worked examples.',
        'What Is House Hacking?','🏘️','Live in one unit, rent the others, and see what it really costs, with worked examples.',body)

# =========================================================== 5. METHODOLOGY
def g_method():
    F=A['fha']; P=A['pmi']; L=A['limits']; H=A['househack']; PL=A['planning']
    bands=P['ficoBands']
    sources=[('IRS — 2026 inflation adjustments','https://www.irs.gov/newsroom/irs-releases-tax-inflation-adjustments-for-tax-year-2026-including-amendments-from-the-one-big-beautiful-bill'),
             ('FHFA — 2026 conforming loan limits','https://www.fhfa.gov/news/news-release/fhfa-announces-conforming-loan-limit-values-for-2026'),
             ('HUD — 2026 FHA loan limits','https://www.hud.gov/news/hud-no-25-145'),
             ('MGIC PMI rate card','https://www.mgic.com/-/media/mi/rates/rate-cards/71-61286-rate-card-cu-bpmi-monthly.pdf?v=1'),
             ('CBRE U.S. Cap Rate Survey, H1 2026','https://www.cbre.com/insights/reports/us-cap-rate-survey-h1-2026')]
    src=''.join(f'<li><a href="{u}" target="_blank" rel="noopener">{t}</a></li>' for t,u in sources)
    body=f'''<p class="g-by">By Dhruv Pratapagiri · Reviewed {A['reviewed']}</p>
<div class="callout"><p><strong>In short:</strong> every calculator on this site runs in your browser using the formulas below. The home-buyer tools share one calculation file and one set of rates and limits, so a number means the same thing everywhere. The assumptions are reviewed each year and checked by automated tests.</p></div>
<div class="g-toc no-print"><a href="#principles">Principles</a><a href="#mortgage">Mortgage payment</a><a href="#afford">Affordability</a><a href="#insurance">Mortgage insurance</a><a href="#refi">Refinance</a><a href="#save">Down payment savings</a><a href="#hack">House hack</a><a href="#rvb">Rent vs. own</a><a href="#payoff">Payoff</a><a href="#invest">Investor tools</a><a href="#sources">Sources</a><a href="#limits">Limits</a></div>

<h2 id="principles">How the numbers are produced</h2>
<ul>
<li><strong>Your inputs are not stored on our servers.</strong> The math runs in your browser and what you type is not uploaded. We do use anonymous analytics to count visits and tool usage, and the <a href="privacy">privacy page</a> lists exactly what is sent.</li>
<li><strong>One shared engine.</strong> Affordability, Rent vs. Own, House Hack, Refinance and Save for a Down Payment use the same payment, insurance and limit functions (<code>repro-engine.js</code>), with every rate and limit kept in one file (<code>site-assumptions.js</code>).</li>
<li><strong>Dated assumptions.</strong> Pages that use them show an "Assumptions as of" line. Current stamp: <strong>{A['asOf']}</strong> (tax year 2026, 2026 loan limits).</li>
<li><strong>Tested.</strong> More than 2,600 automated checks recompute results independently and compare them with what the pages show.</li>
<li><strong>Estimates, not offers.</strong> Real quotes depend on your lender, credit file, property and date.</li>
</ul>

<h2 id="mortgage">Monthly payment</h2>
<p>Principal and interest use the standard fixed-rate amortization formula, with <code>r</code> as the monthly rate (annual rate ÷ 12), <code>n</code> as the number of monthly payments and <code>L</code> as the loan amount:</p>
<div class="formula"><code>payment = L × r ÷ (1 − (1 + r)<sup>−n</sup>)</code></div>
<p>The total housing payment adds property tax (price × annual tax rate ÷ 12), homeowners insurance (annual cost ÷ 12), HOA dues, and mortgage insurance when it applies. Loan balances are tracked month by month: each month's interest is balance × <code>r</code>, and the rest of the payment reduces the balance.</p>

<h2 id="afford">Home affordability</h2>
<p>The tool finds the <em>highest price whose full payment fits</em> inside your limits. It tests candidate prices (a bisection search), because mortgage insurance and fees change with the price. The limits are:</p>
<div class="formula">housing payment ≤ income × front-end ratio<br>housing payment + other debts ≤ income × back-end ratio</div>
<p>Ratios used: conventional {pc(A_DTI('conv','front'),0)} / {pc(A_DTI('conv','back'),0)}, FHA {pc(A_DTI('fha','front'),0)} / {pc(A_DTI('fha','back'),0)}, VA no front-end limit / {pc(A_DTI('va','back'),0)}. A price is also capped by the minimum down payment for the loan type (your down payment ÷ the minimum percent). Several price tiers are shown: a conservative 28/36 price, the standard lender limit, a stretch tier for conventional loans, and a "comfortable" price, where the payment is a chosen share of take-home pay (default 35%, with take-home estimated at {pc(PL['takeHomeShare']*100,0)} of gross unless you enter it). The comfortable price never exceeds the lender limit.</p>
<p>Cash to close adds the down payment, closing costs ({pc(PL['closingCostPct'],0)} of the price by default), {PL['prepaidInsMonths']} months of prepaid insurance and {PL['prepaidTaxMonths']} months of property-tax deposit, moving and repairs ({d(PL['movingRepairs'])}) and an emergency fund ({PL['emergencyMonths']} months of housing costs).</p>
<p><strong>Energy efficiency (optional).</strong> Utility savings = monthly bill × expected savings %. Financed upgrades are added to the loan and their extra payment is netted against the savings. The FHA energy-efficient stretch raises both ratio limits by 2 percentage points; the tool reports how much extra price that allows.</p><p><strong>Home energy upgrades.</strong> For each upgrade: net cost = cost − rebates you enter (no federal credit is assumed; the 25C and 25D credits ended for property placed in service after December 31, 2025). Savings in year <em>t</em> = year-1 savings × (1 + energy price increase)<sup>t−1</sup> × (1 − yearly output decline)<sup>t−1</sup>, and they stop when the upgrade's expected life ends. Payback is the point where running savings equal net cost. Net after N years = savings over those N years − net cost; with a loan it is savings − loan payments − the loan balance still owed. Defaults: price increase 2.0% a year (EIA residential electricity rose about 3.5% a year from 2016 to 2025, so this is cautious); solar output decline 0.5% a year (NREL median). Costs and savings are never filled in for you. Resale value, comfort, repairs and replacement cost are not counted.</p>

<h2 id="insurance">Mortgage insurance, fees and limits</h2>
<ul>
<li><strong>Conventional PMI</strong> applies above 80% loan-to-value. The rate comes from the MGIC rate card, looked up by loan-to-value band (97, 95, 90 and 85%) and credit-score band ({', '.join(str(b) for b in bands[::-1])}). Scores below {P['minScore']} trigger a warning that most conventional lenders will not approve them.</li>
<li><strong>FHA:</strong> upfront premium of {pc(F['upfront']*100,2)} of the base loan, financed into the loan. The annual premium for a 30-year loan is {pc(F['annualLong']['small'][0],2)}–{pc(F['annualLong']['small'][2],2)} for base loans up to {d(F['premiumLoanThreshold'])} and {pc(F['annualLong']['large'][0],2)}–{pc(F['annualLong']['large'][2],2)} above it, depending on loan-to-value. It lasts 11 years if loan-to-value is 90% or less at the start, and for the life of the loan otherwise. Minimum down payment is {pc(F['minDown']*100,1)} with a score of {F['minScore']}+ and {pc(F['minDownLowScore']*100,0)} for scores {F['floorScore']}–{F['minScore']-1}.</li>
<li><strong>VA:</strong> a one-time funding fee from the published table, based on first or later use and down payment (under 5%, 5–10%, 10% or more). It can be financed. There is no monthly mortgage insurance.</li>
<li><strong>Loan limits (2026):</strong> conforming {d(L['conforming'])} (high-cost ceiling {d(L['highCostCeiling'])}); FHA {d(L['fhaFloor'])}–{d(L['fhaCeiling'])} for one unit; FHA two to four units {d(L['fhaMultiFloor']['2'])}, {d(L['fhaMultiFloor']['3'])} and {d(L['fhaMultiFloor']['4'])} at the standard level. Loans over a limit are flagged.</li>
</ul>

<h2 id="refi">Refinance break-even</h2>
<p>The tool follows both loans month by month: <em>keep</em> your current loan, or <em>refinance</em> into the new one (with costs paid upfront or rolled into the balance). For every month it compares two totals: the money paid so far plus the balance still owed.</p>
<div class="formula">advantage(month) = (paid on current loan + balance still owed) − (paid on new loan + balance still owed + upfront costs)</div>
<p>The <strong>break-even month</strong> is the first month the advantage is above zero. The "at your time frame" figure reads the advantage at the horizon you set. Lifetime interest compares total interest on each loan through its final payment. The tool also flags when the new term is longer than the time you have left.</p>

<h2 id="save">Saving for a down payment</h2>
<p>Savings grow monthly: <code>savings = savings × (1 + annual return ÷ 12) + monthly contribution</code>. The target is the home price times (down payment % + closing cost %), and the price itself drifts up each month at the growth rate you choose (compounded monthly), so the goal moves while you save. The tool reports the first month savings reach the target. The "monthly amount needed" for a chosen deadline solves the same equation for the contribution, rounded up to the cent.</p>

<h2 id="hack">House hack</h2>
<ul>
<li>Rented units = total units − 1 (you live in one). Collected rent = rent × rented units × (1 − vacancy).</li>
<li>Your net monthly cost = full payment + maintenance ({pc(H['maintPct'],0)} of the price a year ÷ 12 by default) + utilities you pay − collected rent. The comparison with renting is your current rent minus that net cost.</li>
<li>Lender view: {H['rentCreditPct']}% of the rent from the other units is counted toward qualifying.</li>
<li>FHA three- and four-unit self-sufficiency test: {H['selfSufficiencyPct']}% of the market rent from all units must be at least the full payment.</li>
<li>Flags appear when the down payment is under the minimum or the loan exceeds the multi-unit FHA limit.</li>
</ul>

<h2 id="rvb">Rent vs. own</h2>
<p>For each year up to the holding period (and out to 30 years), the tool tracks both paths. <strong>Renting:</strong> rent grows at your chosen rate, plus renter's insurance; the money you did not spend on a down payment and closing costs is invested at your chosen return, and any year where owning costs more in cash than renting, the difference is invested too. <strong>Owning:</strong> the home grows at your appreciation rate; costs include loan payments, property tax on the current value, insurance, HOA, maintenance (percent of value) and PMI until the balance reaches 80% of the purchase price. The tax benefit comes from itemizing only when it beats the standard deduction, using the 2026 standard deduction, SALT cap and brackets in the assumptions file. At the end, net worth is compared with selling costs (5.5% of the sale price by default) counted against owning, and the break-even year is the first year owning comes out ahead after selling costs.</p>

<h2 id="payoff">Mortgage payoff</h2>
<p>The schedule is rebuilt month by month with your extra monthly payment, extra yearly payment and one-time lump sum. A bi-weekly option adds one extra monthly payment per year (the standard payment ÷ 12 each month). The regular payment is calculated from the original loan and term, so paying extra shortens the term instead of lowering the payment. The "pay off early vs. invest the extra" comparison puts both choices on the same finish date, your original payoff date: one pays the loan off sooner and then invests the freed-up payment; the other keeps the loan and invests the extra every month at the return you enter.</p>

<h2 id="invest">Investor tools (multifamily, commercial/NNN, land)</h2>
<ul>
<li><strong>NOI</strong> = effective gross income − operating expenses. <strong>Cap rate</strong> = NOI ÷ price (going-in) and <strong>exit price</strong> = NOI in the exit year ÷ exit cap rate, less selling costs.</li>
<li><strong>DSCR</strong> = NOI ÷ annual debt service. <strong>Debt yield</strong> = NOI ÷ loan amount. Break-even occupancy is the occupancy at which income covers expenses and debt service.</li>
<li><strong>Levered and unlevered IRR</strong> come from yearly cash flows: the first is the equity invested (negative), then each year's cash flow, with sale proceeds (after selling costs and loan payoff) added in the last year. The rate is found by bisection, polished with Newton's method. <strong>Equity multiple</strong> = total cash returned ÷ equity invested.</li>
<li><strong>Sensitivity tables</strong> re-run the same model with a different exit cap, rent growth, expense growth or vacancy.</li>
<li>The land tool runs the same IRR and equity-multiple math on a development schedule of costs and sales. Market inputs such as cap rates are yours to set; the CBRE survey linked below is one reference for them.</li>
</ul>

<h2 id="sources">Sources and updates</h2>
<ul>{src}</ul>
<p>Rates, limits and tax figures are reviewed every November, or sooner when a source changes. After each change the full test suite is re-run. The page footer on each home-buyer tool shows the "Assumptions as of" date.</p>
{ASOF}

<h2 id="limits">What these tools cannot do</h2>
<ul>
<li>They are not a loan offer, an appraisal, tax advice or legal advice.</li>
<li>Interest rates, fees, mortgage insurance and eligibility depend on your lender. Use the Loan Estimate you receive to compare real offers.</li>
<li>Tax results use simplified rules and assume the filing status and bracket you choose.</li>
<li>Investor results are only as good as the rents, costs and exit assumptions you enter.</li>
</ul>
<p>Found an error or a formula that looks wrong? Please tell me through the <a href="about">About page</a>. I would rather fix it than leave it.</p>
{rel([('how-much-house-can-i-afford','How much house can I afford?'),('fha-vs-conventional-loan','FHA vs. conventional'),('is-refinancing-worth-it','Is refinancing worth it?'),('what-is-house-hacking','What is house hacking?')])}'''
    return article('methodology','Methodology: How REProforma Calculates Everything | REProforma',
        'The formulas, assumptions and sources behind every REProforma calculator: payments, affordability, insurance, refinance, house hacking, rent vs. own, investor returns.',
        'Methodology','🔬','The formulas, assumptions and sources behind every calculator on this site.',body)

def build():
    return {'how-much-house-can-i-afford.html':g_afford(),'fha-vs-conventional-loan.html':g_fha(),
            'is-refinancing-worth-it.html':g_refi(),'what-is-house-hacking.html':g_hack(),'methodology.html':g_method()}

if __name__=='__main__':
    for n,h in build().items():
        open(os.path.join(ROOT,n),'w').write(h); print('wrote',n,len(h))
