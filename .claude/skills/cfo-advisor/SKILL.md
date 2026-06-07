---
name: cfo-advisor
description: >
  CFO-level financial oversight for a small business. Three modes: (1) Monthly
  review -- processes bank export CSVs and CRM revenue data into a structured
  financial report with expense categorization and client profitability; (2)
  Quarterly review -- aggregates three monthly reports with QoQ comparison; (3)
  Scenario model -- models a financial decision using historical data, live
  pipeline data, and live Stripe subscription detail. Use when the user says
  "monthly review," "CFO review," "run the numbers for [month]," "quarterly
  review," "Q[N] review," "how did Q[N] go," "can we afford X," "what's our
  runway if we add Y," "model [expense] at $Z/month," "financial scenario," or
  any variation asking about finances, expenses, revenue, burn rate, runway,
  spending decisions, or client profitability.
metadata:
  version: 1.0.0
  author: your company
  category: finance
  updated: 2026-03-26
---

# CFO Advisor

CFO-level financial oversight for your business. Process bank exports, query
your CRM and Stripe, generate structured financial reports, track per-client
profitability, and model spending decisions.

## When to Use

- "Monthly review" / "CFO review" / "run the numbers for [month]"
- "Quarterly review" / "Q[1-4] review" / "how did Q[1-4] go"
- "Can we afford X" / "what's our runway if we add Y"
- "Model [expense] at $Z/month" / "financial scenario"
- Any question about finances, burn rate, runway, expenses, or spending

## Key Constraints

- **Never auto-read a bank export CSV.** Wait for user to pass the path
  explicitly. Read header + 5 rows first, confirm before reading full file.
- **Always confirm cash position** before calculating runway. Never assume.
- **categories.json is append-only.** Add new mappings; never delete existing.
- **projects.csv is append-only.** Add new rows; never modify or delete existing.
- **Raw bank CSVs never go to Drive.** Source data stays local only.

## File Paths

| File | Purpose |
|---|---|
| `docs/financials/categories.json` | Expense categories + merchant mappings |
| `docs/financials/projects.csv` | Per-project profitability log (all time) |
| `docs/financials/bookkeeping/YYYY-QN/YYYY-MM/checking-export.csv` | Raw bank export (checking) |
| `docs/financials/bookkeeping/YYYY-QN/YYYY-MM/creditcard-export.csv` | Raw bank export (credit card) |
| `docs/financials/bookkeeping/YYYY-QN/YYYY-MM/structured-financials.csv` | Generated financial data |
| `docs/financials/bookkeeping/YYYY-QN/YYYY-MM/summary.md` | Narrative review + YAML data block |
| `docs/financials/bookkeeping/YYYY-QN/structured-financials.csv` | Quarterly aggregated data |
| `docs/financials/bookkeeping/YYYY-QN/summary.md` | Quarterly narrative + YAML data block |

## Expense Categories

**COGS:**
- `cogs_delivery` -- contractor/labor costs tied to delivering a specific build

**OPEX -- Sales & Marketing:**
- `sm_ads` -- paid ads (Meta, Google, LinkedIn)
- `sm_outreach` -- email outreach, prospecting, and lead generation tools
- `sm_other` -- other sales and marketing spend

**OPEX -- General & Administrative:**
- `ga_tools` -- SaaS tools not tied to delivery (AI tools, productivity software, etc.)
- `ga_infra` -- hosting, domains, infrastructure
- `ga_admin` -- office, legal, misc admin

## structured-financials.csv Columns

```
month,revenue_project,revenue_retainer,revenue_total,outstanding_amount,
overdue_amount,pipeline_value,cogs_delivery,cogs_total,gross_profit,
gross_margin,sm_ads,sm_outreach,sm_other,sm_total,ga_tools,ga_infra,
ga_admin,ga_total,opex_total,cac,clients_acquired,ltv_estimate,net,
cash_position,burn_rate,runway_months,notes
```

## projects.csv Columns

```
date_completed,client_name,client_id,project_revenue,delivery_cost,
gross_profit,gross_margin,notes
```

## summary.md YAML Front Matter

```yaml
---
month: YYYY-MM
revenue_project: 0
revenue_retainer: 0
revenue_total: 0
cogs_total: 0
gross_profit: 0
gross_margin: 0.00
sm_total: 0
ga_total: 0
opex_total: 0
net: 0
burn_rate: 0
cash_position: 0
runway_months: 0.0
cac: null
clients_acquired: 0
---
```

## API Reference

### CRM Revenue Report
```bash
source .env && \
curl -s -H "x-api-key: $CRM_API_KEY" \
  https://api.example.com/reports/revenue
```
Returns: `mtd_revenue`, `qtd_revenue`, `ytd_revenue`, `mrr`, `revenue_by_month`,
`avg_project_size`, `pipeline_value`, `outstanding_amount`, `overdue_amount`,
`invoices_by_status`

### CRM Invoices (per client, optional)
```bash
source .env && \
curl -s -H "x-api-key: $CRM_API_KEY" \
  "https://api.example.com/invoices?client_id=CLIENT_UUID"
```

### Stripe Active Subscriptions (scenario model only)
```bash
source .env && \
curl -s -H "Authorization: Bearer $STRIPE_SECRET_KEY" \
  "https://api.stripe.com/v1/subscriptions?status=active&limit=100"
```

---

## Mode 1: Monthly Review

### Step 1 -- Get the bank export path(s)

Ask: "Please paste the path(s) to your bank export CSV(s) for [month].
Checking and/or credit card."

Read header + 5 rows only first. Show columns and sample rows. Confirm:
"Does this look right? Should I process the full file?"

Once confirmed, read the full file. Store transactions in memory as a list of
`{date, description, amount}` objects.

Positive amounts = credits (ignore for expense calculation).
Negative amounts = debits (expenses).

### Step 2 -- Categorize expenses

Read `docs/financials/categories.json`.

For each debit transaction:
1. Uppercase the description
2. Check if any key in `mappings` appears as a substring of the description
3. If matched: assign the mapped category
4. If no match: add to unknowns list

Present unknowns in one batch:

```
I found [N] transactions I couldn't categorize. For each, reply with a
category or "skip" for personal/non-business:

Categories: cogs_delivery | sm_ads | sm_outreach | sm_other |
            ga_tools | ga_infra | ga_admin | skip

1. "AMZN MKTP CA" -- $47.23
2. "LOOM" -- $12.50
...
```

After user responds, update `docs/financials/categories.json` by adding new
merchant mappings (append only -- never remove existing keys). Match the
merchant keyword to the shortest unambiguous substring of the description,
uppercased (e.g. "AMZN MKTP" from "AMZN MKTP CA 1234567").

### Step 3 -- Sum expenses by category

Sum all categorized debits into category totals. Skip "skip" items.

Calculate:
- `sm_total` = sm_ads + sm_outreach + sm_other
- `ga_total` = ga_tools + ga_infra + ga_admin
- `opex_total` = sm_total + ga_total
- `cogs_total` = cogs_delivery

### Step 4 -- Pull CRM revenue data

```bash
source .env && \
curl -s -H "x-api-key: $CRM_API_KEY" \
  https://api.example.com/reports/revenue
```

Find the target month in `revenue_by_month`. Use `mrr` for `revenue_retainer`.
Derive `revenue_project` = month_revenue - mrr.

Confirm with user: "The CRM shows $[X] total revenue for [month] ($[Y] MRR +
$[Z] project). Does that look right?"

Also capture `outstanding_amount`, `overdue_amount`, `pipeline_value`.

### Step 5 -- Log completed builds

Ask: "Were any builds completed or billed this month? For each, I need:
client name, client ID (optional), project revenue, and estimated
delivery cost (contractor time + any project-specific tools)."

If yes, append to `docs/financials/projects.csv`:

```
YYYY-MM,Client Name,uuid-or-blank,[revenue],[cost],[profit],[margin],Notes
```

Calculate per row: `gross_profit = project_revenue - delivery_cost`,
`gross_margin = gross_profit / project_revenue` (round to 2 decimal).

`cogs_delivery` for the structured CSV = sum of all `delivery_cost` entries
for this month.

If no builds completed: `cogs_delivery = 0`.

### Step 6 -- Get cash position

Ask: "What's your current bank balance (checking account closing balance for
[month])?"

If the bank export includes a balance column or closing balance row, show it
and ask to confirm.

### Step 7 -- Calculate derived metrics

```
gross_profit     = revenue_total - cogs_total
gross_margin     = gross_profit / revenue_total  (round 2 decimal, 0 if revenue = 0)
net              = gross_profit - opex_total
cac              = sm_total / clients_acquired  (null if clients_acquired = 0)
burn_rate        = rolling 3-month average of opex_total from prior structured
                   CSVs; fall back to current month opex_total if < 3 months data
runway_months    = cash_position / burn_rate  (round 1 decimal, null if burn = 0)
ltv_estimate     = null (leave until 3+ months retainer data available)
```

### Step 8 -- Create month directory and write structured-financials.csv

```bash
mkdir -p docs/financials/bookkeeping/YYYY-QN/YYYY-MM
```

Write `docs/financials/bookkeeping/YYYY-QN/YYYY-MM/structured-financials.csv` with one header row
and one data row. Use all columns from the "structured-financials.csv Columns"
section above, in order.

Example row (illustrative placeholders only -- replace with real figures):
```
YYYY-MM,[project_rev],[retainer_rev],[total_rev],[outstanding],[overdue],[pipeline],[cogs],[cogs_total],[gross_profit],[gross_margin],[sm_ads],[sm_outreach],[sm_other],[sm_total],[ga_tools],[ga_infra],[ga_admin],[ga_total],[opex_total],[cac],[clients],[ltv],[net],[cash],[burn],[runway],[notes]
```

### Step 9 -- Conversational review

Walk through the numbers:

```
[Month] YYYY -- Financial Review

Revenue
  Project: $X  |  Retainer (MRR): $Y  |  Total: $Z
  Outstanding: $A  |  Overdue: $B  |  Pipeline: $C

COGS & Gross Margin
  Delivery costs: $D
  Gross profit: $E  ([X]% margin)

OPEX
  S&M: $F  (ads $G | outreach $H | other $I)
  G&A: $J  (tools $K | infra $L | admin $M)
  Total OPEX: $N

Net: $O
Burn rate: $P/month  |  Runway: Q months

[Client profitability if builds logged this month]
[Flags]
```

Auto-flag:
- Any new recurring expense not seen in prior months
- Single line item > 20% of opex_total
- overdue_amount > 0
- runway_months < 6
- gross_margin < 0.50
- cac > avg_project_size (acquiring clients costs more than they're worth short-term)

Ask: "Any notes or decisions from this review to record?"

### Step 10 -- Write summary.md

Write `docs/financials/bookkeeping/YYYY-QN/YYYY-MM/summary.md` using the YAML front matter format
above, followed by a narrative section covering: top line, revenue breakdown,
expense breakdown by category, client profitability (if applicable), flags, and
decisions recorded.

### Step 11 -- Sync to Drive

```bash
python3 .claude/skills/cfo-advisor/scripts/sync_to_drive.py --month YYYY-MM
```

---

## Mode 2: Quarterly Review

### Step 1 -- Identify the quarter's months

Q1 = Jan/Feb/Mar, Q2 = Apr/May/Jun, Q3 = Jul/Aug/Sep, Q4 = Oct/Nov/Dec.

Check for `docs/financials/bookkeeping/YYYY-QN/YYYY-MM/structured-financials.csv` for each of the
three months. If any are missing:
"I don't have a report for [month]. Do you want to run that monthly review first,
or proceed without it?"

### Step 2 -- Read projects.csv for the quarter

Read `docs/financials/projects.csv`. Filter rows where `date_completed` matches
any of the three months (YYYY-MM format).

### Step 3 -- Aggregate quarterly structured CSV

Sum all revenue, COGS, and OPEX columns across the three monthly CSVs.

Calculate quarterly:
- `gross_margin` = sum(gross_profit) / sum(revenue_total)
- `cac` = sum(sm_total) / sum(clients_acquired) -- null if 0 clients
- `burn_rate` = sum(opex_total) / 3
- `runway_months` = latest month's cash_position / burn_rate

Create `docs/financials/bookkeeping/YYYY-QN/` directory and write
`structured-financials.csv` with one header row and one data row.

### Step 4 -- Compare to prior quarter

Look for `docs/financials/bookkeeping/YYYY-QN-1/structured-financials.csv` (prior quarter).
If it exists, compute % change for:
- revenue_total, gross_margin, opex_total, burn_rate, cac (if applicable)

If prior quarter data doesn't exist: note "No prior quarter data to compare."

### Step 5 -- Conversational quarterly review

Walk through:
- Revenue trend: project vs. retainer split across the quarter
- Gross margin trend
- Best and worst margin clients from `projects.csv` (by gross_margin column)
- CAC for the quarter and trend vs. prior
- Burn rate trend
- Runway at end of quarter

Include QoQ comparison if prior data exists.

Note for your technical co-founder: adding a delivery cost field to the CRM's
project records would automate per-client profitability tracking.

### Step 6 -- Write quarterly summary.md and sync

Write `docs/financials/bookkeeping/YYYY-QN/summary.md` using the same YAML front matter
and narrative format as monthly, adapted for quarterly aggregates.

```bash
python3 .claude/skills/cfo-advisor/scripts/sync_to_drive.py --quarter YYYY-QN
```

---

## Mode 3: Scenario Model

### Step 1 -- Understand the scenario

Ask user to describe the decision: type of expense, amount (monthly or one-
time), and expected outcome if known.

Examples:
- "Add $500/month on Meta ads"
- "Hire a contractor at $3,000/month for 3 months"
- "Buy software tool at $200/month"

### Step 2 -- Load historical context

Read all available `structured-financials.csv` files (last 3-6 months).

Extract:
- Average `opex_total` (burn rate)
- `sm_ads` + `clients_acquired` history (to estimate CAC and ROI)
- `revenue_retainer` trend (MRR growth)

If prior ad spend exists, calculate historical CAC:
`historical_cac = sum(sm_ads over N months) / sum(clients_acquired over N months)`

### Step 3 -- Pull live data

```bash
# CRM -- pipeline and outstanding
source .env && \
curl -s -H "x-api-key: $CRM_API_KEY" \
  https://api.example.com/reports/revenue

# Stripe -- active subscriptions for live MRR detail
source .env && \
curl -s -H "Authorization: Bearer $STRIPE_SECRET_KEY" \
  "https://api.stripe.com/v1/subscriptions?status=active&limit=100"
```

From Stripe, calculate live MRR:
- For each active subscription with `plan.interval = month`: add `plan.amount / 100`
- For each with `plan.interval = year`: add `plan.amount / 100 / 12`

Compare to CRM `mrr` to confirm alignment. If they differ by > 10%, flag it.

### Step 4 -- Get cash position

Ask: "What's your current bank balance?"

Or read from most recent `summary.md` YAML front matter (`cash_position` field).
Confirm with user: "Last recorded cash position was $[X] from [month]. Is that
still approximately right, or do you have a current number?"

### Step 5 -- Model the scenario

Present a structured comparison:

```
Scenario: [description]

Current state
  Burn rate:      $X/month (rolling 3-month avg)
  Cash position:  $Y
  Runway:         Z months
  MRR (live):     $A/month
  Pipeline:       $B

With new expense ($C/month added)
  New burn rate:  $X + C = $D/month
  New runway:     $E months  ([+/-F] months vs. current)

Historical ROI reference
  [If prior ad spend exists:]
    Avg CAC from prior spend: $G per client
    At $C/month ads, expected: ~[C/G] new clients/month
    Each client avg retainer: $H/month
    Break-even on ad spend: ~[C/H] months of retainer
  [If no prior spend:]
    No prior ad spend data to reference -- this would be a first test.

Pipeline context
  $B in active pipeline -- [N] deals that could close.

Projected MRR in 3 months
  Conservative:  $[low]  (no new clients, retainer churn = 0)
  Expected:      $[mid]  (1 new client from pipeline + spend)
  Optimistic:    $[high] (2+ clients closed)
```

### Step 6 -- Recommendation

Give a go/no-go with reasoning:

- **Go** if: runway stays > 6 months after expense, and either historical ROI
  supports it or cash position provides a safe buffer to test it.
- **No-go** if: runway drops below 4 months, or spend exceeds what the
  business can absorb without a clear ROI path.
- **Conditional go** if: worth testing at a smaller amount first, or contingent
  on closing a specific deal in pipeline.

Always include: what would change the recommendation (e.g. "If you close the
deal in pipeline first, this becomes a clear go").
