# Product backlog

Macro backlog: one line per epic. Each epic has its PRD with the stories; the stories enter the sprint backlog only when
the epic is started. `CHG` is a change left open by an earlier modification. Priority: 1 highest. Status: open,
in progress, blocked, done. No project data here.

Scope: lighting design engineering harness. One discipline is finished before the next starts.

## Epics
| ID | Epic | Goal | PRD | Priority | Status |
|---|---|---|---|---|---|
| EP-001 | Foundation | Engine ready and the shared facts of every lighting study in one design basis, fed by standards data. | `docs/specs/epics/EP-001-foundation.md` | 1 | in progress |
| EP-002 | Photometry and luminaires | Hold luminaire data as one JSON per model, ready to calculate with. | `docs/specs/epics/EP-002-photometry-and-luminaires.md` | 1 | open |
| EP-003 | Interior lighting | Prove that every room meets its illuminance and uniformity requirements. | `docs/specs/epics/EP-003-interior-lighting.md` | 2 | open |
| EP-004 | Exterior and emergency lighting | Cover roads, yards and escape routes. | `docs/specs/epics/EP-004-exterior-and-emergency-lighting.md` | 2 | open |
| EP-005 | Energy and controls | Report the energy used by lighting and the controls that reduce it. | `docs/specs/epics/EP-005-energy-and-controls.md` | 2 | open |
| EP-006 | Deliverables | Issue the documents of the discipline in Spanish and English, rebuilt from templates on every run. | `docs/specs/epics/EP-006-deliverables.md` | 3 | open |
| EP-007 | Contracts and integration | Exchange data with the other harnesses only through the versioned communication contract. | `docs/specs/epics/EP-007-contracts-and-integration.md` | 2 | open |

## Changes left open (`CHG`)
| ID | Change | Impact | Affected paths | Priority | Status |
|---|---|---|---|---|---|
| CHG-001 | `D351-79` data (Argentina, Decree 351/79, Annex IV) was migrated to `knowledge/standards/d351-79/` with every value `pending` and no file or page: the source of EPC-291 gives the clause only. A person gives file and pages before anything is approved or read by a module. | No room takes its target from a norm. | `knowledge/standards/d351-79/` | 1 | open |
| CHG-002 | Data quoting teaching articles was moved to `library/memory/reference-data/` (private). A person reviews it and copies what a project uses into its inputs. | Nothing is defaulted in code (rule 3). | `library/memory/` | 1 | done |
| CHG-003 | Modules over `shared/`: `luminaires`, `interior-lighting`, `lux-map`, `exterior-lighting`, `emergency-lighting`, with manifest, parameters, presenter, record, templates in both languages, READMEs, input schemas and the example `examples/commercial-lighting`. | Reachable from `harness.py run`. | `src/lightingharness/modules/`, `examples/`, `schemas/inputs/` | 1 | done |
| CHG-004 | Luminaire catalogue: schema, validated tables, fictitious luminaires and readers of IES (type C, TILT=NONE) and EULUMDAT files (`shared/photometric_file.py`, `harness.py photometry`). Maker utilisation tables (CU) are typed or pasted into the inputs; no reader exists for them. | EP-002. | `shared/`, `luminaires/` | 1 | done |
| CHG-005 | Zonal-cavity method. | Second method for the same question. | `interior_lighting/domain.py` | 2 | done |
| CHG-006 | Lux map figure with the false-colour look of EPC-291. | EP-003. | `lux_map/figure.py` | 2 | done |
| CHG-007 | Luminaires already placed (`positions` of a room): the layout is theirs, not a grid. | Takes a design from a drawing. | `interior_lighting/` | 2 | done |
| CHG-008 | Mounting height by suspension mode: the project gives `settings.suspension_fractions` and the room names its mode. The table of lighting systems stays in `library/memory/`. | Fewer values typed by hand. | `interior_lighting/` | 3 | done |
| CHG-009 | Suggestion of the activity from the name of the room (`room_types.json`). A design default, never a norm value: kept in `library/memory/`, not in code. | Convenience only. | `library/memory/`, questionnaire | 3 | open |
| CHG-010 | Glare (UGR) calculation: today a value brought from photometric software is compared with its limit. | EP-003 story `glare-check`. | `shared/conformity.py` | 3 | open |
| CHG-011 | Handoff profile `handoffs/cad-bim.json` (positions and totals) is defined and tested. DXF layers and plan output belong to the drawing harness (rule 9): it must read the envelope; the contract of the room geometry it sends back is not defined. | EP-007. | `handoffs/` | 2 | in progress |
| CHG-012 | Golden files of the example: `tests/support.py` points to a private reference project and `tests/golden/files*` is not versioned. Decide whether the example becomes the golden source. | Rule 8. | `tests/golden/` | 2 | open |
| CHG-013 | `schemas/project.schema.json` described photovoltaic system types and inverter fields inherited from the skeleton: aligned with `project.py` (`residential`, `commercial`, `industrial`; installation with `country`). | Wrong schema for a lighting project. | `schemas/project.schema.json` | 2 | done |
| CHG-014 | Rooms that are not rectangles and rotated rooms: the engine of EPC-291 calculated on the enclosing rectangle and dropped luminaires outside; here only rectangles are accepted. | Real floor plans. | `shared/`, `interior_lighting/` | 2 | open |
| CHG-015 | Inter-reflections in the point-by-point calculation, and tilted or rotated luminaires (today direct light, aimed down). | Closer to dedicated software. | `shared/point_by_point.py` | 3 | open |
| CHG-016 | Exterior: place the floodlights and take the beam utilisation from the isocandela curve (today counted, CBU given). | EP-004. | `shared/floodlight.py` | 2 | open |
| CHG-017 | Other lighting standards as packages (IRAM-AADL J 20-06, EN 12464-1): study them from `library/` with the `study-library` skill, with file and page. | EP-001 design basis. | `knowledge/standards/` | 1 | open |
| CHG-018 | Energy verification against a limit in W/m² and cost per kWh: the inputs of a project give them; none is built in. | EP-005. | new module | 3 | open |
| CHG-019 | The escape-grid search tries up to `n_max` luminaires (the source took about 6 s for 400): speed it up or bound it. | Time of a run. | `shared/escape_lighting.py` | 3 | open |
| CHG-020 | The handoff refused any project with invented data, so the drawing harness could not build its example from the lighting example. `handoff --allow-synthetic` hands it over on purpose, as the low-voltage harness does | example of the drawing harness without luminaires | `core/handover.py`, `cli.py` | 2 | done 2026-12-14 |
