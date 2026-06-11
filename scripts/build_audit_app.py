#!/usr/bin/env python3
"""Build a static searchable analysis app from a curated manifest."""

from __future__ import annotations

import argparse
import html
import json
from pathlib import Path


APP_TEMPLATE = """<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title}</title>
  <style>
    :root {{
      --ink: #172033;
      --muted: #64748b;
      --line: #d9e2ec;
      --paper: #ffffff;
      --bg: #f6f8fb;
      --accent: #0f766e;
      --warn: #b45309;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      font-family: "Microsoft YaHei", "PingFang SC", Arial, sans-serif;
      color: var(--ink);
      background: var(--bg);
    }}
    header {{
      padding: 28px 32px 20px;
      background: #0b2545;
      color: #fff;
    }}
    header h1 {{ margin: 0 0 8px; font-size: 28px; letter-spacing: 0; }}
    header p {{ margin: 0; color: #dbeafe; }}
    main {{ max-width: 1180px; margin: 0 auto; padding: 24px; }}
    section {{ margin-bottom: 24px; }}
    h2 {{ font-size: 18px; margin: 0 0 12px; }}
    .grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 12px; }}
    .card {{
      background: var(--paper);
      border: 1px solid var(--line);
      border-radius: 8px;
      padding: 14px;
      min-width: 0;
    }}
    .metric .value {{ font-size: 24px; font-weight: 700; margin: 8px 0 4px; }}
    .muted {{ color: var(--muted); font-size: 13px; }}
    .summary {{ display: grid; gap: 8px; }}
    .summary div {{ border-left: 4px solid var(--accent); padding: 8px 12px; background: #ecfdf5; border-radius: 4px; }}
    .search {{
      position: sticky;
      top: 0;
      z-index: 2;
      padding: 12px;
      background: rgba(246, 248, 251, 0.95);
      border-bottom: 1px solid var(--line);
      margin: -24px -24px 20px;
    }}
    input {{
      width: 100%;
      height: 44px;
      border: 1px solid var(--line);
      border-radius: 6px;
      padding: 0 12px;
      font-size: 16px;
    }}
    table {{ width: 100%; border-collapse: collapse; font-size: 13px; background: #fff; }}
    th, td {{ border: 1px solid var(--line); padding: 8px; text-align: left; vertical-align: top; }}
    th {{ background: #eef3f8; }}
    .result {{ border-left: 4px solid var(--warn); }}
    .hidden {{ display: none; }}
    .tag {{ display: inline-block; padding: 2px 8px; border-radius: 999px; background: #e0f2fe; color: #075985; font-size: 12px; }}
  </style>
</head>
<body>
  <header>
    <h1>{title}</h1>
    <p>{subtitle}</p>
  </header>
  <main>
    <div class="search">
      <input id="query" placeholder="输入问题或关键词，例如：哪个季度最好、退款、利润、渠道、老板会问什么">
    </div>

    <section>
      <h2>核心结论</h2>
      <div class="summary" id="summary"></div>
    </section>

    <section>
      <h2>关键指标</h2>
      <div class="grid" id="metrics"></div>
    </section>

    <section>
      <h2>搜索结果</h2>
      <div class="grid" id="results"></div>
    </section>

    <section>
      <h2>常见追问</h2>
      <div class="grid" id="faqs"></div>
    </section>

    <section>
      <h2>分析表</h2>
      <div id="tables"></div>
    </section>

    <section>
      <h2>数据来源</h2>
      <div class="grid" id="sources"></div>
    </section>
  </main>
  <script>
    const manifest = {manifest_json};

    function textOf(obj) {{
      return JSON.stringify(obj).toLowerCase();
    }}

    function card(title, body, cls = "") {{
      const el = document.createElement("div");
      el.className = "card " + cls;
      el.innerHTML = `<strong>${{escapeHtml(title || "")}}</strong><div class="muted">${{escapeHtml(body || "")}}</div>`;
      return el;
    }}

    function escapeHtml(text) {{
      return String(text).replace(/[&<>"']/g, s => ({{"&":"&amp;","<":"&lt;",">":"&gt;","\\"":"&quot;","'":"&#039;"}}[s]));
    }}

    function renderStatic() {{
      const summary = document.getElementById("summary");
      (manifest.summary || []).forEach(item => {{
        const div = document.createElement("div");
        div.textContent = item;
        summary.appendChild(div);
      }});

      const metrics = document.getElementById("metrics");
      (manifest.metrics || []).forEach(m => {{
        const el = document.createElement("div");
        el.className = "card metric";
        el.innerHTML = `<span class="tag">${{escapeHtml(m.id || "metric")}}</span><div>${{escapeHtml(m.name || "")}}</div><div class="value">${{escapeHtml(m.value || "")}}</div><div class="muted">${{escapeHtml(m.note || "")}}</div>`;
        metrics.appendChild(el);
      }});

      const faqs = document.getElementById("faqs");
      (manifest.faqs || []).forEach(f => {{
        faqs.appendChild(card(f.question, `${{f.answer || ""}} 证据：${{(f.evidence || []).join(", ")}}`));
      }});

      const tables = document.getElementById("tables");
      (manifest.tables || []).forEach(t => {{
        const wrap = document.createElement("div");
        wrap.className = "card";
        const cols = t.columns || [];
        const rows = t.rows || [];
        wrap.innerHTML = `<h3>${{escapeHtml(t.title || t.id || "分析表")}}</h3>` +
          `<table><thead><tr>${{cols.map(c => `<th>${{escapeHtml(c)}}</th>`).join("")}}</tr></thead>` +
          `<tbody>${{rows.map(r => `<tr>${{r.map(v => `<td>${{escapeHtml(v)}}</td>`).join("")}}</tr>`).join("")}}</tbody></table>`;
        tables.appendChild(wrap);
      }});

      const sources = document.getElementById("sources");
      (manifest.sources || []).forEach(s => sources.appendChild(card(s.name, s.scope || s.note || "")));
    }}

    function searchableItems() {{
      const items = [];
      (manifest.metrics || []).forEach(m => items.push({{type:"指标", title:m.name, body:`${{m.value || ""}} ${{m.note || ""}}`, raw:m}}));
      (manifest.findings || []).forEach(f => items.push({{type:"发现", title:f.title, body:`${{f.detail || ""}} 证据：${{f.evidence || ""}}`, raw:f}}));
      (manifest.faqs || []).forEach(f => items.push({{type:"问答", title:f.question, body:`${{f.answer || ""}} 证据：${{(f.evidence || []).join(", ")}}`, raw:f}}));
      (manifest.tables || []).forEach(t => {{
        items.push({{type:"表格", title:t.title || t.id, body:`字段：${{(t.columns || []).join(", ")}}`, raw:t}});
        (t.rows || []).slice(0, 200).forEach((r, idx) => items.push({{type:"表格行", title:`${{t.title || t.id}} #${{idx + 1}}`, body:r.join(" | "), raw:r}}));
      }});
      (manifest.sources || []).forEach(s => items.push({{type:"来源", title:s.name, body:s.scope || s.note || "", raw:s}}));
      return items;
    }}

    const items = searchableItems();
    function renderResults(query) {{
      const q = query.trim().toLowerCase();
      const results = document.getElementById("results");
      results.innerHTML = "";
      if (!q) {{
        (manifest.findings || []).slice(0, 6).forEach(f => results.appendChild(card(f.title, f.detail || "", "result")));
        return;
      }}
      const tokens = q.split(/\\s+/).filter(Boolean);
      const matched = items.filter(item => tokens.every(t => textOf(item).includes(t))).slice(0, 24);
      if (!matched.length) {{
        results.appendChild(card("没有匹配结果", "请换一个关键词，或查看常见追问和分析表。"));
        return;
      }}
      matched.forEach(item => results.appendChild(card(`[${{item.type}}] ${{item.title || ""}}`, item.body || "", "result")));
    }}

    renderStatic();
    renderResults("");
    document.getElementById("query").addEventListener("input", event => renderResults(event.target.value));
  </script>
</body>
</html>
"""


def main() -> None:
    parser = argparse.ArgumentParser(description="Build a static analysis Q&A app.")
    parser.add_argument("--manifest", required=True, help="JSON manifest path.")
    parser.add_argument("--out", required=True, help="Output HTML path.")
    args = parser.parse_args()

    manifest_path = Path(args.manifest)
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    title = html.escape(str(manifest.get("title", "分析汇报助手")))
    subtitle = html.escape(str(manifest.get("subtitle", "支持关键词和自然语言式追问的数据细节检索")))
    manifest_json = json.dumps(manifest, ensure_ascii=False)
    html_text = APP_TEMPLATE.format(title=title, subtitle=subtitle, manifest_json=manifest_json)
    Path(args.out).write_text(html_text, encoding="utf-8")


if __name__ == "__main__":
    main()
