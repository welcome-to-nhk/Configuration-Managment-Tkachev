PYTHON ?= python3

.PHONY: install run test clean

install:
	$(PYTHON) -m pip install -r requirements.txt

run:
	$(PYTHON) -m src.cli -o $(OUT)

test:
	$(PYTHON) -m unittest discover -s tests -v

clean:
	rm -rf __pycache__ src/__pycache__ tests/__pycache__ .pytest_cache
