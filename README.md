# SDD – Prediktívna údržba HJ-Mechanical

Lokálny webový pilot v2.0 pokrýva päť business scenárov z [AIS.pdf](AIS.pdf), § 5.2–5.6. Scenáre zdieľajú jednu SQLite databázu a pracujú s rovnakými zariadeniami, meraniami, incidentmi a servisnými záznamami.

## Spustenie webového pilota

Potrebuješ Python 3.11 alebo novší. Z koreňa priečinka spusti:

```bash
python3 -m src.app --port 8010
```

Otvor [http://127.0.0.1:8010](http://127.0.0.1:8010). Server nechaj bežať v termináli. Pri prvom spustení naplní súbor `pilot-v2.sqlite3` ukážkovými zariadeniami a meraniami. Zmeny zostanú uložené aj po reštarte. Na novú ukážku použi `--db nova-ukazka.sqlite3`. Prepínač `--empty` spustí databázu bez predvyplnených meraní.

## Päť scenárov v rozhraní

Rolu prepínaš vpravo hore. Obsluha, vedúci a technik majú odlišné pracovné kroky. Roly sú v pilote simulované.

| Scenár | Čo preklikať |
| --- | --- |
| **BS-01 · Monitoring** | Otvor existujúce upozornenie a ako obsluha zapíš zistenia a výsledok kontroly. Na overenie pravidla pridaj pre CNC Isel jedno meranie 3,0 mm/s a potom tri nové merania 5,0 mm/s pri limite 4,5 mm/s. |
| **BS-02 · Servisné zásahy** | Z potvrdeného upozornenia navrhni zásah. Ako vedúci schváľ termín. Ako obsluha začni zásah a zapíš výsledok. Ako vedúci ho uzavri s rozhodnutím o návrate do výroby. |
| **BS-03 · Vyhodnotenie** | Vyber zariadenie a obdobie. Ako technik ulož hodnotenie so zisteniami a odporúčaním. Ako vedúci ho schváľ a otvor požiadavku na zmenu konfigurácie. |
| **BS-04 · Výpadky merania** | Simuluj nevierohodné meranie. Ako obsluha zapíš kontrolu a incident nahlás. Ako technik zapíš diagnózu a plán. Ak treba odstavenie, vedúci ho schváli. Po verifikácii pridaj platné meranie a skontroluj obnovenie. Server zároveň vyhodnocuje aj chýbajúce merania podľa intervalu zariadenia. |
| **BS-05 · Konfigurácia** | Ako vedúci vytvor alebo použi požiadavku z BS-03. Ako technik navrhni parametre, ako vedúci ich schváľ a ako technik spusti skúšku. Ako obsluha over skúšobnú hodnotu, ako technik zapíš zaškolenie a ako vedúci aktivuj konfiguráciu. Nový limit sa použije na ďalšie merania a zmena sa zobrazí v histórii. |

Merania, práca servisu a rozhodnutia aktérov sa dajú predviesť lokálne. Pripojenie reálnych snímačov a produkčná autentifikácia sú ďalšou etapou pilotu.

## SDD podľa prezentácie FIIT STU

| Kontrolný bod | Artefakty |
| --- | --- |
| A · Framework | [Roly, šablóny, verzie a kontroly](spec/FRAMEWORK.md) |
| B · Architecture Baseline | [Motivácia a príbehy BS-01 až BS-05](spec/motivation/pilot.md), [architektúra a diagramy](spec/architecture/README.md) |
| C · Specification Baseline | [Pôvodné požiadavky BS-01](spec/requirements/bs-01.yaml), [požiadavky pilotu](spec/requirements/pilot.yaml), [pravidlá](spec/domain/pilot-rules.yaml), [OpenAPI](spec/contracts/pilot-api.yaml), [akceptačné scenáre](spec/scenarios/pilot.yaml), [ADR](spec/decisions/), [trasovateľnosť](spec/traceability.yaml) |
| D · Generated Slice | [Prompt v2.0](spec/prompts/P-03-pilot.md), [implementácia](src/app.py), [akceptačné testy](tests/test_pilot.py), [dôkaz generovania](generated/GENERATION.md) |
| E · Change Experiment | [Zmena CH-01](generated/CHANGE-EXPERIMENT.md), [prompt zmeny](spec/prompts/P-02-change.md), [pôvodný kandidát v1.0](generated/baseline-v1.0/README.md) |

Princíp tretej nadlimitnej hodnoty z experimentu CH-01 používa aj webový pilot. Pôvodný samostatný endpoint sa dá spustiť príkazom `python3 -m src.bs01 --config generated/demo-devices.json --db demo-v1.1.sqlite3`.

## Overenie

```bash
python3 -m unittest discover -s tests -v
```

Výsledky sú v [dôkazoch generovania](generated/GENERATION.md). Význam pilotných limitov a schválenie baseline overujú vlastníci požiadaviek podľa [rámca SDD](spec/FRAMEWORK.md).
