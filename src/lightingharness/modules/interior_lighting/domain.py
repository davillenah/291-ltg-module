"""Interior design: for every room the flux it needs, the luminaires, their grid and the verification of the average lux.

Pure calculation over the shared lighting functions. Anything that needs wording is returned as a ``Note`` (a code and
its fields); the presenter says it in the language of the run.
"""
from collections import namedtuple
from dataclasses import dataclass
from itertools import count

from lightingharness.core.errors import CalculationError
from lightingharness.shared import conformity, energy, lumen_method, room_geometry, utilisation

Note = namedtuple("Note", "code fields")
CuReading = namedtuple("CuReading", "value kind")
GIVEN_ROOM, GIVEN_LUMINAIRE = "given_room", "given_luminaire"
CAVITY = room_geometry.CAVITY_RATIO_FACTOR


@dataclass(frozen=True)
class RoomResult:
    room: object
    luminaire: object
    mounting_height_m: float
    geometry: dict
    cu: CuReading
    required_flux_lm: float
    exact: float
    required: int
    rows: int
    columns: int
    spacing_ratio: object
    spacing_length: object
    spacing_width: object
    average_lux: float
    complies: bool
    ugr: tuple
    energy: object
    positions: tuple
    notes: tuple
    drawn: bool = False  # the luminaires are the ones the person placed: there is no grid

    @property
    def installed(self):
        return len(self.positions) if self.drawn else self.rows * self.columns

    @property
    def margin_pct(self):
        return (self.average_lux / self.room.target_lux - 1) * 100


def resolve_cu(room, luminaire, axes, reflectances, settings):
    """The coefficient of utilisation: the room's value, the luminaire's, or read from the luminaire's table."""
    if room.cu is not None:
        return CuReading(room.cu, GIVEN_ROOM)
    if luminaire.cu is not None:
        return CuReading(luminaire.cu, GIVEN_LUMINAIRE)
    if luminaire.cu_table is None:
        raise CalculationError(f"room {room.id}: luminaire {luminaire.id} has no coefficient of utilisation "
                               f"(give 'cu' in the room or 'cu' or 'cu_table' in the luminaire)")
    table = luminaire.cu_table
    value, kind = utilisation.lookup(table, axes[table.axis], reflectances, settings.idw_power, settings.cu_match_tolerance)
    return CuReading(value, kind)


def _lumen_basis(room, luminaire, height, settings):
    k = room_geometry.room_index(room.index_formula, room.width_m, room.length_m, height, room.work_plane_m)
    ceiling, _, floor = room.reflectances
    cu = resolve_cu(room, luminaire, {"k": k, "rcr": CAVITY / k}, room.reflectances, settings)
    return cu, {"room_index": k, "room_cavity_ratio": CAVITY / k, "effective_ceiling": ceiling, "effective_floor": floor}


def _zonal_basis(room, luminaire, height, settings):
    ceiling, walls, floor = room.reflectances
    width, length = room.width_m, room.length_m
    ceiling_depth = room.height_m - room.work_plane_m - height
    rcr = room_geometry.cavity_ratio(height, width, length)
    effective_ceiling = room_geometry.effective_reflectance(ceiling, walls, width, length, ceiling_depth)
    effective_floor = room_geometry.effective_reflectance(floor, walls, width, length, room.work_plane_m)
    cu = resolve_cu(room, luminaire, {"k": CAVITY / rcr, "rcr": rcr}, (effective_ceiling, walls, effective_floor), settings)
    return cu, {"room_index": CAVITY / rcr, "room_cavity_ratio": rcr, "effective_ceiling": effective_ceiling,
                "effective_floor": effective_floor, "ceiling_cavity_ratio": room_geometry.cavity_ratio(ceiling_depth, width, length),
                "floor_cavity_ratio": room_geometry.cavity_ratio(room.work_plane_m, width, length)}


BASES = {"lumen": _lumen_basis, "zonal": _zonal_basis}


def _spacing_ratio(room, luminaire):
    """The maximum spacing as a multiple of the mounting height: the luminaire's own value wins over the room's."""
    ratio = luminaire.spacing_ratio if luminaire.spacing_ratio is not None else room.spacing_ratio
    if ratio is None:
        raise CalculationError(f"room {room.id}: no maximum spacing ratio (give 'spacing_ratio' in the room or the luminaire)")
    return ratio


def _grid(room, count_needed, height, ratio, settings):
    rows, columns = lumen_method.grid_counts(count_needed, room.width_m, room.length_m)
    if settings.enforce_spacing:
        rows, columns = lumen_method.enforce_spacing(rows, columns, room.width_m, room.length_m, height, ratio,
                                                     settings.spacing_tolerance, settings.enforce_max_steps)
    return rows, columns


def _notes(room, cu, spacings, average, ugr, settings):
    notes = []
    if room.review != "approved":
        notes.append(Note("pending_review", {"id": room.id}))
    if cu.value > settings.cu_warn_above:
        notes.append(Note("cu_above_one", {"id": room.id, "value": cu.value}))
    if cu.kind == utilisation.OUT_OF_RANGE:
        notes.append(Note("cu_out_of_range", {"id": room.id}))
    for axis, found in spacings:
        if found and found["status"] != lumen_method.WITHIN:
            code = "spacing_exceeds" if found["status"] == lumen_method.EXCEEDED else "spacing_tolerated"
            notes.append(Note(code, {"id": room.id, "axis": axis, "spacing": found["spacing_m"],
                                     "limit": found["max_spacing_m"], "tolerance": settings.spacing_tolerance}))
    if ugr[1] is False:
        notes.append(Note("ugr_does_not_meet", {"id": room.id, "calculated": room.ugr_calculated, "limit": room.ugr_limit}))
    if average < room.target_lux:
        notes.append(Note("below_target", {"id": room.id, "average": average, "target": room.target_lux}))
    return tuple(notes)


def _mounting_height(room, settings):
    if room.suspension_mode:
        return room_geometry.mounting_height_by_fraction_m(room.height_m, room.work_plane_m,
                                                           settings.suspension_fractions[room.suspension_mode])
    return room_geometry.mounting_height_m(room.height_m, room.work_plane_m, room.suspension_m)


def _placed(room, height, settings, tags):
    """The luminaires the person placed, with the tag they gave or the next one."""
    z_default = room.work_plane_m + height
    return tuple((tag or f"{settings.tag_prefix}{next(tags):03d}", x, y, z if z is not None else z_default)
                 for x, y, z, tag in room.positions)


def _gridded(room, luminaire, needed, height, settings, tags):
    """``(rows, columns, ratio, spacings, positions)`` of the uniform grid."""
    ratio = _spacing_ratio(room, luminaire)
    rows, columns = _grid(room, needed, height, ratio, settings)
    spacings = (("axis_length", lumen_method.spacing_status(columns, room.length_m, height, ratio, settings.spacing_tolerance)),
                ("axis_width", lumen_method.spacing_status(rows, room.width_m, height, ratio, settings.spacing_tolerance)))
    cells = lumen_method.grid_positions(rows, columns, room.width_m, room.length_m)
    positions = tuple((f"{settings.tag_prefix}{next(tags):03d}", x, y, room.work_plane_m + height) for x, y in cells)
    return rows, columns, ratio, spacings, positions


def design_room(room, luminaire, settings, tags):
    """The complete design of one room; ``tags`` numbers the luminaires across the whole project."""
    if luminaire.kind != "interior":
        raise CalculationError(f"room {room.id}: luminaire {luminaire.id} is of kind {luminaire.kind!r}, not interior")
    height = _mounting_height(room, settings)
    cu, geometry = BASES[room.method](room, luminaire, height, settings)
    flux = lumen_method.required_flux_lm(room.target_lux, room.area_m2, cu.value, room.maintenance)
    exact, needed = lumen_method.luminaires_needed(flux, luminaire.flux_lm, luminaire.efficiency)
    if room.positions:
        rows = columns = 0
        ratio, spacings, positions = None, (("axis_length", None), ("axis_width", None)), _placed(room, height, settings, tags)
    else:
        rows, columns, ratio, spacings, positions = _gridded(room, luminaire, needed, height, settings, tags)
    installed = len(positions)
    average = lumen_method.average_lux(installed, luminaire.flux_lm, luminaire.efficiency, cu.value, room.maintenance, room.area_m2)
    ugr = conformity.ugr_result(room.ugr_calculated, room.ugr_limit)
    return RoomResult(room, luminaire, height, geometry, cu, flux, exact, needed, rows, columns, ratio, spacings[0][1],
                      spacings[1][1], average, average >= room.target_lux - 1e-9, ugr,
                      energy.summarise(luminaire.power_w, installed, room.area_m2, average, room.operating_hours),
                      positions, _notes(room, cu, spacings, average, ugr, settings), bool(room.positions))


def design(rooms, catalogue, settings):
    """Every room in order, with luminaire tags that continue from one room to the next."""
    tags = count(1)
    missing = sorted({r.luminaire for r in rooms} - set(catalogue))
    if missing:
        raise CalculationError(f"luminaires not in the catalogue: {', '.join(missing)}")
    return tuple(design_room(room, catalogue[room.luminaire], settings, tags) for room in rooms)
