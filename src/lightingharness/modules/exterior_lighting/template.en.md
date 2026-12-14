# Introduction
@@CLAUSE_PURPOSE@@

# Design data
@@AREA_COUNT@@ exterior areas are calculated:

| Code | Name | Area (m²) | Floodlight | Target maintained illuminance (lx) | Maintenance factor | Beam utilisation | Review |
|---|---|---|---|---|---|---|---|
@@DESIGN_ROWS@@

# General calculation methodology
The number of floodlights is N = Em · S / (Φ · CBU · fm), with Em the target average maintained illuminance, S the area,
Φ the beam flux of the floodlight, CBU the coefficient of beam utilisation (the share of the beam flux that reaches the
area, taken from the isocandela curves and the aiming points, not calculated here) and fm the maintenance factor. The
result is rounded up and the average illuminance is verified with the installed floodlights. Floodlights are counted,
not placed.

# Calculation
| Area | Beam flux (lm) | Exact floodlights | Installed | Average illuminance (lx) | Target (lx) | Margin (%) | Complies | Installed power (W) |
|---|---|---|---|---|---|---|---|---|
@@RESULT_ROWS@@

# Results
Total: @@LUMINAIRE_COUNT@@ floodlights. Tags:

| Area | Tags |
|---|---|
@@TAG_ROWS@@

Calculation remarks:

@@NOTE_LIST@@

# Conclusions
@@CLAUSE_CONCLUSIONS@@

# References
@@CLAUSE_REFERENCES@@

# Annexes
No annexes.
