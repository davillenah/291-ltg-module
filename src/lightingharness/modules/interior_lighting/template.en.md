# Introduction
@@CLAUSE_PURPOSE@@

# Design data
@@ROOM_COUNT@@ rooms are calculated. The starting values of each one are:

| Code | Name | Area (m²) | Height (m) | Work plane (m) | Luminaire | Method | Target maintained illuminance (lx) | Maintenance factor | Reflectances ceiling/walls/floor | Review |
|---|---|---|---|---|---|---|---|---|---|---|
@@DESIGN_ROWS@@

# General calculation methodology
The luminous flux a room needs is Φ = Em · S / (Cu · Cm), with Em the target average maintained illuminance, S the
area, Cu the coefficient of utilisation and Cm the maintenance factor. The number of luminaires is that flux divided by
the flux of each luminaire and by its efficiency, rounded up.

The coefficient of utilisation is the value declared for the room or the luminaire, or is read from the luminaire table
by the room index k = a·b / (h·(a+b)) (or its variant for indirect lighting) and the reflectances. The zonal method uses
the cavity ratio RCR = 5·h·(a+b) / (a·b) and the effective reflectances of the ceiling and floor cavities. Outside the
table nothing is extrapolated.

The luminaires go on a uniform grid parallel to the room axes; the distance to the wall is half the spacing and the
maximum spacing is the declared ratio times the mounting height. The average maintained illuminance is verified with the
installed luminaires, Em = N · Φ · η · Cu · Cm / S.

# Calculation
| Room | Mounting height (m) | Index k | RCR | Effective ρ ceiling | Effective ρ floor | Cu | Origin of Cu | Flux needed (lm) | Exact luminaires | Luminaires needed |
|---|---|---|---|---|---|---|---|---|---|---|
@@FLUX_ROWS@@

| Room | Rows | Columns | Installed | Spacing / maximum along the length (m) | Spacing / maximum along the width (m) |
|---|---|---|---|---|---|
@@LAYOUT_ROWS@@

# Results
| Room | Average illuminance (lx) | Target (lx) | Margin (%) | Complies | UGR | Installed power (W) | Density (W/m²) |
|---|---|---|---|---|---|---|---|
@@RESULT_ROWS@@

Total: @@LUMINAIRE_COUNT@@ luminaires. Calculation remarks:

@@NOTE_LIST@@

# Conclusions
@@CLAUSE_CONCLUSIONS@@

# References
@@CLAUSE_REFERENCES@@

# Annexes
No annexes.
