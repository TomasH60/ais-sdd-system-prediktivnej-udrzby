# ENTERPRISE CONTINUUM v1.0

Opakovateľný prompt podľa materiálu predmetu „Implementation, Migration, Enterprise Continuum“ (snímky 15 a 16). Výstupom je kapitola 8 Enterprise Continuum v dokumente AIS a [katalóg reuse](../architecture/continuum/reuse-catalog.yaml). Záznam použitia je v [reports/ai-log.md](../../reports/ai-log.md).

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
