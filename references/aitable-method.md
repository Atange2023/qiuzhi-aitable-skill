# AI Table Method

This reference distills the attached AI Table teaching transcript into reusable operating principles.

## Four Moves

### 1. Say the need clearly to design a table

Ask for three things:

1. Industry and role.
2. What the table is for.
3. Special requirements.

Example pattern:

> I am a sales person at a home-products foreign trade company. Build a professional Chinese-English quotation template. It must use USD exchange rates, have a complete structure, and include formulas for price calculation.

Use this for quotation sheets, schedules, project progress sheets, budgets, attendance sheets, teaching rosters, inventory sheets, and other structured templates.

### 2. Find problems to improve a table

When a spreadsheet already exists but is messy:

1. Upload or read the table.
2. List all columns.
3. Randomly sample five values from each column.
4. Infer format and type.
5. Check missing values, blank values, wrong formats, type mismatches, abnormal values, duplicated rows, and inconsistent categories.
6. Repair the issues only after reporting them.

Typical issues from the video:

- Inconsistent date formats.
- Non-standard employee types.
- Missing IDs and departments.
- Multiple department files merged into a messy table.

### 3. Say business rules clearly to calculate a table

Treat formulas as business rules. Ask:

1. What data do you have?
2. What should be calculated?
3. What rules should be followed?

Example commission rule:

- Calculate commission, tax, and net payout for each salesperson.
- Commission is tiered and cumulative, not applied to the whole amount.
- Sales below 50,000: 3%.
- 50,000 to 100,000: 5%.
- Above 100,000: 8%.

Use the same pattern for attendance deductions, performance weights, inventory alerts, refund rules, bonus rules, and risk scoring.

### 4. Let AI ask questions to do analysis

When the user has data but does not know what to analyze:

1. Clean and profile the data first.
2. Ask what valuable questions the data can answer.
3. Convert selected questions into analysis tables and charts.
4. Summarize the results into an interactive dashboard.
5. Expand the dashboard into a full report for the target audience.
6. Predict what the audience may challenge or ask.

Common analysis opportunities:

- Business scale.
- Sales trend.
- Customer consumption.
- Refund status.
- Best month.
- Best product category.
- Quarterly profit.
- Channel performance.
- User or market operations.

## Prompt DNA

Good prompts are plain-language business instructions, not formula requests.

They should include:

- Role/context.
- Data description.
- Desired result.
- Business rules.
- Quality checks.
- Output format.
- Target audience.

Bad prompts are vague:

- "Analyze this."
- "Make it look better."
- "Find insights."

Repair vague prompts by running EDA first and proposing analysis questions.
