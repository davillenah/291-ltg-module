"""Texts of the emergency report."""
from lightingharness.core import formatting, output_text


def _n(value, decimals=2):
    return formatting.number(value, decimals)


def design_rows(parameters):
    return "\n".join(formatting.table_row(r.id, r.name, _n(r.length_m, 1), _n(r.width_m, 1), _n(r.height_m), r.luminaire,
                                          _n(r.e_min_lux), _n(r.ratio_max, 0), _n(r.maintenance), r.criteria_source,
                                          parameters.words[r.review]) for r in parameters.rooms)


def result_rows(parameters, results):
    words = parameters.words
    return "\n".join(formatting.table_row(
        r.room.id, r.installed, r.found.get("columns", 0), r.found.get("rows", 0), _n(r.found.get("e_min"), 3),
        _n(r.found.get("e_avg"), 3), _n(r.found.get("max_over_min"), 1), words["yes" if r.complies else "no"]) for r in results)


def route_rows(parameters, results):
    words = parameters.words
    return "\n".join(formatting.table_row(r.room.id, route.id, _n(route.min_lux, 3), _n(route.average_lux, 3),
                                          _n(route.required_lux, 3), words["yes" if route.complies else "no"])
                     for r in results for route in r.routes) or formatting.MISSING


def tag_rows(results):
    return "\n".join(formatting.table_row(r.room.id, ", ".join(r.tags) or formatting.MISSING) for r in results)


def sentences(parameters, results, only=None):
    found = []
    for result in results:
        for note in result.notes:
            if only is None or note.code in only:
                fields = {k: _n(v, 3) if isinstance(v, float) else v for k, v in note.fields.items()}
                found.append(output_text.say(parameters.messages, note.code, **fields))
    return found
