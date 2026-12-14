"""Antipanic emergency lighting and escape routes.

The smallest regular grid of emergency luminaires that keeps a minimum illuminance and a maximum ratio between the
highest and the lowest lux on the floor. The luminaire is a Lambertian point source (I = I0 cos(theta), I0 = flux / pi)
and only the direct component counts, so the figures are conservative: E = (flux / pi) h^2 / d^4 with
d^2 = dx^2 + dy^2 + h^2 on a horizontal plane at the floor.
"""
import math

from lightingharness.core.errors import CalculationError

_TOLERANCE = 1e-9


def lambertian_lux(flux_lm, height_m, dx_m, dy_m):
    """Direct illuminance on a horizontal plane under a Lambertian source ``height_m`` above it."""
    squared = dx_m * dx_m + dy_m * dy_m + height_m * height_m
    return (flux_lm / math.pi) * (height_m * height_m) / (squared * squared)


def grid_positions(length_m, width_m, columns, rows):
    """Centre of every cell of a grid of ``columns`` along the length and ``rows`` across the width."""
    return [((i + 0.5) * length_m / columns, (j + 0.5) * width_m / rows) for i in range(columns) for j in range(rows)]


def illuminance_at(positions, flux_lm, height_m, x_m, y_m):
    """Direct lux at a floor point from every luminaire of ``positions``."""
    return sum(lambertian_lux(flux_lm, height_m, x_m - px, y_m - py) for px, py in positions)


def evaluate(length_m, width_m, positions, flux_lm, height_m, band_m, step_m):
    """Lux on a grid of floor points leaving out a band along the walls: lowest, average, highest and their ratio."""
    if band_m < 0:
        raise CalculationError("the band along the walls cannot be negative")
    if 2 * band_m >= length_m or 2 * band_m >= width_m:
        raise CalculationError("the band along the walls leaves no floor to check")
    nx = int(math.floor((length_m - 2 * band_m) / step_m + _TOLERANCE)) + 1
    ny = int(math.floor((width_m - 2 * band_m) / step_m + _TOLERANCE)) + 1
    values = [illuminance_at(positions, flux_lm, height_m, band_m + i * step_m, band_m + j * step_m)
              for i in range(nx) for j in range(ny)]
    low, high = min(values), max(values)
    return {"e_min": low, "e_avg": sum(values) / len(values), "e_max": high,
            "max_over_min": high / low if low > 0 else math.inf, "points": len(values)}


def regular_grids(count, length_m, width_m, spacing_ratio_max):
    """The grids of exactly ``count`` luminaires whose two spacings differ by no more than the ratio."""
    for columns in range(1, count + 1):
        if count % columns:
            continue
        rows = count // columns
        spacing_x, spacing_y = length_m / columns, width_m / rows
        if max(spacing_x, spacing_y) / min(spacing_x, spacing_y) <= spacing_ratio_max + _TOLERANCE:
            yield columns, rows


def size_grid(length_m, width_m, height_m, flux_lm, criteria, floor_check):
    """The fewest luminaires on a regular grid that meet ``criteria``; an empty dict when no grid up to the limit does.

    ``criteria``: ``e_min_lux``, ``ratio_max``, ``n_max``, ``spacing_ratio_max``. ``floor_check``: ``band_m``, ``step_m``.
    """
    for count in range(1, criteria["n_max"] + 1):
        for columns, rows in regular_grids(count, length_m, width_m, criteria["spacing_ratio_max"]):
            positions = grid_positions(length_m, width_m, columns, rows)
            found = evaluate(length_m, width_m, positions, flux_lm, height_m, floor_check["band_m"], floor_check["step_m"])
            if found["e_min"] >= criteria["e_min_lux"] and found["max_over_min"] <= criteria["ratio_max"]:
                return {"count": count, "columns": columns, "rows": rows, "positions": positions, **found}
    return {}


def route_axis(positions, flux_lm, height_m, start, end, step_m):
    """Lux along the axis of an escape route, from ``start`` to ``end`` (the end included): lowest, average, highest."""
    length = math.hypot(end[0] - start[0], end[1] - start[1])
    if length <= 0:
        raise CalculationError("an escape route needs two different end points")
    n = int(math.floor(length / step_m + _TOLERANCE)) + 1
    along = [(start[0] + (end[0] - start[0]) * k * step_m / length, start[1] + (end[1] - start[1]) * k * step_m / length)
             for k in range(n)]
    if length - (n - 1) * step_m > _TOLERANCE:
        along.append(end)
    values = [illuminance_at(positions, flux_lm, height_m, x, y) for x, y in along]
    return {"e_min": min(values), "e_avg": sum(values) / len(values), "e_max": max(values), "points": len(values)}
