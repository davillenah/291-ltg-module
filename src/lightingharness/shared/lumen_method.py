"""Lumen (utilisation factor) method and the uniform grid of luminaires.

Phi_T = E_m * S / (C_u * C_m): the luminous flux a room needs for a maintained average illuminance. The luminaires
go on a uniform grid parallel to the room axes: rows across the width N_w = sqrt(N * a / b), columns along the length
N_l = N_w * b / a, and the distance to the wall is half the spacing.
"""
import math

from lightingharness.core.errors import CalculationError

WITHIN, TOLERATED, EXCEEDED = "ok", "within_tolerance", "exceeds"
_COUNT_EPSILON = 1e-9


def required_flux_lm(target_lux, area_m2, utilisation, maintenance):
    """Lamp flux the room needs: E_m * S / (C_u * C_m)."""
    if utilisation <= 0 or maintenance <= 0:
        raise CalculationError("the coefficient of utilisation and the maintenance factor must be above zero")
    return target_lux * area_m2 / (utilisation * maintenance)


def luminaires_needed(required_lm, flux_per_luminaire_lm, efficiency):
    """``(exact, count)``: the luminaires that give the flux (at least one), rounding up."""
    exact = required_lm / efficiency / flux_per_luminaire_lm
    return exact, max(1, math.ceil(exact - _COUNT_EPSILON))


def average_lux(count, flux_per_luminaire_lm, efficiency, utilisation, maintenance, area_m2):
    """Maintained average illuminance of the installed luminaires: N * Phi * eta * C_u * C_m / S."""
    return count * flux_per_luminaire_lm * efficiency * utilisation * maintenance / area_m2


def _half_up(x):
    return int(math.floor(x + 0.5))


def grid_counts(total, width_m, length_m):
    """``(rows across the width, columns along the length)`` holding at least ``total`` luminaires."""
    rows_exact = math.sqrt(total * width_m / length_m)
    rows = max(1, _half_up(rows_exact))
    columns = max(1, _half_up(rows_exact * length_m / width_m))
    while rows * columns < total:
        rows, columns = _grow(rows, columns, total, width_m, length_m)
    return rows, columns


def _grow(rows, columns, total, width_m, length_m):
    """Add one row or one column: the cheapest grid that holds ``total``, else the axis with the wider spacing."""
    candidates = [(rows + 1, columns), (rows, columns + 1)]
    holding = [c for c in candidates if c[0] * c[1] >= total]
    if holding:
        return min(holding, key=lambda c: (c[0] * c[1], -max(width_m / c[0], length_m / c[1])))
    return candidates[0] if width_m / rows >= length_m / columns else candidates[1]


def spacing_status(count, dimension_m, height_m, ratio, tolerance):
    """Compare the spacing along one axis with the maximum ``ratio * h``; ``None`` when one luminaire leaves no spacing."""
    if count < 2:
        return None
    spacing, limit = dimension_m / count, ratio * height_m
    if spacing <= limit * (1 + _COUNT_EPSILON):
        status = WITHIN
    elif spacing <= limit * (1 + tolerance):
        status = TOLERATED
    else:
        status = EXCEEDED
    return {"status": status, "spacing_m": spacing, "max_spacing_m": limit}


def enforce_spacing(rows, columns, width_m, length_m, height_m, ratio, tolerance, max_steps):
    """Add rows or columns until no axis exceeds the maximum spacing (beyond the tolerance)."""
    for _ in range(max_steps):
        across = spacing_status(rows, width_m, height_m, ratio, tolerance)
        along = spacing_status(columns, length_m, height_m, ratio, tolerance)
        more_rows = across is not None and across["status"] == EXCEEDED
        more_columns = along is not None and along["status"] == EXCEEDED
        if not (more_rows or more_columns):
            break
        rows += 1 if more_rows else 0
        columns += 1 if more_columns else 0
    return rows, columns


def grid_positions(rows, columns, width_m, length_m):
    """Centre of every cell, x along the length and y along the width."""
    dx, dy = length_m / columns, width_m / rows
    return [((i + 0.5) * dx, (j + 0.5) * dy) for j in range(rows) for i in range(columns)]
