"""Validated inputs of the interior lighting module: algorithm settings and the rooms, every value explicit."""
from dataclasses import dataclass

from lightingharness.core import output_text
from lightingharness.core.errors import ParameterError
from lightingharness.core.parameters import ParameterReader
from lightingharness.shared.room_geometry import INDEX_FORMULAS

METHODS = ("lumen", "zonal")
REVIEWS = ("pending", "approved")
CU_ORIGINS = ("given_room", "given_luminaire", "table_exact", "table_interpolated_axis",
              "table_interpolated_reflectance", "table_out_of_range")
WORDS = ("yes", "no", "meets", "does_not_meet", "not_verifiable", "approved", "pending", "axis_length", "axis_width",
         "spacing_ok", "spacing_within_tolerance", "spacing_exceeds", "spacing_not_checked", "lumen", "zonal", *CU_ORIGINS)
MESSAGES = ("pending_review", "spacing_exceeds", "spacing_tolerated", "cu_above_one", "cu_out_of_range",
            "ugr_does_not_meet", "below_target")


@dataclass(frozen=True)
class Settings:
    spacing_tolerance: float  # share by which the maximum spacing may be exceeded and still be accepted
    enforce_spacing: bool  # add rows or columns until the maximum spacing is respected
    enforce_max_steps: int
    idw_power: float  # weighting power between reflectance columns of a utilisation table
    cu_match_tolerance: float  # distance in reflectance below which a column of the table is taken as exact
    cu_warn_above: float  # a utilisation factor above this value is questioned
    tag_prefix: str  # nomenclature of the luminaire tags, followed by a three-digit number
    suspension_fractions: dict  # mounting height as a fraction of the free height, by the name of a suspension mode


@dataclass(frozen=True)
class Room:
    id: str
    name: str
    width_m: float
    length_m: float
    height_m: float
    work_plane_m: float
    suspension_m: float
    luminaire: str
    method: str
    index_formula: str
    target_lux: float
    target_source: str
    maintenance: float
    reflectances: tuple  # ceiling, walls, floor
    review: str
    cu: object = None
    spacing_ratio: object = None
    ugr_limit: object = None
    ugr_calculated: object = None
    operating_hours: object = None
    suspension_mode: object = None  # a key of ``suspension_fractions``: replaces ``suspension_m``
    positions: tuple = ()  # luminaires already placed: (x_m, y_m, z_m or None, tag or None)

    @property
    def area_m2(self):
        return self.width_m * self.length_m


@dataclass(frozen=True)
class InteriorParameters:
    settings: Settings
    rooms: tuple
    words: dict
    messages: dict


def _optional(reader, key, minimum):
    return reader.number(key, minimum) if reader.raw(key, None) is not None else None


def _choice(reader, key, allowed):
    value = reader.text(key)
    if value not in allowed:
        raise ParameterError(f"{reader._where(key)}: use one of {', '.join(allowed)}")
    return value


def _positions(item):
    placed = []
    for index, raw in enumerate(item.raw("positions", [])):
        spot = ParameterReader(raw, f"{item._where('positions')}[{index}]")
        z = spot.number("z_m", 0) if spot.raw("z_m", None) is not None else None
        tag = spot.text("tag") if spot.raw("tag", None) is not None else None
        placed.append((spot.number("x_m", 0), spot.number("y_m", 0), z, tag))
    return tuple(placed)


def _suspension(item):
    mode = item.raw("suspension_mode", None)
    if mode is None:
        return item.number("suspension_m", 0), None
    return 0.0, item.text("suspension_mode")


def _room(item):
    reflectance = item.section("reflectances")
    suspension_m, mode = _suspension(item)
    return Room(
        id=item.text("id"), name=item.text("name"), width_m=item.number("width_m", 0.001),
        length_m=item.number("length_m", 0.001), height_m=item.number("height_m", 0.001),
        work_plane_m=item.number("work_plane_m", 0), suspension_m=suspension_m,
        luminaire=item.text("luminaire"), method=_choice(item, "method", METHODS),
        index_formula=_choice(item, "index_formula", INDEX_FORMULAS), target_lux=item.number("target_lux", 0.001),
        target_source=item.text("target_source"), maintenance=item.number("maintenance", 0.001, 1),
        reflectances=tuple(reflectance.number(key, 0, 1) for key in ("ceiling", "walls", "floor")),
        review=_choice(item, "review", REVIEWS), cu=_optional(item, "cu", 0.001),
        spacing_ratio=_optional(item, "spacing_ratio", 0.001), ugr_limit=_optional(item, "ugr_limit", 0),
        ugr_calculated=_optional(item, "ugr_calculated", 0), operating_hours=_optional(item, "operating_hours", 0),
        suspension_mode=mode, positions=_positions(item))


def _flag(reader, key):
    value = reader.raw(key)
    if not isinstance(value, bool):
        raise ParameterError(f"{reader._where(key)}: use true or false")
    return value


def _settings(reader):
    return Settings(reader.number("spacing_tolerance", 0), _flag(reader, "enforce_spacing"),
                    reader.integer("enforce_max_steps", 1), reader.number("idw_power", 0.1),
                    reader.number("cu_match_tolerance", 0), reader.number("cu_warn_above", 0), reader.text("tag_prefix"), _fractions(reader))


def _fractions(reader):
    given = reader.raw("suspension_fractions", {})
    if not isinstance(given, dict):
        raise ParameterError(f"{reader._where('suspension_fractions')}: expected an object")
    return {name: ParameterReader(given, reader._where("suspension_fractions")).number(name, 0.001, 1) for name in given}


def parse(raw):
    reader = ParameterReader(raw)
    rooms = tuple(_room(item) for item in reader.items("rooms"))
    if len({room.id for room in rooms}) != len(rooms):
        raise ParameterError("rooms: an id is used twice")
    settings = _settings(reader.section("settings"))
    unknown = sorted({r.suspension_mode for r in rooms if r.suspension_mode and r.suspension_mode not in settings.suspension_fractions})
    if unknown:
        raise ParameterError(f"rooms: suspension mode not in settings.suspension_fractions: {', '.join(unknown)}")
    words, messages = output_text.read(raw, WORDS, MESSAGES)
    return InteriorParameters(settings, rooms, words, messages)
