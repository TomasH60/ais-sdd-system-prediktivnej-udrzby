# Záznam o použití AI

Záznam podľa materiálu predmetu „Implementation, Migration, Enterprise Continuum“ (snímka 16, bod 5 AI záznam): verzia promptu, použité vstupy, odpovede AI, otvorené otázky a rozhodnutia človeka. Odpoveď AI nie je zdrojom pravdy; platí to, čo potvrdil tím.

## AI-01 · Enterprise Continuum

| Položka | Obsah |
| --- | --- |
| Prompt | [ENTERPRISE CONTINUUM v1.0](../spec/prompts/enterprise-continuum.md) |
| AI asistent | Claude (claude.ai) |
| Dátum rozhodnutí | 12. 12. 2026 |
| Výstup | Kapitola 8 Enterprise Continuum dokumentu AIS (8.1 – 8.6) |
| Použité vstupy | EA model projektu (Layered View, Technology View a Technology Usage View TO-BE, Implementation and Migration Viewpoint), business scenáre, materiál predmetu o Enterprise Continuum, poznámka vyučujúceho k progress reportu 2 („konkrétne technológie spomenúť“), verejné cenníky a katalógy výrobcov |

### Odpovede AI

1. Klasifikácia stavebných blokov do štyroch úrovní kontinua: ABB-01 až ABB-08 a SBB-01 až SBB-08, väzby Guides a Supports.
2. Prvý návrh riešenia Schaeffler OPTIME. AI pri ňom uviedla, že je určené pre rotačné stroje a štandardne sa pripája cez mobilnú sieť.
3. Po otázkach tímu zmenený návrh na ifm moneo s IO-Link mastrami a edgeGateway AE2100, ktoré pokryjú vibračné, tlakové aj teplotné snímače, a na doplnkový nástroj MaintainX pre schvaľovanie zásahov, keďže moneo ho nepodporuje.
4. Po rozhodnutí tímu o vlastnom softvéri (pozri Rozhodnutia človeka) prepracovaný katalóg reuse: snímače, IO-Link mastre a edgeGateway ifm ostali ako obstarávaný hardvér, platformu prediktívnej údržby a modul údržby a schvaľovania zásahov vyvíja a vlastní naša spoločnosť. Pri každom SBB je vlastník, verzia, zrelosť a rozhodnutie.
5. Výber snímačov a orientačné ceny z verejných zdrojov s odkazom na zdroj pri každej položke.

### Otvorené otázky a odpovede tímu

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

### Neoverené údaje

- Cena montáže: odhad 40 h × 35 €/h a 300 € materiál. Odhad povolil tím, ponuka nie je k dispozícii.

### Rozhodnutia človeka

- Pripojenie brány cez podnikovú sieť, schvaľovanie zásahov vedúcim a použitie existujúceho firewallu TP-Link ER707-M2 (12. 12. 2026).
- Namiesto komerčných platforiem OPTIME, moneo a MaintainX tvorí prediktívnu údržbu softvér vyvíjaný a vlastnený našou spoločnosťou; HJ-Mechanical je pilotný zákazník. Aplikácia sa navrhuje ako produkt pre rôzne firmy, pre zákazníka sa iba nastavuje (12. 12. 2026, kapitola 8.5).
- moneo, OPTIME a MaintainX ostávajú v dokumente iba ako porovnanie existujúcich riešení (kapitola 4.7).
- Rozsah kapitoly sa zhoduje s prezentáciou, doplnené sú konkrétne technológie podľa poznámky vyučujúceho.

## AI-02 · Zosúladenie SDD balíka so šablónou predmetu a úpravy pilota

| Položka | Obsah |
| --- | --- |
| Pravidlá práce AI | [AGENTS.md](../AGENTS.md) (SDD_AI_RULES v4.0) |
| AI asistent | Claude Code |
| Dátum | 15. 12. 2026 |
| Použité vstupy | Repozitár SDD (spec/, src/, tests/, generated/), SDD_PROJECT_TEMPLATE_v4, SDD_framework_pre_studentov_v4, SDD_AI_RULES_v4, SDD_FIIT_STU_architect_v4, dokument AIS s diagramami zo Sparx EA |
| Výstup | Štruktúra spec/ podľa šablóny, manifest, drafty aplikačnej, technologickej a migračnej vrstvy, Gherkin scenáre, prompty režimov, [report súladu s modelom](model-conformance-2026-12-15.md) |

### Odpovede AI

1. Presun a zlúčenie existujúcich súborov do štruktúry šablóny bez zmeny znenia a ID; nové vrstvy v stave draft a otvorené otázky OQ-01 až OQ-09 v manifeste namiesto domýšľania.
2. Report súladu SDD balíka s diagramami modelu (VERIFY_CHANGE): zhody, rozdiely a návrhy opráv.
3. Úpravy pilota podľa pokynov tímu, overené automatickými testami a v prehliadači.

### Otvorené otázky a odpovede tímu

| Otázka AI | Rozhodnutie tímu |
| --- | --- |
| Zosúladiť SDD balík s modelom vrstvu po vrstve? | Nie. SDD je jednoduchý klikateľný model, ArchiMate model slúži ako ukážka. |
| Vadí lokálny beh a SQLite oproti hostingu v modeli? | Nie, je to prijatá odchýlka pilota. |
| Doplniť väzbu komponentov pilota na šesť funkcií modelu? | Nie, nie je potrebná. |
| Je rola technika v rozpore s dokumentom AIS? | Nie, tak to má byť. |

### Rozhodnutia človeka

- Stroj sa volá CNC fréza Konečný (ID CNC-KONECNY), v súlade s modelom.
- Z rozhrania sa odstránilo logo a blok „Pilotná prevádzka / Lokálna demonštrácia“.
- CH-02: hodnotenie účinnosti údržby (BS-03) ukladá vedúci namiesto technika.
- Rola „Technik dodávateľa“ sa premenovala na „Externý servis“ podľa diagramov.
