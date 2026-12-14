"""Comparisons of figures already calculated: glare rating and agreement between the flux method and the point grid.

The glare rating (UGR) is not calculated here: it needs the luminance of the luminaires and the position of the
observer. A value brought from photometric software is compared with the limit, and without one it is not verifiable.
"""
import math

from lightingharness.core.errors import CalculationError

_TOLERANCE = 1e-9
NOT_VERIFIABLE, MEETS, DOES_NOT_MEET = "not_verifiable", "meets", "does_not_meet"


def ugr_result(calculated, limit):
    """``(result, complies)`` of a UGR against its limit; ``complies`` is None when it cannot be verified."""
    if calculated is None or limit is None:
        return NOT_VERIFIABLE, None
    if isinstance(calculated, bool) or not math.isfinite(calculated) or calculated < 0:
        raise CalculationError(f"UGR {calculated!r} is not a valid value")
    complies = calculated <= limit
    return (MEETS if complies else DOES_NOT_MEET), complies


def direct_check(target_lux, flux_average_lux, direct_average_lux, direct_factor):
    """The flux method sizes the room and the direct point grid (no reflections: a lower bound) checks it.

    It complies when the flux average reaches the target and the direct average reaches ``direct_factor`` of it.
    """
    limit = direct_factor * target_lux
    flux_ok = flux_average_lux >= target_lux - _TOLERANCE
    direct_ok = direct_average_lux >= limit - _TOLERANCE
    return {"complies": flux_ok and direct_ok, "flux_ok": flux_ok, "direct_ok": direct_ok, "direct_min_acceptable_lux": limit}
