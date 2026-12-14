# ADR 0006: modules are ported from EPC-291 once, then evolve here
**Decision.** The engines and norm data of `EPC-291` for this discipline are the starting point of the modules. Each is
copied once, split into `domain`, `parameters`, `presenter` and `record`, fed by `knowledge/standards` instead of
embedded tables, and given a manifest, templates in both languages and an example.
**Why.** The methods exist and were tested there; the structure of this harness is different (plugins, contract,
i18n, simulations), so a straight copy would not fit.
**Consequence.** Every ported module records its origin below. Nothing imports from `EPC-291`. PDFs, golden files and
project data are never copied. Norm values keep the status `pending review` until a person approves them.

## Origins
| Module | Source in EPC-291 (`harness/src/engines/` unless stated) | Ported |
|---|---|---|
| lighting engine `calculation/lighting` | `epc_lighting` (40 files) | ported, 2026-12-08 |
| lux map | `electrical_lv/lux_map.py` (look) and `config/dxf/luxmap.json` | ported without DXF output |
| lighting stage | `electrical_lv/stages/lighting_stage.py` | not ported: platform stage of the electrical discipline |
| norm data D351-79 | `epc_lighting/rules`, `standards` | ported to `knowledge/standards/d351-79/`, pending, no page |
| norm data AEA 90364-7-771, lighting outlets | `config/normative/AR/electrical/aea90364/rules/iluminacion.json` | ported to `knowledge/standards/aea90364-7-771/`, pending |
| teaching-article data (levels, maintenance, reflectances, spacing, generic CU table, illustrative luminaires) | `epc_lighting/data/*.json`, `params.json` | ported to `library/memory/reference-data/` (private, never versioned) |

## What was done
Source: `harness/src/engines/calculation/lighting/src/epc_lighting/` of EPC-291. Only the arithmetic was copied and
adapted; every design value that the source read from `params.json` or `data/*.json` is now an argument or an input, so
nothing is defaulted in code (rule 3), and rounding and wording are out of the domain (rule 4).

| Here | Source (`epc_lighting/`) |
|---|---|
| `shared/photometry.py`, `shared/luminaire.py` | `photometry.py`, `tables.py`, `Photometry` and `Luminaire` of `model.py` |
| `shared/utilisation.py` | `cu.py` (table lookup) |
| `shared/room_geometry.py` | `geometry.py` |
| `shared/lumen_method.py` | `methods/lumen.py`, `layout.py`, count and verification of `pipeline.py` |
| `shared/point_by_point.py` | `pointcalc.py` |
| `shared/escape_lighting.py` | `emergency.py` |
| `shared/floodlight.py` | `exterior.py` |
| `shared/energy.py`, `shared/conformity.py` | `energy.py`, `checks.py` |
| `modules/luminaires` | `catalogue.py`, `document.py` (luminaires) |
| `modules/interior_lighting` | `pipeline.py` (rooms), `methods/zonal.py`, `factors.py`, `document.py` (rooms) |
| `modules/lux_map` | `pointcalc.py` (grid), look of `lux_map.py` |
| `modules/exterior_lighting`, `modules/emergency_lighting` | `exterior.py`, `emergency.py` and their documents |

Changes of design on purpose:
- The estimates with `reason` and `confidence` (target from an activity, maintenance from an environment, reflectance
  from a material, generic CU table, assumed CBU, antipanic criteria) are gone: the data come from the project inputs,
  each room names the source of its target and carries a `review` state, and a `pending` review keeps the set a draft.
- Words and messages come from `output_text` of the inputs (translated in `inputs/i18n/en/`), not from code
  (`core/output_text.py`). The source `messages.py` was not copied.
- The lumen and zonal methods are one strategy table in `interior_lighting/domain.py`; the glare comparison and the
  direct check moved to `shared/conformity.py`.
- Published envelopes carry no names, so they are identical in both languages.

## Not ported, and why
- Room-type guessing from names, the `D351-79` loader of the engine (`norm_data.py`), non-rectangular rooms,
  inter-reflections, floodlight placement and the other standards: CHG-009, CHG-014 to CHG-018.
- Added after the first port, from the same source backlog (ILU-13): readers of IES and EULUMDAT files; luminaires already
  placed; mounting height by suspension mode (as inputs, not as a table in code).
- Also copied, privately, the formulas map of the source: `library/memory/reference-data/formulas-epc291.md`.
- DXF output of the lux map and `lighting_stage.py`: drawing and platform concerns (rule 9).
- Tests, `norm_register/`, golden `classroom.expected.json`: never copied (rule 22). New tests use worked examples that
  can be checked by hand and the fictitious example of `examples/commercial-lighting`.
