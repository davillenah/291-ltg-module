"""Emergency design: the smallest regular grid that keeps the minimum lux and the ratio, and the escape routes. Pure."""
from collections import namedtuple
from dataclasses import dataclass
from itertools import count

from lightingharness.core.errors import CalculationError
from lightingharness.shared import escape_lighting

Note = namedtuple("Note", "code fields")
_TOLERANCE = 1e-9


@dataclass(frozen=True)
class RouteResult:
    id: str
    points: int
    min_lux: float
    average_lux: float
    max_lux: float
    required_lux: float
    complies: bool


@dataclass(frozen=True)
class RoomResult:
    room: object
    luminaire: object
    flux_lm: float  # maintained flux of one luminaire used in the calculation
    found: dict  # empty when no grid meets the criteria
    routes: tuple
    tags: tuple
    notes: tuple

    @property
    def installed(self):
        return self.found.get("count", 0)

    @property
    def complies(self):
        return bool(self.found) and all(r.complies for r in self.routes)


def _routes(room, found, flux, step):
    results = []
    for route in room.routes:
        axis = escape_lighting.route_axis(found["positions"], flux, room.height_m, route.start, route.end, step)
        required = route.e_min_lux if route.e_min_lux is not None else room.e_min_lux
        results.append(RouteResult(route.id, axis["points"], axis["e_min"], axis["e_avg"], axis["e_max"], required,
                                   axis["e_min"] >= required - _TOLERANCE))
    return tuple(results)


def _notes(room, found, routes):
    notes = []
    if room.review != "approved":
        notes.append(Note("pending_review", {"id": room.id}))
    if not found:
        notes.append(Note("no_grid", {"id": room.id, "e_min": room.e_min_lux, "ratio": room.ratio_max}))
    notes += [Note("route_below_minimum", {"id": room.id, "route": r.id, "min": r.min_lux, "required": r.required_lux})
              for r in routes if not r.complies]
    return tuple(notes)


def design_room(room, luminaire, settings, tags):
    if luminaire.kind != "emergency":
        raise CalculationError(f"room {room.id}: luminaire {luminaire.id} is of kind {luminaire.kind!r}, not emergency")
    flux = luminaire.flux_lm * luminaire.efficiency * room.maintenance
    criteria = {"e_min_lux": room.e_min_lux, "ratio_max": room.ratio_max, "n_max": settings.n_max,
                "spacing_ratio_max": settings.spacing_ratio_max}
    found = escape_lighting.size_grid(room.length_m, room.width_m, room.height_m, flux, criteria,
                                      {"band_m": room.band_m, "step_m": room.step_m})
    routes = _routes(room, found, flux, room.step_m) if found else ()
    names = tuple(f"{settings.tag_prefix}{next(tags):03d}" for _ in found.get("positions", ()))
    return RoomResult(room, luminaire, flux, found, routes, names, _notes(room, found, routes))


def design(rooms, catalogue, settings):
    tags = count(1)
    missing = sorted({r.luminaire for r in rooms} - set(catalogue))
    if missing:
        raise CalculationError(f"luminaires not in the catalogue: {', '.join(missing)}")
    return tuple(design_room(room, catalogue[room.luminaire], settings, tags) for room in rooms)
