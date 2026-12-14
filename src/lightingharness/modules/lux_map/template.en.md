# Introduction
@@CLAUSE_PURPOSE@@

# Design data
The direct illuminance on the work plane of @@ROOM_COUNT@@ rooms is calculated from the positions of the luminaires of
the interior calculation and the intensity table of each model.

# General calculation methodology
The illuminance at a point is E = I·cos θ / r², summed over all luminaires, with I the intensity towards the point taken
from the table of the model, r the distance and θ the angle to the normal of the surface. Only the direct component is
calculated: it does not include the light reflected by walls and ceiling and is therefore a lower bound of the average
illuminance of the flux method. The luminaires are taken as aimed downwards. The plane is divided into cells no larger
than the set step; the result is the maintained illuminance, with the maintenance factor of the room.

Uniformity is judged with the minimum/average, maximum/average and maximum/minimum ratios, and agreement with the flux
method requires the direct average to reach the set fraction of the target.

# Calculation
@@FIGURE_LIST@@

# Results
| Room | Minimum (lx) | Average (lx) | Maximum (lx) | Min/avg | Max/avg | Max/min | Complies |
|---|---|---|---|---|---|---|---|
@@RESULT_ROWS@@

Calculation remarks:

@@NOTE_LIST@@

# Conclusions
@@CLAUSE_CONCLUSIONS@@

# References
@@CLAUSE_REFERENCES@@

# Annexes
No annexes.
