# Prompty

Všetky prompty a záznam o použití AI sú zhrnuté v jednom dokumente [AI-PROMPTY.md](../../AI-PROMPTY.md).

Opakovateľné prompty pre štyri režimy práce AI podľa [AGENTS.md](../../AGENTS.md) a SDD_PROJECT_TEMPLATE_v4, kap. 17:

| Režim | Prompt |
| --- | --- |
| PREPARE_SPEC | [prepare-spec.md](prepare-spec.md) |
| DESIGN_CONTRACT | [design-contract.md](design-contract.md) |
| IMPLEMENT_CHANGE | [implement-change.md](implement-change.md) |
| VERIFY_CHANGE | [verify-change.md](verify-change.md) |

Pre Enterprise Continuum podľa materiálu predmetu „Implementation, Migration, Enterprise Continuum“ slúži [enterprise-continuum.md](enterprise-continuum.md). Záznam jeho použitia je v [reports/ai-log.md](../../reports/ai-log.md).

[P-01](P-01-baseline.md), [P-02](P-02-change.md) a [P-03](P-03-pilot.md) sú záznamy predchádzajúcich generovaní v1.0, v1.1 a v2.0. Uvádzajú cesty platné v čase generovania. Po zosúladení so šablónou zodpovedajú týmto súborom:

| Pôvodná cesta | Súčasná cesta |
| --- | --- |
| `spec/motivation/bs-01.md`, `pilot.md` | `spec/business/scenarios/bs-01.md`, `pilot.md` |
| `spec/architecture/*.puml`, `README.md` | `spec/architecture/views/` |
| `spec/requirements/bs-01.yaml`, `pilot.yaml` | `spec/requirements/requirements.yaml` (R-*) a `quality-requirements.yaml` (NFR-*) |
| `spec/domain/glossary.md` | `spec/glossary.md` |
| `spec/domain/rules.yaml`, `pilot-rules.yaml` | `spec/requirements/business-rules.yaml` |
| `spec/scenarios/bs-01.yaml`, `pilot.yaml` | `spec/stories/features/*.feature` |
| `spec/contracts/openapi.yaml`, `pilot-api.yaml` | `spec/contracts/proposed/` |
| `spec/decisions/ADR-*.md` | `spec/architecture/decisions/` |
| `spec/traceability.yaml` | `spec/traceability/traceability.yaml` |
| `spec/templates/` | `spec/architecture/decisions/ADR-template.md`, `spec/requirements/requirement-template.yaml` |
