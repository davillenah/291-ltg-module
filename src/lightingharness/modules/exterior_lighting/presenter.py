"""Texts of the exterior report."""
from lightingharness.core import formatting, output_text

BLOCKING = ("pending_review", "below_target")


def _n(value, decimals=2):
    return formatting.number(value, decimals)


def design_rows(parameters):
    return "\n".join(formatting.table_row(a.id, a.name, _n(a.area_m2, 1), a.luminaire, _n(a.target_lux, 0), _n(a.maintenance),
                                          _n(a.beam_utilisation), parameters.words[a.review]) for a in parameters.areas)


def result_rows(parameters, results):
    words = parameters.words
    return "\n".join(formatting.table_row(
        r.area.id, formatting.grouped(r.beam_flux_lm), _n(r.exact), r.installed, _n(r.average_lux, 1), _n(r.area.target_lux, 0),
        _n(r.margin_pct, 1), words["yes" if r.complies else "no"],
        formatting.grouped(r.energy["installed_power_w"]) if r.energy else formatting.MISSING) for r in results)


def tag_rows(results):
    return "\n".join(formatting.table_row(r.area.id, ", ".join(r.tags)) for r in results)


def sentences(parameters, results, only=None):
    found = []
    for result in results:
        for note in result.notes:
            if only is None or note.code in only:
                fields = {k: _n(v) if isinstance(v, float) else v for k, v in note.fields.items()}
                found.append(output_text.say(parameters.messages, note.code, **fields))
    return found
