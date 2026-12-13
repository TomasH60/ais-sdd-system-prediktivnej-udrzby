# P-02 v1.0 – Generovanie zmeny CH-01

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
