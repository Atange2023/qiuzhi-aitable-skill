# Report, Q&A, And Lightweight App Specification

## Stakeholder Q&A

After analysis results are ready, identify the presentation target:

- Boss / CEO: asks about overall performance, causes, risks, next-year strategy, resource allocation.
- Department manager: asks about team contribution, bottlenecks, execution actions.
- Finance: asks about formulas, totals, reconciliation, tax, margin, cash impact.
- Sales / operations: asks about channels, customers, products, targets, abnormal orders.
- Client: asks about service results, ROI, reliability, and next actions.

For each predicted question, provide:

| Question | Short answer | Evidence | Follow-up action |
|---|---|---|---|

Answer with data first, then interpretation, then action.

## Report Structure

Use this structure when the user needs a complete report:

1. Executive summary.
2. Data scope and quality.
3. Core operating metrics.
4. Trend and driver analysis.
5. Segment analysis by product/channel/customer/person/region as applicable.
6. Exceptions and risks.
7. Recommended actions.
8. Appendix: metric definitions and cleaning log.

## Lightweight Natural-Language Query App

The app is not a full database agent. It is a bounded, static analysis companion for a delivered report.

Minimum capabilities:

- Show key metrics and findings.
- Search across metric names, conclusions, table names, row labels, FAQ questions, and source notes.
- Return relevant rows/cards for natural-language-like keyword queries.
- Provide curated FAQ answers for likely stakeholder questions.
- Link answers back to supporting table names or metric IDs.

Manifest shape for `scripts/build_audit_app.py`:

```json
{
  "title": "Q1-Q4商品订单分析汇报助手",
  "subtitle": "面向老板汇报的经营分析追问助手",
  "summary": ["结论1", "结论2"],
  "metrics": [
    {"id": "gmv", "name": "成交金额", "value": "1234万", "note": "同比+18%"}
  ],
  "findings": [
    {"title": "Q4成交金额最高", "evidence": "orders_by_quarter", "detail": "Q4占全年35%"}
  ],
  "tables": [
    {
      "id": "orders_by_quarter",
      "title": "季度成交金额",
      "columns": ["季度", "成交金额", "利润"],
      "rows": [["Q1", 100, 20], ["Q2", 120, 26]]
    }
  ],
  "faqs": [
    {
      "question": "今年整体情况怎么样？",
      "answer": "全年成交金额增长，Q4贡献最高，但退款率也上升。",
      "evidence": ["gmv", "orders_by_quarter"]
    }
  ],
  "sources": [
    {"name": "订单明细.xlsx", "scope": "2026 Q1-Q4订单明细，清洗后12345行"}
  ]
}
```

Bound the app data:

- Prefer aggregated tables, not raw sensitive rows.
- Keep under 2,000 displayed rows unless the user explicitly needs more.
- Mask personal contact/payment identifiers.
- Include source scope and limitations.

## App Quality Checks

- First screen shows key conclusions without requiring search.
- Search returns meaningful results for common Chinese keywords.
- FAQ answers include evidence IDs or table names.
- Sensitive raw columns are absent or masked.
- The HTML opens locally without a server.
