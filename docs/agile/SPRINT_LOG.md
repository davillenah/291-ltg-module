# Sprint log

Entries up to 2026-12-17. Every later entry is its own file in `sprint-log/`; `python tools/sprint_log.py` prints the whole log.

## 2026-12-07
- Harness created from the skeleton of `291-lv-module` (EP-001).
- Epics and their PRDs written from the structure of EPC-291.

## 2026-12-08
- Analysed the lighting engine of EPC-291 and the structure of this harness; recorded the port plan in ADR 0006.
- Ported the pure calculation to `shared/` (photometry, utilisation, room geometry, lumen method and grid,
  point-by-point, escape lighting, floodlights, energy, conformity) with 33 new tests (US-001). Added `CalculationError`.
- Left open as CHG-001 to CHG-006 what cannot move yet: standard data without pages, article data for `library/memory/`,
  the modules, luminaire schema, zonal method and lux map. Findings FND-001 to FND-003.
- Second pass, same day, on the user's request to migrate everything lighting: the five modules (`luminaires`,
  `interior-lighting`, `lux-map`, `exterior-lighting`, `emergency-lighting`) with templates in both languages, input
  schemas, READMEs and the example `examples/commercial-lighting`; D351-79 and AEA 90364-7-771 lighting data in
  `knowledge/standards/` (pending, D351-79 without pages); article data in `library/memory/reference-data/`.
  155 tests pass. CHG-001 to CHG-013 and FND-004 to FND-006 record what remains.
- Third pass: readers of IES and EULUMDAT files with a `photometry` command; luminaires already placed and mounting height by
  suspension mode in `interior-lighting`; handoff profile `cad-bim`; project schema aligned with `project.py`. Open items
  CHG-014 to CHG-019 come from the lighting backlog of EPC-291. 173 tests pass.
