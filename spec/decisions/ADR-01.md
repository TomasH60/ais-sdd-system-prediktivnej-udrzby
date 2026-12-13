# ADR-01 – Limity vibrácií podľa zariadenia

Stav · proposed  
Vlastník · Softvérový architekt  
Verzia · 1.0

## Kontext

BS-01 vyžaduje nastaviť pravidlá podľa prevádzkových podmienok zariadenia. Výsek demonštruje detekciu prekročenia vibrácií.

## Zvažované možnosti

- Jeden spoločný limit má jednoduchú konfiguráciu, ale zvyšuje riziko nesprávnej klasifikácie rozdielnych strojov.
- Limit podľa zariadenia podporuje rozdielne technické podmienky a zachováva jednoduché vyhodnotenie.
- Adaptívny model potrebuje históriu, kontext pracovného režimu a kalibráciu.

## Riešenie

Použiť kladný konečný limit v mm/s podľa `device_id`, načítaný zo súboru pri štarte. Porovnávať pomocou `>`.

## Dôsledky

Pre každý monitorovaný stroj treba určiť a overiť limit. Zmena konfigurácie sa prejaví po reštarte. Ukážkové limity slúžia na demonštráciu a nepoužívajú sa na riadenie výroby.

Väzby · R-01, BR-02, AC-01, AC-05, [UML komponenty](../architecture/components.puml).
