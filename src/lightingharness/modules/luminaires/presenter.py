"""Texts of the catalogue report: table rows and the open matters in the words of the inputs."""
from lightingharness.core import formatting, output_text


def _yes_no(flag, words):
    return words["yes"] if flag else words["no"]


def design_rows(parameters):
    return "\n".join(formatting.table_row(r["id"], r["name"], r["kind"], r["lamps"], formatting.grouped(r["lamp_flux_lm"]),
                                          formatting.number(r["efficiency"]), formatting.number(r["power_w"], 1))
                     for r in parameters.records)


def result_rows(parameters, results):
    words = parameters.words
    return "\n".join(formatting.table_row(r.id, formatting.grouped(r.flux_lm), formatting.grouped(r.useful_flux_lm),
                                          formatting.number(r.output_ratio) if r.output_ratio is not None else formatting.MISSING,
                                          _yes_no(r.ratio_above_limit, words)) for r in results)


def warnings(parameters, results):
    found = []
    for result in results:
        if result.ratio_above_limit:
            found.append(output_text.say(parameters.messages, "output_ratio_above_limit", id=result.id,
                                         percent=formatting.number(result.output_ratio * 100, 0)))
        if result.output_ratio is None:
            found.append(output_text.say(parameters.messages, "no_photometry", id=result.id))
    return found
