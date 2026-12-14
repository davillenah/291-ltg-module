"""Validated inputs of the emergency lighting module."""
from dataclasses import dataclass

from lightingharness.core import output_text
from lightingharness.core.errors import ParameterError
from lightingharness.core.parameters import ParameterReader

REVIEWS = ("pending", "approved")
WORDS = ("yes", "no", "approved", "pending")
MESSAGES = ("pending_review", "no_grid", "route_below_minimum")


@dataclass(frozen=True)
class Settings:
    n_max: int  # most luminaires tried in one room
    spacing_ratio_max: float  # the two spacings of a grid differ by no more than this ratio
    tag_prefix: str


@dataclass(frozen=True)
class Route:
    id: str
    start: tuple
    end: tuple
    e_min_lux: object = None


@dataclass(frozen=True)
class Room:
    id: str
    name: str
    width_m: float
    length_m: float
    height_m: float
    luminaire: str
    e_min_lux: float
    ratio_max: float
    maintenance: float
    band_m: float  # strip along the walls left out of the floor check
    step_m: float
    criteria_source: str
    review: str
    routes: tuple = ()


@dataclass(frozen=True)
class EmergencyParameters:
    settings: Settings
    rooms: tuple
    words: dict
    messages: dict


def _route(item):
    minimum = item.number("e_min_lux", 0.001) if item.raw("e_min_lux", None) is not None else None
    return Route(item.text("id"), item.series("start", 2), item.series("end", 2), minimum)


def _room(item):
    review = item.text("review")
    if review not in REVIEWS:
        raise ParameterError(f"{item._where('review')}: use one of {', '.join(REVIEWS)}")
    routes = tuple(_route(ParameterReader(r, f"{item._where('routes')}[{i}]")) for i, r in enumerate(item.raw("routes", [])))
    return Room(item.text("id"), item.text("name"), item.number("width_m", 0.001), item.number("length_m", 0.001),
                item.number("height_m", 0.001), item.text("luminaire"), item.number("e_min_lux", 0.001),
                item.number("ratio_max", 1), item.number("maintenance", 0.001, 1), item.number("band_m", 0),
                item.number("step_m", 0.001), item.text("criteria_source"), review, routes)


def parse(raw):
    reader = ParameterReader(raw)
    rooms = tuple(_room(item) for item in reader.items("rooms"))
    if len({r.id for r in rooms}) != len(rooms):
        raise ParameterError("rooms: an id is used twice")
    section = reader.section("settings")
    settings = Settings(section.integer("n_max", 1), section.number("spacing_ratio_max", 1), section.text("tag_prefix"))
    words, messages = output_text.read(raw, WORDS, MESSAGES)
    return EmergencyParameters(settings, rooms, words, messages)
