# EP-003 Interior lighting
Harness: `291-ltg-module` · Priority: 2 · Status: open

## Goal
Prove that every room meets its illuminance and uniformity requirements.

## Scope
- Maintained illuminance and uniformity.
- Lux maps by room.
- Glare and colour rendering checks.

## Out of scope
What belongs to another harness: it is reached only through the communication contract (rule 9).

## Stories
- [ ] `interior-lighting` module.
- [ ] `lux-map` module.
- [ ] `glare-check` module.

## Source in EPC-291
calculation/lighting, electrical_lv/lux_map.py. Ported once, as in `docs/adr/0006-port-from-epc-291.md`.

## Acceptance
- Every story is done with tests; both languages are generated; no design value is hard-coded.
- Norm values are read from `knowledge/standards` and stay `pending review` until a person approves them.
- The example in `examples/` runs the whole pipeline for what this epic covers (rule 19).
