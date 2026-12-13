# P-03 v1.0 – Generovanie webového pilotu v2.0

**Rola.** Implementátor lokálneho pilotu prediktívnej údržby.

**Zmena.** Rozšírenie BS-01 na BS-01 až BS-05 so spoločným stavom, webovým rozhraním a rolovými pracovnými postupmi.

**Vstupy.** AIS.pdf § 5.2–5.6, špecifikácia v1.1 pre C-01 a CH-01 a kandidát v2.0 v súboroch `spec/motivation/pilot.md`, `spec/requirements/pilot.yaml`, `spec/domain/pilot-rules.yaml`, `spec/scenarios/pilot.yaml`, `spec/contracts/pilot-api.yaml` a ADR-04.

**Povolený rozsah.** Lokálny Python server, SQLite, úprava spoločného príjmu meraní, webové zdroje, testy a záznamy generovania. Pôvodnú snímku v1.0 zachovaj. Pravidlo tretieho prekročenia, tvar odpovede C-01 a opakovanie meraní zachovaj. Doplň profil C-01 pre fyzikálne nevierohodnú hodnotu.

**Výstupy.** Navigácia a vykonateľné kroky pre päť scenárov. Ukladanie väzieb meranie–upozornenie–zásah–hodnotenie–zmena konfigurácie. Akceptačné dôkazy vrátane kontroly rolí, intervalov a aktivácie limitu po reštarte.

**Overenie.** Spusť `python3 -m unittest discover -s tests -v` a prehliadačovú skúšku ponuky a všetkých piatich reťazcov práce z README.
