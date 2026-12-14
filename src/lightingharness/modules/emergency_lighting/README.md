# emergency-lighting

Question: how many emergency luminaires does each room need and do the escape routes keep the minimum illuminance?

Requires `luminaire.catalogue`. Inputs (`inputs/emergency-lighting.json`): `settings` (`n_max`, `spacing_ratio_max`,
`tag_prefix`), `rooms` (size, luminaire of kind `emergency`, `e_min_lux`, `ratio_max`, `maintenance`, `band_m`, `step_m`,
`criteria_source`, `review`, `routes` with `start` and `end` in metres from the corner of the room, optional own
`e_min_lux`) and `output_text`. The criteria are never defaulted: the engineer gives them with their source (FND-001).
Lambertian source, direct light only: conservative.

Publishes: `emergency.luminaire_count`, `emergency.installed_power_w`, `emergency.all_comply`.
Origin: `epc_lighting/emergency.py` (ported there from `epc_aea90364.lighting`, CAL-001).
