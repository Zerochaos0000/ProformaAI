Run before every upload:
  node tests/run-tests.js          # math: engine vs published tables + independent formulas (no install needed)
  python3 tests/page-tests.py      # all 21 pages in a real browser (needs: pip install playwright; chart.js + xlsx copies in /tmp/cdn)
  python3 tests/payoff-tests.py    # Mortgage Payoff vs an independent Python model (goal mode, invest comparison)
  python3 tests/rentvsbuy-tests.py # Rent vs Own PMI-by-credit-score + selling-cost input
  python3 tests/hero-tests.py      # homepage hero: home-buyer row, tab toggle, sample-card math
  python3 tests/align-audit.py     # every input row in all 10 tools: paired boxes must sit at the same height
  python3 tests/site-audit.py      # whole site: links, assets, anchors, sitemap; all tools Demo + every tab + Excel export; NaN scan; mobile overflow

  python3 tests/newcalc-tests.py   # House Hack, Refinance, Save-for-down-payment pages vs independent math
  python3 tests/learn-tests.py     # first-time buyer checklist (progress, persistence, links) + glossary (search, filters, links)
  python3 tests/summary-tests.py   # Affordability one-page lender summary prints on exactly 1 page (PDF render)
  python3 tests/ga-tests.py        # GA4 events on the 3 new calculators + summary_printed (stubbed gtag, no-gtag safety)
  python3 tests/green-tests.py     # Affordability energy card: savings/EEM math, FHA 2-point stretch, VA/FHA caps, green_calc events
  python3 tests/share-tests.py     # shareable results links on the 6 home-buyer tools: round trip, events, junk hash, guide deep links match guide numbers
  python3 tests/guides-tests.py    # 4 home-buyer guides + Methodology: fresh vs engine, links, JSON-LD, menus, figures, mobile
  python3 tests/font-tests.py      # typography: one font family, same footer/nav sizes everywhere, tool pages (h1 24, labels 11, hints 11) and reading pages (h1 40, h2 24) each consistent

mobile-audit.py  - opens every page at 360/390/430/768px; fails on sideways overflow. Run: python3 tests/mobile-audit.py (last line should say 0).
