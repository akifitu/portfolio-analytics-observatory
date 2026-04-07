"""Analysis helpers for the observatory."""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from typing import Any, Dict, List, Mapping, Sequence


VALID_STATUSES = {"ready", "needs_work", "blocked", "in_build"}
REQUIRED_FIELDS = {
    "repo_name",
    "layer",
    "status",
    "automation_score",
    "documentation_score",
    "integration_links",
}


@dataclass
class ObservatoryResult:
    errors: List[str]
    warnings: List[str]
    summary: Dict[str, Any]
    metric_rows: List[Dict[str, str]]
    layer_rows: List[Dict[str, str]]


def analyze_metrics(records: Sequence[Mapping[str, Any]]) -> ObservatoryResult:
    """Validate portfolio metric records and build export rows."""
    errors: List[str] = []
    warnings: List[str] = []
    _check_duplicate_repos(records, errors)

    metric_rows: List[Dict[str, str]] = []
    layer_rollup: Dict[str, Dict[str, float]] = defaultdict(lambda: {"count": 0.0, "automation": 0.0, "docs": 0.0})

    for record in records:
        if not _validate_record(record, errors):
            continue
        metric_rows.append(
            {
                "repo_name": record["repo_name"],
                "layer": record["layer"],
                "status": record["status"],
                "automation_score": str(record["automation_score"]),
                "documentation_score": str(record["documentation_score"]),
                "integration_links": str(record["integration_links"]),
            }
        )
        layer_rollup[record["layer"]]["count"] += 1
        layer_rollup[record["layer"]]["automation"] += record["automation_score"]
        layer_rollup[record["layer"]]["docs"] += record["documentation_score"]
        if record["automation_score"] < 75:
            warnings.append(f"{record['repo_name']}: automation score is below 75.")

    layer_rows = []
    for layer, values in sorted(layer_rollup.items()):
        count = values["count"]
        layer_rows.append(
            {
                "layer": layer,
                "repo_count": str(int(count)),
                "average_automation_score": f"{values['automation'] / count:.1f}",
                "average_documentation_score": f"{values['docs'] / count:.1f}",
            }
        )

    summary = {
        "repo_count": len(metric_rows),
        "ready_count": sum(1 for row in metric_rows if row["status"] == "ready"),
        "layer_count": len(layer_rows),
        "average_automation_score": f"{sum(int(row['automation_score']) for row in metric_rows) / len(metric_rows):.1f}" if metric_rows else "0.0",
        "average_documentation_score": f"{sum(int(row['documentation_score']) for row in metric_rows) / len(metric_rows):.1f}" if metric_rows else "0.0",
        "error_count": len(errors),
        "warning_count": len(warnings),
    }
    return ObservatoryResult(errors, warnings, summary, metric_rows, layer_rows)


def _check_duplicate_repos(records: Sequence[Mapping[str, Any]], errors: List[str]) -> None:
    seen = set()
    for record in records:
        repo_name = record.get("repo_name")
        if repo_name in seen:
            errors.append(f"duplicate repo_name '{repo_name}' detected.")
        seen.add(repo_name)


def _validate_record(record: Mapping[str, Any], errors: List[str]) -> bool:
    repo_name = str(record.get("repo_name", "<missing-repo>"))
    missing = sorted(field for field in REQUIRED_FIELDS if record.get(field) in ("", None))
    if missing:
        errors.append(f"{repo_name}: missing required fields: {', '.join(missing)}.")
        return False
    if record["status"] not in VALID_STATUSES:
        errors.append(f"{repo_name}: invalid status '{record['status']}'.")
    for field in ("automation_score", "documentation_score"):
        value = record[field]
        if not isinstance(value, int) or value < 0 or value > 100:
            errors.append(f"{repo_name}: {field} must be an integer between 0 and 100.")
    if not isinstance(record["integration_links"], int) or record["integration_links"] < 0:
        errors.append(f"{repo_name}: integration_links must be a non-negative integer.")
    return True
