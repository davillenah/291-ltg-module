"""Texts of the interior report: table rows and sentences, in the words of the inputs and the language of the run."""
from lightingharness.core import formatting, output_text

CODES_AS_BLOCKERS = ("pending_review", "spacing_exceeds", "ugr_does_not_meet", "below_target")


def _n(value, decimals=2):
    return formatting.number(value, decimals)


def _yes_no(flag, words):
    return words["yes" if flag else "no"]


def design_rows(parameters):
    words = parameters.words
    return "\n".join(formatting.table_row(
        r.id, r.name, _n(r.area_m2, 1), _n(r.height_m), _n(r.work_plane_m), r.luminaire, words[r.method], _n(r.target_lux, 0),
        _n(r.maintenance), "/".join(formatting.compact(v) for v in r.reflectances), words[r.review])
        for r in parameters.rooms)


def flux_rows(parameters, results):
    words = parameters.words
    return "\n".join(formatting.table_row(
        r.room.id, _n(r.mounting_height_m), _n(r.geometry["room_index"], 3), _n(r.geometry["room_cavity_ratio"], 3),
        _n(r.geometry["effective_ceiling"], 3), _n(r.geometry["effective_floor"], 3), _n(r.cu.value, 3), words[r.cu.kind],
        formatting.grouped(r.required_flux_lm), _n(r.exact), r.required) for r in results)


def _spacing(found, words):
    if found is None:
        return words["spacing_not_checked"]
    return f"{_n(found['spacing_m'])} / {_n(found['max_spacing_m'])} ({words['spacing_' + found['status']]})"


def layout_rows(parameters, results):
    return "\n".join(formatting.table_row(
        r.room.id, formatting.MISSING if r.drawn else r.rows, formatting.MISSING if r.drawn else r.columns, r.installed,
        _spacing(r.spacing_length, parameters.words),
        _spacing(r.spacing_width, parameters.words)) for r in results)


def result_rows(parameters, results):
    words = parameters.words
    return "\n".join(formatting.table_row(
        r.room.id, _n(r.average_lux, 1), _n(r.room.target_lux, 0), _n(r.margin_pct, 1), _yes_no(r.complies, words),
        words[r.ugr[0]], formatting.grouped(r.energy["installed_power_w"]) if r.energy else formatting.MISSING,
        _n(r.energy["power_density_w_m2"]) if r.energy else formatting.MISSING) for r in results)


def _fields(note):
    fields = dict(note.fields)
    for key in ("spacing", "limit", "value", "average", "target", "calculated"):
        if key in fields and fields[key] is not None:
            fields[key] = _n(fields[key])
    return fields


def sentences(parameters, results, only=None):
    """Messages of the notes, all of them or only those whose code is in ``only``."""
    found = []
    for result in results:
        for note in result.notes:
            if only is not None and note.code not in only:
                continue
            fields = _fields(note)
            if "axis" in fields:
                fields["axis"] = parameters.words[fields["axis"]]
            found.append(output_text.say(parameters.messages, note.code, **fields))
    return found
