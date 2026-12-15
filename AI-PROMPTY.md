# AI prompty a záznam o použití AI

Jeden dokument so všetkými výstupmi k práci s AI, ktoré požadujú materiály predmetu. Zdrojové súbory zostávajú v [spec/prompts/](spec/prompts/) a [reports/](reports/); tento dokument ich zhromažďuje na jednom mieste.

## 1. Čo predmet požaduje

| Požiadavka | Zdroj v materiáloch predmetu | Kde je splnená |
| --- | --- | --- |
| Pravidlá práce AI v repozitári | SDD_PROJECT_TEMPLATE_v4, kap. 4.3; SDD_AI_RULES_v4 | [AGENTS.md](AGENTS.md) |
| Verziovaná šablóna promptu: rola, ID zmeny, autoritatívne vstupy, povolený rozsah, výstupy, kontroly, pravidlo „stop and ask“ | SDD_FIIT_STU_architect_v4, snímka „Opakovateľný prompt je súčasť rámca“ (PROMPT TEMPLATE) | [kap. 2](#2-šablóna-promptu) |
| Opakovateľný prompt obsahuje režim, Requirement alebo change request, baseline, povolené vstupy, požadovaný výstup, stop and ask, validácie a traceability | SDD_framework_pre_studentov_v4, kap. 16 | [kap. 3](#3-prompty-režimov-práce-ai) |
| Prompty pre štyri režimy PREPARE_SPEC, DESIGN_CONTRACT, IMPLEMENT_CHANGE, VERIFY_CHANGE; jeden prompt = jeden režim | SDD_PROJECT_TEMPLATE_v4, kap. 17; SDD_AI_RULES_v4, kap. 2 | [kap. 3](#3-prompty-režimov-práce-ai) |
| Kontrolný bod G4 Generation ready: verzia promptu, presný vstup, povolený rozsah | SDD_FIIT_STU_architect_v4 | [kap. 5](#5-prompty-generovania-a-dôkazy-kontrolné-body-d-a-e) |
| Kontrolné body D Generated slice (prompt, kód, testy, dôkazy) a E Change experiment | SDD_FIIT_STU_architect_v4 | [kap. 5](#5-prompty-generovania-a-dôkazy-kontrolné-body-d-a-e) |
| Opakovateľný prompt pre Enterprise Continuum, uložený a verziovaný v repozitári | Implementation, Migration, Enterprise Continuum, snímka 15 | [kap. 4](#4-prompt-pre-enterprise-continuum) |
| AI záznam: verzia promptu, použité vstupy, odpovede AI, otvorené otázky, rozhodnutia človeka | Implementation, Migration, Enterprise Continuum, snímka 16, bod 5 | [kap. 6](#6-záznam-o-použití-ai) |

Prompt ani odpoveď AI nie sú zdrojom pravdy (SDD_AI_RULES_v4, kap. 3). Platí schválená špecifikácia a rozhodnutia tímu.

## 2. Šablóna promptu

- Rola · softvérový architekt a implementátor.
- ID zmeny a verzia špecifikácie · doplň konkrétne ID a verziu.
- Autoritatívne vstupy · vypíš presné súbory vrátane predchádzajúcej verzie, ak ide o zmenu.
- Povolený rozsah · vymenuj súbory a dotknuté komponenty.
- Výstupy · kandidátsky kód, testy, aktualizované väzby, záznam generovania.
- Kontroly · uveď príkazy, očakávané výsledky a povinné dôkazy.
- Rozhodovanie · rozpory v správaní alebo v architektúre predlož vlastníkovi s možnosťami a dôsledkami. Zapracuj potvrdené rozhodnutie do špecifikácie pred vydaním.

## 3. Prompty režimov práce AI

Každý prompt má jeden režim podľa [AGENTS.md](AGENTS.md). Pri použití sa doplní konkrétne ID zmeny a verzia schváleného kontraktu.

### 3.1 PREPARE_SPEC (v1.0)

Zdroj: [spec/prompts/prepare-spec.md](spec/prompts/prepare-spec.md)

```text
Mode: PREPARE_SPEC
Change: <R-xx alebo CH-xx>
Specification baseline: 2.0.0

Prečítaj AGENTS.md a spec/manifest.yaml a registrované podklady v rozsahu úlohy.
Architektonické pohľady v spec/architecture/views/ použi podľa uvedeného baseline a stavu kontroly.
Pracovné návrhy (status draft) a neoverené údaje nepovažuj za schválené.
Skontroluj actors, process, Requirement, Service Realization,
Application Structure, Data Objects, rules a scenarios.

Priprav iba draft chýbajúcich specifications do spec/drafts/.
Ak treba ľudské rozhodnutie, vráť DECISION REQUIRED pre závislú časť.
Nezávislé drafty a zoznam otázok môžeš dokončiť. Nič neschvaľuj.
```

### 3.2 DESIGN_CONTRACT (v1.0)

Zdroj: [spec/prompts/design-contract.md](spec/prompts/design-contract.md)

```text
Mode: DESIGN_CONTRACT
Change: <R-xx alebo CH-xx>
Specification baseline: 2.0.0

Navrhni contract podľa approved architecture a spec/policies/contract-design-profile.yaml.
Použi registrované a človekom overené pohľady a textové podklady z manifestu.
Ak podstatnú väzbu z pohľadu nemožno overiť, neodhaduj ju.
Každú operation namapuj na Requirement, Application Service,
Component, rules, Data Objects a scenarios (spec/contracts/proposed/contract-mapping.yaml).

Výstup ulož do spec/contracts/proposed/ a report do reports/. Neschvaľuj ho.
Ak chýba integračné alebo business rozhodnutie, zastav sa.
```

### 3.3 IMPLEMENT_CHANGE (v1.0)

Zdroj: [spec/prompts/implement-change.md](spec/prompts/implement-change.md)

```text
Mode: IMPLEMENT_CHANGE
Change: <R-xx alebo CH-xx>
Specification baseline: 2.0.0
Approved contract: <ID a verzia zo spec/contracts/approved/>

Najprv priprav impact analysis a generation plan po súboroch.
Po kontrole vytvor najmenší candidate code v src/ a tests v tests/.
Nemeň approved contract ani component boundaries zo spec/application/components.yaml.
Aktualizuj spec/traceability/traceability.yaml.
Ak narazíš na chýbajúce rozhodnutie, vráť DECISION REQUIRED.
```

### 3.4 VERIFY_CHANGE (v1.0)

Zdroj: [spec/prompts/verify-change.md](spec/prompts/verify-change.md)

```text
Mode: VERIFY_CHANGE
Change: <R-xx alebo CH-xx>
Specification baseline: 2.0.0
Approved contract: <ID a verzia zo spec/contracts/approved/>

Nemeň specification, contract, code, tests ani rozhodnutia.
Výsledok môžeš zapísať iba ako nový validation report do reports/.
Skontroluj syntax, IDs, traceability, architecture boundaries,
zhodu code s contractom a pokrytie scenarios a invariants.
Testy spusti príkazom: python -m unittest discover -s tests -v

Každú kontrolu označ PASS, FAIL alebo UNKNOWN a pripoj dôkaz.
```

## 4. Prompt pre Enterprise Continuum

Zdroj: [spec/prompts/enterprise-continuum.md](spec/prompts/enterprise-continuum.md)

Opakovateľný prompt podľa materiálu predmetu „Implementation, Migration, Enterprise Continuum“ (snímky 15 a 16). Výstupom je kapitola 8 Enterprise Continuum v dokumente AIS a [katalóg reuse](spec/architecture/continuum/reuse-catalog.yaml). Záznam použitia je v [reports/ai-log.md](reports/ai-log.md).

```text
Prompt: ENTERPRISE CONTINUUM v1.0
Projekt: Implementácia prediktívnej údržby do výrobného procesu (HJ-Mechanical)

Rola
Si asistent enterprise a solution architekta. Nevymýšľaj chýbajúce assets,
produkty, verzie, ceny ani rozhodnutia.

Vstupy
Použi iba:
- EA model projektu: Layered View, Technology View a Technology Usage View TO-BE,
  Implementation and Migration Viewpoint,
- business scenáre BS-01 až BS-05 a ich stakeholderov,
- materiál predmetu Implementation, Migration, Enterprise Continuum,
- poznámky vyučujúceho k progress reportu,
- schválený zoznam existujúcich riešení a zariadení spoločnosti,
- verejné zdroje výrobcov, ak úloha žiada konkrétny produkt alebo cenu;
  pri každom údaji uveď zdroj.

Úloha
Navrhni Enterprise Continuum. Rozlíš Architecture a Solutions Continuum,
ABB a SBB a úrovne Foundation, Common Systems, Industry a Organization-Specific.
SBB pomenuj konkrétnou technológiou, produktom alebo normou.

Pre každú položku
ID, názov, typ (ABB/SBB), úroveň, účel v projekte, zdroj dôkazu, vlastník,
verzia, zrelosť, návrh reuse (použiť / upraviť / vyvinúť / odmietnuť),
prispôsobenie pre HJ-Mechanical a otvorené otázky.

Pravidlo
Ak vstup nestačí, označ hodnotu UNKNOWN, polož otázku človeku a navrhni,
kam sa má rozhodnutie zapísať. Nevyplň ju odhadom. Odhad použi iba vtedy,
keď ho tím výslovne povolí, a označ ho ako odhad.
Výber produktov potvrdzuje tím; tvoj návrh nie je rozhodnutie.

Výstup
1. Tabuľka úrovní Enterprise Continuum (Architecture a Solutions Continuum).
2. Aspoň dva páry ABB a SBB s vysvetlením, prečo SBB realizuje ABB (Guides, Supports).
3. Katalóg reuse: vlastník, verzia, zrelosť, obmedzenia, rozhodnutie.
4. Otvorené otázky pre tím a návrhy ADR.
5. Podklady pre záznam AI: použité vstupy, zdroje, neoverené údaje.
```

## 5. Prompty generovania a dôkazy (kontrolné body D a E)

Prompty P-01 až P-03 sú záznamy predchádzajúcich generovaní. Uvádzajú cesty platné v čase generovania; ich mapovanie na súčasnú štruktúru je v [spec/prompts/README.md](spec/prompts/README.md). Výsledky a logy testov sú v [generated/GENERATION.md](generated/GENERATION.md) a zmena CH-01 v [generated/CHANGE-EXPERIMENT.md](generated/CHANGE-EXPERIMENT.md).

| Kandidát | Prompt | Dôkaz |
| --- | --- | --- |
| v1.0 – výsek BS-01 | P-01 v1.0 | [log testov v1.0](generated/test-v1.0.log) |
| v1.1 – zmena CH-01 (kontrolný bod E) | P-02 v1.0 | [log testov v1.1](generated/test-v1.1.log), [test zmeny proti v1.0](generated/test-change-against-v1.0.log) |
| v2.0 – webový pilot BS-01 až BS-05 | P-03 v1.0 | [log testov v2.0](generated/test-v2.0.log), [skúška v prehliadači](generated/browser-v2.0.log) |

### 5.1 P-01 v1.0 – Generovanie výseku BS-01

Zdroj: [spec/prompts/P-01-baseline.md](spec/prompts/P-01-baseline.md)

**Rola.** Implementátor kandidátskeho výseku prediktívnej údržby.

**Zmena.** Prvá iterácia BS-01, špecifikácia v1.0, R-01 až R-03 a NFR-01 až NFR-02.

**Vstupy.** Všetky z kandidáta v1.0.

- `spec/motivation/bs-01.md` a `spec/architecture/README.md`, `components.puml`, `sequence.puml`
- `spec/requirements/bs-01.yaml` a `spec/domain/glossary.md`, `rules.yaml`
- `spec/contracts/openapi.yaml` a `spec/scenarios/bs-01.yaml`
- `spec/decisions/ADR-01.md`, `spec/decisions/ADR-02.md`, `spec/traceability.yaml`

**Povolený rozsah.** `src/`, `tests/` a záznamy generovania v `generated/`. Zmeny významu zapíš najskôr do kandidátskej špecifikácie a zaznamenaj dôvod. Nevytváraj ďalšie funkcionality mimo architektonického rozsahu.

**Výstupy.** Lokálny POST endpoint v Pythone so SQLite, ukážkové limity, testy pre AC-01 až AC-09 a výsledok spustenia. Použi štandardnú knižnicu Pythonu.

**Overenie.** Spusť `python3 -m unittest discover -s tests -v`. Zahrň HTTP, hraničné hodnoty, súbeh a reštart. Skontroluj zhodu scenárov s trasovacou maticou.

**Rozhodovanie.** Pri rozpore alebo chýbajúcom zmysle pravidla uveď možnosti a dôsledky v ADR. Výsledok označ ako kandidáta na ľudské review.

### 5.2 P-02 v1.0 – Generovanie zmeny CH-01

Zdroj: [spec/prompts/P-02-change.md](spec/prompts/P-02-change.md)

**Rola.** Implementátor zmeny pravidla upozornení.

**Zmena.** Kandidát špecifikácie v1.1. R-02 vytvorí upozornenie pri treťom po sebe nasledujúcom prekročení limitu.

**Vstupy.**

- Zachovaná špecifikácia, kód a testy z `generated/baseline-v1.0/`
- `spec/requirements/bs-01.yaml`, `spec/domain/rules.yaml`, `spec/domain/glossary.md`, `spec/decisions/ADR-03.md`
- `spec/contracts/openapi.yaml`, `spec/scenarios/bs-01.yaml`, `spec/architecture/sequence.puml`, `spec/traceability.yaml`

**Povolený rozsah.** Uprav pravidlo vo `src/bs01.py`, príslušné testy a záznamy experimentu. Zachovaj tvar API, individuálne limity, validáciu, transakciu a idempotenciu.

**Výstupy.** Aktualizuj vyhodnotenie s využitím uloženej histórie. Zahrň test resetu, oddelenia zariadení, reštartu, opakovania a časovo prehodených meraní. Aktualizuj trasovateľnosť pre AC-10 až AC-13.

**Overenie.** Najprv spusti testy CH-01 proti kandidátovi v1.0. Nové očakávania musia zlyhať pre pôvodné správanie. Potom spusti celú sadu proti v1.1 a zaznamenaj dôkaz oboch behov.

**Rozhodovanie.** Pravidlá pre poradie, reset a ďalšie prekročenia čerpaj z ADR-03. Ak vznikne rozpor, predlož ho vlastníkovi na review.

### 5.3 P-03 v1.0 – Generovanie webového pilotu v2.0

Zdroj: [spec/prompts/P-03-pilot.md](spec/prompts/P-03-pilot.md)

**Rola.** Implementátor lokálneho pilotu prediktívnej údržby.

**Zmena.** Rozšírenie BS-01 na BS-01 až BS-05 so spoločným stavom, webovým rozhraním a rolovými pracovnými postupmi.

**Vstupy.** AIS.pdf § 5.2–5.6, špecifikácia v1.1 pre C-01 a CH-01 a kandidát v2.0 v súboroch `spec/motivation/pilot.md`, `spec/requirements/pilot.yaml`, `spec/domain/pilot-rules.yaml`, `spec/scenarios/pilot.yaml`, `spec/contracts/pilot-api.yaml` a ADR-04.

**Povolený rozsah.** Lokálny Python server, SQLite, úprava spoločného príjmu meraní, webové zdroje, testy a záznamy generovania. Pôvodnú snímku v1.0 zachovaj. Pravidlo tretieho prekročenia, tvar odpovede C-01 a opakovanie meraní zachovaj. Doplň profil C-01 pre fyzikálne nevierohodnú hodnotu.

**Výstupy.** Navigácia a vykonateľné kroky pre päť scenárov. Ukladanie väzieb meranie–upozornenie–zásah–hodnotenie–zmena konfigurácie. Akceptačné dôkazy vrátane kontroly rolí, intervalov a aktivácie limitu po reštarte.

**Overenie.** Spusť `python3 -m unittest discover -s tests -v` a prehliadačovú skúšku ponuky a všetkých piatich reťazcov práce z README.

## 6. Záznam o použití AI

Zdroj: [reports/ai-log.md](reports/ai-log.md)

Záznam podľa materiálu predmetu „Implementation, Migration, Enterprise Continuum“ (snímka 16, bod 5 AI záznam): verzia promptu, použité vstupy, odpovede AI, otvorené otázky a rozhodnutia človeka. Odpoveď AI nie je zdrojom pravdy; platí to, čo potvrdil tím.

#### AI-01 · Enterprise Continuum

| Položka | Obsah |
| --- | --- |
| Prompt | [ENTERPRISE CONTINUUM v1.0](spec/prompts/enterprise-continuum.md) |
| AI asistent | Claude (claude.ai) |
| Dátum rozhodnutí | 12. 12. 2026 |
| Výstup | Kapitola 8 Enterprise Continuum dokumentu AIS (8.1 – 8.6) |
| Použité vstupy | EA model projektu (Layered View, Technology View a Technology Usage View TO-BE, Implementation and Migration Viewpoint), business scenáre, materiál predmetu o Enterprise Continuum, poznámka vyučujúceho k progress reportu 2 („konkrétne technológie spomenúť“), verejné cenníky a katalógy výrobcov |

##### Odpovede AI

1. Klasifikácia stavebných blokov do štyroch úrovní kontinua: ABB-01 až ABB-08 a SBB-01 až SBB-08, väzby Guides a Supports.
2. Prvý návrh riešenia Schaeffler OPTIME. AI pri ňom uviedla, že je určené pre rotačné stroje a štandardne sa pripája cez mobilnú sieť.
3. Po otázkach tímu zmenený návrh na ifm moneo s IO-Link mastrami a edgeGateway AE2100, ktoré pokryjú vibračné, tlakové aj teplotné snímače, a na doplnkový nástroj MaintainX pre schvaľovanie zásahov, keďže moneo ho nepodporuje.
4. Po rozhodnutí tímu o vlastnom softvéri (pozri Rozhodnutia človeka) prepracovaný katalóg reuse: snímače, IO-Link mastre a edgeGateway ifm ostali ako obstarávaný hardvér, platformu prediktívnej údržby a modul údržby a schvaľovania zásahov vyvíja a vlastní naša spoločnosť. Pri každom SBB je vlastník, verzia, zrelosť a rozhodnutie.
5. Výber snímačov a orientačné ceny z verejných zdrojov s odkazom na zdroj pri každej položke.

##### Otvorené otázky a odpovede tímu

| Otázka AI | Rozhodnutie tímu |
| --- | --- |
| Pripojí sa brána cez SIM kartu alebo cez podnikovú sieť? | Cez podnikovú sieť, tak ako v diagramoch. |
| Existuje brána, ktorá pokryje všetky typy strojov? | Tím požiadal o overenie; AI navrhla hardvér ifm (IO-Link mastre, edgeGateway) s platformou moneo namiesto OPTIME. Hardvér tím prijal, platformu neskôr nahradil vlastným softvérom. |
| Kto schvaľuje zásahy a zvládne evidenciu samotná brána? | Schvaľuje vedúci. Evidenciu nerobí brána, ale aplikácia. Návrh MaintainX tím nahradil vlastným modulom údržby a schvaľovania zásahov. |
| Aký firewall firma používa? | Existujúci TP-Link ER707-M2, v rozpočte za 0 €. |
| Odkiaľ vziať ceny? | Z verejných zdrojov; kde presné číslo nie je, tím povolil odhad. |
| Aký je maximálny tlak v hydraulike? | 250 bar, preto snímač PN7071 (0 – 250 bar). |
| Aká bude spotreba kreditov moneo? | Na začiatok balík IIoT Core s 500 kreditmi. Otázka zanikla po rozhodnutí o vlastnom softvéri. |
| Je k dispozícii ponuka na montáž? | Nie, cena montáže ostáva odhadom. |

##### Neoverené údaje

- Cena montáže: odhad 40 h × 35 €/h a 300 € materiál. Odhad povolil tím, ponuka nie je k dispozícii.

##### Rozhodnutia človeka

- Pripojenie brány cez podnikovú sieť, schvaľovanie zásahov vedúcim a použitie existujúceho firewallu TP-Link ER707-M2 (12. 12. 2026).
- Namiesto komerčných platforiem OPTIME, moneo a MaintainX tvorí prediktívnu údržbu softvér vyvíjaný a vlastnený našou spoločnosťou; HJ-Mechanical je pilotný zákazník. Aplikácia sa navrhuje ako produkt pre rôzne firmy, pre zákazníka sa iba nastavuje (12. 12. 2026, kapitola 8.5).
- moneo, OPTIME a MaintainX ostávajú v dokumente iba ako porovnanie existujúcich riešení (kapitola 4.7).
- Rozsah kapitoly sa zhoduje s prezentáciou, doplnené sú konkrétne technológie podľa poznámky vyučujúceho.

#### AI-02 · Zosúladenie SDD balíka so šablónou predmetu a úpravy pilota

| Položka | Obsah |
| --- | --- |
| Pravidlá práce AI | [AGENTS.md](AGENTS.md) (SDD_AI_RULES v4.0) |
| AI asistent | Claude Code |
| Dátum | 15. 12. 2026 |
| Použité vstupy | Repozitár SDD (spec/, src/, tests/, generated/), SDD_PROJECT_TEMPLATE_v4, SDD_framework_pre_studentov_v4, SDD_AI_RULES_v4, SDD_FIIT_STU_architect_v4, dokument AIS s diagramami zo Sparx EA |
| Výstup | Štruktúra spec/ podľa šablóny, manifest, drafty aplikačnej, technologickej a migračnej vrstvy, Gherkin scenáre, prompty režimov, [report súladu s modelom](reports/model-conformance-2026-12-15.md) |

##### Odpovede AI

1. Presun a zlúčenie existujúcich súborov do štruktúry šablóny bez zmeny znenia a ID; nové vrstvy v stave draft a otvorené otázky OQ-01 až OQ-09 v manifeste namiesto domýšľania.
2. Report súladu SDD balíka s diagramami modelu (VERIFY_CHANGE): zhody, rozdiely a návrhy opráv.
3. Úpravy pilota podľa pokynov tímu, overené automatickými testami a v prehliadači.

##### Otvorené otázky a odpovede tímu

| Otázka AI | Rozhodnutie tímu |
| --- | --- |
| Zosúladiť SDD balík s modelom vrstvu po vrstve? | Nie. SDD je jednoduchý klikateľný model, ArchiMate model slúži ako ukážka. |
| Vadí lokálny beh a SQLite oproti hostingu v modeli? | Nie, je to prijatá odchýlka pilota. |
| Doplniť väzbu komponentov pilota na šesť funkcií modelu? | Nie, nie je potrebná. |
| Je rola technika v rozpore s dokumentom AIS? | Nie, tak to má byť. |

##### Rozhodnutia človeka

- Stroj sa volá CNC fréza Konečný (ID CNC-KONECNY), v súlade s modelom.
- Z rozhrania sa odstránilo logo a blok „Pilotná prevádzka / Lokálna demonštrácia“.
- CH-02: hodnotenie účinnosti údržby (BS-03) ukladá vedúci namiesto technika.
- Rola „Technik dodávateľa“ sa premenovala na „Externý servis“ podľa diagramov.
