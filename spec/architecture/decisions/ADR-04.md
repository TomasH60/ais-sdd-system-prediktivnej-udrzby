# ADR-04 – Spoločný lokálny pilot s rolovými pracovnými postupmi

Stav · proposed  
Vlastník · Softvérový architekt  
Verzia · 2.0

## Kontext

Päť business scenárov potrebuje spoločné údaje. Upozornenie je vstupom zásahu, servisné záznamy sú podkladom hodnotenia a schválené hodnotenie môže viesť k zmene konfigurácie.

## Zvažované možnosti

- Oddelené prototypy obrazoviek majú jednoduchú obsluhu, ale nepreukážu prenos údajov ani výsledky pracovných krokov.
- Spoločné lokálne API, SQLite a serverom podávaný frontend umožnia overiť prepojené procesy s jedným spustením.
- Plné nasadenie s MQTT, samostatným používateľským systémom a zariadeniami si vyžaduje integračné a prevádzkové prostredie zákazníka.

## Riešenie

Použiť existujúce vyhodnocovanie BS-01 a doplniť lokálne webové rozhranie so spoločnou SQLite databázou. Každý úspešný pracovný krok mení stav a zapisuje čas a rolu v jednej transakcii. Roly vyberá demonštrujúci používateľ a server overuje povolené prechody. Platné prevádzkové meranie je súčasne potvrdením obnovy incidentu, keď externý servis už vykonal krok overenia.

## Dôsledky

Pilot je spustiteľný bez balíčkov a integrácií. Rozhranie simuluje príchod snímačových hodnôt a úkony ľudí. Produkčný pilot si vyžiada autentifikáciu, reálne identity a oprávnenia, TLS, integráciu so zariadeniami a kalibráciu limitov.

Väzby · R-04 až R-09, NFR-03, NFR-04, AC-14 až AC-22, [komponenty](../views/pilot-components.puml).
