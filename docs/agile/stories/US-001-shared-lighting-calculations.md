# US-001 Shared lighting calculations
Epic: EP-002, EP-003, EP-004 · Status: done · Origin: `docs/adr/0006-port-from-epc-291.md`

As a module author I want the lighting arithmetic in one pure package, so that each module only reads its inputs,
calls it and presents the result.

## Acceptance
- Given the classroom of 4 m x 6 m, 300 lx, Cu 0.97, Cm 0.8, two lamps of 2400 lm,
  When the lumen method runs, Then it needs 9278.35 lm, 2 luminaires on a 1 x 2 grid, and 310.4 lx are reached.
- Given a table that emits 100 % of the lamp flux and a point 4 m to the side of a source 3 m high,
  When point-by-point and the closed form are compared, Then they agree within 0.5 %.
- Given a spacing above the maximum and above the tolerance, When the layout is enforced, Then columns are added.
- Given a table whose k lies outside it, When the utilisation is read, Then the nearest row is kept and the kind says so.
- Given criteria no grid up to the limit meets, When the escape grid is sized, Then the answer is empty, not a guess.
- Given any input, When the functions run, Then they read no file, hold no design value and format nothing
  (`tests/unit/test_architecture.py`).
