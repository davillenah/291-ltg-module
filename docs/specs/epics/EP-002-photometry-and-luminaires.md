# EP-002 Photometry and luminaires
Harness: `291-ltg-module` · Priority: 1 · Status: open

## Goal
Hold luminaire data as one JSON per model, ready to calculate with.

## Scope
- Luminaire catalogue as data (maker data kept as manufacturer, code and photometry).
- Intensity distribution handling.
- Own nomenclature for luminaires.

## Out of scope
What belongs to another harness: it is reached only through the communication contract (rule 9).

## Stories
- [x] Luminaire data schema (`luminaires` module).
- [ ] Photometric file reader. (intensity interpolation done in `shared/photometry.py`; file reading open, CHG-004)
- [x] Catalogue of fictitious luminaires for examples (`examples/commercial-lighting`).

## Source in EPC-291
calculation/lighting (photometry). Ported once, as in `docs/adr/0006-port-from-epc-291.md`.

## Acceptance
- Every story is done with tests; both languages are generated; no design value is hard-coded.
- Norm values are read from `knowledge/standards` and stay `pending review` until a person approves them.
- The example in `examples/` runs the whole pipeline for what this epic covers (rule 19).
