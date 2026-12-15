# Súlad SDD balíka s modelom AIS (VERIFY_CHANGE)

- Režim: VERIFY_CHANGE. Report nemení špecifikáciu ani rozhodnutia.
- Specification baseline: 2.0.0 (spec/manifest.yaml), architecture_baseline: null.
- Podklad modelu: „AIS (1).pdf“ dodaný tímom 15. 12. 2026, obrázky 1–24 exportované zo Sparx EA.
- Oproti AIS.pdf v repozitári sa zmenil iba obrázok 23 (Technology Usage View – TO BE). Text kapitol 1–9 je rovnaký okrem tabuľky stavebných blokov v § 8.3. Zmenili sa ešte kapitoly 10–11 (plán a financie), ktoré nie sú predmetom SDD.
- Skontrolované obrázky: 3 Motivation TO BE, 9 Layered TO BE, 11 Requirements Realization TO BE, 15 Business Process Cooperation TO BE, 17 Application Cooperation TO BE, 19 Application Usage TO BE, 23 Technology Usage TO BE, 24 Implementation and Migration.
- Neskontrolované: všetky pohľady AS-IS, Organization, Solution Concept, Strategy, Product a Technology View TO BE.

## Výsledky

| # | Kontrola | Výsledok | Dôkaz |
| --- | --- | --- | --- |
| 1 | Názvy strojov | PASS | Obr. 9 a § 8.4 uvádzajú „CNC frézy Konečný a Isel“; balík používa CNC-KONECNY. |
| 2 | Vedúci schvaľuje každý zásah | PASS | Obr. 11 požiadavka „Zabezpečiť schválenie každého servisného zásahu vedúcim“ ↔ R-05, BR pre schválenie, BP-02. |
| 3 | Vyhodnotenie účinnosti (BS-03) | PASS s poznámkou | Obr. 19: proces „Vyhodnotenie účinnosti údržby“ používa Vedúci spoločnosti aj Výrobný pracovník. Balík po CH-02 priraďuje BP-03 iba ROLE-Manager; účasť výrobného pracovníka nie je zachytená. |
| 4 | Zberná brána ako externý prvok | PASS | Obr. 17 „Softvér zbernej a komunikačnej brány“ posiela „Prevádzkové merania“ ↔ EXT-Gateway, INT-01. |
| 5 | Business role „Technik dodávateľa“ | FAIL | V obr. 3, 9, 15, 19 nie je. Stakeholder SH-06 je „Naša spoločnosť – vývojár systému“ (§ 3). Model má aktérov Externý servis a Účtovníčka, ktorých balík ako roly nemá. ROLE-Technician vykonáva v pilote BS-04 a časť BS-05. |
| 6 | Application component | FAIL | Model: jeden komponent „Systém prediktívnej údržby“ so šiestimi aplikačnými funkciami a rozhraním „Webové rozhranie“. Balík: CMP-Web, CMP-Api, CMP-Monitoring, CMP-Workflow, CMP-Poller podľa pilot-components.puml, ktorý nie je v modeli. |
| 7 | Application services | FAIL | Model (obr. 19): Sprístupnenie upozornení a evidencia zistení; Plánovanie a schvaľovanie údržby; Evidencia vykonanej údržby; Sprístupnenie histórie meraní, upozornení a zásahov. Balík AS-01 až AS-07 má iné rozdelenie a názvy. AS-05 (incidenty) a AS-06 (konfigurácia) nemajú službu v modeli, iba požiadavky v obr. 11. |
| 8 | Business processes | FAIL | Model (obr. 15): Posúdenie upozornenia a kontrola zariadenia → Príprava návrhu servisného zásahu → Schválenie zásahu a odstavenia zariadenia → Koordinácia a zabezpečenie servisu → … → Evidencia výsledku servisného zásahu → Rozhodnutie o opätovnom zaradení do výroby. BP-01 až BP-03 sú hrubšie zlúčenia; BP-04 a BP-05 nemajú proces v modeli. |
| 9 | Data objects | FAIL | Model (obr. 9): Prevádzkové údaje; Evidencia zariadení a servisných zásahov; Upozornenia a odporúčania; business object Záznam o servisnom zásahu. Balík má 10 DO-* podľa kódu. Model ukazuje prístup funkcií (Read/Write), nie vlastníctvo, takže OQ-02 a OQ-05 ostávajú otvorené. |
| 10 | Goals | FAIL | Model (obr. 3): ciele Dodržanie termínov zákaziek, Minimalizovanie nákladov na údržbu, Minimalizovanie nechceného opotrebovania strojov, Maximalizovanie výrobnej kapacity. Balík G-01 až G-05 sú ciele scenárov z § 5 a nie sú na ne namapované. |
| 11 | Technológia | PASS (rozhodnutie tímu 15. 12. 2026: model je ukážka, lokálny beh a SQLite sú prijatá odchýlka pilota) | Model (obr. 9, 23): aplikácia beží v „Hostingové prostredie dodávateľa“, prístup cez webový prehliadač a mobilné zariadenia, brána cez podnikovú sieť, firewall a internet. Balík: NODE-LocalPilot na 127.0.0.1, SQLite. Model DBMS neurčuje. Odchýlka je zámer pilotu (NFR-02), no v balíku nie je označená ako rozdiel voči modelu. |
| 12 | Implementation and Migration | UNKNOWN → dá sa doplniť | Obr. 24: plateaus Reaktívna údržba (AS-IS), Pilotná prevádzka monitorovania, Prediktívna údržba v prevádzke (TO-BE); gapy, 3 work packages, 4 deliverables. implementation-context.yaml má plateaus null (OQ-07). |
| 13 | Enterprise Continuum | UNKNOWN → dá sa doplniť | § 8.2–8.3 nového PDF: ABB-01 až ABB-08, SBB-01 až SBB-08 so zdrojom, úrovňou, zrelosťou a rozhodnutím. reuse-catalog.yaml je prázdny (OQ-06). |

## Rozhodnutie tímu (15. 12. 2026)

SDD pilot má byť jednoduchý klikateľný model a ArchiMate model slúži ako ukážka. Odchýlky v technológii (riadok 11) a rozdelenie komponentov podľa vrstiev kódu namiesto šiestich funkcií modelu (riadok 6) sú prijaté; väzba komponentov na funkcie modelu sa nedopĺňa.

## Návrh opráv (čaká na rozhodnutie tímu)

- A. Zladiť aplikačnú vrstvu s modelom: jeden komponent „Systém prediktívnej údržby“, šesť aplikačných funkcií z obr. 17, štyri služby z obr. 19. Súčasné CMP-* a AS-* ponechať ako vnútorné moduly pilota s mapovaním na funkcie modelu.
- B. Rozhodnúť rolu technika (riadok 5): doplniť ju do modelu, alebo v pilote mapovať jej kroky na existujúcich aktérov.
- C. Preniesť obr. 24 a § 8.2–8.3 do implementation-context.yaml a reuse-catalog.yaml.
- E. Namapovať G-01 až G-05 na ciele a požiadavky z obr. 3 a 11.
