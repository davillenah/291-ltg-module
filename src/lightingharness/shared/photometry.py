"""Luminous intensity of a luminaire in a given direction.

The table gives candela per klm of lamp flux; the real intensity is that value times the lamp flux in klm. Angles
beyond the last tabulated gamma emit nothing: a distribution the maker did not publish is never extrapolated.
"""
import math
from bisect import bisect_right
from dataclasses import dataclass

FULL_CIRCLE_DEG = 360.0
HALF_CIRCLE_DEG = 180.0
LUMENS_PER_KILOLUMEN = 1000.0
_ANGLE_TOLERANCE_DEG = 1e-9


@dataclass(frozen=True)
class Photometry:
    """Intensity distribution in cd per klm of lamp flux.

    ``gamma_deg`` is the angle from the downward vertical; ``c_deg`` lists the C planes (a single plane means
    rotational symmetry); ``values[c][gamma]``.
    """

    gamma_deg: tuple
    c_deg: tuple
    values: tuple


def _along_gamma(gammas, values, gamma):
    if gamma > gammas[-1] + _ANGLE_TOLERANCE_DEG:
        return 0.0
    if gamma <= gammas[0] or len(gammas) == 1:
        return values[0]
    index = min(bisect_right(gammas, gamma) - 1, len(gammas) - 2)
    weight = (gamma - gammas[index]) / (gammas[index + 1] - gammas[index])
    return values[index] + weight * (values[index + 1] - values[index])


def _c_weights(c_deg, c):
    """The two C planes around ``c`` (wrapping at 360) and the weight of the second one."""
    count = len(c_deg)
    if count == 1:
        return 0, 0, 0.0
    c = c % FULL_CIRCLE_DEG
    index = bisect_right(c_deg, c) - 1
    low = c_deg[index] if index >= 0 else c_deg[-1] - FULL_CIRCLE_DEG
    high = c_deg[index + 1] if index + 1 < count else c_deg[0] + FULL_CIRCLE_DEG
    return index % count, (index + 1) % count, (c - low) / (high - low)


def intensity_cd(photometry, gamma_deg, c_deg, lamp_flux_lm):
    """Intensity in candela towards (gamma, C) for a luminaire of the given lamp flux."""
    first, second, weight = _c_weights(photometry.c_deg, c_deg)
    a = _along_gamma(photometry.gamma_deg, photometry.values[first], gamma_deg)
    b = _along_gamma(photometry.gamma_deg, photometry.values[second], gamma_deg)
    return (a + weight * (b - a)) * lamp_flux_lm / LUMENS_PER_KILOLUMEN


def emitted_fraction(photometry, step_deg):
    """Share of the lamp flux the intensity table emits: 2 pi times the integral of I(gamma) sin(gamma), per klm / 1000.

    A luminaire cannot emit more than its lamps produce, so a value above 1 means the table or its unit is wrong;
    below 1 it is the light output ratio. The C planes are averaged with equal weight.
    """
    last = min(HALF_CIRCLE_DEG, photometry.gamma_deg[-1])
    cells = int(math.ceil(last / step_deg))
    per_plane = [_plane_flux(photometry.gamma_deg, row, last, cells) for row in photometry.values]
    return sum(per_plane) / len(per_plane)


def _plane_flux(gammas, row, last, cells):
    total = 0.0
    for i in range(cells):
        start, end = i * last / cells, (i + 1) * last / cells
        middle = (start + end) / 2
        total += _along_gamma(gammas, row, middle) * math.sin(math.radians(middle)) * math.radians(end - start)
    return 2 * math.pi * total / LUMENS_PER_KILOLUMEN
