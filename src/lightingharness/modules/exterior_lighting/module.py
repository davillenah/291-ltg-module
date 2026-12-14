"""Facade of the exterior lighting module."""
from lightingharness.contracts.envelope import Output
from lightingharness.core import formatting
from lightingharness.core.module import Module
from lightingharness.modules.exterior_lighting import domain, parameters, presenter, record
from lightingharness.shared import luminaire


class ExteriorLightingModule(Module):
    def parse(self, raw):
        return parameters.parse(raw)

    def compute(self, parameters_, requirements):
        catalogue = luminaire.catalogue_from(requirements["luminaire.catalogue"])
        return domain.design(parameters_.areas, catalogue, parameters_.settings)

    def outputs(self, parameters_, results):
        power = sum(r.energy["installed_power_w"] for r in results if r.energy)
        return [Output("exterior.luminaire_count", sum(r.installed for r in results), "-"),
                Output("exterior.installed_power_w", round(power, record.ROUNDING), "W"),
                Output("exterior.all_comply", all(r.complies for r in results), "-")]

    def markers(self, parameters_, results):
        notes = presenter.sentences(parameters_, results)
        return {"AREA_COUNT": formatting.number(len(results), 0),
                "LUMINAIRE_COUNT": formatting.number(sum(r.installed for r in results), 0),
                "DESIGN_ROWS": presenter.design_rows(parameters_), "RESULT_ROWS": presenter.result_rows(parameters_, results),
                "TAG_ROWS": presenter.tag_rows(results), "NOTE_LIST": "\n".join(f"- {n}" for n in notes) or formatting.MISSING}

    def serialize(self, parameters_, results):
        return record.serialize(parameters_, results)

    def warnings(self, parameters_, results):
        return presenter.sentences(parameters_, results)

    def blockers(self, parameters_, results):
        return presenter.sentences(parameters_, results, presenter.BLOCKING)
