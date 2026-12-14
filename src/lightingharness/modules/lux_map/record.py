"""Calculation record of the lux map."""
ROUNDING = 3


def _r(value):
    return None if value is None else round(value, ROUNDING)


def _room(result):
    base = {"id": result.room["id"], "computed": result.computed, "notes": [{"code": n.code} for n in result.notes]}
    if not result.computed:
        return base
    return {**base, "stats": {k: _r(v) for k, v in result.stats.items()}, "uniformity_issues": list(result.issues),
            "direct_check": {k: (_r(v) if isinstance(v, float) else v) for k, v in result.check.items()},
            "grid": {"nx": result.shape[0], "ny": result.shape[1], "initial_lux": [_r(v) for v in result.cells]}}


def serialize(parameters, results):
    return {"rooms": [_room(r) for r in results]}
