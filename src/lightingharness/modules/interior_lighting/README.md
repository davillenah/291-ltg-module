# interior-lighting

Question: how many luminaires does each room need, where do they go and do they reach the maintained illuminance?

Requires `luminaire.catalogue`. Inputs (`inputs/interior-lighting.json`): `settings` (`spacing_tolerance`,
`enforce_spacing`, `enforce_max_steps`, `idw_power`, `cu_match_tolerance`, `cu_warn_above`, `tag_prefix`), `rooms` and
`output_text`. A room gives every value explicitly: size, work plane, suspension, luminaire, `method`
(`lumen|zonal`), `index_formula` (`direct|indirect`), `target_lux` and its `target_source`, `maintenance`,
`reflectances`, `review` (`pending|approved`) and, optionally, `cu`, `spacing_ratio` (the luminaire's wins),
`ugr_limit`, `ugr_calculated`, `operating_hours`, `positions` (luminaires already placed, each with `x_m`, `y_m`,
optional `z_m` and `tag`: the layout is theirs and no grid or spacing is checked) and `suspension_mode` (a key of
`settings.suspension_fractions`, the mounting height as a fraction of the free height; it replaces `suspension_m`). The coefficient of utilisation is the room's, the luminaire's or read
from its table; with none the room is refused. Nothing is estimated or defaulted.

Publishes: `interior.rooms` (size, luminaire, maintenance, positions: what `lux-map` needs), `interior.luminaire_count`,
`interior.installed_power_w`, `interior.all_comply`. A room whose `review` is `pending` keeps the set a draft.
Origin: `epc_lighting` (`geometry.py`, `cu.py`, `layout.py`, `methods/`, `energy.py`, `checks.py`).
