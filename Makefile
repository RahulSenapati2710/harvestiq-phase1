PYTHON ?= python
.PHONY: check test
check:
	$(PYTHON) -m pip check
	$(PYTHON) -m pipeline.check_environment
test:
	$(PYTHON) -m pytest -q
