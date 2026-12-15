# A – Rámec Specification Driven Design

| Záznam | Umiestnenie | Vlastník roly |
| --- | --- | --- |
| Obsah balíka a pravidlá práce AI | `manifest.yaml`, `../AGENTS.md` | Reviewer |
| Business scenáre, aktéri a procesy | `business/` | Podnikový architekt |
| Architektonické pohľady, rozhodnutia, Enterprise Continuum a migrácia | `architecture/views/`, `architecture/decisions/`, `architecture/continuum/`, `architecture/migration/` | Podnikový architekt, softvérový architekt |
| Požiadavky, pravidlá, kvalita a slovník | `requirements/`, `glossary.md` | Doménový analytik, význam potvrdzuje zodpovedný výrobný pracovník |
| User stories a akceptačné scenáre (Gherkin) | `stories/`, `stories/features/` | Doménový analytik |
| Aplikačné komponenty, služby, interakcie, dáta a životné cykly | `application/` | Softvérový architekt |
| Technologický a deployment kontext | `technology/` | Softvérový architekt |
| Contract design profile a kontrakty | `policies/`, `contracts/proposed/`, `contracts/approved/` | Softvérový architekt, schválenie reviewer |
| Prompty, kód, konfigurácia a technické kontroly | `prompts/`, `../src/`, `../config/`, `../tests/` | Vývojár |
| Trasovateľnosť, reporty a dôkazy | `traceability/traceability.yaml`, `../reports/`, `../generated/` | Reviewer a vlastník príslušnej požiadavky |
| Rozpracované návrhy AI | `drafts/` | Autor návrhu, zapracovanie potvrdzuje vlastník |

Štruktúra zodpovedá SDD_PROJECT_TEMPLATE_v4, kap. 2. Roly sú navrhnuté pre študentský tím. Člen tímu môže zastávať viac rolí. Záznamy čakajúce na ľudské potvrdenie majú stav `proposed` alebo `draft`. Otvorené otázky sú v `manifest.yaml`.

## Zdroj pravdy a verzie

- Platné podklady a ich úlohu určuje `manifest.yaml`. `requirements/` určuje záväzné správanie a kvalitu po schválení a spresňuje pravidlá. `contracts/` definuje verejnú hranicu a `stories/features/` obsahuje príklady, podľa ktorých sa hodnotí zhoda. Pravidlá práce AI sú v `AGENTS.md`.
- Významné voľby sa zaznamenajú v ADR. Modely, YAML, scenáre a ADR sa menia v jednej revízii. Rozpor rieši vlastník požiadavky a reviewer pred schválením zmeny.
- Kód, testy a záznamy behov sú odvodené výstupy. Verziu vstupnej špecifikácie a promptu uvádza záznam generovania v `generated/`.
- ID zostávajú stabilné pri zmene znenia. Pre tento projekt verzie `1.0`, `1.1` a `2.0` označujú konzistentné sady vstupov. Pri schválení sa zaznamená verzia, reviewer, dátum a výsledok kontrol. Po zavedení Git sa každá schválená verzia označí tagom `spec-vX.Y`.
- Použité prefixy sú `G` cieľ, `US` user story, `R` funkčná požiadavka, `NFR` kvalita, `BR` pravidlo, `C` kontrakt, `AC` scenár, `ADR` rozhodnutie a `CH` zmena. Pri zosúladení so šablónou pribudli `ROLE` business rola, `EXT` externý aktér, `BP` business proces, `BSV` business služba, `AS` aplikačná služba, `CMP` aplikačný komponent, `INT` interakcia, `DO` dátový objekt, `NODE`, `SSW`, `TS` a `ART` technologické prvky a `OQ` otvorená otázka. `BS` ostáva business scenár a `AC` akceptačný scenár, preto sa pre business službu a komponent nepoužívajú prefixy zo šablóny. Stabilnú identifikáciu testu tvorí názov triedy a metódy z trasovacej matice.

## Kontroly zmeny

| Kontrola z prednášky | Kritérium |
| --- | --- |
| G0 | Tím potvrdil štruktúru, šablóny, vlastníkov a verzovanie. |
| G1 | Architekt potvrdil cieľ, hranice, modely a kvalitatívne požiadavky. |
| G2 | Analytik overil požiadavky, pravidlá, chyby a akceptačné scenáre. |
| G3 | Vlastníci potvrdili architektonické rozhodnutia a dôsledky. |
| G4 | Vývojár zaznamenal verziu vstupov, prompt a povolený rozsah. |
| G5 | Reviewer skontroloval trasovateľnosť, architektúru, reálne výsledky testov a schválil vydanie. |

Šablóny sú v [ADR-template.md](architecture/decisions/ADR-template.md), [requirement-template.yaml](requirements/requirement-template.yaml) a [prompts](prompts/). Režimy práce AI a kontrolné brány predmetu popisuje [AGENTS.md](../AGENTS.md). Kandidátsku implementáciu je možné spustiť a posúdiť pred schválením vydania.
