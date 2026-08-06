PYTHON  := python3
PIP     := $(PYTHON) -m pip
MAP     ?= maps/easy/01_linear_path.txt
SRC		:= *.py

MYPY_FLAGS := --warn-return-any --warn-unused-ignores \
              --ignore-missing-imports --disallow-untyped-defs \
              --check-untyped-defs

.PHONY: install run gui debug clean lint lint-strict bench help

help:
	@echo "make install      install dependencies"
	@echo "make run          run the simulation   (MAP=path/to/map.txt)"
	@echo "make gui          run with the graphical interface"
	@echo "make debug        run under pdb"
	@echo "make clean        remove caches"
	@echo "make lint         flake8 + mypy"
	@echo "make lint-strict  flake8 + mypy --strict"
	@echo "make bench        run every provided map against its target"

install:
	uv sync

run:
	uv run $(PYTHON) main.py $(MAP)

gui:
	uv run $(PYTHON) main.py $(MAP) --gui

debug:
	$(PYTHON) -m pdb main.py $(MAP)

clean:
	rm -rf __pycache__ .mypy_cache .pytest_cache
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete

lint:
	flake8 $(SRC)
	mypy $(SRC) $(MYPY_FLAGS)

lint-strict:
	flake8 $(SRC)
	mypy $(SRC) --strict

bench:
	uv run $(PYTHON) benchmark.py