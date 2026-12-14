"""Coefficient of utilisation read from a maker's table.

The table is indexed by the room index k (or by the cavity ratio RCR = 5 / k) and by the reflectances of ceiling,
walls and floor. The lookup interpolates linearly along the axis and, between reflectance columns, by
inverse-distance weighting. It never extrapolates: outside the table it keeps the nearest row and says so.
"""
import math
from bisect import bisect_right
from dataclasses import dataclass

EXACT = "table_exact"
INTERPOLATED_AXIS = "table_interpolated_axis"
INTERPOLATED_REFLECTANCE = "table_interpolated_reflectance"
OUT_OF_RANGE = "table_out_of_range"
_AXIS_TOLERANCE = 1e-9


@dataclass(frozen=True)
class CuTable:
    """``values[i][j]`` for axis value ``i`` and reflectance column ``j``; a column is (ceiling, walls, floor)."""

    axis: str
    axis_values: tuple
    columns: tuple
    values: tuple


def _interpolate(xs, ys, x):
    if len(xs) == 1 or x <= xs[0]:
        return ys[0]
    if x >= xs[-1]:
        return ys[-1]
    index = bisect_right(xs, x) - 1
    weight = (x - xs[index]) / (xs[index + 1] - xs[index])
    return ys[index] + weight * (ys[index + 1] - ys[index])


def _column_values(table, axis_value):
    return [_interpolate(table.axis_values, [row[j] for row in table.values], axis_value)
            for j in range(len(table.columns))]


def _distance(a, b):
    return math.sqrt(sum((x - y) ** 2 for x, y in zip(a, b)))


def _weighted(table, per_column, reflectances, power):
    weights = [1.0 / (_distance(column, reflectances) ** power) for column in table.columns]
    return sum(w * v for w, v in zip(weights, per_column)) / sum(weights)


def lookup(table, axis_value, reflectances, idw_power, match_tolerance):
    """``(cu, kind)``: ``kind`` says how the value was obtained (exact, interpolated, out of range)."""
    low, high = table.axis_values[0], table.axis_values[-1]
    out_of_range = axis_value < low - _AXIS_TOLERANCE or axis_value > high + _AXIS_TOLERANCE
    per_column = _column_values(table, axis_value)
    distances = [_distance(column, reflectances) for column in table.columns]
    nearest = min(range(len(distances)), key=distances.__getitem__)
    if distances[nearest] <= match_tolerance:
        on_node = any(abs(axis_value - v) < _AXIS_TOLERANCE for v in table.axis_values)
        value, kind = per_column[nearest], (EXACT if on_node else INTERPOLATED_AXIS)
    else:
        value, kind = _weighted(table, per_column, reflectances, idw_power), INTERPOLATED_REFLECTANCE
    return value, (OUT_OF_RANGE if out_of_range else kind)
