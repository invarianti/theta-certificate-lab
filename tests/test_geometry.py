import math
import unittest
from fractions import Fraction

from theta_cert.geometry import geometry_report


def endpoints(record):
    return tuple(map(Fraction, record))


class GeometryTests(unittest.TestCase):
    def test_one_site_and_translation(self):
        first = geometry_report(["0"])
        shifted = geometry_report(["123/7"])
        self.assertEqual(first["lambda_min_interval"], shifted["lambda_min_interval"])
        self.assertEqual(endpoints(first["lambda_min_interval"]), (1, 1))
        self.assertEqual(first["ordinary_coefficient_margin_status"], "CERTIFIED_POSITIVE_LOWER_BOUND")

    def test_two_site_gap_has_expected_quadratic_scale(self):
        result = geometry_report(["0", "1/100"])
        lo, hi = endpoints(result["lambda_min_interval"])
        # Alternating-series enclosures for 1-sinc(x), x=d/2.
        x = Fraction(1, 200)
        self.assertGreater(lo, x*x/6 - x**4/120)
        self.assertLess(hi, x*x/6)

    def test_repeated_sites_are_singular(self):
        result = geometry_report(["0", "3", "0"])
        self.assertFalse(result["sites_distinct"])
        self.assertEqual(endpoints(result["lambda_min_interval"]), (0, 0))
        self.assertEqual(result["ordinary_coefficient_margin_status"], "CERTIFIED_NONNEGATIVE_LOWER_BOUND")

    def test_coincident_two_sites(self):
        result = geometry_report(["0", "0"], absolute_error="1/10")
        lo, hi = endpoints(result["ordinary_coefficient_margin_interval"])
        self.assertEqual((lo, hi), (Fraction(-1, 10), Fraction(-1, 10)))
        self.assertEqual(result["ordinary_coefficient_margin_status"], "INCONCLUSIVE")

    def test_tiny_nonzero_gap_is_not_silently_coincident(self):
        result = geometry_report(["0", "1e-90"])
        self.assertTrue(result["sites_distinct"])
        lo, hi = endpoints(result["lambda_min_interval"])
        self.assertEqual(lo, 0)
        self.assertGreater(hi, 0)

    def test_relative_one_radius_and_two_radius_are_different(self):
        result = geometry_report(["0", "1"], relative_error="1/250")
        self.assertEqual(result["relative_one_radius_status"], "CERTIFIED_POSITIVE_LOWER_BOUND")
        self.assertEqual(result["relative_two_radius_status"], "INCONCLUSIVE")
        one = endpoints(result["relative_one_radius_coefficient"])
        two = endpoints(result["relative_two_radius_coefficient"])
        self.assertEqual(one[0] - two[0], Fraction(1, 250))

    def test_many_sites_gershgorin_can_be_inconclusive(self):
        result = geometry_report(["0", "1/100", "2/100"])
        lo, hi = endpoints(result["lambda_min_interval"])
        self.assertEqual((lo, hi), (0, 1))
        self.assertIn("Gershgorin", result["lambda_min_method"])

    def test_widely_spaced_sites_have_positive_bound(self):
        result = geometry_report(["0", "100", "200"])
        lo, hi = endpoints(result["lambda_min_interval"])
        self.assertGreater(lo, Fraction(9, 10))
        self.assertEqual(hi, 1)

    def test_matrix_is_symmetric_and_diagonal_is_one(self):
        result = geometry_report(["-3/2", "0", "7/3"])
        H = result["matrix_intervals"]
        for i in range(3):
            self.assertEqual(endpoints(H[i][i]), (1, 1))
            for j in range(3):
                self.assertEqual(H[i][j], H[j][i])

    def test_source_scope_is_kept(self):
        result = geometry_report(["0", "1"])
        self.assertFalse(result["lean_verified"])
        self.assertIn("Riemann Hypothesis", result["conditional_G_comparison"]["premises"][0])
        self.assertFalse(result["conditional_G_comparison"]["error_models_combined"])

    def test_invalid_inputs(self):
        for sites in ([], "0,1", [0.1], [True]):
            with self.subTest(sites=sites), self.assertRaises(ValueError):
                geometry_report(sites)
        with self.assertRaises(ValueError):
            geometry_report(["0"], relative_error="-1")
        with self.assertRaises(ValueError):
            geometry_report(["0"], absolute_error="NaN")


if __name__ == "__main__":
    unittest.main()
