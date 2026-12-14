"""IES and EULUMDAT readers, with files written here from fictitious data."""
import math
import unittest

from lightingharness.core.errors import CalculationError
from lightingharness.shared import luminaire, photometric_file, photometry

GAMMAS = list(range(0, 91, 10))


def lambert_cd(flux_lm, gamma):
    return flux_lm / math.pi * math.cos(math.radians(gamma))


def ies_text(horizontals, flux=3000.0, lamps=1, tilt="TILT=NONE", kind=1):
    rows = "\n".join(" ".join(f"{lambert_cd(flux * lamps, g):.3f}" for g in GAMMAS) for _ in horizontals)
    return (f"IESNA:LM-63-2002\n[TEST] fictitious\n{tilt}\n{lamps} {flux} 1.0 {len(GAMMAS)} {len(horizontals)} {kind} 2 0.6 0.6 0.1\n"
            f"1.0 1.0 36.0\n{' '.join(map(str, GAMMAS))}\n{' '.join(map(str, horizontals))}\n{rows}\n")


def ldt_text(symmetry, planes, flux=3000.0):
    head = ["Fictitious maker", "1", str(symmetry), str(len(planes)), "30", str(len(GAMMAS)), "10", "n/a", "Fictitious luminaire", "L1",
            "file", "2026", "600", "600", "100", "590", "590", "0", "0", "0", "0", "1", "80", "1", "0", "1"]
    lamp = ["1", "LED", str(flux), "4000", "80", "36"]
    ratios = ["0.5"] * 10
    per_klm = [1000 / math.pi * math.cos(math.radians(g)) for g in GAMMAS]
    table = [f"{v:.3f}" for _ in planes for v in per_klm]
    return "\n".join(head + lamp + ratios + [str(p) for p in planes] + [str(g) for g in GAMMAS] + table) + "\n"


class IesTest(unittest.TestCase):
    def test_a_symmetric_file_gives_one_plane_in_cd_per_klm(self):
        record, info = photometric_file.parse_ies(ies_text([0]))
        self.assertNotIn("c_deg", record)
        self.assertAlmostEqual(record["intensity_cd_per_klm"][0], 1000 / math.pi, places=1)
        self.assertEqual((info["lamps"], info["lamp_flux_lm"], info["input_watts"]), (1, 3000.0, 36.0))

    def test_the_result_is_a_valid_table_that_emits_the_lamp_flux(self):
        record, _ = photometric_file.parse_ies(ies_text([0]))
        table = luminaire.photometry_from(record, "ies")
        self.assertAlmostEqual(photometry.emitted_fraction(table, 1.0), 1.0, delta=0.02)

    def test_quarter_and_half_symmetry_expand_to_the_planes_around(self):
        quarter, _ = photometric_file.parse_ies(ies_text([0, 45, 90]))
        self.assertEqual(quarter["c_deg"], [0.0, 45.0, 90.0, 135.0, 180.0, 225.0, 270.0, 315.0])
        half, _ = photometric_file.parse_ies(ies_text([0, 90, 180]))
        self.assertEqual(half["c_deg"], [0.0, 90.0, 180.0, 270.0])
        full, _ = photometric_file.parse_ies(ies_text([0, 90, 180, 270, 360]))
        self.assertEqual(full["c_deg"], [0.0, 90.0, 180.0, 270.0])

    def test_lamps_multiply_the_flux(self):
        record, info = photometric_file.parse_ies(ies_text([0], lamps=2))
        self.assertEqual(info["lamp_flux_lm"], 6000.0)
        self.assertAlmostEqual(record["intensity_cd_per_klm"][0], 1000 / math.pi, places=1)

    def test_absolute_photometry_needs_the_flux(self):
        text = ies_text([0], flux=-1.0)
        with self.assertRaisesRegex(CalculationError, "lamp flux"):
            photometric_file.parse_ies(text)

    def test_what_is_not_supported_is_named(self):
        with self.assertRaisesRegex(CalculationError, "TILT=NONE"):
            photometric_file.parse_ies(ies_text([0], tilt="TILT=INCLUDE"))
        with self.assertRaisesRegex(CalculationError, "type 2"):
            photometric_file.parse_ies(ies_text([0], kind=2))
        with self.assertRaisesRegex(CalculationError, "ends before"):
            photometric_file.parse_ies(ies_text([0])[:-80])
        with self.assertRaisesRegex(CalculationError, "no TILT"):
            photometric_file.parse_ies("nothing")


class LdtTest(unittest.TestCase):
    def test_an_axis_symmetric_file(self):
        record, info = photometric_file.parse_ldt(ldt_text(1, [0]))
        self.assertAlmostEqual(record["intensity_cd_per_klm"][0], 1000 / math.pi, places=1)
        self.assertEqual((info["lamps"], info["lamp_flux_lm"], info["input_watts"]), (1, 3000.0, 36.0))
        self.assertAlmostEqual(info["output_ratio"], 0.8)

    def test_quarter_symmetry_expands(self):
        record, _ = photometric_file.parse_ldt(ldt_text(4, [0, 90]))
        self.assertEqual(record["c_deg"], [0.0, 90.0, 180.0, 270.0])
        luminaire.photometry_from(record, "ldt")

    def test_unsupported_symmetry_and_truncation_are_errors(self):
        with self.assertRaisesRegex(CalculationError, "Isym 3"):
            photometric_file.parse_ldt(ldt_text(3, [270, 0, 90]))
        with self.assertRaisesRegex(CalculationError, "ends before"):
            photometric_file.parse_ldt(ldt_text(1, [0])[:-30])

    def test_dispatch_by_kind(self):
        self.assertEqual(photometric_file.parse(ldt_text(1, [0]), "ldt")[1]["lamps"], 1)
        with self.assertRaises(CalculationError):
            photometric_file.parse("x", "pdf")


if __name__ == "__main__":
    unittest.main()
