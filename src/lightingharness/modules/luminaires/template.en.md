# Introduction
@@CLAUSE_PURPOSE@@

# Design data
The design uses @@MODEL_COUNT@@ luminaire models, whose declared data are summarised below.

| Code | Name | Kind | Lamps | Flux per lamp (lm) | Luminaire efficiency | Power (W) |
|---|---|---|---|---|---|---|
@@DESIGN_ROWS@@

# General calculation methodology
The flux of a luminaire is the number of lamps times the flux of each. The useful flux is that flux times the
efficiency of the luminaire. When the model brings its intensity table (cd per klm of lamp flux), it is integrated over
the lower hemisphere to obtain the share of the lamp flux that the table emits: a luminaire cannot emit more than its
lamps, so a value above the limit set in the data points to a wrong table or unit.

# Calculation
| Code | Luminaire flux (lm) | Useful flux (lm) | Flux emitted by the table (fraction) | Above the limit |
|---|---|---|---|---|
@@RESULT_ROWS@@

# Results
Catalogue warnings:

@@WARNING_LIST@@

# Conclusions
@@CLAUSE_CONCLUSIONS@@

# References
@@CLAUSE_REFERENCES@@

# Annexes
No annexes.
