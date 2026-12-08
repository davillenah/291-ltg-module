# EP-006 Deliverables
Harness: `291-ltg-module` · Priority: 3 · Status: open

## Goal
Issue the documents of the discipline in Spanish and English, rebuilt from templates on every run.

## Scope
- Calculation memo of each study.
- One-page project summary: requirement and technical data.
- Luminaire schedule and lighting circuit list.
- Technical specification for tendering.

## Out of scope
What belongs to another harness: it is reached only through the communication contract (rule 9).

## Stories
- [ ] Calculation memo template and generator, `es` and `en`.
- [ ] Project summary template.
- [ ] Luminaire schedule and lighting circuit list.
- [ ] Technical specification.

## Source in EPC-291
none: written for this harness. Ported once, as in `docs/adr/0006-port-from-epc-291.md`.

## Acceptance
- Every story is done with tests; both languages are generated; no design value is hard-coded.
- Norm values are read from `knowledge/standards` and stay `pending review` until a person approves them.
- The example in `examples/` runs the whole pipeline for what this epic covers (rule 19).
