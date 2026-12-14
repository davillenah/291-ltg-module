"""Parameters and domain of the lighting modules: what they refuse and how they decide. Fictitious data only."""
import copy
import json
import unittest

from lightingharness.core.errors import CalculationError, ParameterError
from lightingharness.modules.emergency_lighting import domain as emergency_domain
from lightingharness.modules.emergency_lighting import parameters as emergency_parameters
from lightingharness.modules.exterior_lighting import domain as exterior_domain
from lightingharness.modules.exterior_lighting import parameters as exterior_parameters
from lightingharness.modules.interior_lighting import domain, parameters
from lightingharness.modules.luminaires import parameters as luminaire_parameters
from lightingharness.modules.lux_map import domain as lux_domain
from lightingharness.modules.lux_map import parameters as lux_parameters
from lightingharness.shared import luminaire
from tests.support import ROOT

EXAMPLE = ROOT / "examples" / "commercial-lighting" / "inputs"


def example(name):
    return copy.deepcopy(json.loads((EXAMPLE / f"{name}.json").read_text(encoding="utf-8")))


def catalogue():
    parsed = luminaire_parameters.parse(example("luminaires"))
    return luminaire.catalogue_from({r["id"]: {k: v for k, v in r.items() if k != "name"} for r in parsed.records})


class LuminaireParametersTest(unittest.TestCase):
    def test_a_duplicated_id_is_refused(self):
        raw = example("luminaires")
        raw["luminaires"].append(copy.deepcopy(raw["luminaires"][0]))
        with self.assertRaisesRegex(ParameterError, "twice"):
            luminaire_parameters.parse(raw)

    def test_a_malformed_table_names_the_faulty_value(self):
        raw = example("luminaires")
        raw["luminaires"][1]["cu_table"]["values"][0] = [0.4]
        with self.assertRaisesRegex(ParameterError, r"cu_table\.values\[0\]"):
            luminaire_parameters.parse(raw)

    def test_an_intensity_table_must_increase_in_angle(self):
        raw = example("luminaires")
        raw["luminaires"][0]["photometry"]["gamma_deg"][2] = 5
        with self.assertRaisesRegex(ParameterError, "increasing"):
            luminaire_parameters.parse(raw)

    def test_the_words_of_the_inputs_are_required(self):
        raw = example("luminaires")
        del raw["output_text"]["messages"]["no_photometry"]
        with self.assertRaisesRegex(ParameterError, "no_photometry"):
            luminaire_parameters.parse(raw)


class InteriorTest(unittest.TestCase):
    def setUp(self):
        self.raw = example("interior-lighting")
        self.catalogue = catalogue()

    def design(self, raw=None):
        parsed = parameters.parse(raw or self.raw)
        return domain.design(parsed.rooms, self.catalogue, parsed.settings)

    def test_tags_continue_from_room_to_room(self):
        tags = [p[0] for r in self.design() for p in r.positions]
        self.assertEqual(tags[:17], [f"LU-{n:03d}" for n in range(1, 18)])

    def test_the_room_value_of_cu_wins_over_the_luminaire_table(self):
        self.raw["rooms"][1]["cu"] = 0.5
        result = self.design()[1]
        self.assertEqual((result.cu.value, result.cu.kind), (0.5, "given_room"))

    def test_without_any_cu_the_room_cannot_be_calculated(self):
        del self.raw["rooms"][0]["cu"]
        with self.assertRaisesRegex(CalculationError, "coefficient of utilisation"):
            self.design()

    def test_without_a_spacing_ratio_the_room_cannot_be_calculated(self):
        del self.raw["rooms"][0]["spacing_ratio"]
        with self.assertRaisesRegex(CalculationError, "spacing ratio"):
            self.design()

    def test_the_luminaire_must_be_interior_and_in_the_catalogue(self):
        self.raw["rooms"][0]["luminaire"] = "LX-01"
        with self.assertRaisesRegex(CalculationError, "not interior"):
            self.design()
        self.raw["rooms"][0]["luminaire"] = "NOPE"
        with self.assertRaisesRegex(CalculationError, "not in the catalogue"):
            self.design()

    def test_enforcing_the_spacing_adds_columns_to_the_corridor(self):
        self.raw["settings"]["enforce_spacing"] = True
        corridor = self.design()[2]
        self.assertGreater(corridor.installed, 3)
        self.assertNotEqual(corridor.spacing_length["status"], "exceeds")

    def test_the_zonal_method_reports_the_cavities(self):
        geometry = self.design()[1].geometry
        self.assertIn("ceiling_cavity_ratio", geometry)
        self.assertAlmostEqual(geometry["room_index"] * geometry["room_cavity_ratio"], 5.0)

    def test_a_pending_review_is_noted(self):
        self.assertIn("pending_review", [n.code for n in self.design()[0].notes])
        self.raw["rooms"][0]["review"] = "approved"
        self.assertNotIn("pending_review", [n.code for n in self.design()[0].notes])

    def test_drawn_luminaires_replace_the_grid(self):
        room = self.design()[3]
        self.assertTrue(room.drawn)
        self.assertEqual((room.rows, room.columns, room.installed), (0, 0, 3))
        self.assertEqual(room.positions[0][0], "LU-D01")
        self.assertIsNone(room.spacing_length)

    def test_a_suspension_mode_sets_the_mounting_height_from_the_free_height(self):
        self.assertAlmostEqual(self.design()[3].mounting_height_m, 0.8 * (3.2 - 0.85))

    def test_an_unknown_suspension_mode_is_refused(self):
        self.raw["rooms"][3]["suspension_mode"] = "auto_deep"
        with self.assertRaisesRegex(ParameterError, "auto_deep"):
            parameters.parse(self.raw)

    def test_a_room_without_suspension_value_or_mode_is_refused(self):
        del self.raw["rooms"][0]["suspension_m"]
        with self.assertRaisesRegex(ParameterError, "suspension_m"):
            parameters.parse(self.raw)

    def test_invalid_choices_are_refused_with_their_path(self):
        self.raw["rooms"][0]["method"] = "magic"
        with self.assertRaisesRegex(ParameterError, r"rooms\[0\]\.method"):
            parameters.parse(self.raw)

    def test_a_missing_design_value_is_refused(self):
        del self.raw["rooms"][0]["target_lux"]
        with self.assertRaisesRegex(ParameterError, r"rooms\[0\]\.target_lux"):
            parameters.parse(self.raw)

    def test_the_settings_must_be_given(self):
        del self.raw["settings"]["spacing_tolerance"]
        with self.assertRaisesRegex(ParameterError, "spacing_tolerance"):
            parameters.parse(self.raw)


class ExteriorEmergencyAndMapTest(unittest.TestCase):
    def test_floodlights_reach_the_target_and_get_tags(self):
        raw = example("exterior-lighting")
        parsed = exterior_parameters.parse(raw)
        results = exterior_domain.design(parsed.areas, catalogue(), parsed.settings)
        self.assertTrue(all(r.complies for r in results))
        self.assertEqual([t for r in results for t in r.tags], ["LX-001", "LX-002", "LX-003", "LX-004"])

    def test_an_interior_luminaire_is_not_a_floodlight(self):
        raw = example("exterior-lighting")
        raw["areas"][0]["luminaire"] = "LD-01"
        parsed = exterior_parameters.parse(raw)
        with self.assertRaisesRegex(CalculationError, "not exterior"):
            exterior_domain.design(parsed.areas, catalogue(), parsed.settings)

    def test_no_grid_is_reported_not_guessed(self):
        raw = example("emergency-lighting")
        raw["settings"]["n_max"] = 1
        raw["rooms"][0]["e_min_lux"] = 50
        parsed = emergency_parameters.parse(raw)
        result = emergency_domain.design(parsed.rooms, catalogue(), parsed.settings)[0]
        self.assertFalse(result.complies)
        self.assertEqual(result.installed, 0)
        self.assertIn("no_grid", [n.code for n in result.notes])

    def test_a_route_below_its_minimum_is_reported(self):
        raw = example("emergency-lighting")
        raw["rooms"][0]["routes"][0]["e_min_lux"] = 500
        parsed = emergency_parameters.parse(raw)
        result = emergency_domain.design(parsed.rooms, catalogue(), parsed.settings)[0]
        self.assertFalse(result.complies)
        self.assertIn("route_below_minimum", [n.code for n in result.notes])

    def test_a_luminaire_without_intensity_table_gives_no_map(self):
        parsed = lux_parameters.parse(example("lux-map"))
        room = {"id": "R", "width_m": 4.0, "length_m": 6.0, "work_plane_m": 0.85, "luminaire": "LX-01", "maintenance": 0.8,
                "target_lux": 300.0, "average_lux": 310.0, "positions": [{"tag": "T", "x_m": 3.0, "y_m": 2.0, "z_m": 2.6}]}
        result = lux_domain.map_rooms([room], catalogue(), parsed)[0]
        self.assertFalse(result.computed)
        self.assertEqual([n.code for n in result.notes], ["no_photometry"])

    def test_the_map_peaks_under_a_single_luminaire(self):
        parsed = lux_parameters.parse(example("lux-map"))
        room = {"id": "R", "width_m": 4.0, "length_m": 6.0, "work_plane_m": 0.85, "luminaire": "LD-01", "maintenance": 0.8,
                "target_lux": 100.0, "average_lux": 100.0, "positions": [{"tag": "T", "x_m": 3.0, "y_m": 2.0, "z_m": 2.6}]}
        result = lux_domain.map_rooms([room], catalogue(), parsed)[0]
        self.assertTrue(result.computed)
        self.assertGreater(max(result.cells), 2 * min(result.cells))


if __name__ == "__main__":
    unittest.main()
