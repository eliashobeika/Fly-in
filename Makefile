.PHONY: install run debug clean lint lint-strict

path ?= config.txt

install:
	python3 -m pip install flake8 mypy
	python3 -m pip install -r requirements.txt

run:
	python3 main.py "$(path)"

debug:
	python3 -m pdb main.py "$(path)"

clean:
	rm -rf __pycache__
	rm -rf .mypy_cache

lint:
	flake8 .
	mypy . --warn-return-any --warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs --check-untyped-defs

lint-strict:
	flake8 .
	mypy . --strict --ignore-missing-imports