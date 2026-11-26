PY      := .venv/bin/python
export PYTHONHASHSEED := 0

.PHONY: venv up down test session1 results clean

venv: .venv/.installed

.venv/.installed: pyproject.toml
	python3.12 -m venv .venv
	$(PY) -m pip install --quiet --upgrade pip
	$(PY) -m pip install --quiet -e '.[dev]'
	touch $@

up:
	docker compose up -d --wait

down:
	docker compose down -v

test: venv up
	$(PY) -m pytest

session1: venv up
	$(PY) -m scripts.random_transfers --seed 42 --n 1000

results:
	@echo "make results: nothing to generate yet (M0)."

clean: down
	rm -rf .venv .pytest_cache .hypothesis *.egg-info
