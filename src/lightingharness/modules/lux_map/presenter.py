"""Texts of the lux map report."""
from lightingharness.core import formatting, output_text


def _n(value, decimals=2):
    return formatting.number(value, decimals)


def result_rows(parameters, results):
    words = parameters.words
    rows = []
    for r in results:
        if not r.computed:
            rows.append(formatting.table_row(r.room["id"], *[words["not_computed"]] * 7))
            continue
        s = r.stats
        rows.append(formatting.table_row(r.room["id"], _n(s["min_lux"], 1), _n(s["avg_lux"], 1), _n(s["max_lux"], 1),
                                         _n(s["min_over_avg"]), _n(s["max_over_avg"]),
                                         _n(s["max_over_min"], 1) if s["max_over_min"] is not None else formatting.MISSING,
                                         words["yes" if r.check["complies"] and not r.issues else "no"]))
    return "\n".join(rows)


def figure_name(room_id):
    return f"luxmap-{room_id}.png"


def figures_markdown(parameters, results):
    lines = []
    for number, r in enumerate((r for r in results if r.computed), 1):
        caption = output_text.say(parameters.messages, "figure_caption", number=number, room=r.room["id"])
        lines.append(f"![{caption}](assets/{figure_name(r.room['id'])})\n\n{caption}\n")
    return "\n".join(lines) or formatting.MISSING


def sentences(parameters, results):
    found = []
    for result in results:
        for note in result.notes:
            fields = {k: _n(v) if isinstance(v, float) else v for k, v in note.fields.items()}
            found.append(output_text.say(parameters.messages, note.code, **fields))
    return found
