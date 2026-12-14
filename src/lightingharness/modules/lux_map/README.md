# lux-map

Question: how is the direct illuminance distributed over the work plane of each interior room?

Requires `luminaire.catalogue` and `interior.rooms`. Inputs (`inputs/lux-map.json`): `settings` (`step_m`,
`max_points`, the three uniformity limits, `direct_factor`, and the look: `colour_scale`, `contours`, `ticks`, all
as fractions of the level the room requires) and `output_text`.
Direct light only (no inter-reflections): a lower bound of the flux-method average. A luminaire without intensity table
gives no map and a note. One PNG per room in `assets/`.

Publishes: `luxmap.rooms_computed`, `luxmap.all_uniform`, `luxmap.worst_min_over_avg` (omitted when no room was mapped).
Origin: `epc_lighting/pointcalc.py` and the look of `electrical_lv/lux_map.py` and `config/dxf/luxmap.json`. Drawing
for CAD (DXF layers) is not here: it goes to the drawing harness through the contract.
