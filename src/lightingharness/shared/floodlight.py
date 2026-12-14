"""Floodlight method for exterior areas: N = E_m * S / (Phi * CBU * f_m).

CBU, the coefficient of beam utilisation, is the share of the beam lumens that reach the area; it comes from the
isocandela curves of the floodlight and the aiming points, which are not computed here: it is always given.
"""
import math

from lightingharness.core.errors import CalculationError

_COUNT_EPSILON = 1e-9


def floodlights_needed(target_lux, area_m2, beam_flux_lm, beam_utilisation, maintenance):
    """``(exact, count)``: floodlights that give the maintained illuminance over the area (at least one)."""
    if min(beam_flux_lm, beam_utilisation, maintenance) <= 0:
        raise CalculationError("the beam flux, the beam utilisation and the maintenance factor must be above zero")
    exact = target_lux * area_m2 / (beam_flux_lm * beam_utilisation * maintenance)
    return exact, max(1, math.ceil(exact - _COUNT_EPSILON))


def achieved_lux(count, beam_flux_lm, beam_utilisation, maintenance, area_m2):
    """Maintained average illuminance of ``count`` floodlights over the area."""
    return count * beam_flux_lm * beam_utilisation * maintenance / area_m2
