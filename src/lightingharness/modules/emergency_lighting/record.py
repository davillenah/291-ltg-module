"""Calculation record of the emergency design."""
ROUNDING = 3


def _r(value):
    return None if value is None else round(value, ROUNDING)


def _room(result):
    found = result.found
    return {"id": result.room.id, "luminaire": result.room.luminaire, "criteria_e_min_lux": _r(result.room.e_min_lux),
            "criteria_max_over_min": _r(result.room.ratio_max), "flux_lm": _r(result.flux_lm), "installed": result.installed,
            "columns": found.get("columns", 0), "rows": found.get("rows", 0),
            "min_lux": _r(found.get("e_min")), "average_lux": _r(found.get("e_avg")), "max_lux": _r(found.get("e_max")),
            "max_over_min": _r(found.get("max_over_min")), "complies": result.complies, "tags": list(result.tags),
            "positions": [{"x_m": _r(x), "y_m": _r(y)} for x, y in found.get("positions", ())],
            "routes": [{"id": r.id, "points": r.points, "min_lux": _r(r.min_lux), "average_lux": _r(r.average_lux),
                        "max_lux": _r(r.max_lux), "required_lux": _r(r.required_lux), "complies": r.complies}
                       for r in result.routes],
            "notes": [{"code": n.code} for n in result.notes]}


def serialize(parameters, results):
    return {"rooms": [_room(r) for r in results]}
