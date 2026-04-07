"""Export observatory outputs."""

from __future__ import annotations

from csv import DictWriter
from html import escape
from pathlib import Path
from typing import Iterable, Mapping

from .analysis import ObservatoryResult


def export_reports(result: ObservatoryResult, export_dir: Path | str) -> None:
    """Write observatory report artifacts."""
    export_path = Path(export_dir)
    export_path.mkdir(parents=True, exist_ok=True)
    _write_text(export_path / "portfolio-summary.md", _render_summary_markdown(result))
    _write_csv(export_path / "repo-metrics.csv", result.metric_rows)
    _write_csv(export_path / "layer-rollup.csv", result.layer_rows)
    _write_text(export_path / "observatory-dashboard.html", _render_dashboard_html(result))


def _write_text(path: Path, content: str) -> None:
    path.write_text(content, encoding="utf-8")


def _write_csv(path: Path, rows: Iterable[Mapping[str, str]]) -> None:
    row_list = list(rows)
    if not row_list:
        path.write_text("", encoding="utf-8")
        return
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = DictWriter(handle, fieldnames=list(row_list[0].keys()))
        writer.writeheader()
        writer.writerows(row_list)


def _render_summary_markdown(result: ObservatoryResult) -> str:
    summary = result.summary
    repos = "\n".join(
        f"- {row['repo_name']} | layer: {row['layer']} | automation: {row['automation_score']} | docs: {row['documentation_score']}"
        for row in result.metric_rows
    ) or "- None"
    errors = "\n".join(f"- {item}" for item in result.errors) or "- None"
    warnings = "\n".join(f"- {item}" for item in result.warnings) or "- None"
    return (
        "# Portfolio Analytics Summary\n\n"
        f"- Repositories: {summary['repo_count']}\n"
        f"- Ready repositories: {summary['ready_count']}\n"
        f"- Layers: {summary['layer_count']}\n"
        f"- Average automation score: {summary['average_automation_score']}\n"
        f"- Average documentation score: {summary['average_documentation_score']}\n"
        f"- Errors: {summary['error_count']}\n"
        f"- Warnings: {summary['warning_count']}\n\n"
        "## Repository Metrics\n\n"
        f"{repos}\n\n"
        "## Errors\n\n"
        f"{errors}\n\n"
        "## Warnings\n\n"
        f"{warnings}\n"
    )


def _render_dashboard_html(result: ObservatoryResult) -> str:
    summary = result.summary
    cards = [
        ("Repositories", str(summary["repo_count"])),
        ("Ready", str(summary["ready_count"])),
        ("Layers", str(summary["layer_count"])),
        ("Avg Automation", summary["average_automation_score"]),
    ]
    card_html = "\n".join(
        f"<article class=\"card\"><span>{escape(label)}</span><strong>{escape(value)}</strong></article>"
        for label, value in cards
    )
    metrics_table = _render_table(
        result.metric_rows,
        ["repo_name", "layer", "status", "automation_score", "documentation_score", "integration_links"],
        "No repository metrics available.",
    )
    layer_table = _render_table(
        result.layer_rows,
        ["layer", "repo_count", "average_automation_score", "average_documentation_score"],
        "No layer rollup available.",
    )
    warnings = "".join(f"<li>{escape(item)}</li>" for item in (result.warnings or ["None"]))
    errors = "".join(f"<li>{escape(item)}</li>" for item in (result.errors or ["None"]))
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Portfolio Analytics Observatory</title>
  <style>
    :root {{
      --bg: #eef3f6;
      --panel: rgba(255,255,255,0.9);
      --ink: #1c2c39;
      --muted: #617586;
      --accent: #0f766e;
      --line: rgba(28,44,57,0.12);
      --shadow: 0 18px 40px rgba(28,44,57,0.08);
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      font-family: "Avenir Next", "Segoe UI", sans-serif;
      color: var(--ink);
      background: linear-gradient(180deg, #f3f8fb, #e1eaf0);
    }}
    main {{
      width: min(1100px, calc(100% - 28px));
      margin: 0 auto;
      padding: 28px 0 54px;
    }}
    .hero, section, .card {{
      background: var(--panel);
      border: 1px solid var(--line);
      box-shadow: var(--shadow);
      border-radius: 24px;
    }}
    .hero {{
      padding: 28px;
      background: linear-gradient(135deg, rgba(15,118,110,0.95), rgba(37,99,235,0.95));
      color: #f6fffe;
    }}
    h1, h2 {{
      margin: 0 0 12px;
      font-family: "Georgia", serif;
    }}
    .metrics {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
      gap: 16px;
      margin: 18px 0;
    }}
    .card {{
      padding: 20px;
      min-height: 116px;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
    }}
    .card span {{
      color: var(--muted);
      text-transform: uppercase;
      font-size: 0.84rem;
      letter-spacing: 0.07em;
    }}
    .card strong {{
      color: var(--accent);
      font-size: 1.9rem;
    }}
    .grid {{
      display: grid;
      grid-template-columns: 1fr;
      gap: 18px;
    }}
    section {{
      padding: 22px;
      overflow: hidden;
    }}
    table {{
      width: 100%;
      border-collapse: collapse;
      font-size: 0.94rem;
    }}
    th, td {{
      text-align: left;
      padding: 10px 12px;
      border-bottom: 1px solid var(--line);
      vertical-align: top;
    }}
    th {{
      color: var(--muted);
      text-transform: uppercase;
      font-size: 0.8rem;
      letter-spacing: 0.06em;
    }}
    ul {{
      margin: 0;
      padding-left: 20px;
    }}
  </style>
</head>
<body>
  <main>
    <section class="hero">
      <h1>Portfolio Analytics Observatory</h1>
      <p>Cross-repository engineering metrics and layer-level observability for a systems engineering portfolio.</p>
    </section>
    <div class="metrics">{card_html}</div>
    <div class="grid">
      <section>
        <h2>Repository Metrics</h2>
        {metrics_table}
      </section>
      <section>
        <h2>Layer Rollup</h2>
        {layer_table}
      </section>
      <section>
        <h2>Warnings</h2>
        <ul>{warnings}</ul>
      </section>
      <section>
        <h2>Errors</h2>
        <ul>{errors}</ul>
      </section>
    </div>
  </main>
</body>
</html>
"""


def _render_table(rows: Iterable[Mapping[str, str]], columns: list[str], empty_message: str) -> str:
    row_list = list(rows)
    if not row_list:
        return f"<p>{escape(empty_message)}</p>"
    header_html = "".join(f"<th>{escape(column.replace('_', ' '))}</th>" for column in columns)
    body_html = []
    for row in row_list:
        body_html.append(
            "<tr>" + "".join(f"<td>{escape(str(row.get(column, '')))}</td>" for column in columns) + "</tr>"
        )
    return f"<table><thead><tr>{header_html}</tr></thead><tbody>{''.join(body_html)}</tbody></table>"
