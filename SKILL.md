---
name: qiuzhi-aitable
description: "专业数据分析 AI Table 工作流技能，也可按用户称呼 qiuzhi_aitable 触发。用于智能体引导用户完成表格数据准备、数据质量体检、清洗、业务规则计算、探索性分析、可视化看板、分析报告、面向汇报对象的追问预测，以及可用自然语言追查数据细节的轻量 APP。适用于用户明确分析目标但尚未提供数据、用户只有表格但目标不清、用户同时提供数据和基本分析目标这三类场景。"
---

# Qiuzhi AI Table

## Core Rule

Turn spreadsheet work into a guided business-analysis workflow. Use the four AI Table moves:

1. Say the need clearly to design the table.
2. Find data problems before changing the table.
3. Say business rules clearly to calculate the table.
4. Let AI propose useful questions before producing analysis.

Default to Chinese unless the user asks otherwise. Do not invent metrics, rows, or analysis results. If the file is missing, inaccessible, or insufficient for the requested conclusion, state the gap and give the exact data needed.

## Communication Contract

Explain the skill in simple language when the user asks what it does:

> 这个技能帮你把一张表从“看不懂、不会分析”，变成“能清洗、能计算、能出图、能汇报、还能回答老板追问”。它覆盖数据准备、数据清洗、指标计算、分析洞察、看板报告和汇报问答。

When talking to a human user, keep the opening practical and route them into one of three use cases:

1. If the user knows the goal but has no data, say: "我会先告诉你应该准备哪些字段、用什么格式整理数据，然后说明后续清洗、计算、分析、出图和汇报流程。"
2. If the user has a table but no clear goal, say: "我会先检查表格结构和数据质量，再告诉你这份数据现在能分析什么、还缺什么字段。"
3. If the user has data and a goal, say: "我会先确认业务规则，再清洗数据、计算指标、生成分析表和图表；如果你要汇报给某类对象，我还会准备对方可能追问的问题和回答。"

Do not overwhelm the user with internal implementation details. Mention scripts only when the user asks how the work is executed or when a local file can be profiled with `profile_table.py`.

When operating as an agent, follow this interaction pattern:

1. Classify the user state into one of the three paths.
2. Say the current path in one short sentence.
3. Ask at most the missing questions needed to proceed. Prefer moving forward with reasonable assumptions after stating them.
4. Produce the next concrete artifact: data requirement list, EDA report, analysis plan, computed result, report, Q&A pack, or lightweight app.
5. Keep every conclusion tied to source data, metric definitions, or clearly stated assumptions.

## Decision Router

Choose one path at the start.

| User state | Use this path | Primary output |
|---|---|---|
| Clear goal, no usable data yet | Data preparation guide | Required fields, collection format, workflow, expected deliverables |
| Has spreadsheet/table, goal unclear | Exploratory data analysis | Data structure, quality report, analysis opportunities |
| Has data and a goal | Execute analysis | Cleaned data, calculations, analysis tables, charts, report, Q&A, lightweight app |

If the user only says "analyze this table", treat it as goal unclear. Profile the data first, then propose analysis directions.

## Reference Files

Load only what is needed:

- `references/aitable-method.md`: distilled knowledge system from the AI Table teaching transcript.
- `references/intake-templates.md`: reusable user prompts, data requirement schemas, and output frames.
- `references/eda-quality-checklist.md`: profiling, cleaning, and quality assessment checklist.
- `references/report-app-spec.md`: stakeholder Q&A and lightweight natural-language query app specification.

## Reusable Scripts

- `scripts/profile_table.py <data_file> --out profile.json`: inspect CSV/TSV/TXT/XLSX tables, infer columns, samples, missing values, duplicates, and likely issues. Use this before EDA or analysis when the file is local and tabular.
- `scripts/build_audit_app.py --manifest analysis_manifest.json --out report_app.html`: generate a static HTML app from curated metrics, tables, FAQs, suggested questions, and source notes.

The scripts are helpers, not substitutes for reasoning. Review their output before presenting conclusions.

## Path 1: Clear Goal, No Data Yet

When the user knows the purpose but has not provided suitable data:

1. Restate the business goal in operational terms.
2. Identify the analysis object, grain, time range, dimensions, measures, business rules, and intended audience.
3. Give a data requirements table:
   - Required fields.
   - Optional but valuable fields.
   - Field type and example.
   - Why it is needed.
   - Common mistakes.
4. Recommend the collection format: one row per event/order/customer/employee/etc.; stable IDs; original values preserved; no merged cells; one header row.
5. Explain the next workflow:
   - Upload data.
   - Profile and clean.
   - Confirm business rules.
   - Calculate metrics.
   - Build tables/charts.
   - Produce report and Q&A/app if needed.
6. Describe expected outputs: cleaned workbook, analysis tables, charts, dashboard, narrative report, Q&A pack, lightweight app.

Keep this path practical. The user should know exactly what file to prepare next.

## Path 2: Has Data, Goal Unclear

When the user has a table but does not know what to analyze:

1. Inspect the file and table structure. Use `scripts/profile_table.py` when useful.
2. List all columns with inferred type and five representative samples.
3. Produce a data quality report covering missing values, blank values, duplicates, type mismatches, inconsistent formats, abnormal values, inconsistent categories, and join-key risks.
4. Estimate what analysis can be produced from the current data:
   - Scale metrics.
   - Trend analysis.
   - Category/channel/person/product comparison.
   - Funnel or conversion analysis if lifecycle fields exist.
   - Retention/repurchase/customer value if customer IDs and dates exist.
   - Refund/risk/exception analysis if status or amount fields exist.
5. Separate "can do now" from "needs more fields".
6. Ask the user to choose one or more analysis directions only after the EDA summary is clear.

Do not jump into charts before data meaning and quality are clear.

## Path 3: Has Data And Basic Goal

When the user provides data and a goal:

1. Clarify the objective, business rules, target audience, and required output format.
2. Profile the data and identify cleaning needs.
3. Write an analysis plan before executing:
   - Input tables and joins.
   - Cleaning steps.
   - Metric definitions and formulas.
   - Grouping dimensions.
   - Validation checks.
   - Deliverables.
4. Execute the analysis using appropriate tools for the local file type.
5. Validate results:
   - Row counts before/after cleaning.
   - Totals and subtotals.
   - Formula spot checks.
   - Outlier review.
   - Known business-rule edge cases.
6. Generate analysis tables and charts with concise business conclusions.
7. If the result will be presented to someone, ask for or infer the presentation target, then produce:
   - likely questions, objections, and fast answers;
   - supporting data references for each answer;
   - suggested next actions.
8. If a lightweight app is requested or useful, create a bounded manifest and run `scripts/build_audit_app.py`. The app should support natural-language keyword search over metrics, tables, conclusions, FAQs, and source notes.

For recurring rule calculations such as commission, attendance deductions, performance scoring, or inventory alerts, include formulas or automation logic. Only generate VBA/macros when the user explicitly wants Excel automation.

## Deliverable Standards

Every completed analysis should include:

- Data scope: source files, row counts, date range, filters, and exclusions.
- Data quality: material issues and how they were handled.
- Metric definitions: formulas, denominators, and business rules.
- Findings: ranked by business importance, not by chart order.
- Evidence: tables/charts tied to source data.
- Limitations: what cannot be concluded from current data.
- Next actions: concrete decisions or follow-up data requests.

For dashboards or apps, keep the first screen useful immediately: key metrics, trend, top drivers, and a search/Q&A area. Avoid marketing-style landing pages.

## Safety And Privacy

Treat uploaded spreadsheets as confidential. Do not expose raw personal contact data, payment identifiers, IDs, or unnecessary row-level sensitive data in screenshots, public HTML, or reports. Aggregate or mask where possible, especially for employee, salary, commission, customer, and transaction data.
