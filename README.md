# SDD – Prediktívna údržba HJ-Mechanical

Lokálny webový pilot v2.0 pokrýva päť business scenárov z [AIS.pdf](AIS.pdf), § 5.2–5.6. Scenáre zdieľajú jednu SQLite databázu a pracujú s rovnakými zariadeniami, meraniami, incidentmi a servisnými záznamami.

## Spustenie webového pilota

Potrebuješ Python 3.11 alebo novší. Z koreňa priečinka spusti:

```bash
python3 -m src.app --port 8010
```

Otvor [http://127.0.0.1:8010](http://127.0.0.1:8010). Server nechaj bežať v termináli. Pri prvom spustení naplní súbor `pilot-v2.sqlite3` ukážkovými zariadeniami a meraniami. Zmeny zostanú uložené aj po reštarte. Na novú ukážku použi `--db nova-ukazka.sqlite3`. Prepínač `--empty` spustí databázu bez predvyplnených meraní.

## Päť scenárov v rozhraní

Rolu prepínaš vpravo hore. Obsluha, vedúci a externý servis majú odlišné pracovné kroky. Roly sú v pilote simulované.

| Scenár | Čo preklikať |
| --- | --- |
| **BS-01 · Monitoring** | Otvor existujúce upozornenie a ako obsluha zapíš zistenia a výsledok kontroly. Na overenie pravidla pridaj pre CNC Isel jedno meranie 3,0 mm/s a potom tri nové merania 5,0 mm/s pri limite 4,5 mm/s. |
| **BS-02 · Servisné zásahy** | Z potvrdeného upozornenia navrhni zásah. Ako vedúci schváľ termín. Ako obsluha začni zásah a zapíš výsledok. Ako vedúci ho uzavri s rozhodnutím o návrate do výroby. |
| **BS-03 · Vyhodnotenie** | Vyber zariadenie a obdobie. Ako vedúci ulož hodnotenie so zisteniami a odporúčaním, schváľ ho a otvor požiadavku na zmenu konfigurácie. |
| **BS-04 · Výpadky merania** | Simuluj nevierohodné meranie. Ako obsluha zapíš kontrolu a incident nahlás. Ako externý servis zapíš diagnózu a plán. Ak treba odstavenie, vedúci ho schváli. Po verifikácii pridaj platné meranie a skontroluj obnovenie. Server zároveň vyhodnocuje aj chýbajúce merania podľa intervalu zariadenia. |
| **BS-05 · Konfigurácia** | Ako vedúci vytvor alebo použi požiadavku z BS-03. Ako externý servis navrhni parametre, ako vedúci ich schváľ a ako externý servis spusti skúšku. Ako obsluha over skúšobnú hodnotu, ako externý servis zapíš zaškolenie a ako vedúci aktivuj konfiguráciu. Nový limit sa použije na ďalšie merania a zmena sa zobrazí v histórii. |

Merania, práca servisu a rozhodnutia aktérov sa dajú predviesť lokálne. Pripojenie reálnych snímačov a produkčná autentifikácia sú ďalšou etapou pilotu.

## SDD podľa prezentácie FIIT STU

| Kontrolný bod | Artefakty |
| --- | --- |
| A · Framework | [Roly, šablóny, verzie a kontroly](spec/FRAMEWORK.md), [manifest](spec/manifest.yaml), [pravidlá práce AI](AGENTS.md) |
| B · Architecture Baseline | [Motivácia a príbehy BS-01 až BS-05](spec/business/scenarios/pilot.md), [aktéri a procesy](spec/business/actors-processes.yaml), [architektúra a diagramy](spec/architecture/views/README.md), [aplikačná vrstva](spec/application/), [technológia](spec/technology/) |
| C · Specification Baseline | [Požiadavky](spec/requirements/requirements.yaml), [kvalita](spec/requirements/quality-requirements.yaml), [pravidlá](spec/requirements/business-rules.yaml), [user stories a Gherkin](spec/stories/), [OpenAPI](spec/contracts/proposed/pilot-api.yaml), [ADR](spec/architecture/decisions/), [trasovateľnosť](spec/traceability/traceability.yaml) |
| D · Generated Slice | [AI prompty a záznam AI](AI-PROMPTY.md), [prompty režimov AI](spec/prompts/README.md), [prompt v2.0](spec/prompts/P-03-pilot.md), [implementácia](src/app.py), [akceptačné testy](tests/test_pilot.py), [dôkaz generovania](generated/GENERATION.md) |
| E · Change Experiment | [Zmena CH-01](generated/CHANGE-EXPERIMENT.md), [prompt zmeny](spec/prompts/P-02-change.md), [pôvodný kandidát v1.0](generated/baseline-v1.0/README.md) |

Štruktúra `spec/` zodpovedá SDD_PROJECT_TEMPLATE_v4. Nové súbory aplikačnej, technologickej a migračnej vrstvy sú v stave `draft` a otvorené otázky na ich potvrdenie sú v [manifeste](spec/manifest.yaml). Žiadny kontrakt zatiaľ nie je v `spec/contracts/approved/`. Ukážkové limity pilota sú v `config/demo-devices.json`.

Princíp tretej nadlimitnej hodnoty z experimentu CH-01 používa aj webový pilot. Pôvodný samostatný endpoint sa dá spustiť príkazom `python3 -m src.bs01 --config config/demo-devices.json --db demo-v1.1.sqlite3`.

## Overenie

```bash
python3 -m unittest discover -s tests -v
```

Výsledky sú v [dôkazoch generovania](generated/GENERATION.md). Význam pilotných limitov a schválenie baseline overujú vlastníci požiadaviek podľa [rámca SDD](spec/FRAMEWORK.md).
