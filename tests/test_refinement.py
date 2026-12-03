import unittest
from fractions import Fraction

from theta_cert.refinement import alias_error, refinement_report


class RefinementTests(unittest.TestCase):
    def test_registered_paper_witness(self):
        result = refinement_report(dimension=10**22)
        self.assertEqual(result["status"], "CERTIFIED_NEGATIVE_READING_WITNESS")
        self.assertLess(Fraction(result["U_upper_bound"]), Fraction(4, 10**21))
        self.assertLess(Fraction(result["A_upper_bound"]), 17)
        self.assertLess(Fraction(result["rayleigh_upper_bound"]), -Fraction(43, 10**22))
        self.assertFalse(result["finite_matrix_assembled"])
        self.assertFalse(result["dimension_minimality_claimed"])

    def test_auto_dimension_is_strictly_sufficient(self):
        result = refinement_report()
        n = int(result["dimension"])
        threshold = Fraction(result["strict_dimension_threshold"])
        self.assertGreater(n, threshold)
        self.assertLessEqual(n - 1, threshold)
        self.assertLess(Fraction(result["rayleigh_upper_bound"]), 0)

    def test_previous_integer_does_not_pass_same_bound(self):
        first = refinement_report()
        previous = refinement_report(dimension=int(first["dimension"]) - 1)
        self.assertEqual(previous["status"], "INCONCLUSIVE")
        self.assertGreaterEqual(Fraction(previous["rayleigh_upper_bound"]), 0)

    def test_coarse_pitch_does_not_invent_negative_witness(self):
        result = refinement_report(pitch="1", error="1e-20")
        self.assertEqual(result["status"], "INCONCLUSIVE")
        self.assertNotIn("rayleigh_upper_bound", result)

    def test_alias_bound_and_nyquist_relation(self):
        refinement = refinement_report()
        alias = alias_error("9/200")
        self.assertEqual(alias["status"], "CERTIFIED_ARITHMETIC_BOUND")
        self.assertEqual(Fraction(alias["upper_bound"]), Fraction(9, 200) * Fraction(refinement["U_upper_bound"]))
        self.assertFalse(alias["RH_required"])

    def test_decreasing_pitch_reduces_alias_bound(self):
        coarse = alias_error("1/10")
        fine = alias_error("1/20")
        self.assertLess(Fraction(fine["upper_bound"]), Fraction(coarse["lower_bound"]))

    def test_small_pitch_underflow_remains_sound(self):
        result = refinement_report(pitch="1/1000", error="1e-20")
        self.assertEqual(result["status"], "CERTIFIED_NEGATIVE_READING_WITNESS")
        self.assertGreater(Fraction(result["U_upper_bound"]), 0)

    def test_large_pitch_can_exhaust_precision_without_false_certificate(self):
        result = refinement_report(pitch="1e100", error="1")
        self.assertEqual(result["status"], "INCONCLUSIVE")
        self.assertIn("precision", result["reason"])

    def test_fractional_dimension_rejected(self):
        for dimension in ("3/2", 1.5, True, 0, -1):
            with self.subTest(dimension=dimension), self.assertRaises(ValueError):
                refinement_report(dimension=dimension)

    def test_invalid_inputs(self):
        for kwargs in ({"pitch": "0"}, {"pitch": "-1"}, {"error": "0"}, {"error": 0.1}):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                refinement_report(**kwargs)
        with self.assertRaises(ValueError):
            alias_error("1/2", C="-2")
        with self.assertRaises(ValueError):
            alias_error("1/2", a="0")


if __name__ == "__main__":
    unittest.main()
