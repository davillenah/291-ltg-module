"""Calculation record of the catalogue, and the catalogue as the other modules receive it."""
ROUNDING = 3


def serialize(parameters, results):
    return {"models": [{"id": r.id, "flux_lm": round(r.flux_lm, ROUNDING), "useful_flux_lm": round(r.useful_flux_lm, ROUNDING),
                        "output_ratio": None if r.output_ratio is None else round(r.output_ratio, ROUNDING),
                        "ratio_above_limit": r.ratio_above_limit} for r in results]}


def catalogue(parameters):
    """The published catalogue: id -> record. Names are wording of a language, so they are not published."""
    return {item["id"]: {k: v for k, v in item.items() if k != "name"} for item in parameters.records}
