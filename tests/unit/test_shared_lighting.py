"""The pure lighting calculations in ``shared``: worked examples and properties, with fictitious data only."""
import math
import unittest

from lightingharness.core.errors import CalculationError
from lightingharness.shared import conformity, energy, escape_lighting, floodlight, lumen_method, point_by_point
from lightingharness.shared import photometry, room_geometry, utilisation

# a 4 m x 6 m room, work plane 0.85 m, ceiling 2.6 m, luminaires on the ceiling: h = 1.75 m
WIDTH, LENGTH, CEILING, PLANE = 4.0, 6.0, 2.6, 0.85


def cosine_table(flux_lm_per_klm=1000.0, step=1.0):
    """I = I0 cos(gamma) with I0 = flux / pi: a Lambertian luminaire that emits all of its lamp flux."""
    gammas = tuple(float(g) for g in range(0, 91, int(step)))
    peak = flux_lm_per_klm / math.pi
    return photometry.Photometry(gammas, (0.0,), (tuple(peak * math.cos(math.radians(g)) for g in gammas),))


class RoomGeometryTest(unittest.TestCase):
    def test_mounting_height_and_room_index(self):
        height = room_geometry.mounting_height_m(CEILING, PLANE, 0.0)
        self.assertAlmostEqual(height, 1.75)
        self.assertAlmostEqual(room_geometry.room_index("direct", WIDTH, LENGTH, height, PLANE), 1.3714, places=4)

    def test_indirect_index_uses_the_height_over_the_floor(self):
        k = room_geometry.room_index("indirect", WIDTH, LENGTH, 1.75, PLANE)
        self.assertAlmostEqual(k, 3 * 24 / (2 * 2.6 * 10))

    def test_a_fraction_of_the_free_height(self):
        self.assertAlmostEqual(room_geometry.mounting_height_by_fraction_m(3.2, 0.85, 0.8), 1.88)
        with self.assertRaises(CalculationError):
            room_geometry.mounting_height_by_fraction_m(3.2, 0.85, 1.5)

    def test_cavity_ratio_is_five_over_the_room_index(self):
        rcr = room_geometry.cavity_ratio(1.75, WIDTH, LENGTH)
        self.assertAlmostEqual(5.0 / rcr, room_geometry.room_index("direct", WIDTH, LENGTH, 1.75, PLANE))

    def test_effective_reflectance(self):
        self.assertEqual(room_geometry.effective_reflectance(0.7, 0.5, WIDTH, LENGTH, 0.0), 0.7)
        self.assertAlmostEqual(room_geometry.effective_reflectance(0.5, 0.5, WIDTH, LENGTH, 1.0), 24 / 68)
        deep = room_geometry.effective_reflectance(0.7, 0.5, WIDTH, LENGTH, 50.0)
        self.assertLess(deep, 0.6)

    def test_impossible_heights_are_refused(self):
        with self.assertRaises(CalculationError):
            room_geometry.mounting_height_m(0.8, PLANE, 0.0)
        with self.assertRaises(CalculationError):
            room_geometry.mounting_height_m(CEILING, PLANE, 1.75)
        with self.assertRaises(CalculationError):
            room_geometry.room_index("sideways", WIDTH, LENGTH, 1.75, PLANE)


class LumenMethodTest(unittest.TestCase):
    def test_classroom_worked_example(self):
        flux = lumen_method.required_flux_lm(300, WIDTH * LENGTH, 0.97, 0.8)
        self.assertAlmostEqual(flux, 9278.35, places=2)
        exact, count = lumen_method.luminaires_needed(flux, 2 * 2400, 1.0)
        self.assertAlmostEqual(exact, 1.933, places=3)
        self.assertEqual(count, 2)
        self.assertAlmostEqual(lumen_method.average_lux(count, 4800, 1.0, 0.97, 0.8, 24), 310.4, places=1)

    def test_efficiency_raises_the_count(self):
        self.assertEqual(lumen_method.luminaires_needed(4800, 4800, 1.0)[1], 1)
        self.assertEqual(lumen_method.luminaires_needed(4800, 4800, 0.8)[1], 2)

    def test_non_positive_factors_are_refused(self):
        with self.assertRaises(CalculationError):
            lumen_method.required_flux_lm(300, 24, 0.0, 0.8)

    def test_grid_counts_always_hold_the_luminaires(self):
        self.assertEqual(lumen_method.grid_counts(2, WIDTH, LENGTH), (1, 2))
        self.assertEqual(lumen_method.grid_counts(7, WIDTH, LENGTH), (2, 4))
        for total in range(1, 60):
            rows, columns = lumen_method.grid_counts(total, WIDTH, LENGTH)
            self.assertGreaterEqual(rows * columns, total)

    def test_spacing_status(self):
        self.assertIsNone(lumen_method.spacing_status(1, LENGTH, 1.75, 1.6, 0.1))
        tolerated = lumen_method.spacing_status(2, LENGTH, 1.75, 1.6, 0.1)
        self.assertEqual(tolerated["status"], lumen_method.TOLERATED)
        self.assertEqual(lumen_method.spacing_status(2, LENGTH, 1.75, 1.6, 0.0)["status"], lumen_method.EXCEEDED)
        self.assertEqual(lumen_method.spacing_status(3, LENGTH, 1.75, 1.6, 0.0)["status"], lumen_method.WITHIN)

    def test_enforcing_spacing_adds_columns(self):
        self.assertEqual(lumen_method.enforce_spacing(1, 2, WIDTH, LENGTH, 1.75, 1.6, 0.0, 200), (1, 3))

    def test_positions_are_cell_centres(self):
        positions = lumen_method.grid_positions(1, 2, WIDTH, LENGTH)
        self.assertEqual(positions, [(1.5, 2.0), (4.5, 2.0)])


class UtilisationTest(unittest.TestCase):
    TABLE = utilisation.CuTable("k", (1.0, 2.0), ((0.7, 0.5, 0.2), (0.5, 0.3, 0.1)), ((0.6, 0.5), (0.7, 0.6)))

    def lookup(self, k, reflectances):
        return utilisation.lookup(self.TABLE, k, reflectances, 2, 0.005)

    def test_exact_and_interpolated_along_the_axis(self):
        self.assertEqual(self.lookup(1.0, (0.7, 0.5, 0.2)), (0.6, utilisation.EXACT))
        value, kind = self.lookup(1.5, (0.7, 0.5, 0.2))
        self.assertAlmostEqual(value, 0.65)
        self.assertEqual(kind, utilisation.INTERPOLATED_AXIS)

    def test_between_reflectance_columns(self):
        value, kind = self.lookup(1.0, (0.6, 0.4, 0.15))
        self.assertAlmostEqual(value, 0.55)
        self.assertEqual(kind, utilisation.INTERPOLATED_REFLECTANCE)

    def test_outside_the_table_nothing_is_extrapolated(self):
        self.assertEqual(self.lookup(3.0, (0.7, 0.5, 0.2)), (0.7, utilisation.OUT_OF_RANGE))
        self.assertEqual(self.lookup(0.5, (0.7, 0.5, 0.2)), (0.6, utilisation.OUT_OF_RANGE))


class PhotometryTest(unittest.TestCase):
    TABLE = photometry.Photometry((0.0, 30.0, 60.0, 90.0), (0.0, 180.0), ((300.0, 250.0, 150.0, 0.0), (300.0, 150.0, 50.0, 0.0)))

    def test_intensity_scales_with_the_lamp_flux(self):
        self.assertAlmostEqual(photometry.intensity_cd(self.TABLE, 0.0, 0.0, 3600.0), 1080.0)
        self.assertAlmostEqual(photometry.intensity_cd(self.TABLE, 45.0, 0.0, 1000.0), 200.0)

    def test_planes_are_interpolated_and_wrap_around(self):
        self.assertAlmostEqual(photometry.intensity_cd(self.TABLE, 30.0, 90.0, 1000.0), 200.0)
        self.assertAlmostEqual(photometry.intensity_cd(self.TABLE, 30.0, 270.0, 1000.0), 200.0)
        self.assertAlmostEqual(photometry.intensity_cd(self.TABLE, 30.0, 360.0, 1000.0), 250.0)

    def test_beyond_the_last_angle_nothing_is_emitted(self):
        self.assertEqual(photometry.intensity_cd(self.TABLE, 95.0, 0.0, 1000.0), 0.0)

    def test_a_lambertian_table_emits_the_whole_lamp_flux(self):
        half_space = photometry.emitted_fraction(cosine_table(), 1.0)
        self.assertAlmostEqual(half_space, 1.0, delta=0.005)


class PointByPointTest(unittest.TestCase):
    def setUp(self):
        self.source = point_by_point.Source(0.0, 0.0, 3.0, cosine_table(), 1000.0)

    def test_it_agrees_with_the_lambertian_closed_form(self):
        for dx in (0.0, 2.0, 4.0):
            expected = escape_lighting.lambertian_lux(1000.0, 3.0, dx, 0.0)
            found = point_by_point.illuminance_at([self.source], (dx, 0.0, 0.0))
            self.assertAlmostEqual(found, expected, delta=expected * 0.005)

    def test_vertical_and_horizontal_planes(self):
        horizontal = point_by_point.illuminance_at([self.source], (4.0, 0.0, 0.0))
        vertical = point_by_point.illuminance_at([self.source], (4.0, 0.0, 0.0), (-1.0, 0.0, 0.0))
        self.assertAlmostEqual(vertical / horizontal, 0.8 / 0.6, places=2)
        facing_away = point_by_point.illuminance_at([self.source], (4.0, 0.0, 0.0), (1.0, 0.0, 0.0))
        self.assertEqual(facing_away, 0.0)

    def test_a_point_level_with_the_source_gets_nothing_from_it(self):
        self.assertEqual(point_by_point.illuminance_at([self.source], (0.0, 0.0, 3.0)), 0.0)

    def test_the_grid_is_never_coarser_than_the_step_nor_larger_than_the_limit(self):
        self.assertEqual(point_by_point.grid_shape(WIDTH, LENGTH, 0.5, 2500), (12, 8))
        nx, ny = point_by_point.grid_shape(WIDTH, LENGTH, 0.5, 20)
        self.assertLessEqual(nx * ny, 20)
        with self.assertRaises(CalculationError):
            point_by_point.grid_shape(WIDTH, LENGTH, 0.0, 20)

    def test_statistics_and_uniformity(self):
        stats = point_by_point.statistics([100.0, 200.0, 300.0], 0.8)
        self.assertAlmostEqual(stats["avg_lux"], 160.0)
        self.assertAlmostEqual(stats["min_over_avg"], 0.5)
        self.assertEqual(point_by_point.uniformity_issues(stats, 1 / 3, 3.0, 10.0), [])
        dark = point_by_point.statistics([10.0, 200.0, 300.0], 1.0)
        self.assertEqual(point_by_point.uniformity_issues(dark, 1 / 3, 3.0, 10.0), ["min_over_avg", "max_over_min"])
        self.assertEqual(point_by_point.uniformity_issues(point_by_point.statistics([0.0, 5.0], 1.0), 0.3, 3.0, 10.0),
                         ["min_over_avg", "max_over_min"])

    def test_grid_illuminance_peaks_under_the_luminaire(self):
        source = point_by_point.Source(3.0, 2.0, 2.6, cosine_table(), 3600.0)
        values = point_by_point.grid_illuminance([source], WIDTH, LENGTH, PLANE, 0.5, 2500)
        self.assertEqual(len(values), 96)
        self.assertEqual(max(values), values[point_by_point.grid_points(WIDTH, LENGTH, 0.5, 2500).index(
            min(point_by_point.grid_points(WIDTH, LENGTH, 0.5, 2500), key=lambda p: (p[0] - 3) ** 2 + (p[1] - 2) ** 2))])


class EscapeLightingTest(unittest.TestCase):
    CRITERIA = dict(e_min_lux=0.5, ratio_max=40.0, n_max=60, spacing_ratio_max=1.5)
    FLOOR = dict(band_m=0.5, step_m=0.5)

    def size(self, flux_lm, **changes):
        return escape_lighting.size_grid(10.0, 6.0, 3.0, flux_lm, {**self.CRITERIA, **changes}, self.FLOOR)

    def test_the_grid_meets_the_criteria_and_is_the_smallest(self):
        found = self.size(200.0)
        self.assertGreaterEqual(found["e_min"], 0.5)
        self.assertLessEqual(found["max_over_min"], 40.0)
        self.assertEqual(len(found["positions"]), found["count"])
        self.assertEqual(self.size(200.0, n_max=found["count"] - 1), {})

    def test_more_flux_never_needs_more_luminaires(self):
        self.assertLessEqual(self.size(400.0)["count"], self.size(200.0)["count"])

    def test_no_grid_within_the_limit_gives_an_empty_answer(self):
        self.assertEqual(self.size(1.0, n_max=4), {})

    def test_route_axis_includes_both_ends(self):
        found = self.size(200.0)
        axis = escape_lighting.route_axis(found["positions"], 200.0, 3.0, (0.5, 0.5), (9.5, 0.5), 0.5)
        self.assertEqual(axis["points"], 19)
        shorter = escape_lighting.route_axis(found["positions"], 200.0, 3.0, (0.5, 0.5), (9.3, 0.5), 0.5)
        self.assertEqual(shorter["points"], 19)
        self.assertGreater(axis["e_min"], 0.0)

    def test_invalid_geometry_is_refused(self):
        positions = escape_lighting.grid_positions(10.0, 6.0, 2, 1)
        with self.assertRaises(CalculationError):
            escape_lighting.route_axis(positions, 200.0, 3.0, (1.0, 1.0), (1.0, 1.0), 0.5)
        with self.assertRaises(CalculationError):
            escape_lighting.evaluate(10.0, 6.0, positions, 200.0, 3.0, 3.0, 0.5)
        with self.assertRaises(CalculationError):
            escape_lighting.evaluate(10.0, 6.0, positions, 200.0, 3.0, -1.0, 0.5)


class FloodlightEnergyConformityTest(unittest.TestCase):
    def test_floodlight_count_meets_the_target(self):
        exact, count = floodlight.floodlights_needed(50.0, 1000.0, 10000.0, 0.75, 0.85)
        self.assertAlmostEqual(exact, 7.843, places=3)
        self.assertEqual(count, 8)
        self.assertGreaterEqual(floodlight.achieved_lux(count, 10000.0, 0.75, 0.85, 1000.0), 50.0)
        with self.assertRaises(CalculationError):
            floodlight.floodlights_needed(50.0, 1000.0, 10000.0, 0.0, 0.85)

    def test_energy(self):
        found = energy.summarise(36.0, 10, 100.0, 500.0, 2000.0)
        self.assertEqual(found["installed_power_w"], 360.0)
        self.assertAlmostEqual(found["power_density_w_m2_per_100lx"], 0.72)
        self.assertAlmostEqual(found["annual_energy_kwh"], 720.0)
        self.assertIsNone(energy.summarise(36.0, 10, 100.0, 500.0)["annual_energy_kwh"])
        self.assertIsNone(energy.summarise(None, 10, 100.0, 500.0))
        self.assertIsNone(energy.summarise(36.0, 10, 100.0, 0.0)["power_density_w_m2_per_100lx"])

    def test_glare_and_direct_check(self):
        self.assertEqual(conformity.ugr_result(None, 19), (conformity.NOT_VERIFIABLE, None))
        self.assertEqual(conformity.ugr_result(18, 19), (conformity.MEETS, True))
        self.assertEqual(conformity.ugr_result(20, 19), (conformity.DOES_NOT_MEET, False))
        with self.assertRaises(CalculationError):
            conformity.ugr_result(-1, 19)
        self.assertTrue(conformity.direct_check(300.0, 310.0, 280.0, 0.9)["complies"])
        self.assertFalse(conformity.direct_check(300.0, 310.0, 200.0, 0.9)["direct_ok"])
        self.assertFalse(conformity.direct_check(300.0, 290.0, 280.0, 0.9)["flux_ok"])


if __name__ == "__main__":
    unittest.main()
