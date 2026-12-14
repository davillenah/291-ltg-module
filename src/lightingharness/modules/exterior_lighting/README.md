# exterior-lighting

Question: how many floodlights does each exterior area need to reach its maintained illuminance?

Requires `luminaire.catalogue`. Inputs (`inputs/exterior-lighting.json`): `settings` (`beam_utilisation_low`,
`beam_utilisation_high`, `tag_prefix`), `areas` (size, luminaire of kind `exterior`, `target_lux`, `target_source`,
`maintenance`, `beam_utilisation` taken from the isocandela curves, `review`, optional `operating_hours`) and `output_text`.
Floodlights are counted, not placed.

Publishes: `exterior.luminaire_count`, `exterior.installed_power_w`, `exterior.all_comply`.
Origin: `epc_lighting/exterior.py`.
