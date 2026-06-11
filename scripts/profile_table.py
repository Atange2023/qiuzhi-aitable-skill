#!/usr/bin/env python3
"""Profile CSV/TSV/TXT/XLSX tables for qiuzhi-aitable workflows."""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import math
import os
import re
from collections import Counter, defaultdict
from typing import Any, Iterable


DATE_PATTERNS = (
    "%Y-%m-%d",
    "%Y/%m/%d",
    "%Y.%m.%d",
    "%Y-%m-%d %H:%M:%S",
    "%Y/%m/%d %H:%M:%S",
    "%m/%d/%Y",
    "%d/%m/%Y",
)


def clean_cell(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, (dt.datetime, dt.date)):
        return value.isoformat()
    return str(value).strip()


def read_csv_like(path: str, max_rows: int) -> dict[str, list[dict[str, str]]]:
    with open(path, "r", encoding="utf-8-sig", newline="") as f:
        sample = f.read(8192)
        f.seek(0)
        try:
            dialect = csv.Sniffer().sniff(sample, delimiters=",\t;|")
        except csv.Error:
            delimiter = "\t" if path.lower().endswith((".tsv", ".txt")) else ","
            dialect = csv.excel
            dialect.delimiter = delimiter
        reader = csv.DictReader(f, dialect=dialect)
        rows = []
        for i, row in enumerate(reader):
            if i >= max_rows:
                break
            rows.append({clean_cell(k): clean_cell(v) for k, v in row.items() if k is not None})
    return {os.path.basename(path): rows}


def read_xlsx(path: str, max_rows: int, sheet_name: str | None) -> dict[str, list[dict[str, str]]]:
    try:
        import openpyxl  # type: ignore
    except ImportError as exc:
        raise SystemExit("openpyxl is required for .xlsx files. Install it or export the sheet as CSV.") from exc

    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    names = [sheet_name] if sheet_name else wb.sheetnames
    result: dict[str, list[dict[str, str]]] = {}
    for name in names:
        ws = wb[name]
        rows_iter = ws.iter_rows(values_only=True)
        try:
            headers = [clean_cell(v) or f"column_{i+1}" for i, v in enumerate(next(rows_iter))]
        except StopIteration:
            result[name] = []
            continue
        rows = []
        for i, values in enumerate(rows_iter):
            if i >= max_rows:
                break
            row = {headers[j]: clean_cell(values[j]) if j < len(values) else "" for j in range(len(headers))}
            if any(v != "" for v in row.values()):
                rows.append(row)
        result[name] = rows
    return result


def is_number(value: str) -> bool:
    if not value:
        return False
    v = value.replace(",", "").replace("￥", "").replace("$", "").replace("元", "").strip()
    if v.endswith("%"):
        v = v[:-1]
    try:
        float(v)
        return True
    except ValueError:
        return False


def parse_number(value: str) -> float | None:
    v = value.replace(",", "").replace("￥", "").replace("$", "").replace("元", "").strip()
    if v.endswith("%"):
        v = v[:-1]
    try:
        return float(v)
    except ValueError:
        return None


def is_date(value: str) -> bool:
    if not value:
        return False
    if re.fullmatch(r"\d{5}", value):
        return True
    for pattern in DATE_PATTERNS:
        try:
            dt.datetime.strptime(value, pattern)
            return True
        except ValueError:
            pass
    return False


def classify(value: str) -> str:
    if value == "":
        return "blank"
    lowered = value.lower()
    if lowered in {"true", "false", "yes", "no", "y", "n", "是", "否"}:
        return "boolean"
    if is_date(value):
        return "date"
    if is_number(value):
        if value.strip().endswith("%"):
            return "percent"
        if any(sym in value for sym in ("￥", "$", "元")):
            return "currency"
        return "number"
    return "text"


def infer_type(type_counts: Counter[str]) -> str:
    counts = Counter(type_counts)
    counts.pop("blank", None)
    if not counts:
        return "empty"
    major, _ = counts.most_common(1)[0]
    if major in {"currency", "percent"}:
        return major
    if major == "number":
        return "number"
    if major == "date":
        return "date"
    if major == "boolean":
        return "boolean"
    total = sum(counts.values())
    distinct_ratio = counts.get("text", 0) / total if total else 0
    return "category_or_text" if distinct_ratio >= 0.5 else "mixed"


def profile_rows(rows: list[dict[str, str]], sample_size: int) -> dict[str, Any]:
    columns = list(rows[0].keys()) if rows else []
    col_values: dict[str, list[str]] = {col: [] for col in columns}
    duplicate_counter: Counter[tuple[tuple[str, str], ...]] = Counter()
    for row in rows:
        duplicate_counter[tuple(sorted(row.items()))] += 1
        for col in columns:
            col_values[col].append(clean_cell(row.get(col, "")))

    profiles = []
    issues = []
    for col, values in col_values.items():
        samples = []
        seen = set()
        for value in values:
            if value != "" and value not in seen:
                seen.add(value)
                samples.append(value)
            if len(samples) >= sample_size:
                break
        type_counts = Counter(classify(v) for v in values)
        missing = type_counts.get("blank", 0)
        distinct = len(set(v for v in values if v != ""))
        nums = [parse_number(v) for v in values if parse_number(v) is not None]
        inferred = infer_type(type_counts)
        column_profile = {
            "name": col,
            "inferred_type": inferred,
            "samples": samples,
            "missing_count": missing,
            "missing_rate": round(missing / len(values), 4) if values else 0,
            "distinct_count": distinct,
            "type_counts": dict(type_counts),
        }
        if nums:
            column_profile["numeric_min"] = min(nums)
            column_profile["numeric_max"] = max(nums)
            column_profile["numeric_mean"] = round(sum(nums) / len(nums), 4)
        profiles.append(column_profile)

        non_blank_types = [t for t in type_counts if t != "blank"]
        if missing:
            issues.append({"field": col, "issue": "missing_values", "count": missing, "severity": "medium"})
        if len(non_blank_types) > 1 and not set(non_blank_types).issubset({"number", "currency", "percent"}):
            issues.append({"field": col, "issue": "mixed_types", "types": non_blank_types, "severity": "high"})
        if inferred == "category_or_text" and 1 < distinct <= max(20, math.sqrt(len(values))):
            top = Counter(v for v in values if v != "").most_common(10)
            column_profile["top_values"] = top

    duplicate_rows = sum(count - 1 for count in duplicate_counter.values() if count > 1)
    if duplicate_rows:
        issues.append({"field": "*", "issue": "duplicate_rows", "count": duplicate_rows, "severity": "medium"})

    return {
        "row_count": len(rows),
        "column_count": len(columns),
        "columns": profiles,
        "duplicate_row_count": duplicate_rows,
        "issues": issues,
        "analysis_opportunities": suggest_analysis(columns),
    }


def suggest_analysis(columns: Iterable[str]) -> list[str]:
    joined = " ".join(columns).lower()
    suggestions = []
    has_date = any(k in joined for k in ["date", "time", "日期", "时间", "月份", "季度", "period"])
    has_amount = any(k in joined for k in ["amount", "price", "sales", "revenue", "gmv", "金额", "销售", "成交", "收入", "价格"])
    has_customer = any(k in joined for k in ["customer", "client", "member", "用户", "客户", "会员"])
    has_product = any(k in joined for k in ["product", "sku", "category", "商品", "产品", "品类", "类别"])
    has_channel = any(k in joined for k in ["channel", "store", "region", "渠道", "门店", "地区", "区域"])
    has_status = any(k in joined for k in ["status", "refund", "状态", "退款", "退货"])
    has_employee = any(k in joined for k in ["employee", "staff", "salesperson", "员工", "销售", "部门"])
    if has_date and has_amount:
        suggestions.append("趋势分析：按日期/月/季度查看金额、增长和峰值。")
    if has_product and has_amount:
        suggestions.append("商品/品类分析：找出贡献最高、增长最快或利润异常的商品。")
    if has_customer and has_amount:
        suggestions.append("客户分析：消费金额、复购、客户分层和重点客户识别。")
    if has_channel and has_amount:
        suggestions.append("渠道/区域分析：比较不同渠道、门店或区域的贡献与效率。")
    if has_status:
        suggestions.append("异常/退款分析：识别退款、取消、异常状态的规模和原因。")
    if has_employee and has_amount:
        suggestions.append("人员/团队分析：销售贡献、达成率、提成或绩效分析。")
    if not suggestions:
        suggestions.append("先做字段含义确认和数据质量修复，再选择规模、趋势、分类对比或异常分析。")
    return suggestions


def main() -> None:
    parser = argparse.ArgumentParser(description="Profile tabular files for qiuzhi-aitable.")
    parser.add_argument("data_file")
    parser.add_argument("--sheet", help="XLSX sheet name to inspect. Defaults to all sheets.")
    parser.add_argument("--max-rows", type=int, default=20000)
    parser.add_argument("--sample-size", type=int, default=5)
    parser.add_argument("--out", help="Write JSON profile to this path.")
    args = parser.parse_args()

    path = args.data_file
    ext = os.path.splitext(path)[1].lower()
    if ext in {".xlsx", ".xlsm"}:
        tables = read_xlsx(path, args.max_rows, args.sheet)
    elif ext in {".csv", ".tsv", ".txt"}:
        tables = read_csv_like(path, args.max_rows)
    else:
        raise SystemExit(f"Unsupported file type: {ext}. Use CSV/TSV/TXT/XLSX.")

    output = {
        "file": os.path.abspath(path),
        "max_rows_profiled": args.max_rows,
        "tables": {name: profile_rows(rows, args.sample_size) for name, rows in tables.items()},
    }
    text = json.dumps(output, ensure_ascii=False, indent=2)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            f.write(text)
    else:
        print(text)


if __name__ == "__main__":
    main()
