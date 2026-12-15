# ARA 906 — Robótica
.PHONY: test demo grafico serve assets check clean

test:
	python3 -m unittest discover -s tests -v

demo:
	./bin/ara906 demo

grafico:
	./bin/ara906 grafico assets/grafico.svg

serve:
	./bin/ara906 serve

assets:
	python3 tools/make_assets.py

check: test
	./bin/ara906 grafico /tmp/ara906-grafico-check.svg
	diff assets/grafico.svg /tmp/ara906-grafico-check.svg
	./bin/ara906 demo > /dev/null

clean:
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
