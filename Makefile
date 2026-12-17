PYTHON ?= .venv/bin/python

.PHONY: setup verify tables test lint check

setup:
	python3 -m venv .venv
	.venv/bin/python -m pip install --upgrade pip
	.venv/bin/python -m pip install -r requirements-dev.txt

# Hashes of the frozen configuration and of the sealed test set
verify:
	$(PYTHON) scripts/verify_artifact.py

# Recompute the test-set statistics from the stored evaluation files (no GPU, no model)
tables:
	$(PYTHON) scripts/paper_v3_case_counts_v1.py
	$(PYTHON) scripts/test4_analysis_v1.py
	$(PYTHON) scripts/test4_supp_baselines_v1.py
	$(PYTHON) scripts/test4_gemini_ref_v1.py
	$(PYTHON) scripts/adaptive_v3target_analysis_v1.py
	$(PYTHON) scripts/test4_power_posthoc_v1.py
	git diff --stat -- results

test:
	$(PYTHON) -m pytest

lint:
	$(PYTHON) -m ruff check .

check: verify lint test
