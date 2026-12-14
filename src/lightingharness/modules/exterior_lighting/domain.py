"""Exterior design: the floodlights each area needs and the illuminance they give. Pure calculation."""
from collections import namedtuple
from dataclasses import dataclass
from itertools import count

from lightingharness.core.errors import CalculationError
from lightingharness.shared import energy, floodlight

Note = namedtuple("Note", "code fields")


@dataclass(frozen=True)
class AreaResult:
    area: object
    luminaire: object
    beam_flux_lm: float
    exact: float
    installed: int
    average_lux: float
    complies: bool
    energy: object
    tags: tuple
    notes: tuple

    @property
    def margin_pct(self):
        return (self.average_lux / self.area.target_lux - 1) * 100


def _notes(area, average, settings):
    notes = []
    if area.review != "approved":
        notes.append(Note("pending_review", {"id": area.id}))
    if area.beam_utilisation < settings.beam_utilisation_low:
        notes.append(Note("beam_utilisation_low", {"id": area.id, "value": area.beam_utilisation, "limit": settings.beam_utilisation_low}))
    if area.beam_utilisation > settings.beam_utilisation_high:
        notes.append(Note("beam_utilisation_high", {"id": area.id, "value": area.beam_utilisation, "limit": settings.beam_utilisation_high}))
    if average < area.target_lux:
        notes.append(Note("below_target", {"id": area.id, "average": average, "target": area.target_lux}))
    return tuple(notes)


def design_area(area, luminaire, settings, tags):
    if luminaire.kind != "exterior":
        raise CalculationError(f"area {area.id}: luminaire {luminaire.id} is of kind {luminaire.kind!r}, not exterior")
    beam = luminaire.flux_lm * luminaire.efficiency
    exact, needed = floodlight.floodlights_needed(area.target_lux, area.area_m2, beam, area.beam_utilisation, area.maintenance)
    average = floodlight.achieved_lux(needed, beam, area.beam_utilisation, area.maintenance, area.area_m2)
    names = tuple(f"{settings.tag_prefix}{next(tags):03d}" for _ in range(needed))
    return AreaResult(area, luminaire, beam, exact, needed, average, average >= area.target_lux - 1e-9,
                      energy.summarise(luminaire.power_w, needed, area.area_m2, average, area.operating_hours), names,
                      _notes(area, average, settings))


def design(areas, catalogue, settings):
    tags = count(1)
    missing = sorted({a.luminaire for a in areas} - set(catalogue))
    if missing:
        raise CalculationError(f"luminaires not in the catalogue: {', '.join(missing)}")
    return tuple(design_area(area, catalogue[area.luminaire], settings, tags) for area in areas)
