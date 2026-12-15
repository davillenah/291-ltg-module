"""The example project runs the whole pipeline in both languages (rule 19)."""
import json
import shutil
import tempfile
import unittest
from pathlib import Path

from lightingharness.core.errors import ContractError
from lightingharness.core.handover import select, write_handover
from lightingharness.core.pipeline import DRAFT, Pipeline
from lightingharness.core.project import Project
from lightingharness.core.registry import Registry
from lightingharness.core.services import OfflineTransport
from tests.support import ROOT

EXAMPLE = ROOT / "examples" / "commercial-lighting"


def values(build, module):
    data = json.loads((build / module / "outputs.json").read_text(encoding="utf-8"))
    return {o["name"]: o["value"] for o in data["outputs"]}


def record(build, module):
    return json.loads((build / module / "results.json").read_text(encoding="utf-8"))


class ExamplePipelineTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        directory = tempfile.TemporaryDirectory()
        cls.addClassCleanup(directory.cleanup)
        target = Path(directory.name) / "project"
        shutil.copytree(EXAMPLE, target, ignore=shutil.ignore_patterns(".lightingharness"))
        cls.project = Project.load(target)
        cls.runs = {}
        for language in ("es", "en"):
            pipeline = Pipeline(cls.project, Registry.discover(), transport=OfflineTransport(), report_language=language)
            cls.runs[language] = pipeline.run()
        cls.build = cls.project.build_path

    def test_every_module_publishes_what_its_manifest_declares(self):
        registry = Registry.discover()
        for report in self.runs["es"]:
            published = {o.name for o in report.envelope.outputs}
            self.assertEqual(published, set(registry.get(report.module_id).publishes) - set(registry.get(report.module_id).may_omit)
                             | (published & set(registry.get(report.module_id).may_omit)))

    def test_the_classroom_reproduces_the_worked_example(self):
        room = record(self.build, "interior-lighting")["rooms"][0]
        self.assertAlmostEqual(room["required_flux_lm"], 9278.351, places=2)
        self.assertEqual((room["luminaires_required"], room["rows"], room["columns"]), (2, 1, 2))
        self.assertAlmostEqual(room["average_lux"], 310.4, places=1)
        self.assertAlmostEqual(room["geometry"]["room_index"], 1.371, places=3)

    def test_totals_published_to_other_disciplines(self):
        interior = values(self.build, "interior-lighting")
        self.assertEqual(interior["interior.luminaire_count"], 20)
        self.assertTrue(interior["interior.all_comply"])
        self.assertEqual(values(self.build, "exterior-lighting")["exterior.luminaire_count"], 4)
        self.assertEqual(values(self.build, "emergency-lighting")["emergency.luminaire_count"], 2)
        self.assertEqual(values(self.build, "lux-map")["luxmap.rooms_computed"], 4)

    def test_the_two_languages_calculate_the_same_values(self):
        for module in ("luminaires", "interior-lighting", "lux-map", "exterior-lighting", "emergency-lighting"):
            with self.subTest(module=module):
                self.assertEqual(values(self.build, module), values(self.build / "en", module))

    def test_both_reports_are_complete_and_in_their_language(self):
        for module in ("luminaires", "interior-lighting", "lux-map", "exterior-lighting", "emergency-lighting"):
            for base, heading in ((self.build, "# Introducción"), (self.build / "en", "# Introduction")):
                with self.subTest(module=module, base=base.name):
                    text = (base / module / "report.md").read_text(encoding="utf-8")
                    self.assertNotIn("@@", text)
                    self.assertIn(heading, text)

    def test_spanish_uses_the_decimal_comma_and_english_the_point(self):
        spanish = (self.build / "interior-lighting" / "report.md").read_text(encoding="utf-8")
        english = (self.build / "en" / "interior-lighting" / "report.md").read_text(encoding="utf-8")
        self.assertIn("310,4", spanish)
        self.assertIn("310.4", english)

    def test_the_lux_map_draws_one_figure_per_room(self):
        figures = sorted(p.name for p in (self.build / "lux-map" / "assets").glob("*.png"))
        self.assertEqual(figures, ["luxmap-R-01.png", "luxmap-R-02.png", "luxmap-R-03.png", "luxmap-R-04.png"])

    def test_invented_data_and_pending_review_keep_the_set_a_draft(self):
        status = json.loads((self.build / "status.json").read_text(encoding="utf-8"))
        self.assertEqual(status["state"], DRAFT)
        self.assertTrue(any("R-03" in s for s in status["blockers"]["interior-lighting"]))

    def test_the_inputs_match_their_schemas(self):
        for report in self.runs["es"]:
            self.assertFalse([w for w in report.warnings if w.startswith("input structure")], report.module_id)

    def test_the_drawn_room_keeps_its_own_luminaires_and_tags(self):
        room = record(self.build, "interior-lighting")["rooms"][3]
        self.assertTrue(room["drawn"])
        self.assertEqual([p["tag"] for p in room["positions"]][0], "LU-D01")
        self.assertAlmostEqual(room["mounting_height_m"], 1.88)

    def test_a_project_with_invented_data_is_never_handed_over(self):
        with self.assertRaisesRegex(ContractError, "invented"):
            write_handover(self.project, ROOT / "handoffs" / "cad-bim.json")

    def test_invented_data_is_handed_over_only_when_asked(self):
        path = write_handover(self.project, ROOT / "handoffs" / "cad-bim.json", allow_synthetic=True)
        self.assertTrue(path.is_file())

    def test_the_design_is_handed_over_once_the_data_is_not_invented(self):
        exchange = json.loads((self.build / "exchange.json").read_text(encoding="utf-8"))
        exchange.pop("synthetic_data")
        chosen = select(exchange, json.loads((ROOT / "handoffs" / "cad-bim.json").read_text(encoding="utf-8"))["outputs"])
        names = {o.name for o in chosen}
        self.assertIn("interior.rooms", names)
        self.assertEqual(len(chosen), 7)

    def test_nothing_is_written_outside_the_project(self):
        self.assertTrue(self.build.is_relative_to(self.project.directory))


if __name__ == "__main__":
    unittest.main()
