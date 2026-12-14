# EP-004 Exterior and emergency lighting
Harness: `291-ltg-module` · Priority: 2 · Status: open

## Goal
Cover roads, yards and escape routes.

## Scope
- Exterior illuminance and uniformity.
- Emergency and escape lighting autonomy.

## Out of scope
What belongs to another harness: it is reached only through the communication contract (rule 9).

## Stories
- [x] `exterior-lighting` module.
- [x] `emergency-lighting` module.

## Source in EPC-291
calculation/lighting (`emergency.py`, `exterior.py`). Ported once, as in `docs/adr/0006-port-from-epc-291.md`.

## Acceptance
- Every story is done with tests; both languages are generated; no design value is hard-coded.
- Norm values are read from `knowledge/standards` and stay `pending review` until a person approves them.
- The example in `examples/` runs the whole pipeline for what this epic covers (rule 19).
