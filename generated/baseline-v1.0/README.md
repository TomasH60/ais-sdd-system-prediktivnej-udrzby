# Kandidát BS-01 v1.0

Snímka pred CH-01 obsahuje pôvodnú špecifikáciu, implementáciu a testy. Každé nové nadlimitné meranie vytvára upozornenie.

Z tohto priečinka spusti:

```bash
python3 -m unittest discover -s tests -v
python3 -m src.bs01 --config ../demo-devices.json --db demo-v1.0.sqlite3
```

[Prompt v1.0](spec/prompts/P-01-baseline.md) · [Dôkaz testov](../test-v1.0.log) · [Experiment zmeny](../CHANGE-EXPERIMENT.md)
