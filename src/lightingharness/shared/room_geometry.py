"""Room geometry: room index, cavity ratios and effective reflectances.

The effective cavity reflectance is the standard IES (Gershun) formula.
"""
from lightingharness.core.errors import CalculationError

CAVITY_RATIO_FACTOR = 5.0  # RCR = 5 h (l + w) / (l w), by definition of the cavity ratio
DIRECT, INDIRECT = "direct", "indirect"
INDEX_FORMULAS = (DIRECT, INDIRECT)


def mounting_height_m(room_height_m, work_plane_m, suspension_m):
    """Height of the luminaire plane over the work plane."""
    available = room_height_m - work_plane_m
    if available <= 0:
        raise CalculationError(f"the work plane ({work_plane_m} m) is not below the ceiling ({room_height_m} m)")
    height = available - suspension_m
    if height <= 0:
        raise CalculationError(f"a suspension of {suspension_m} m leaves no height: the limit is {available:.3f} m")
    return height


def mounting_height_by_fraction_m(room_height_m, work_plane_m, fraction):
    """Height of the luminaire plane when it is a fraction of the free height (the rest is the suspension)."""
    available = room_height_m - work_plane_m
    if available <= 0 or not 0 < fraction <= 1:
        raise CalculationError(f"a fraction of {fraction} of a free height of {available:.3f} m gives no mounting height")
    return fraction * available


def room_index(formula, width_m, length_m, height_m, work_plane_m):
    """Room index k; ``height_m`` is the luminaire plane height over the work plane."""
    if formula not in INDEX_FORMULAS:
        raise CalculationError(f"unknown room index formula {formula!r}: use one of {INDEX_FORMULAS}")
    if formula == DIRECT:
        return width_m * length_m / (height_m * (width_m + length_m))
    plane_above_floor = work_plane_m + height_m
    return 3 * width_m * length_m / (2 * plane_above_floor * (width_m + length_m))


def cavity_ratio(depth_m, width_m, length_m):
    """Cavity ratio 5 * depth * (length + width) / (length * width)."""
    return CAVITY_RATIO_FACTOR * depth_m * (width_m + length_m) / (width_m * length_m)


def effective_reflectance(base, walls, width_m, length_m, depth_m):
    """Effective reflectance of a cavity seen from its open face: its base when it has no depth, tending to zero when deep."""
    if depth_m <= 0:
        return base
    opening = width_m * length_m
    wall_area = 2 * (width_m + length_m) * depth_m
    surface = opening + wall_area
    average = (base * opening + walls * wall_area) / surface
    return average * opening / (surface - average * surface + average * opening)
