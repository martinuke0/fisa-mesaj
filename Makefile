.PHONY: test run

test:
	PYTHONPATH=src python3 -m unittest discover -s tests

run:
	@PYTHONPATH=src python3 -m fisa_mesaj examples/sample.json
