"""Calculation record of the exterior design."""
ROUNDING = 3


def _r(value):
    return None if value is None else round(value, ROUNDING)


def serialize(parameters, results):
    return {"areas": [{"id": r.area.id, "luminaire": r.area.luminaire, "target_lux": _r(r.area.target_lux),
                       "beam_flux_lm": _r(r.beam_flux_lm), "beam_utilisation": _r(r.area.beam_utilisation),
                       "luminaires_exact": _r(r.exact), "installed": r.installed, "average_lux": _r(r.average_lux),
                       "margin_pct": _r(r.margin_pct), "complies": r.complies, "tags": list(r.tags),
                       "energy": None if r.energy is None else {k: _r(v) for k, v in r.energy.items()},
                       "notes": [{"code": n.code} for n in r.notes]} for r in results]}
