"""Facade of the lux map module."""
from lightingharness.contracts.envelope import Output
from lightingharness.core import formatting
from lightingharness.core.module import Module
from lightingharness.modules.lux_map import domain, figure, parameters, presenter, record
from lightingharness.shared import luminaire


class LuxMapModule(Module):
    def parse(self, raw):
        return parameters.parse(raw)

    def compute(self, parameters_, requirements):
        catalogue = luminaire.catalogue_from(requirements["luminaire.catalogue"])
        return domain.map_rooms(requirements["interior.rooms"], catalogue, parameters_)

    def outputs(self, parameters_, results):
        computed = [r for r in results if r.computed]
        found = [Output("luxmap.rooms_computed", len(computed), "-"),
                 Output("luxmap.all_uniform", len(computed) == len(results) and not any(r.issues for r in computed), "-")]
        if computed:
            worst = min(r.stats["min_over_avg"] for r in computed)
            found.append(Output("luxmap.worst_min_over_avg", round(worst, record.ROUNDING), "-"))
        return found

    def markers(self, parameters_, results):
        notes = presenter.sentences(parameters_, results)
        return {"ROOM_COUNT": formatting.number(len(results), 0), "RESULT_ROWS": presenter.result_rows(parameters_, results),
                "FIGURE_LIST": presenter.figures_markdown(parameters_, results),
                "NOTE_LIST": "\n".join(f"- {n}" for n in notes) or formatting.MISSING}

    def figures(self, parameters_, results, directory):
        return [figure.draw(r, directory, parameters_) for r in results if r.computed]

    def serialize(self, parameters_, results):
        return record.serialize(parameters_, results)

    def warnings(self, parameters_, results):
        return presenter.sentences(parameters_, results)

    def blockers(self, parameters_, results):
        return presenter.sentences(parameters_, results)
