# REProforma — GA4 Event Reference
*Added: this session. Measurement ID: G-LH8SQ9TVZ8*

All 6 calculator tools now fire consistent events. Every tool uses the same `gaEvent(action, params)` helper (`gtag('event', action, params)` under the hood, silently no-ops if `gtag` isn't loaded).

## Events fired by every tool

| Event | Fires when | Params |
|---|---|---|
| `calculate` | Every time Calculate is clicked, unconditionally | `{tool: '<tool_name>'}` |
| `demo_loaded` | Demo button clicked | `{tool: '<tool_name>'}` |
| `deal_saved` | Save Deal confirmed | `{tool: '<tool_name>'}` |
| `green_calc` | **Only** fires alongside `calculate` when at least one green/ESG field was actually used (not on every calc) | Tool-specific, see below |

`tool` values: `commercial_nnn`, `multifamily`, `affordability`, `land_development`, `rent_vs_buy`, `mortgage_payoff`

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
{ tool, eem_used (bool), utility_savings_mo ($), green_boost ($) }
```
`green_boost` is the actual dollar increase in max home price — this is the single most citable number from the whole feature set.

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

- **% of users who modeled a green scenario** = count of unique users triggering `green_calc` ÷ count of unique users triggering `calculate`
- **Aggregate utility savings modeled** = sum of `utility_savings` / `green_boost` / `utility_savings_mo` across all `green_calc` events
- **LEED estimator adoption** = count of `leed_estimate_applied` ÷ count of `green_calc` events on those two tools
- **Which tool drives the most green engagement** = breakdown of `green_calc` by `tool` parameter

In GA4: **Reports → Engagement → Events** to see raw counts, or build a free-form **Exploration** report using `green_calc` as the event and the params above as breakdown dimensions (GA4 auto-registers custom event parameters as dimensions once they've fired at least once in production — may take a few hours after first real user interaction).

## What this doesn't cover yet

No event fires for the LEED point *estimator inputs themselves* (typing into individual category fields) — only when a level is actually *applied*. This is deliberate: tracking every keystroke would be noisy; tracking the moment someone commits to a certification level is the meaningful signal.
