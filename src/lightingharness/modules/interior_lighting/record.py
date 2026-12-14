"""Calculation record of the interior design, and the room summaries other modules receive."""
ROUNDING = 3


def _r(value):
    return None if value is None else round(value, ROUNDING)


def _spacing(found):
    return None if found is None else {"status": found["status"], "spacing_m": _r(found["spacing_m"]),
                                      "max_spacing_m": _r(found["max_spacing_m"])}


def _room(result):
    room = result.room
    return {"id": room.id, "method": room.method, "luminaire": room.luminaire, "target_lux": _r(room.target_lux),
            "mounting_height_m": _r(result.mounting_height_m), "geometry": {k: _r(v) for k, v in result.geometry.items()},
            "cu": {"value": _r(result.cu.value), "origin": result.cu.kind},
            "required_flux_lm": _r(result.required_flux_lm), "luminaires_exact": _r(result.exact),
            "luminaires_required": result.required, "rows": result.rows, "columns": result.columns,
            "installed": result.installed, "drawn": result.drawn, "spacing_ratio": _r(result.spacing_ratio),
            "spacing_length": _spacing(result.spacing_length), "spacing_width": _spacing(result.spacing_width),
            "average_lux": _r(result.average_lux), "margin_pct": _r(result.margin_pct), "complies": result.complies,
            "ugr": {"result": result.ugr[0], "complies": result.ugr[1]},
            "energy": None if result.energy is None else {k: _r(v) for k, v in result.energy.items()},
            "notes": [{"code": n.code} for n in result.notes],
            "positions": [{"tag": t, "x_m": _r(x), "y_m": _r(y), "z_m": _r(z)} for t, x, y, z in result.positions]}


def serialize(parameters, results):
    return {"rooms": [_room(r) for r in results]}


def published_rooms(results):
    """What the lux map needs of each room: size, work plane, luminaire, maintenance and where the luminaires are.

    Names are wording of a language and are not published: the envelope is the same in every language."""
    return [{"id": r.room.id, "width_m": r.room.width_m, "length_m": r.room.length_m,
             "work_plane_m": r.room.work_plane_m, "luminaire": r.room.luminaire, "maintenance": r.room.maintenance,
             "target_lux": r.room.target_lux, "installed": r.installed, "average_lux": _r(r.average_lux),
             "complies": r.complies,
             "positions": [{"tag": t, "x_m": _r(x), "y_m": _r(y), "z_m": _r(z)} for t, x, y, z in r.positions]}
            for r in results]
