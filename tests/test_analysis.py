"""Regression tests for the observatory."""

from __future__ import annotations

from pathlib import Path
import tempfile
import unittest

import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from portfolio_analytics_observatory.analysis import analyze_metrics
from portfolio_analytics_observatory.cli import run
from portfolio_analytics_observatory.data import load_metrics


DATA_FILE = ROOT / "data" / "portfolio_metrics.json"


class ObservatoryTests(unittest.TestCase):
    def test_clean_dataset_passes(self) -> None:
        result = analyze_metrics(load_metrics(DATA_FILE))
        self.assertEqual(result.errors, [])
        self.assertEqual(result.summary["repo_count"], 6)

    def test_invalid_score_is_detected(self) -> None:
        records = load_metrics(DATA_FILE)
        records[0]["automation_score"] = 120
        result = analyze_metrics(records)
        self.assertTrue(any("automation_score must be an integer between 0 and 100" in item for item in result.errors))

    def test_cli_exports_reports(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            exit_code = run(["observe", "--data-file", str(DATA_FILE), "--export-dir", temp_dir])
            self.assertEqual(exit_code, 0)
            export_dir = Path(temp_dir)
            self.assertTrue((export_dir / "portfolio-summary.md").exists())
            self.assertTrue((export_dir / "repo-metrics.csv").exists())
            self.assertTrue((export_dir / "layer-rollup.csv").exists())
            self.assertTrue((export_dir / "observatory-dashboard.html").exists())


if __name__ == "__main__":
    unittest.main()
