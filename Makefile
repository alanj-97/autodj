PYTHON   := python3.11
VENV     := .venv
PIP      := $(VENV)/bin/pip
PYTEST   := $(VENV)/bin/pytest
PYBIN    := $(VENV)/bin/python

.PHONY: setup test run

setup:
	$(PYTHON) -m venv $(VENV)
	$(PIP) install --upgrade pip
	$(PIP) install -r requirements.txt

test:
	$(PYTEST) tests/ -v

run:
	$(PYBIN) main.py $(ARGS)
