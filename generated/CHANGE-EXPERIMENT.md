# E – CH-01 · Tri prekročenia pred upozornením

Dôvod zmeny je obmedziť upozornenia na krátke výkyvy vibrácií. Požiadavka R-02 vo v1.0 vytvára upozornenie už pri prvom prekročení. Vo v1.1 vznikne jedno upozornenie pri treťom po sebe nasledujúcom prekročení limitu daného zariadenia. Meranie na limite alebo pod limitom ukončí sériu.

| Merania CNC-ISEL v poradí prijatia | Limit | Upozornenia vo v1.0 | Upozornenia vo v1.1 |
| --- | --- | --- | --- |
| 5.0 → 5.0 → 5.0 → 5.0 mm/s | 4.5 mm/s | pri 1., 2., 3. a 4. meraní | pri 3. meraní |
| 5.0 → 5.0 → 4.5 → 5.0 → 5.0 → 5.0 mm/s | 4.5 mm/s | pri 1., 2., 4., 5. a 6. meraní | pri 6. meraní |

## Dopad zmeny

| Artefakt | Úprava |
| --- | --- |
| [Požiadavka](../spec/requirements/requirements.yaml) a [pravidlá](../spec/requirements/business-rules.yaml) | R-02 v1.1, upravené BR-03, nové BR-05 pre poradie, oddelenie zariadení a reset. |
| [Rozhodnutie ADR-03](../spec/architecture/decisions/ADR-03.md) | Posúdenie alternatív, výber poradia uloženia a správanie po reštarte. |
| [Sekvencia](../spec/architecture/views/sequence.puml) a [OpenAPI](../spec/contracts/proposed/openapi.yaml) | Kontrola nedávnych meraní v transakcii. Odpoveď `alert` je počas prvých dvoch prekročení `null`, aj keď `above_limit` je `true`. |
| [Implementácia](../src/bs01.py) | Načítanie najviac troch posledných klasifikácií konkrétneho zariadenia zo SQLite a vyhodnotenie pred zápisom. |
| [Scenáre](../spec/stories/features/US-01.feature), [trasovanie](../spec/traceability/traceability.yaml) a [testy](../tests/test_change_experiment.py) | AC-10 až AC-13 overujú hranicu tretej vzorky, reset, nezávislosť zariadení, reštart a opakované požiadavky. |

## Zopakovať experiment

Z koreňa priečinka spusti nové akceptačné testy nad zachovaným kódom v1.0 bez kopírovania alebo prepisovania súborov.

```bash
(cd generated/baseline-v1.0 && python3 -m unittest discover -s ../../tests -p test_change_experiment.py -v)
```

Tento beh má skončiť zlyhaním, pretože očakávania testov vychádzajú z v1.1. Pri zmene sa skutočne vykonali štyri testovacie metódy a zlyhalo 16 asercií vrátane podtestov. [Log zlyhania proti v1.0](test-change-against-v1.0.log)

```bash
python3 -m unittest discover -s tests -v
```

Po implementácii vyhoveli všetky štyri testy experimentu a celá sada 14 testov. [Log kandidáta v1.1](test-v1.1.log)
