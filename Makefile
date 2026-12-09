PYTHON ?= $(shell if [ -x .venv/bin/python ]; then echo .venv/bin/python; else echo python3; fi)

.PHONY: check lint test security

check: lint test security

lint:
	$(PYTHON) -m ruff check .
	$(PYTHON) -m ruff format --check .

test:
	$(PYTHON) -m pytest

security:
	$(PYTHON) -m bandit -r backend -x 'backend/tests/*'
	$(PYTHON) -m pip_audit -r requirements.txt
