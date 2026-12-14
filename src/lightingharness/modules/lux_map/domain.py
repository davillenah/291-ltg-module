"""Lux map: the direct illuminance of the work plane of every interior room from its luminaire positions. Pure."""
from collections import namedtuple
from dataclasses import dataclass

from lightingharness.core.errors import CalculationError
from lightingharness.shared import conformity, point_by_point

Note = namedtuple("Note", "code fields")


@dataclass(frozen=True)
class RoomMap:
    room: dict  # the published summary of the room
    computed: bool
    stats: object = None  # maintained lux and uniformity ratios
    issues: tuple = ()  # names of the uniformity ratios outside their limits
    check: object = None  # agreement of the flux average and the direct average
    cells: tuple = ()  # initial lux of every cell, row by row
    shape: tuple = (0, 0)  # cells along the length, cells along the width
    notes: tuple = ()


def _sources(room, luminaire):
    return [point_by_point.Source(p["x_m"], p["y_m"], p["z_m"], luminaire.photometry, luminaire.flux_lm)
            for p in room["positions"]]


def map_room(room, luminaire, parameters):
    """The map of one room; a luminaire without intensity table gives no map and a note."""
    if luminaire.photometry is None:
        return RoomMap(room, False, notes=(Note("no_photometry", {"id": room["id"], "luminaire": luminaire.id}),))
    values = point_by_point.grid_illuminance(_sources(room, luminaire), room["width_m"], room["length_m"],
                                             room["work_plane_m"], parameters.step_m, parameters.max_points)
    stats = point_by_point.statistics(values, room["maintenance"])
    issues = tuple(point_by_point.uniformity_issues(stats, parameters.min_over_avg, parameters.max_over_avg,
                                                    parameters.max_over_min))
    check = conformity.direct_check(room["target_lux"], room["average_lux"], stats["avg_lux"], parameters.direct_factor)
    shape = point_by_point.grid_shape(room["width_m"], room["length_m"], parameters.step_m, parameters.max_points)
    notes = [Note(code, {"id": room["id"], "value": stats[code], "limit": getattr(parameters, code)}) for code in issues]
    if not check["complies"]:
        notes.append(Note("direct_check_failed", {"id": room["id"], "direct": stats["avg_lux"],
                                                  "minimum": check["direct_min_acceptable_lux"]}))
    return RoomMap(room, True, stats, issues, check, tuple(values), shape, tuple(notes))


def map_rooms(rooms, catalogue, parameters):
    missing = sorted({r["luminaire"] for r in rooms} - set(catalogue))
    if missing:
        raise CalculationError(f"luminaires not in the catalogue: {', '.join(missing)}")
    return tuple(map_room(room, catalogue[room["luminaire"]], parameters) for room in rooms)
