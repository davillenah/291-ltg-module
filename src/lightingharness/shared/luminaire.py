"""A luminaire as the modules exchange it: a plain record that is rebuilt into typed, validated objects.

The record is what the ``luminaires`` module publishes. Tables are validated here, once, with the path of the faulty
value, so that a consumer never meets a malformed intensity table or utilisation table.
"""
import math
from dataclasses import dataclass
from typing import Optional

from lightingharness.core.errors import CalculationError
from lightingharness.shared.photometry import Photometry
from lightingharness.shared.utilisation import CuTable

KINDS = ("interior", "exterior", "emergency")
CU_AXES = ("k", "rcr")
CU_UNITS = {"fraction": 1.0, "percent": 0.01}
MAX_GAMMA_DEG, MAX_C_DEG = 180.0, 359.999


@dataclass(frozen=True)
class Luminaire:
    id: str
    name: str
    kind: str
    lamps: int
    lamp_flux_lm: float
    efficiency: float
    power_w: float
    cu: Optional[float] = None
    cu_table: Optional[CuTable] = None
    photometry: Optional[Photometry] = None
    spacing_ratio: Optional[float] = None

    @property
    def flux_lm(self):
        """Lamp flux of the whole luminaire."""
        return self.lamps * self.lamp_flux_lm


def _number(value, path, minimum=None, maximum=None, positive=False):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise CalculationError(f"{path}: expected a finite number, got {value!r}")
    if (positive and value <= 0) or (minimum is not None and value < minimum) or (maximum is not None and value > maximum):
        raise CalculationError(f"{path}: {value} is outside the allowed range")
    return float(value)


def _list(value, path, length=None):
    if not isinstance(value, list) or not value or (length is not None and len(value) != length):
        raise CalculationError(f"{path}: expected a list" + (f" of {length}" if length else " with values"))
    return value


def _increasing(values, path):
    if any(b <= a for a, b in zip(values, values[1:])):
        raise CalculationError(f"{path}: values must be strictly increasing")
    return tuple(values)


def _row(raw, width, scale, path):
    return tuple(_number(v, f"{path}[{j}]", minimum=0) * scale for j, v in enumerate(_list(raw, path, width)))


def cu_table_from(raw, path):
    """The utilisation table of a record: axis values, (ceiling, walls, floor) columns and one row per axis value."""
    axis = raw.get("axis", "k")
    if axis not in CU_AXES:
        raise CalculationError(f"{path}.axis: use one of {CU_AXES}")
    unit = raw.get("unit", "fraction")
    if unit not in CU_UNITS:
        raise CalculationError(f"{path}.unit: use one of {tuple(CU_UNITS)}")
    axis_values = _increasing([_number(v, f"{path}.axis_values[{i}]", minimum=0)
                               for i, v in enumerate(_list(raw.get("axis_values"), f"{path}.axis_values"))], path)
    columns = tuple(_row(c, 3, 1.0, f"{path}.reflectances[{i}]") for i, c in
                    enumerate(_list(raw.get("reflectances"), f"{path}.reflectances")))
    if any(max(c) > 1 for c in columns):
        raise CalculationError(f"{path}.reflectances: a reflectance is a fraction up to 1")
    rows = _list(raw.get("values"), f"{path}.values", len(axis_values))
    values = tuple(_row(r, len(columns), CU_UNITS[unit], f"{path}.values[{i}]") for i, r in enumerate(rows))
    return CuTable(axis, axis_values, columns, values)


def photometry_from(raw, path):
    """The intensity table of a record: cd per klm by angle gamma, for one plane or for several C planes."""
    gamma = _increasing([_number(v, f"{path}.gamma_deg[{i}]", 0, MAX_GAMMA_DEG)
                         for i, v in enumerate(_list(raw.get("gamma_deg"), f"{path}.gamma_deg"))], path)
    table = raw.get("intensity_cd_per_klm")
    if "c_deg" not in raw:
        return Photometry(gamma, (0.0,), (_row(table, len(gamma), 1.0, f"{path}.intensity_cd_per_klm"),))
    planes = _increasing([_number(v, f"{path}.c_deg[{i}]", 0, MAX_C_DEG)
                          for i, v in enumerate(_list(raw["c_deg"], f"{path}.c_deg"))], path)
    rows = _list(table, f"{path}.intensity_cd_per_klm", len(planes))
    return Photometry(gamma, planes, tuple(_row(r, len(gamma), 1.0, f"{path}.intensity_cd_per_klm[{i}]")
                                           for i, r in enumerate(rows)))


def from_record(record, path="luminaire"):
    """Typed luminaire from its published record; a malformed record is a ``CalculationError`` naming the value."""
    if not isinstance(record, dict):
        raise CalculationError(f"{path}: expected an object")
    kind = record.get("kind")
    if kind not in KINDS:
        raise CalculationError(f"{path}.kind: use one of {KINDS}")
    optional = {key: _number(record[key], f"{path}.{key}", positive=True) for key in ("cu", "spacing_ratio") if key in record}
    return Luminaire(
        id=str(record.get("id", "")), name=str(record.get("name", "")), kind=kind,
        lamps=int(_number(record.get("lamps"), f"{path}.lamps", positive=True)),
        lamp_flux_lm=_number(record.get("lamp_flux_lm"), f"{path}.lamp_flux_lm", positive=True),
        efficiency=_number(record.get("efficiency"), f"{path}.efficiency", positive=True, maximum=1),
        power_w=_number(record.get("power_w"), f"{path}.power_w", minimum=0),
        cu_table=cu_table_from(record["cu_table"], f"{path}.cu_table") if "cu_table" in record else None,
        photometry=photometry_from(record["photometry"], f"{path}.photometry") if "photometry" in record else None,
        **optional)


def catalogue_from(records):
    """Typed luminaires by id from the published catalogue (a mapping id -> record)."""
    if not isinstance(records, dict) or not records:
        raise CalculationError("luminaire.catalogue: expected a non-empty mapping")
    return {key: from_record(record, f"luminaire.catalogue.{key}") for key, record in records.items()}
