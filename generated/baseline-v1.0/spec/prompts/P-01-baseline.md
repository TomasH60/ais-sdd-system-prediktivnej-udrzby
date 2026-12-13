# P-01 v1.0 – Generovanie výseku BS-01

**Rola.** Implementátor kandidátskeho výseku prediktívnej údržby.

**Zmena.** Prvá iterácia BS-01, špecifikácia v1.0, R-01 až R-03 a NFR-01 až NFR-02.

**Vstupy.** Všetky z kandidáta v1.0.

- `spec/motivation/bs-01.md` a `spec/architecture/README.md`, `components.puml`, `sequence.puml`
- `spec/requirements/bs-01.yaml` a `spec/domain/glossary.md`, `rules.yaml`
- `spec/contracts/openapi.yaml` a `spec/scenarios/bs-01.yaml`
- `spec/decisions/ADR-01.md`, `spec/decisions/ADR-02.md`, `spec/traceability.yaml`

**Povolený rozsah.** `src/`, `tests/` a záznamy generovania v `generated/`. Zmeny významu zapíš najskôr do kandidátskej špecifikácie a zaznamenaj dôvod. Nevytváraj ďalšie funkcionality mimo architektonického rozsahu.

**Výstupy.** Lokálny POST endpoint v Pythone so SQLite, ukážkové limity, testy pre AC-01 až AC-09 a výsledok spustenia. Použi štandardnú knižnicu Pythonu.

**Overenie.** Spusť `python3 -m unittest discover -s tests -v`. Zahrň HTTP, hraničné hodnoty, súbeh a reštart. Skontroluj zhodu scenárov s trasovacou maticou.

**Rozhodovanie.** Pri rozpore alebo chýbajúcom zmysle pravidla uveď možnosti a dôsledky v ADR. Výsledok označ ako kandidáta na ľudské review.
