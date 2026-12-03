"""Mathematical and failure-path controls for all-angle lag certificates."""

from fractions import Fraction
import unittest

from theta_cert.lags import (
    _cos_pi, _margin_at, certify_lags, parse_model, verify_lag_certificate,
)
from theta_cert.arithmetic import SCALE


def model(a, b=(), epsilon=None, delta=None, tails=None):
    return {
        "schema": "theta-cert-lags-v1",
        "a": list(map(str, a)), "b": list(map(str, b)),
        "epsilon": list(map(str, epsilon if epsilon is not None else [0] * len(a))),
        "delta": list(map(str, delta if delta is not None else [0] * len(b))),
        "tails": tails or {"mode": "zero"},
    }


class LagTests(unittest.TestCase):
    def test_strict_positive_cover(self):
        report = certify_lags(model([1, "1/10"], ["1/10"], ["1/100", "1/100"], ["1/100"]), 64)
        self.assertEqual(report["status"], "PASS")
        self.assertGreater(Fraction(report["global_lower_bound"]), 0)
        self.assertEqual(verify_lag_certificate(report)["conclusion"], "PASS")

    def test_zero_symbol_is_psd(self):
        report = certify_lags(model([0]), 1)
        self.assertEqual(report["status"], "PASS")
        self.assertEqual(report["global_lower_bound"], "0")

    def test_adaptive_cover_resolves_small_positive_margin(self):
        # True minimum 1 - 98/100 = 1/50 at theta zero.  A one-cell
        # Lipschitz bound fails, and a refined gap-free cover succeeds.
        data = model([1], ["49/100"])
        coarse = certify_lags(data, 1)
        fine = certify_lags(data, 64)
        self.assertEqual(coarse["status"], "INCONCLUSIVE")
        self.assertEqual(fine["status"], "PASS")
        self.assertGreater(fine["leaf_count"], 1)
        self.assertLessEqual(Fraction(fine["global_lower_bound"]), Fraction(1, 50))
        verify_lag_certificate(fine)

    def test_positive_center_but_interval_contains_negative(self):
        report = certify_lags(model([1], ["2/5"], [0], ["1/5"]), 1)
        self.assertEqual(report["status"], "NEGATIVE_WITNESS")
        self.assertEqual(report["witness"]["angle_pi_multiple"], "0")
        self.assertEqual(report["witness"]["b"], ["3/5"])
        lo, hi = map(Fraction, report["witness"]["rayleigh_quotient_interval"])
        self.assertEqual(lo, Fraction(-1, 5))
        self.assertEqual(hi, Fraction(-1, 5))
        self.assertEqual(verify_lag_certificate(report)["checked_witnesses"], 1)

    def test_negative_coarse_endpoint(self):
        report = certify_lags(model([1, 1]), 1)
        self.assertEqual(report["status"], "NEGATIVE_WITNESS")
        self.assertEqual(report["witness"]["angle_pi_multiple"], "1")

    def test_interior_negative_angle(self):
        # Both endpoint symbols equal 3; the center equals -1.
        report = certify_lags(model([1, 0, 1]), 1)
        self.assertEqual(report["status"], "NEGATIVE_WITNESS")
        self.assertEqual(report["witness"]["angle_pi_multiple"], "1/2")
        self.assertEqual(report["witness"]["rayleigh_quotient_interval"], ["-1", "-1"])
        verify_lag_certificate(report)

    def test_halfstep_terms_vanish_at_pi_exactly(self):
        parsed = parse_model(model([1], ["7/3", "-1/5"], [0], ["2/3", "9/10"]))
        value = _margin_at(parsed, Fraction(1))
        self.assertEqual((value.lo, value.hi), (SCALE, SCALE))
        self.assertEqual((_cos_pi(Fraction(3, 2)).lo, _cos_pi(Fraction(3, 2)).hi), (0, 0))

    def test_budget_exhaustion_is_inconclusive(self):
        # 2-2 cos(theta) is nonnegative, but a one-cell Lipschitz enclosure
        # cannot prove its endpoint zero.  Mesh observations cannot earn PASS.
        report = certify_lags(model([2, -1]), 1)
        self.assertEqual(report["status"], "INCONCLUSIVE")
        self.assertEqual(verify_lag_certificate(report)["conclusion"], "INCONCLUSIVE")

    def test_nonzero_tail_budget_used(self):
        report = certify_lags(model([1], tails={"mode": "l1_bounds", "even": "1/10", "odd": "1/5"}), 1)
        self.assertEqual(report["status"], "PASS")
        self.assertEqual(Fraction(report["global_lower_bound"]), Fraction(2, 5))
        self.assertEqual(report["uniform_tail_penalty"], "3/5")

    def test_tail_budget_cannot_be_ignored(self):
        report = certify_lags(model([1], tails={"mode": "l1_bounds", "even": "1", "odd": "0"}), 1)
        self.assertEqual(report["status"], "INCONCLUSIVE")
        self.assertEqual(report["global_lower_bound"], "-1")

    def test_missing_tails_rejected(self):
        data = model([1])
        del data["tails"]
        with self.assertRaises(ValueError):
            certify_lags(data)

    def test_negative_radius_rejected(self):
        with self.assertRaises(ValueError):
            certify_lags(model([1], epsilon=["-1/10"]))

    def test_negative_tail_rejected(self):
        with self.assertRaises(ValueError):
            certify_lags(model([1], tails={"mode": "l1_bounds", "even": "-1", "odd": "0"}))

    def test_floats_and_booleans_rejected(self):
        for bad in (0.1, True):
            data = model([1])
            data["a"][0] = bad
            with self.assertRaises(ValueError):
                certify_lags(data)

    def test_length_mismatch_rejected(self):
        data = model([1, 2])
        data["epsilon"] = ["0"]
        with self.assertRaises(ValueError):
            certify_lags(data)

    def test_cell_budget_validation(self):
        for bad in (0, -1, True, 1.5):
            with self.assertRaises(ValueError):
                certify_lags(model([1]), bad)

    def test_cover_tamper_rejected(self):
        report = certify_lags(model([1]), 1)
        report["cells"][0]["uniform_lower_bound"] = "100"
        with self.assertRaises(ValueError):
            verify_lag_certificate(report)

    def test_input_tamper_rejected(self):
        report = certify_lags(model([1]), 1)
        report["input"]["a"][0] = "2"
        with self.assertRaises(ValueError):
            verify_lag_certificate(report)

    def test_witness_tamper_rejected(self):
        report = certify_lags(model([1], [1]), 1)
        report["witness"]["b"][0] = "0"
        with self.assertRaises(ValueError):
            verify_lag_certificate(report)

    def test_inconclusive_not_promotable(self):
        report = certify_lags(model([2, -1]), 1)
        report["status"] = "PASS"
        with self.assertRaises(ValueError):
            verify_lag_certificate(report)

    def test_gapped_cover_rejected(self):
        report = certify_lags(model([1]), 1)
        report["cells"][0]["left_pi_multiple"] = "1/2"
        with self.assertRaises(ValueError):
            verify_lag_certificate(report)

    def test_scoped_claim_flags_not_promotable(self):
        report = certify_lags(model([1]), 1)
        report["new_Lean_verification"] = True
        with self.assertRaises(ValueError):
            verify_lag_certificate(report)

    def test_unknown_report_claim_rejected(self):
        report = certify_lags(model([1]), 1)
        report["zero_spacing_theorem"] = True
        with self.assertRaises(ValueError):
            verify_lag_certificate(report)

    def test_scope_text_tamper_rejected(self):
        report = certify_lags(model([1]), 1)
        report["evidence"] = "a new Lean theorem"
        with self.assertRaises(ValueError):
            verify_lag_certificate(report)

    def test_exact_integer_cover_count_types(self):
        for key, bad in (("leaf_count", True), ("leaf_count", 1.0),
                         ("unresolved_cells", False), ("unresolved_cells", 0.0)):
            with self.subTest(key=key, bad=bad):
                report = certify_lags(model([1]), 1)
                report[key] = bad
                with self.assertRaises(ValueError):
                    verify_lag_certificate(report)

    def test_exact_integer_witness_vector_types(self):
        for bad in (True, 1.0):
            with self.subTest(bad=bad):
                report = certify_lags(model([1], [1]), 1)
                report["witness"]["vector"][0] = bad
                with self.assertRaises(ValueError):
                    verify_lag_certificate(report)


if __name__ == "__main__":
    unittest.main()
