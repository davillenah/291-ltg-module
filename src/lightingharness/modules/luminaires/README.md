# luminaires

Question: which luminaires does the design use and what do they emit?

Inputs (`inputs/luminaires.json`): `luminaires` (id, name, kind `interior|exterior|emergency`, lamps, `lamp_flux_lm`,
`efficiency`, `power_w`; optional `cu`, `spacing_ratio`, `cu_table`, `photometry`), `settings` (`max_output_ratio`,
`step_deg`) and `output_text`.
`cu_table`: `axis` (`k` or `rcr`), `axis_values`, `reflectances` as (ceiling, walls, floor) columns, `values` by axis
value and column, `unit` (`fraction` or `percent`). `photometry`: `gamma_deg`, `intensity_cd_per_klm` and, for several
planes, `c_deg` with one row per plane.

To read a maker's file: `python harness.py photometry <file.ies|file.ldt> [--lamp-flux <lm>]` prints the `photometry` table and
the lamps, flux and watts of the file, to paste into the inputs. IES type C with `TILT=NONE` and EULUMDAT (symmetry 0, 1, 2 and 4).

Publishes: `luminaire.catalogue` (id -> record, without names), `luminaire.model_count`.
Origin: `epc_lighting` of EPC-291 (`catalogue.py`, `tables.py`, `photometry.py`), see `docs/adr/0006-port-from-epc-291.md`.
