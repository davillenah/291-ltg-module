"""Validated inputs of the lux map module."""
from dataclasses import dataclass

from lightingharness.core import output_text
from lightingharness.core.errors import ParameterError
from lightingharness.core.parameters import ParameterReader

WORDS = ("yes", "no", "not_computed")
MESSAGES = ("no_photometry", "min_over_avg", "max_over_avg", "max_over_min", "direct_check_failed", "figure_caption")


@dataclass(frozen=True)
class LuxMapParameters:
    step_m: float  # largest size of a cell of the grid
    max_points: int  # the grid is made coarser rather than exceed this many cells
    min_over_avg: float  # uniformity limits of the grid of the work plane
    max_over_avg: float
    max_over_min: float
    direct_factor: float  # the direct average (no reflections) must reach this share of the target
    colour_scale: tuple  # (ratio, colour): the colour of a cell by its lux as a fraction of the level the room requires
    contours: tuple  # (ratio, colour, weight): lines of equal level at fractions of the required level
    ticks: tuple  # fractions written on the colour bar
    words: dict
    messages: dict


def _scale(settings):
    stops = tuple((item.number("ratio", 0), item.text("color")) for item in settings.items("colour_scale"))
    if any(b[0] <= a[0] for a, b in zip(stops, stops[1:])):
        raise ParameterError("settings.colour_scale: the ratios must increase")
    return stops


def parse(raw):
    settings = ParameterReader(raw).section("settings")
    words, messages = output_text.read(raw, WORDS, MESSAGES)
    contours = tuple((item.number("ratio", 0), item.text("color"), item.number("weight", 0.01))
                     for item in settings.items("contours"))
    return LuxMapParameters(settings.number("step_m", 0.01), settings.integer("max_points", 4),
                            settings.number("min_over_avg", 0, 1), settings.number("max_over_avg", 1),
                            settings.number("max_over_min", 1), settings.number("direct_factor", 0, 1),
                            _scale(settings), contours, settings.series("ticks"), words, messages)
