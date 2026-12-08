# Product requirements

## Purpose
Lighting design engineering harness: produce lighting engineering calculation reports and data from validated project inputs, with traceable results.

## Users
A designer who owns the project data, and the licensed professional who reviews and signs.

## In scope
- Photometry and luminaire data kept as JSON.
- Interior lighting calculation and lux maps.
- Exterior and emergency lighting.
- Lighting energy efficiency and controls.
- Reports in Spanish or English, rebuilt from templates on every run, and numbered simulations with fictitious data.

## Out of scope
- Power distribution (`291-lv-module`).
- Drawings (`291-dwg-module`).
- Daylight modelling beyond a factor.
- Approval of engineering.

## Requirements
1. A change in an earlier module propagates through the whole pipeline.
2. Templates hold no project data and are never written by code.
3. Offline runs are reproducible.
4. Nothing private is published to the repository.
5. No norm value is hard-coded: it is read from `knowledge/standards` and stays `pending review` until a person approves it.

## Epics
| ID | Epic | PRD |
|---|---|---|
| EP-001 | Foundation | `docs/specs/epics/EP-001-foundation.md` |
| EP-002 | Photometry and luminaires | `docs/specs/epics/EP-002-photometry-and-luminaires.md` |
| EP-003 | Interior lighting | `docs/specs/epics/EP-003-interior-lighting.md` |
| EP-004 | Exterior and emergency lighting | `docs/specs/epics/EP-004-exterior-and-emergency-lighting.md` |
| EP-005 | Energy and controls | `docs/specs/epics/EP-005-energy-and-controls.md` |
| EP-006 | Deliverables | `docs/specs/epics/EP-006-deliverables.md` |
| EP-007 | Contracts and integration | `docs/specs/epics/EP-007-contracts-and-integration.md` |
