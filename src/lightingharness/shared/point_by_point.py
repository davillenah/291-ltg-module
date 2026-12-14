"""Point-by-point illuminance: E = I * cos(theta) / r^2 summed over the luminaires.

For a horizontal plane this is E_H = I cos^3(alpha) / H^2 and for a vertical one E_V = I cos^2(alpha) sin(alpha) / H^2;
the vector form gives both (and any tilt) from the angle between the ray and the surface normal. Only the direct
component is computed: light reflected by walls and ceiling is not included, so the figures are a lower bound of the
lumen-method average. Luminaires are aimed straight down.
"""
import math
from dataclasses import dataclass

from lightingharness.core.errors import CalculationError
from lightingharness.shared.photometry import Photometry, intensity_cd

HORIZONTAL = (0.0, 0.0, 1.0)
_STEP_GROWTH = 1.1
_CELL_TOLERANCE = 1e-9


@dataclass(frozen=True)
class Source:
    """A luminaire placed in the room, with its intensity table and the flux of its lamps."""

    x: float
    y: float
    z: float
    photometry: Photometry
    lamp_flux_lm: float


def _contribution(source, point, normal):
    dx, dy, dz = source.x - point[0], source.y - point[1], source.z - point[2]
    squared = dx * dx + dy * dy + dz * dz
    if squared <= 0:
        return 0.0
    distance = math.sqrt(squared)
    cos_incidence = (dx * normal[0] + dy * normal[1] + dz * normal[2]) / distance
    if cos_incidence <= 0:
        return 0.0
    gamma = math.degrees(math.acos(max(-1.0, min(1.0, dz / distance))))
    c_plane = math.degrees(math.atan2(-dy, -dx))
    return intensity_cd(source.photometry, gamma, c_plane, source.lamp_flux_lm) * cos_incidence / squared


def illuminance_at(sources, point, normal=HORIZONTAL):
    """Direct illuminance in lux at a point of a surface with the given unit normal."""
    return sum(_contribution(s, point, normal) for s in sources)


def grid_shape(width_m, length_m, step_m, max_points):
    """Cells along the length and along the width, never coarser than ``step_m`` and never more than ``max_points``."""
    if step_m <= 0:
        raise CalculationError("the point step must be above zero")
    step = step_m
    while True:
        nx = math.ceil(length_m / step - _CELL_TOLERANCE)
        ny = math.ceil(width_m / step - _CELL_TOLERANCE)
        if nx * ny <= max_points:
            return nx, ny
        step *= _STEP_GROWTH


def grid_points(width_m, length_m, step_m, max_points):
    """Cell-centre points, x along the length and y along the width."""
    nx, ny = grid_shape(width_m, length_m, step_m, max_points)
    dx, dy = length_m / nx, width_m / ny
    return [((i + 0.5) * dx, (j + 0.5) * dy) for j in range(ny) for i in range(nx)]


def statistics(values, maintenance):
    """Lowest, average and highest maintained lux and the uniformity ratios of a set of cell values."""
    low, high, mean = min(values), max(values), sum(values) / len(values)
    return {"min_lux": low * maintenance, "avg_lux": mean * maintenance, "max_lux": high * maintenance,
            "min_over_avg": low / mean if mean > 0 else 0.0, "max_over_avg": high / mean if mean > 0 else 0.0,
            "max_over_min": high / low if low > 0 else None}


def uniformity_issues(stats, min_over_avg, max_over_avg, max_over_min):
    """Which uniformity ratios of ``statistics`` are outside the limits given: names, not wording."""
    found = []
    if stats["min_over_avg"] < min_over_avg:
        found.append("min_over_avg")
    if stats["max_over_avg"] > max_over_avg:
        found.append("max_over_avg")
    if stats["max_over_min"] is None or stats["max_over_min"] > max_over_min:
        found.append("max_over_min")
    return found


def grid_illuminance(sources, width_m, length_m, plane_m, step_m, max_points):
    """Direct illuminance (initial lux) at every cell centre of the work plane."""
    points = grid_points(width_m, length_m, step_m, max_points)
    return [illuminance_at(sources, (x, y, plane_m)) for x, y in points]
