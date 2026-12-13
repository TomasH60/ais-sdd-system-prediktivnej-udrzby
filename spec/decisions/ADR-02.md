# ADR-02 – Lokálne HTTP a transakčné uloženie meraní

Stav · proposed  
Vlastník · Softvérový architekt  
Verzia · 1.0

## Kontext

Výsek potrebuje reprodukovateľný vstup aj možnosť preveriť odpoveď po výpadku klienta. Cieľová architektúra ráta s komunikačnou bránou, MQTT a šifrovaným prenosom.

## Zvažované možnosti

- HTTP s pamäťovým úložiskom je jednoduché, ale po reštarte stratí výsledky.
- HTTP so SQLite umožní lokálne overiť kontrakt, trvácnosť a súbežné opakovanie.
- MQTT broker a cloudová databáza by testovali aj infraštruktúru nezahrnutú do úvodnej iterácie.

## Riešenie

Pre demonštráciu použiť JSON cez HTTP na IPv4 loopback a súborovú databázu SQLite. V jednej transakcii skontrolovať globálne ID merania, vykonať vyhodnotenie a uložiť meranie s výsledkom. Použiť `BEGIN IMMEDIATE`, aby dva zápisy nemohli vyhodnotiť rovnaké ID ako nové.

## Dôsledky

SQLite serializuje zápisy. Upozornenie je súčasťou uloženej odpovede C-01. Cieľovú integráciu s bránou a produkčné zabezpečenie treba overiť pred pilotným nasadením.

Väzby · R-03, NFR-01, NFR-02, BR-04, C-01, [UML sekvencia](../architecture/sequence.puml).
