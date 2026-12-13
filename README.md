# SDD – Systém prediktívnej údržby HJ-Mechanical

Implementovaný výsek **BS-01 – Včasné odhalenie zhoršeného technického stavu zariadenia** prijíma merania vibrácií, vyhodnotí ich podľa limitu konkrétneho stroja a uloží výsledok s prípadným upozornením. Opiera sa o [AIS.pdf](AIS.pdf), najmä § 5.2, a o kontrolné body A–E na slide 26 [prezentácie FIIT STU](SDD_FIIT_STU_architect_v4.pdf).

| Kontrolný bod | Obsah |
| --- | --- |
| A – Framework | [Roly, šablóny, verzie a kontroly](spec/FRAMEWORK.md) |
| B – Architecture Baseline | [Motivácia a user story](spec/motivation/bs-01.md), [hranice, kvalita a ArchiMate/UML pohľady](spec/architecture/README.md) |
| C – Specification Baseline | [Požiadavky](spec/requirements/bs-01.yaml), [pravidlá](spec/domain/rules.yaml), [kontrakt API](spec/contracts/openapi.yaml), [scenáre](spec/scenarios/bs-01.yaml), [ADR](spec/decisions/), [trasovateľnosť](spec/traceability.yaml) |
| D – Generated Slice | [Prompt v1.0](spec/prompts/P-01-baseline.md), [zachovaná v1.0](generated/baseline-v1.0/README.md), [výsledky testov](generated/GENERATION.md) |
| E – Change Experiment | [Zmena CH-01 a jej dôkazy](generated/CHANGE-EXPERIMENT.md), [prompt zmeny](spec/prompts/P-02-change.md) |

Priečinky `spec/`, `src/` a `tests/` obsahujú kandidáta **v1.1**. Pôvodný kandidát **v1.0** je spustiteľný zo snímky v `generated/`. Ukážkové limity sú predpoklady demonštrácie. Vlastníci požiadaviek a reviewer majú potvrdiť význam a schváliť baseline.

## Spustenie

Stačí Python 3.11 alebo novší so štandardným modulom SQLite. Z koreňa priečinka spusti testy a potom server v samostatnom termináli.

```bash
python3 -m unittest discover -s tests -v
python3 -m src.bs01 --config generated/demo-devices.json --db demo-v1.1.sqlite3
```

Druhý terminál odošle štyri nové merania s hodnotou 5.0 mm/s pri limite 4.5 mm/s. Pri opakovaní ukážky spusti server s novým súborom databázy.

```bash
for i in 1 2 3 4; do
  curl -sS -X POST http://127.0.0.1:8000/measurements \
    -H 'Content-Type: application/json' \
    -d "{\"measurement_id\":\"M-$i\",\"device_id\":\"CNC-ISEL\",\"measured_at\":\"2026-12-13T10:00:0${i}Z\",\"vibration_mm_s\":5.0}"
  printf '\n'
done
```

Všetky štyri odpovede pri prvom uložení majú HTTP 201 a `above_limit: true`. Iba tretia má objekt `alert`. Ostatné majú `alert: null`. Identické opakovanie vráti HTTP 200 s pôvodným výsledkom.

Diagramy majú editovateľné zdroje PlantUML v [spec/architecture](spec/architecture/README.md).
# ais-sdd-system-prediktivnej-udrzby
# ais-sdd-system-prediktivnej-udrzby
