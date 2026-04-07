PYTHON ?= python3

.PHONY: test observe

test:
	PYTHONPATH=src $(PYTHON) -m unittest discover -s tests -v

observe:
	PYTHONPATH=src $(PYTHON) -m portfolio_analytics_observatory.cli observe --data-file data/portfolio_metrics.json --export-dir reports
