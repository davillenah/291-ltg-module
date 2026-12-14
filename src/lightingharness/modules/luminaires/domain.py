"""What each luminaire emits: lamp flux, power and the share of the lamp flux its intensity table emits."""
from dataclasses import dataclass

from lightingharness.shared import luminaire, photometry


@dataclass(frozen=True)
class ModelResult:
    id: str
    flux_lm: float
    useful_flux_lm: float
    output_ratio: object  # None when the model has no intensity table
    ratio_above_limit: bool


def evaluate(records, max_output_ratio, step_deg):
    """One result per model, in the order of the catalogue."""
    results = []
    for record in records:
        model = luminaire.from_record(record)
        ratio = photometry.emitted_fraction(model.photometry, step_deg) if model.photometry else None
        results.append(ModelResult(model.id, model.flux_lm, model.flux_lm * model.efficiency, ratio,
                                   ratio is not None and ratio > max_output_ratio))
    return tuple(results)
