# Intake Templates

## How Users Can Ask

Teach users these simple prompts when they ask how to use the skill:

1. Goal clear, data not ready:

```text
我想分析每月销售趋势和客户复购率，应该准备什么数据？
```

2. Data present, goal unclear:

```text
这是我的订单表，我不知道该看什么。请先帮我检查数据质量，并告诉我能分析哪些问题。
```

3. Data and goal both present:

```text
这是销售数据。我想计算每个销售的提成，并生成给老板看的报告。
```

4. Presentation follow-up:

```text
假设汇报对象是老板，他可能会问哪些问题？我应该怎么回答？能不能做一个可追查数据细节的轻量 APP？
```

## Agent Use Case Contract

For every task, first identify which use case applies:

| Use case | Human meaning | Agent behavior |
|---|---|---|
| Data preparation | 用户知道想分析什么，但还没准备好数据 | Tell them exactly what fields and file shape to prepare |
| Exploratory analysis | 用户有表，但不知道能分析什么 | Profile the table, assess quality, and propose feasible analysis directions |
| Execution and reporting | 用户有数据，也有基本目标 | Design the analysis workflow, execute it, validate it, then produce report/Q&A/app if needed |

The user experience should feel like guided work, not a questionnaire. Ask only for information that blocks the next step.

## Path 1: Goal Clear, Data Not Ready

Use this output frame:

```markdown
## 目标复述
你要解决的问题是：{business_goal}

## 需要准备的数据
| 字段 | 必需/可选 | 类型 | 示例 | 用途 | 常见错误 |
|---|---|---|---|---|---|

## 数据组织方式
- 一行代表：{grain}
- 时间范围：{time_range}
- 主键/唯一标识：{id_fields}
- 不要合并单元格；保留一行表头；金额/日期/状态字段要统一格式。

## 后续工作流
1. 数据体检和字段理解
2. 数据清洗与规则确认
3. 指标计算与交叉分析
4. 图表/看板生成
5. 面向{audience}的结论、追问预测和回答

## 预期成果
- 清洗后的数据表
- 核心指标表
- 可视化图表/看板
- 汇报报告
- 常见追问与快速答案
```

## Path 2: Data Present, Goal Unclear

Use this prompt internally before analysis:

```text
请列出电子表格中的所有列，并从每一列数据中抽取最多5个代表性样本，
以确认每一列的信息格式和类型。然后对每一列做数据质量检查：
缺失值、空值、重复、错误格式、数据类型异常、异常值、类别不统一、
日期/金额/百分比格式混乱、跨表合并风险。最后说明这份数据当前能回答
哪些有价值的业务问题，以及哪些问题需要补充字段才能回答。
```

Output frame:

```markdown
## 表结构理解
| 字段 | 推断类型 | 样本 | 可能含义 | 风险 |
|---|---|---|---|---|

## 数据质量评估
| 问题 | 影响字段 | 严重程度 | 影响 | 建议处理 |
|---|---|---|---|---|

## 当前可做的分析
| 分析方向 | 可回答的问题 | 需要字段 | 预期产出 |
|---|---|---|---|

## 需要补充的数据
| 目标 | 缺失字段 | 为什么需要 |
|---|---|---|
```

## Path 3: Data And Goal Present

Clarification checklist:

- 业务目标是什么？
- 分析对象和粒度是什么？
- 时间范围和筛选条件是什么？
- 需要按哪些维度拆分？
- 指标公式/业务规则是什么？
- 是否有例外规则？
- 汇报对象是谁？
- 输出需要 Excel、HTML、PPT、DOCX、PDF、可交互 APP，还是 Markdown？

Analysis plan frame:

```markdown
## 分析流程设计
1. 数据读取：{files_and_tables}
2. 数据清洗：{cleaning_steps}
3. 指标定义：{metric_definitions}
4. 分析维度：{dimensions}
5. 校验方法：{validation_checks}
6. 输出物：{deliverables}
```

## Data Requirement Patterns

### Sales / E-commerce

Required:

- Order ID.
- Order date.
- Customer ID.
- Product ID/name/category.
- Quantity.
- Gross amount.
- Discount.
- Refund amount/status.
- Channel/store/salesperson.
- Cost or gross profit if profit analysis is required.

Useful:

- Customer acquisition source.
- Region.
- Campaign.
- New/returning customer flag.
- Fulfillment status.

### Commission

Required:

- Employee/salesperson ID.
- Name.
- Department/team.
- Period.
- Sales amount or eligible amount.
- Commission rule.
- Tax or deduction rule if net payout is required.

Useful:

- Role level.
- Product category.
- Refund adjustment.
- Target/quota.

### Attendance / HR

Required:

- Employee ID.
- Name.
- Department.
- Employment status.
- Attendance date.
- Check-in/out time or absence type.
- Deduction/scoring rule.

Useful:

- Employee type.
- Hire/resignation date.
- Shift schedule.
- Leave approval status.

### Inventory

Required:

- SKU.
- Product name/category.
- Current stock.
- Inbound/outbound quantity.
- Date.
- Safety stock or reorder threshold.

Useful:

- Lead time.
- Supplier.
- Sales velocity.
- Expiry date.
