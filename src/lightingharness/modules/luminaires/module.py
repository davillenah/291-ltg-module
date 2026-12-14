"""Facade of the catalogue module: the only class the pipeline knows."""
from lightingharness.contracts.envelope import Output
from lightingharness.core import formatting
from lightingharness.core.module import Module
from lightingharness.modules.luminaires import domain, parameters, presenter, record


class LuminairesModule(Module):
    def parse(self, raw):
        return parameters.parse(raw)

    def compute(self, parameters_, requirements):
        return domain.evaluate(parameters_.records, parameters_.max_output_ratio, parameters_.step_deg)

    def outputs(self, parameters_, results):
        return [Output("luminaire.catalogue", record.catalogue(parameters_), "-", "declared"),
                Output("luminaire.model_count", len(results), "-")]

    def markers(self, parameters_, results):
        return {"MODEL_COUNT": formatting.number(len(results), 0), "DESIGN_ROWS": presenter.design_rows(parameters_),
                "RESULT_ROWS": presenter.result_rows(parameters_, results),
                "WARNING_LIST": "\n".join(f"- {w}" for w in presenter.warnings(parameters_, results)) or formatting.MISSING}

    def serialize(self, parameters_, results):
        return record.serialize(parameters_, results)

    def warnings(self, parameters_, results):
        return presenter.warnings(parameters_, results)
