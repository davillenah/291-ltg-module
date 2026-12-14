"""Validated inputs of the exterior lighting module."""
from dataclasses import dataclass

from lightingharness.core import output_text
from lightingharness.core.errors import ParameterError
from lightingharness.core.parameters import ParameterReader

REVIEWS = ("pending", "approved")
WORDS = ("yes", "no", "approved", "pending")
MESSAGES = ("pending_review", "beam_utilisation_low", "beam_utilisation_high", "below_target")


@dataclass(frozen=True)
class Settings:
    beam_utilisation_low: float  # below this share of the beam reaching the area, a narrower beam may be better
    beam_utilisation_high: float  # above it the beam is probably too narrow
    tag_prefix: str


@dataclass(frozen=True)
class Area:
    id: str
    name: str
    area_m2: float
    luminaire: str
    target_lux: float
    target_source: str
    maintenance: float
    beam_utilisation: float
    review: str
    operating_hours: object = None


@dataclass(frozen=True)
class ExteriorParameters:
    settings: Settings
    areas: tuple
    words: dict
    messages: dict


def _area(item):
    review = item.text("review")
    if review not in REVIEWS:
        raise ParameterError(f"{item._where('review')}: use one of {', '.join(REVIEWS)}")
    hours = item.number("operating_hours", 0) if item.raw("operating_hours", None) is not None else None
    return Area(item.text("id"), item.text("name"), item.number("area_m2", 0.001), item.text("luminaire"),
                item.number("target_lux", 0.001), item.text("target_source"), item.number("maintenance", 0.001, 1),
                item.number("beam_utilisation", 0.001, 1), review, hours)


def parse(raw):
    reader = ParameterReader(raw)
    areas = tuple(_area(item) for item in reader.items("areas"))
    if len({a.id for a in areas}) != len(areas):
        raise ParameterError("areas: an id is used twice")
    section = reader.section("settings")
    settings = Settings(section.number("beam_utilisation_low", 0, 1), section.number("beam_utilisation_high", 0, 1),
                        section.text("tag_prefix"))
    words, messages = output_text.read(raw, WORDS, MESSAGES)
    return ExteriorParameters(settings, areas, words, messages)
