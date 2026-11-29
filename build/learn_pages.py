import sys,os,json,html
sys.path.insert(0,os.path.dirname(__file__))
from shell import page, ROOT

# ============================ CHECKLIST ============================
PHASES=[
 ("1","Get your money ready","💰",[
  ("pull-credit","Check your credit reports","Get your free reports from all three bureaus at <a href=\"https://www.annualcreditreport.com/\" target=\"_blank\" rel=\"noopener\">AnnualCreditReport.com</a> (the official free site) and dispute any errors. Your score affects your rate and mortgage insurance cost."),
  ("budget","Work out a monthly budget you're comfortable with","Lenders will tell you the most they'll lend. You decide what you can comfortably pay. Try the <a href=\"index-affordability\">Home Affordability tool</a>."),
  ("debts","Avoid new debt until after closing","Don't open credit cards, finance a car or make big purchases before closing. New debt can change your approval."),
  ("down","Decide how much you'll put down and start saving","You may not need 20%. Try the <a href=\"index-savedown\">down payment savings calculator</a> to see how long it takes."),
  ("reserve","Plan cash for closing costs and a cushion","Budget for closing costs (often 2–5% of the price), moving, and repairs, and keep an emergency fund after closing."),
  ("docs","Gather paperwork lenders ask for","Typically: recent pay stubs, W-2s or tax returns for 2 years, recent bank statements, photo ID and a list of debts. Self-employed buyers usually need more.")]),
 ("2","Learn the programs and get help","🎓",[
  ("counsel","Consider a HUD-approved housing counselor","Counselors give low-cost or free, unbiased advice. Find one through the <a href=\"https://www.consumerfinance.gov/find-a-housing-counselor/\" target=\"_blank\" rel=\"noopener\">CFPB's find-a-housing-counselor tool</a>."),
  ("hfa","Look up your state's down payment assistance","Every state has a housing finance agency, many with grants, loans or lower rates for first-time buyers. Start at the <a href=\"https://www.ncsha.org/?p=1229\" target=\"_blank\" rel=\"noopener\">NCSHA state HFA directory</a>, and see <a href=\"https://dpaone.freddiemac.com/\" target=\"_blank\" rel=\"noopener\">Freddie Mac's DPA One</a> to search programs. Income, price and credit limits apply."),
  ("loantypes","Compare loan types","Conventional, FHA, VA (for eligible veterans and service members) and USDA (certain rural areas) each have different down payments, insurance and credit rules. See the <a href=\"glossary\">glossary</a> and the <a href=\"https://www.consumerfinance.gov/owning-a-home/\" target=\"_blank\" rel=\"noopener\">CFPB Owning a Home guide</a>."),
  ("course","Ask whether a homebuyer education course is required","Some assistance programs and loan types require one. Your counselor or lender can tell you.")]),
 ("3","Get pre-approved and find a home","🔎",[
  ("shop-lenders","Compare offers from at least 3 lenders","Rates and fees vary. Ask each for a Loan Estimate on the same day so you can compare them side by side."),
  ("preapproval","Get a pre-approval letter","A pre-approval is based on your documents, not just what you tell the lender, so it carries more weight with sellers than a pre-qualification."),
  ("agent","Choose a buyer's agent","Interview more than one. Ask how they're paid and get any agreement in writing. Compensation terms are negotiable."),
  ("wants","List your must-haves and nice-to-haves","Commute, schools, size, condition and total monthly costs. Keep your budget as the limit, not the pre-approval amount."),
  ("tour","Tour homes and compare true monthly costs","Look at property tax, insurance, HOA fees and utilities — not just the listing price. Run the numbers in the <a href=\"index-affordability\">Affordability tool</a>."),
  ("rentbuy","Check that buying beats renting for how long you'll stay","Buying usually pays off over several years. Compare with the <a href=\"index-rentvsbuy\">Rent vs. Own calculator</a>."),
  ("househack","Optional: consider a 2–4 unit home","Renting out other units can offset your payment. See the <a href=\"index-househack\">House Hack Calculator</a>.")]),
 ("4","Make an offer and protect yourself","📝",[
  ("offer","Decide your offer price, earnest money and terms","Your agent can pull recent comparable sales. Earnest money is a deposit that shows you're serious; read when you could lose it."),
  ("contingencies","Understand your contingencies","Inspection, financing and appraisal contingencies let you renegotiate or walk away under certain conditions. Waiving them adds risk."),
  ("inspect","Get a home inspection","Hire your own inspector and attend if you can. Consider extra inspections (sewer line, radon, roof, pests) based on the home."),
  ("appraisal","Expect an appraisal","Your lender orders it. If it comes in below the price, you may need to renegotiate, pay the gap or walk away if you have that protection."),
  ("insurance","Shop for homeowners insurance","Get quotes before you commit. Cost varies by location and condition, and some areas need flood or other coverage. Your lender will require proof of insurance.")]),
 ("5","Close the loan","🔑",[
  ("underwrite","Respond to lender requests quickly","Underwriting may ask for more documents. Don't change jobs, move money around or take on credit without talking to your lender first."),
  ("cd","Review your Closing Disclosure","You must receive it at least 3 business days before closing. Compare it with your Loan Estimate and ask about any fee increases."),
  ("wire","Verify wiring instructions by phone","Wire fraud is common at closing. Before sending money, call your title or escrow company at a number you already know — never one from an email — to confirm the instructions."),
  ("walkthrough","Do a final walkthrough","Typically 24 hours before closing. Confirm agreed repairs were made and nothing has changed."),
  ("cash","Bring your funds and ID to closing","Use a cashier's check or a verified wire as instructed. Bring a government photo ID."),
  ("sign","Sign, get the keys, and keep copies","Keep your closing documents in a safe place. You'll need them for taxes and future refinancing.")]),
 ("6","After you move in","🏡",[
  ("escrow","Understand your payment and escrow","Your monthly payment may include taxes and insurance held in escrow. Expect it to change when those costs change."),
  ("emerg","Build your repair and emergency fund","Many owners set aside about 1% of the home's value a year for maintenance, and more for older homes."),
  ("tax","Keep records for taxes","Save your Closing Disclosure and receipts for improvements. Ask a tax professional what applies to you."),
  ("autopay","Set up payments and mark key dates","Set up automatic payments, track when your property tax bills are due, and renew insurance on time."),
  ("refi","Revisit your loan if rates drop","If rates fall, test it with the <a href=\"index-refinance\">refinance break-even calculator</a>. Paying extra? See the <a href=\"index-mortgage-payoff\">mortgage payoff tool</a>.")]),
]

def checklist_body():
    parts=[]
    for num,title,icon,items in PHASES:
        li=''.join(f'''<label class="ck" for="c-{k}"><input type="checkbox" id="c-{k}" data-k="{k}"><span class="ckb"></span><span class="ckt"><strong>{t}</strong><em>{d}</em></span></label>''' for k,t,d in items)
        parts.append(f'''<section class="card ph" data-ph="{num}"><div class="ch"><div class="ci" style="background:#dbeafe;">{icon}</div><span class="ct">{num}. {title}</span><span class="phc" id="phc{num}"></span></div>{li}</section>''')
    return '''
<div class="wrap" style="padding:22px 16px 40px;max-width:860px;">
  <div class="card no-print" style="margin-bottom:16px;">
    <div style="display:flex;justify-content:space-between;align-items:center;font-size:13px;font-weight:600;margin-bottom:8px;"><span id="pgl">0 of 0 done</span><span id="pgp">0%</span></div>
    <div style="height:10px;background:#e2e8f0;border-radius:99px;overflow:hidden;"><div id="pgb" style="height:100%;width:0;background:linear-gradient(90deg,#0043ce,#16a34a);transition:width .25s;"></div></div>
    <div style="display:flex;gap:8px;margin-top:12px;"><button class="btn-o" onclick="resetAll()">↺ Reset</button><button class="btn-o" onclick="window.print()">🖨 Print checklist</button></div>
    <p class="hint" style="margin-top:8px;">Your checkmarks are saved in this browser only (nothing is sent anywhere). If your browser blocks saving, the list still works until you close the page.</p>
  </div>
  '''+'\n  '.join(parts)+'''
  <div class="card">
    <div class="flag info" style="margin-top:0;">General information only — not legal, tax or financial advice. Programs, limits and rules differ by state, lender and loan type and change often. Confirm details with your lender, a HUD-approved housing counselor, and the official sources linked above.</div>
    <div data-asof-block style="font-size:11px;color:#94a3b8;line-height:1.6;margin:12px 0 4px;"></div>
    <div class="next-links no-print"><a href="index-affordability">What can I afford? →</a><a href="index-savedown">Save for the down payment →</a><a href="index-househack">House hack calculator →</a><a href="glossary">Glossary →</a></div>
  </div>
</div>'''

CK_CSS='''<style>
.ph{margin-bottom:16px;}
.phc{margin-left:auto;font-size:11px;font-weight:700;color:#64748b;background:#f1f5f9;border-radius:99px;padding:2px 9px;}
.ck{display:flex;gap:12px;align-items:flex-start;padding:11px 4px;border-top:1px solid #f1f5f9;cursor:pointer;}
.ck:first-of-type{border-top:0;}
.ck input{position:absolute;opacity:0;width:1px;height:1px;}
.ckb{flex:0 0 22px;height:22px;border:2px solid #94a3b8;border-radius:6px;margin-top:1px;background:#fff;position:relative;transition:all .15s;}
.ck input:focus-visible+.ckb{outline:3px solid #93c5fd;outline-offset:2px;}
.ck input:checked+.ckb{background:#16a34a;border-color:#16a34a;}
.ck input:checked+.ckb:after{content:"";position:absolute;left:6px;top:2px;width:5px;height:10px;border:solid #fff;border-width:0 2.5px 2.5px 0;transform:rotate(45deg);}
.ckt{display:block;font-size:14px;color:#1e293b;line-height:1.4;}
.ckt em{display:block;font-style:normal;font-size:12.5px;color:#64748b;line-height:1.6;margin-top:3px;}
.ckt a{color:#0043ce;font-weight:600;}
.ck input:checked~.ckt strong{color:#64748b;text-decoration:line-through;}
@media print{.ck{break-inside:avoid;}.ckt em{color:#334155;}.ckb{border-color:#000;}}
</style>'''

CK_JS='''<script src="site-assumptions.js"></script>
<script>
const KEY='reproforma.ftb.checklist.v1';
const boxes=[...document.querySelectorAll('.ck input')];
let saved={};
try{saved=JSON.parse(localStorage.getItem(KEY)||'{}')||{};}catch(e){saved={};}
function save(){const o={};boxes.forEach(b=>{if(b.checked)o[b.dataset.k]=1});try{localStorage.setItem(KEY,JSON.stringify(o));}catch(e){}}
function prog(){
  const d=boxes.filter(b=>b.checked).length,t=boxes.length;
  document.getElementById('pgl').textContent=d+' of '+t+' done';
  document.getElementById('pgp').textContent=Math.round(d/t*100)+'%';
  document.getElementById('pgb').style.width=(d/t*100)+'%';
  document.querySelectorAll('.ph').forEach(s=>{const bs=[...s.querySelectorAll('input')];document.getElementById('phc'+s.dataset.ph).textContent=bs.filter(b=>b.checked).length+'/'+bs.length;});
}
boxes.forEach(b=>{b.checked=!!saved[b.dataset.k];b.addEventListener('change',()=>{save();prog();});});
function loadDemo(){boxes.forEach((b,i)=>b.checked=i<8);save();prog();}
function resetAll(){boxes.forEach(b=>b.checked=false);save();prog();}
prog();
</script>'''

# ============================ GLOSSARY ============================
G=[
("Adjustable-rate mortgage (ARM)","Loans","A mortgage whose interest rate can change after an initial fixed period (for example, a 5/1 ARM is fixed for 5 years, then adjusts yearly). Your payment can go up or down.",None),
("Amortization","Loans","Paying a loan off in regular payments. Early payments are mostly interest; over time more goes to principal.","index-mortgage-payoff|See it in the Mortgage Payoff tool"),
("Appraisal","Buying","An estimate of a home's value by a licensed appraiser, usually ordered by your lender. The loan is based on the lower of the price or the appraised value.",None),
("APR (annual percentage rate)","Loans","The yearly cost of a loan including some fees, shown as a percentage. It lets you compare loans better than the interest rate alone.",None),
("Cap rate","Investing","Net operating income divided by a property's price or value. A quick way to compare income properties, ignoring financing.","index-multifamily|Multifamily tool"),
("Cash-on-cash return","Investing","Yearly cash flow divided by the cash you actually put in. It shows the return on your own money.","index-multifamily|Multifamily tool"),
("Cash flow","Investing","Money left each month or year after paying operating costs and the mortgage.",None),
("Closing costs","Buying","Fees paid at closing — lender, title, appraisal, recording and prepaid items. Often about 2–5% of the price.","index-affordability|Estimate them in Affordability"),
("Closing Disclosure","Buying","A form your lender must give you at least 3 business days before closing with your final loan terms and costs. Compare it with your Loan Estimate.","first-time-buyer-checklist|Home buyer checklist"),
("Conforming loan","Loans","A conventional loan within the size limits set each year by FHFA and eligible to be bought by Fannie Mae or Freddie Mac. The baseline limit for one-unit homes is <span data-conf></span> in 2026 (higher in some costly counties).",None),
("Contingency","Buying","A condition in the contract that lets you back out or renegotiate, such as a home inspection, financing or appraisal contingency.",None),
("Conventional loan","Loans","A mortgage not backed by a government agency. Usually needs mortgage insurance if you put down less than 20%.",None),
("Credit score","Buying","A number summarizing your credit history. Higher scores usually mean lower rates and lower mortgage insurance.",None),
("Debt service coverage ratio (DSCR)","Investing","Net operating income divided by yearly loan payments. Lenders on income properties often want 1.20 or higher.","index-multifamily|Multifamily tool"),
("Debt-to-income ratio (DTI)","Buying","Your monthly debt payments divided by your gross monthly income. Lenders use it to decide how much you can borrow.","index-affordability|Affordability tool"),
("Down payment","Buying","The part of the price you pay up front. The rest is the mortgage.","index-savedown|Time to save"),
("Earnest money","Buying","A deposit you put down when your offer is accepted to show good faith. It's usually credited toward your costs at closing.",None),
("Equity","Buying","What you own: the home's value minus what you owe on it.",None),
("Escrow","Buying","A neutral account where money is held. Lenders often collect property tax and insurance with your payment and pay those bills from escrow for you.",None),
("FHA loan","Loans","A mortgage insured by the Federal Housing Administration. Allows as little as 3.5% down with a 580+ credit score, with upfront and yearly mortgage insurance premiums.","index-affordability|Affordability tool"),
("Fixed-rate mortgage","Loans","A mortgage whose interest rate stays the same for the whole term.",None),
("Gross rent multiplier (GRM)","Investing","Price divided by yearly gross rent. A quick, rough way to compare rental properties.",None),
("HOA (homeowners association)","Buying","A group that manages a community and charges dues. Dues count toward your monthly housing cost.",None),
("Home inspection","Buying","A hired inspector's review of a home's condition. Different from an appraisal, which is about value.",None),
("House hacking","Investing","Buying a 2–4 unit home, living in one unit and renting the others to lower your housing cost.","index-househack|House Hack Calculator"),
("Interest rate","Loans","The percentage a lender charges for borrowing, before fees.",None),
("Internal rate of return (IRR)","Investing","A yearly return figure that accounts for the timing of all cash in and out, including the sale.",None),
("Jumbo loan","Loans","A mortgage larger than the conforming limit. It often has stricter requirements.",None),
("Loan estimate","Buying","A standard 3-page form lenders must give you within 3 business days of applying, showing rate, payment and costs. Use it to compare lenders.",None),
("Loan-to-value ratio (LTV)","Loans","Your loan divided by the home's value. A 95% LTV means you're borrowing 95% and putting down 5%.",None),
("Mortgage insurance (PMI or MIP)","Loans","Insurance that protects the lender if you stop paying. Conventional loans call it PMI; FHA loans call it MIP. It's usually required with less than 20% down.","index-rentvsbuy|Rent vs. Own tool"),
("Net operating income (NOI)","Investing","A property's income minus operating expenses, before mortgage payments and taxes on income.","index-multifamily|Multifamily tool"),
("Pre-approval","Buying","A lender's written estimate of what you can borrow, based on checked documents. Stronger than pre-qualification.",None),
("Points (discount points)","Loans","Fees paid up front to lower your interest rate. One point is 1% of the loan.",None),
("Principal","Loans","The amount you borrowed, not counting interest.",None),
("Property tax","Buying","A yearly tax charged by your local government, usually a percentage of assessed value. Rates vary widely by location.",None),
("Refinance","Loans","Replacing your mortgage with a new one, usually to lower the rate or change the term. It costs money, so check the break-even.","index-refinance|Refinance Break-Even"),
("Self-sufficiency test","Investing","For FHA loans on 3–4 unit homes: 75% of the market rent from all units must cover the full monthly payment.","index-househack|House Hack Calculator"),
("Title insurance","Buying","Insurance that protects you and your lender if someone later challenges ownership of the property.",None),
("Underwriting","Buying","The lender's review of your finances, the loan and the home before final approval.",None),
("VA loan","Loans","A mortgage backed by the Department of Veterans Affairs for eligible veterans and service members, often with no down payment and no monthly mortgage insurance, but with a funding fee.",None),
("Vacancy rate","Investing","The share of rental income lost to empty units or unpaid rent.",None),
]
G.sort(key=lambda t:t[0].lower())

def glossary_body():
    letters=sorted({t[0][0].upper() for t in G})
    nav=''.join(f'<a href="#L{l}" class="gl">{l}</a>' for l in letters)
    cats=['All','Buying','Loans','Investing']
    chips=''.join(f'<button type="button" class="chip{" on" if c=="All" else ""}" data-cat="{c}" onclick="setCat(\'{c}\')">{c}</button>' for c in cats)
    out=[];cur=None
    for term,cat,defn,link in G:
        L=term[0].upper()
        if L!=cur:
            if cur: out.append('</div>')
            out.append(f'<div class="gsec" id="L{L}"><div class="gh">{L}</div>'); cur=L
        slug=''.join(ch.lower() if ch.isalnum() else '-' for ch in term).strip('-')
        lk=''
        if link:
            h,txt=link.split('|'); lk=f' <a class="gtl no-print" href="{h}">{txt} →</a>'
        out.append(f'<div class="gt" id="{slug}" data-cat="{cat}" data-txt="{html.escape((term+" "+defn).lower())}"><dt>{term} <span class="gc">{cat}</span></dt><dd>{defn}{lk}</dd></div>')
    out.append('</div>')
    return f'''
<div class="wrap" style="padding:22px 16px 40px;max-width:860px;">
  <div class="card no-print" style="margin-bottom:16px;">
    <input class="inp" id="q" type="search" placeholder="Search terms (e.g. escrow, PMI, cap rate)…" oninput="filt()" aria-label="Search the glossary">
    <div style="margin-top:10px;">{chips}</div>
    <div class="gnav">{nav}</div>
  </div>
  <div class="card"><dl id="gl">{''.join(out)}</dl><p id="none" class="hint" style="display:none;">No matching terms.</p></div>
  <div class="card" style="margin-top:16px;"><div class="flag info" style="margin-top:0;">Plain-English explanations for general information, not legal or financial advice. Definitions and limits can differ by lender and loan program.</div>
  <div data-asof-block style="font-size:11px;color:#94a3b8;line-height:1.6;margin:12px 0 4px;"></div>
  <div class="next-links no-print"><a href="first-time-buyer-checklist">Home buyer checklist →</a><a href="index-affordability">What can I afford? →</a><a href="index-multifamily">Multifamily tool →</a></div></div>
</div>'''

GL_CSS='''<style>
.gnav{display:flex;flex-wrap:wrap;gap:4px;margin-top:12px;}
.gl{display:inline-block;min-width:26px;text-align:center;padding:3px 6px;border-radius:6px;background:#f1f5f9;color:#0043ce;font-size:12px;font-weight:700;text-decoration:none;}
.gl:hover{background:#dbeafe;}
.chip.on{background:#0043ce;color:#fff;border-color:#0043ce;}
.gh{font-size:20px;font-weight:800;color:#0043ce;border-bottom:2px solid #e2e8f0;padding:14px 0 4px;margin-bottom:4px;}
.gt{padding:10px 0;border-bottom:1px solid #f1f5f9;scroll-margin-top:80px;}
.gt dt{font-size:14.5px;font-weight:700;color:#1e293b;}
.gt dd{font-size:13px;color:#475569;line-height:1.65;margin:3px 0 0;}
.gc{font-size:10px;font-weight:700;text-transform:uppercase;letter-spacing:.05em;color:#64748b;background:#f1f5f9;border-radius:99px;padding:1px 7px;margin-left:6px;vertical-align:middle;}
.gtl{color:#0043ce;font-weight:600;font-size:12px;white-space:nowrap;}
.gt:target{background:#fffbeb;}
</style>'''

GL_JS='''<script src="site-assumptions.js"></script>
<script>
document.querySelectorAll('[data-conf]').forEach(e=>e.textContent='$'+window.REPRO_ASSUMPTIONS.limits.conforming.toLocaleString('en-US'));
let cat='All';
function setCat(c){cat=c;document.querySelectorAll('.chip[data-cat]').forEach(b=>b.classList.toggle('on',b.dataset.cat===c));filt();}
function filt(){
  const q=document.getElementById('q').value.trim().toLowerCase();let n=0;
  document.querySelectorAll('.gt').forEach(t=>{const ok=(cat==='All'||t.dataset.cat===cat)&&(!q||t.dataset.txt.includes(q));t.style.display=ok?'':'none';if(ok)n++;});
  document.querySelectorAll('.gsec').forEach(s=>{s.style.display=[...s.querySelectorAll('.gt')].some(t=>t.style.display!=='none')?'':'none';});
  document.getElementById('none').style.display=n?'none':'';
}
function loadDemo(){document.getElementById('q').value='pmi';filt();}
function resetAll(){document.getElementById('q').value='';setCat('All');}
</script>'''

OTHER=('Home-buyer tools',[('index-affordability','🏠 Home Affordability'),('index-rentvsbuy','⚖️ Rent vs. Own'),('index-savedown','🎯 Save for a Down Payment'),('index-househack','🏘️ House Hack Calculator'),('index-refinance','🔁 Refinance Break-Even')])

def build():
    return {
     'first-time-buyer-checklist.html':page(slug='first-time-buyer-checklist',title='First-Time Home Buyer Checklist — Step by Step | REProforma',
        desc='Free interactive first-time home buyer checklist: credit, savings, assistance programs, pre-approval, offer, inspection, closing day and after you move in. Progress saves in your browser.',
        h1='First-Time Home Buyer Checklist',icon='✅',tagline='Six phases from getting your money ready to life after closing. Tick items off as you go — your progress is saved in this browser.',
        section='learn',buttons=False,body=checklist_body(),script=CK_JS,other=OTHER,extra_head=CK_CSS,jsonld_type='WebPage'),
     'glossary.html':page(slug='glossary',title='Real Estate & Mortgage Glossary — Plain-English Terms | REProforma',
        desc='Plain-English glossary of home-buying, mortgage and real estate investing terms: escrow, PMI, DTI, cap rate, DSCR, FHA, refinance and more.',
        h1='Real Estate Glossary',icon='📖',tagline='Home-buying, mortgage and investing terms in plain English. Search or browse by letter.',
        section='learn',buttons=False,body=glossary_body(),script=GL_JS,other=OTHER,extra_head=GL_CSS,jsonld_type='WebPage'),
    }
if __name__=='__main__':
    for n,h in build().items():
        open(os.path.join(ROOT,n),'w').write(h); print('wrote',n,len(h))
