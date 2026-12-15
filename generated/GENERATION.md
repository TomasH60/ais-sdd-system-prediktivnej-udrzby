# D – Generovanie a dôkaz zhody

| Kandidát | Vstupy | Výstup generovania | Skutočný výsledok |
| --- | --- | --- | --- |
| v1.0 | [Snímka špecifikácie](baseline-v1.0/spec/FRAMEWORK.md), [P-01 v1.0](baseline-v1.0/spec/prompts/P-01-baseline.md) | [Zdrojový kód](baseline-v1.0/src/bs01.py), [testy](baseline-v1.0/tests/test_bs01.py) | 11 úspešných testov · [log](test-v1.0.log) |
| v1.1 | [Špecifikácia v1.1](../spec/requirements/requirements.yaml), [P-02 v1.0](../spec/prompts/P-02-change.md) | [Zdrojový kód](../src/bs01.py), [akceptačné testy](../tests/test_bs01.py), [testy experimentu](../tests/test_change_experiment.py) | 14 úspešných testov · [log](test-v1.1.log) |
| v2.0 | [Špecifikácia pilotu](../spec/requirements/requirements.yaml), [kontrakt](../spec/contracts/proposed/pilot-api.yaml), [P-03 v1.0](../spec/prompts/P-03-pilot.md) | [Lokálny server](../src/app.py), [webové rozhranie](../src/web/index.html), [akceptačné testy](../tests/test_pilot.py) | 23 úspešných testov · [log](test-v2.0.log) · [skúška v prehliadači](browser-v2.0.log) |

Codex vytvoril kandidátsku špecifikáciu, implementáciu a testy v jednej relácii na základe AIS.pdf, prezentácie FIIT STU a výberu výseku a zmeny v zadaní. P-01 a P-02 zapisujú reprodukovateľné zadania pre ďalšie generovanie. Každý beh použil Python 3.12.3, dočasnú SQLite databázu a pri HTTP testoch lokálne pripojenie na 127.0.0.1. Testy boli vykonané 13. decembra 2026.

Príkaz `python3 -m unittest discover -s tests -v` sa spúšťa v koreňovom priečinku danej verzie. [Trasovacia matica](../spec/traceability/traceability.yaml) odkazuje na konkrétne akceptačné testy.

Stav vydania · kandidát na ľudské review. Automatické testy overujú popísaný výsek. O výbere limitov pre pilot a schválení ADR rozhodujú vlastníci uvedení v [rámci](../spec/FRAMEWORK.md).

Pri spustení cez `python3 -m src.bs01` vytvorila v1.0 upozornenia pri meraniach 1, 2, 3 a 4. V1.1 pri rovnakom vstupe vytvorila upozornenie pri meraní 3. Pri spustení v1.1 nad databázou z v1.0 vrátilo opakovanie pôvodného merania uloženú odpoveď. Ďalšie prekročenie bolo piate v uloženej sérii a vrátilo `alert: null`.

V oboch verziách sa overili odkazy z požiadaviek na pravidlá, ADR, modely a existujúce testovacie metódy, vnútorné odkazy OpenAPI, schémy komponentov aj príklad merania. Diagramy sa dodávajú v editovateľnom formáte PlantUML.


## Overenie pilotu v2.0

Codex doplnil webový pilot a pracovné postupy podľa AIS.pdf § 5.2–5.6. Testy sa spustili 13. decembra 2026 na Pythone 3.12.3 s dočasnými databázami. Automatické testy pokryli roly a nepovolené prechody, väzbu upozornenia na zásah, ukazovatele, chýbajúce a nevierohodné merania a účinnosť nového limitu po reštarte.

V headless Chromium prešiel celý postup cez používateľské rozhranie od posúdenia upozornenia po uzavretý zásah, schválené hodnotenie a zaradenie zariadenia z hodnotenia. Samostatne sa overil nevierohodný údaj, diagnostika a obnovenie platným meraním. Rozloženie sa overilo pri šírkach 1440 a 390 px. Test nepoužíval fyzické zariadenia ani produkčné účty.

Strojová kontrola potvrdila odkazy medzi 13 požiadavkami, 22 akceptačnými scenármi, pravidlami, ADR a testovacími metódami, ako aj zhodu 25 zdokumentovaných krokov a rolí s implementáciou API.
