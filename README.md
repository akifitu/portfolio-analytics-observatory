# Portfolio Analytics Observatory

`Portfolio Analytics Observatory` is a systems engineering portfolio repository for cross-repository metrics. It turns portfolio health into structured data so reviewers can inspect automation maturity, documentation quality, and integration depth across the repo set.

## What This Repo Demonstrates

- portfolio-level metrics thinking
- engineering observability across repositories
- structured scorecards and rollups
- automation, tests, and reviewer-friendly exports

## Repository Map

```text
.
|-- data/                                   # Portfolio metric records
|-- docs/                                   # Build plan and observability notes
|-- reports/                                # Generated summaries and dashboards
|-- src/portfolio_analytics_observatory/    # Validation, analysis, export, and CLI logic
|-- tests/                                  # Regression tests
|-- .github/workflows/                      # CI pipeline
|-- Makefile                                # Common commands
`-- README.md
```

## Quick Start

```bash
make test
make observe
```

Or run the CLI directly:

```bash
PYTHONPATH=src python3 -m portfolio_analytics_observatory.cli observe --data-file data/portfolio_metrics.json --export-dir reports
```

## Generated Outputs

- `reports/portfolio-summary.md`
- `reports/repo-metrics.csv`
- `reports/layer-rollup.csv`
- `reports/observatory-dashboard.html`

## Documentation

- [docs/README.md](docs/README.md)
- [docs/project_plan.md](docs/project_plan.md)
- [docs/observability_notes.md](docs/observability_notes.md)
