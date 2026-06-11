# EDA And Data Quality Checklist

## Structure

- File type, sheet names, row count, column count.
- Header row position and duplicate headers.
- Merged cells, blank rows, totals embedded in the body.
- One row meaning: order, customer, employee, SKU, event, period, etc.
- Candidate primary keys and join keys.

## Column Profiling

For each column:

- Inferred type: text, category, integer, decimal, currency, percent, date, datetime, boolean, ID.
- Five representative samples.
- Missing count and missing rate.
- Distinct count and top frequent values.
- Minimum/maximum for numeric and date fields.
- Format variants for dates, IDs, currency, percent, and categories.

## Quality Issues

Check:

- Missing values and empty strings.
- Duplicate rows and duplicate IDs.
- Mixed data types.
- Dates stored as text or multiple date formats.
- Numeric values containing units, currency symbols, commas, or percent signs.
- Category inconsistency: "active", "在职", "在岗" meaning the same thing.
- Outliers: negative amounts, impossible dates, extreme quantities, zero prices.
- Inconsistent grain: monthly rows mixed with daily rows, order rows mixed with totals.
- Cross-table key mismatch: customer/product/employee names without stable IDs.
- Privacy-sensitive columns that should be masked or aggregated.

## Severity Guide

- High: changes conclusions or prevents calculation.
- Medium: can bias segmentation or chart interpretation.
- Low: formatting issue or cosmetic cleanup.

## Cleaning Log

Always keep a cleaning log:

| Step | Rule | Rows affected | Fields affected | Reason |
|---|---:|---:|---|---|

Do not silently delete rows. If deleting, state the rule and count.

## Analysis Opportunity Heuristics

Use fields to infer possible analysis:

- Date + amount: trend, seasonality, growth, peak period.
- Customer ID + date + amount: repeat purchase, retention, customer value.
- Product/category + quantity/amount/profit: product ranking, category mix, margin.
- Channel/region/salesperson + amount: contribution, efficiency, variance.
- Status/refund + amount/date: exception, refund risk, process bottleneck.
- Target/quota + actual: achievement rate, gap, pacing.
- Inventory + outbound + threshold: warning, turnover, replenishment.
- Employee + attendance/performance + rules: deductions, score, team comparison.

## Validation Checks

Before finalizing:

- Compare raw total amount with cleaned total amount.
- Check row counts before and after every filter.
- Spot-check 3-5 rows against formulas.
- Reconcile group totals with grand total.
- Validate date range and currency/units.
- Confirm business rules with the user if rules materially affect money, salary, tax, commission, or compliance.
