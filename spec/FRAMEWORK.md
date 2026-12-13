# A – Rámec Specification Driven Design

| Záznam | Umiestnenie | Vlastník roly |
| --- | --- | --- |
| Motivácia, rozsah a architektonické modely | `motivation/`, `architecture/` | Podnikový architekt, softvérový architekt |
| Požiadavky, slovník, pravidlá a scenáre | `requirements/`, `domain/`, `scenarios/` | Doménový analytik, význam potvrdzuje zodpovedný výrobný pracovník |
| API a rozhodnutia | `contracts/`, `decisions/` | Softvérový architekt |
| Prompty, kód a technické kontroly | `prompts/`, `../src/`, `../tests/` | Vývojár |
| Trasovateľnosť, dôkazy a schválenie baseline | `traceability.yaml`, `../generated/` | Reviewer a vlastník príslušnej požiadavky |

Roly sú navrhnuté pre študentský tím. Člen tímu môže zastávať viac rolí. Záznamy čakajúce na ľudské potvrdenie majú stav `proposed`.

## Zdroj pravdy a verzie

- `requirements/` určuje záväzné správanie a kvalitu po schválení. `domain/` spresňuje pravidlá, `contracts/` definuje verejnú hranicu a `scenarios/` obsahuje príklady, podľa ktorých sa hodnotí zhoda.
- Významné voľby sa zaznamenajú v ADR. Modely, YAML, scenáre a ADR sa menia v jednej revízii. Rozpor rieši vlastník požiadavky a reviewer pred schválením zmeny.
- Kód, testy a záznamy behov sú odvodené výstupy. Verziu vstupnej špecifikácie a promptu uvádza záznam generovania v `generated/`.
- ID zostávajú stabilné pri zmene znenia. Pre tento projekt verzie `1.0`, `1.1` a `2.0` označujú konzistentné sady vstupov. Pri schválení sa zaznamená verzia, reviewer, dátum a výsledok kontrol. Po zavedení Git sa každá schválená verzia označí tagom `spec-vX.Y`.
- Použité prefixy sú `G` cieľ, `US` user story, `R` funkčná požiadavka, `NFR` kvalita, `BR` pravidlo, `C` kontrakt, `AC` scenár, `ADR` rozhodnutie a `CH` zmena. Stabilnú identifikáciu testu tvorí názov triedy a metódy z trasovacej matice.

## Kontroly zmeny

| Kontrola z prednášky | Kritérium |
| --- | --- |
| G0 | Tím potvrdil štruktúru, šablóny, vlastníkov a verzovanie. |
| G1 | Architekt potvrdil cieľ, hranice, modely a kvalitatívne požiadavky. |
| G2 | Analytik overil požiadavky, pravidlá, chyby a akceptačné scenáre. |
| G3 | Vlastníci potvrdili architektonické rozhodnutia a dôsledky. |
| G4 | Vývojár zaznamenal verziu vstupov, prompt a povolený rozsah. |
| G5 | Reviewer skontroloval trasovateľnosť, architektúru, reálne výsledky testov a schválil vydanie. |

Šablóny sú v [templates](templates/) a [prompts](prompts/). Kandidátsku implementáciu je možné spustiť a posúdiť pred schválením vydania.
