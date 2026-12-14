"""Validated inputs of the luminaire catalogue."""
from dataclasses import dataclass

from lightingharness.core import output_text
from lightingharness.core.errors import CalculationError, ParameterError
from lightingharness.core.parameters import ParameterReader
from lightingharness.shared import luminaire

WORDS = ("yes", "no")
MESSAGES = ("output_ratio_above_limit", "no_photometry", "duplicated_id")
OPTIONAL_NUMBERS = ("cu", "spacing_ratio")
OPTIONAL_TABLES = ("cu_table", "photometry")


@dataclass(frozen=True)
class LuminaireParameters:
    records: tuple  # the published records, in the order of the inputs
    max_output_ratio: float  # an intensity table cannot emit more than the lamps produce, within this margin
    step_deg: float  # angular step of the integration of the intensity table
    words: dict
    messages: dict


def _record(item):
    record = {"id": item.text("id"), "name": item.text("name"), "kind": item.text("kind"),
              "lamps": item.integer("lamps", 1), "lamp_flux_lm": item.number("lamp_flux_lm", 0.001),
              "efficiency": item.number("efficiency", 0.001, 1), "power_w": item.number("power_w", 0)}
    record.update({key: item.number(key, 0.001) for key in OPTIONAL_NUMBERS if key in item.data})
    record.update({key: item.raw(key) for key in OPTIONAL_TABLES if key in item.data})
    try:
        luminaire.from_record(record, f"luminaires.{record['id']}")
    except CalculationError as error:
        raise ParameterError(str(error)) from error
    return record


def parse(raw):
    reader = ParameterReader(raw)
    records = tuple(_record(item) for item in reader.items("luminaires"))
    ids = [r["id"] for r in records]
    if len(set(ids)) != len(ids):
        raise ParameterError("luminaires: an id is used twice")
    settings = reader.section("settings")
    words, messages = output_text.read(raw, WORDS, MESSAGES)
    return LuminaireParameters(records, settings.number("max_output_ratio", 1.0), settings.number("step_deg", 0.01, 10),
                               words, messages)
