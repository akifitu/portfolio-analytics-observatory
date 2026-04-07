"""CLI for the observatory."""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Sequence

from .analysis import analyze_metrics
from .data import load_metrics
from .export import export_reports


def build_parser() -> argparse.ArgumentParser:
    """Build the command line parser."""
    parser = argparse.ArgumentParser(
        prog="portfolio-observatory",
        description="Validate and export portfolio analytics artifacts.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    observe_parser = subparsers.add_parser("observe", help="Analyze portfolio metrics and export reports.")
    observe_parser.add_argument("--data-file", default="data/portfolio_metrics.json", help="Path to the metrics JSON file.")
    observe_parser.add_argument("--export-dir", help="Directory where reports should be written.")
    return parser


def run(argv: Sequence[str] | None = None) -> int:
    """Run the CLI and return an exit code."""
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "observe":
        result = analyze_metrics(load_metrics(Path(args.data_file)))
        _print_summary(result)
        if args.export_dir:
            export_reports(result, Path(args.export_dir))
            print(f"Reports exported to: {args.export_dir}")
        return 1 if result.errors else 0

    parser.error("Unknown command.")
    return 2


def _print_summary(result) -> None:
    summary = result.summary
    print("Portfolio analytics summary")
    print(f"  Repositories: {summary['repo_count']}")
    print(f"  Ready repositories: {summary['ready_count']}")
    print(f"  Layers: {summary['layer_count']}")
    print(f"  Average automation score: {summary['average_automation_score']}")
    print(f"  Average documentation score: {summary['average_documentation_score']}")
    print(f"  Errors: {summary['error_count']}")
    print(f"  Warnings: {summary['warning_count']}")
    if result.errors:
        print("Validation errors:")
        for item in result.errors:
            print(f"  - {item}")
    if result.warnings:
        print("Validation warnings:")
        for item in result.warnings:
            print(f"  - {item}")


if __name__ == "__main__":
    raise SystemExit(run())
