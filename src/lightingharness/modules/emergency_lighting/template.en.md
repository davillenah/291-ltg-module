# Introduction
@@CLAUSE_PURPOSE@@

# Design data
@@ROOM_COUNT@@ rooms with antipanic emergency lighting are calculated:

| Code | Name | Length (m) | Width (m) | Height (m) | Luminaire | Minimum illuminance (lx) | Maximum/minimum ratio | Maintenance factor | Origin of the criteria | Review |
|---|---|---|---|---|---|---|---|---|---|---|
@@DESIGN_ROWS@@

# General calculation methodology
The smallest regular grid of emergency luminaires is sought with which the floor keeps the minimum illuminance and a
ratio between the highest and the lowest value not above the set one. The luminaire is taken as a Lambertian point source
(I = I0·cos θ, with I0 = Φ/π) and only the direct component counts, so the figures are conservative:
E = (Φ/π)·h² / d⁴, with d² = dx² + dy² + h². A strip along the walls is left out of the check. The flux is that of the
luminaire times its efficiency and the maintenance factor. On escape routes the illuminance is obtained along their axis.

# Calculation
| Room | Luminaires | Columns | Rows | Minimum (lx) | Average (lx) | Max/min | Complies |
|---|---|---|---|---|---|---|---|
@@RESULT_ROWS@@

# Results
Escape routes:

| Room | Route | Minimum (lx) | Average (lx) | Required (lx) | Complies |
|---|---|---|---|---|---|
@@ROUTE_ROWS@@

Total: @@LUMINAIRE_COUNT@@ emergency luminaires. Tags:

| Room | Tags |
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
