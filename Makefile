.PHONY: setup download seed analyze report clean lint test all

REPO_DIR := $(shell dirname $(realpath $(firstword $(MAKEFILE_LIST))))

setup:
	@bash scripts/setup.sh

download:
	@bash scripts/download_data.sh

seed: setup
	@python3 -m src.main seed

analyze: seed
	@python3 -m src.main analyze all

report: analyze
	@python3 -m src.main report

all: report
	@echo "Full pipeline complete."

run: all

lint:
	@python3 -m ruff check src/ tests/
	@python3 -m mypy src/ --ignore-missing-imports

test:
	@python3 -m pytest tests/ -v --cov=src --cov-report=term-missing

clean:
	rm -rf data/analysis.db output/ reports/
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	@echo "Cleaned."
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	@echo "Cleaned."
