# REProforma — GA4 Event Reference
*Updated for all 10 tools. Measurement ID: G-LH8SQ9TVZ8*

All 10 calculator tools use consistent event names. Every tool uses the same `gaEvent(action, params)` helper (`gtag('event', action, params)` under the hood, silently no-ops if `gtag` isn't loaded).

## Events fired by every tool

| Event | Fires when | Params |
|---|---|---|
| `calculate` | Every time Calculate is clicked, unconditionally | `{tool: '<tool_name>'}` |
| `demo_loaded` | Demo button clicked | `{tool: '<tool_name>'}` |
| `deal_saved` | Save Deal confirmed | `{tool: '<tool_name>'}` |
| `green_calc` | **Only** fires alongside `calculate` when at least one green/ESG field was actually used (not on every calc) | Tool-specific, see below |

`tool` values (10): `commercial_nnn`, `multifamily`, `land_development`, `affordability`, `rent_vs_buy`, `mortgage_payoff`, `house_hack`, `refinance`, `save_down_payment`, `home_energy_upgrades`

## The three newest tools (House Hack, Refinance, Save for a Down Payment)

These update live as you type and have no Calculate button, so their events work a little differently:

| Event | Fires when | Params |
|---|---|---|
| `calculate` | The person stops editing for 1.5 seconds **and** a valid result is showing. One event per settled change, not per keystroke. Partial or invalid inputs never fire it. | `{tool, method:'manual'}` (`'shared'` for the moment a shared link is opened) |
| `demo_loaded` | Demo button clicked | `{tool}` |
| `calculate` (demo) | Fires together with `demo_loaded` | `{tool, method:'demo'}` |

Not wired on these three: `deal_saved` (they have no Save Deal button) and `green_calc` / `leed_estimate_applied` (no green features). Filter on `method` to separate real use (`manual`) from demo clicks (`demo`) and opened shared links (`shared`); Land Development uses the same `method` param.

## Other events

| Event | Fires when | Params |
|---|---|---|
| `summary_printed` | "One-page summary" clicked in Home Affordability and a summary was generated | `{tool:'affordability'}` |
| `share_link_copied` | "🔗 Copy link" clicked on one of the six home-buyer tools (Affordability, Rent vs. Own, Mortgage Payoff, House Hack, Refinance, Save for a Down Payment) | `{tool}` |
| `share_link_opened` | A page was opened from a shared link and the numbers were restored | `{tool}` |
| `contact_click` | An email link in the About page's "Let's talk" section is clicked (replaces the old contact form's `form_submit`) | `{topic: 'general' \| 'tool_feedback' \| 'bug_report' \| 'feature_request' \| 'business'}` |

## `green_calc` parameters by tool

**Commercial/NNN & Multifamily**
```
{
  tool, cert (e.g. "leed_gold"), green_financing (bool),
  utility_savings ($), climate_risk_tier ("low"/"moderate"/"high"/"veryhigh")
}
```

**Home Affordability**
```
{ tool, method ('manual' | 'demo'), eem_used (bool), utility_savings_mo ($), green_boost ($) }
```
Fires only when the Energy Efficiency card was used (a utility bill and savings %, upgrades to finance, or the FHA energy-efficient-home box). `eem_used` is true when upgrades were entered or the FHA stretch box was checked. `green_boost` is the actual dollar increase in max home price from the FHA 2-point ratio stretch (0 for other loans, or when the down payment is the limit). Filter `method = manual` to leave out Demo clicks and shared-link opens.

**Land Development**
```
{ tool, canopy_pct (%), green_lot_premium_pct (%), green_infra_cost ($) }
```

**Rent vs. Buy**
```
{ tool, green_home_used (bool), utility_reduction_pct (%), util_rent_mo ($), util_own_mo ($) }
```

**Mortgage Payoff**
```
{ tool, green_savings_redirected ($), interest_saved ($), months_saved }
```

## Commercial/NNN & Multifamily only

| Event | Fires when | Params |
|---|---|---|
| `leed_estimate_applied` | "Apply This Level to Green Certification" clicked successfully | `{tool, level, points}` |

## How to actually use this in GA4

Once this is live for a few weeks, the queries that answer Maya's "collect evidence, not activities" ask:

- **% of users who modeled a green scenario** = count of unique users triggering `green_calc` ÷ count of unique users triggering `calculate` (restrict `calculate` to the six tools that have green features, i.e. exclude `house_hack`, `refinance`, `save_down_payment`, `home_energy_upgrades`, or the percentage will be diluted)
- **Aggregate utility savings modeled** = sum of `utility_savings` / `green_boost` / `utility_savings_mo` across all `green_calc` events
- **LEED estimator adoption** = count of `leed_estimate_applied` ÷ count of `green_calc` events on those two tools
- **Which tool drives the most green engagement** = breakdown of `green_calc` by `tool` parameter

In GA4: **Reports → Engagement → Events** to see raw counts, or build a free-form **Exploration** report using `green_calc` as the event and the params above as breakdown dimensions (GA4 auto-registers custom event parameters as dimensions once they've fired at least once in production — may take a few hours after first real user interaction).

## What this doesn't cover yet

No event fires for the LEED point *estimator inputs themselves* (typing into individual category fields) — only when a level is actually *applied*. This is deliberate: tracking every keystroke would be noisy; tracking the moment someone commits to a certification level is the meaningful signal.

## Shared links

The numbers in a shared link sit after the `#` in the URL, so they are never sent to any server. The GA4 config on every page now sends `page_location` without the `#` part, so the numbers also never reach Analytics. Useful ratio: `share_link_opened` ÷ `share_link_copied` shows how often shared links get used.

## Check before you publish (as of this update)

The tool pages in the latest site package were checked directly. What they actually contain:

- **House Hack, Refinance, Save for a Down Payment:** `calculate` and `demo_loaded` are wired and tested (`tests/ga-tests.py`).
- **Home Affordability:** `calculate`, `demo_loaded`, `deal_saved`, `green_calc` and `summary_printed` are wired, together with the Energy Efficiency card (utility savings, Energy Efficient Mortgage upgrade financing, FHA 2-point ratio stretch). Tested in `tests/green-tests.py`.
- **Land Development:** `calculate`, `demo_loaded`, `deal_saved` are wired.
- **Multifamily, Commercial/NNN, Rent vs. Own, Mortgage Payoff:** no GA event code was found. The LEED estimator, green financing, climate-risk and canopy features described in the sections above are not in these pages either. The sections above describe the intended design for them; do not rely on those events until the features are built.
- The `green_calc` parameters listed above for Commercial/NNN, Multifamily, Land Development, Rent vs. Buy and Mortgage Payoff are **not live yet**. Only the Home Affordability version is.
