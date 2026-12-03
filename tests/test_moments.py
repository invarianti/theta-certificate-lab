"""Checks of mathematical tampering and the replay/consistency distinction."""

from copy import deepcopy
from fractions import Fraction
import unittest

from theta_cert import moments


class MomentCertificateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.coarse = moments.generate_certificate(128)

    def test_original_records_have_same_algebra_but_are_not_replayed(self):
        for cells in (8192, 16384):
            with self.subTest(cells=cells):
                report = moments.verify_certificate(moments.load_reference_certificate(cells))
                self.assertEqual(report["status"], "CONSISTENCY_ONLY")
                self.assertFalse(report["source_recomputed"])
                self.assertTrue(report["conditional_floor_pass"])
                self.assertFalse(report["Lean_verified"])

    def test_coarse_grid_is_inconclusive_not_a_negative_source(self):
        self.assertEqual(self.coarse["floor_status"], "INCONCLUSIVE")
        lo, hi = map(Fraction, self.coarse["half_band_lower_expression_interval"])
        self.assertLess(lo, Fraction(9, 200))
        self.assertGreater(hi, Fraction(9, 200))
        report = moments.verify_certificate(self.coarse, replay=True)
        self.assertEqual(report["status"], "INCONCLUSIVE")
        self.assertTrue(report["source_recomputed"])

    def test_full_replay_rejects_algebraically_consistent_forgery(self):
        # Multiplying every supplied moment by 2 keeps all formulas internally
        # consistent but no longer describes this theta source.
        forged = deepcopy(self.coarse)
        scale = moments._engine.SCALE
        vals = {}
        for key, pair in forged["moments"].items():
            lo, hi = (int(Fraction(s) * scale) * 2 for s in pair)
            vals[key] = moments._engine.I(lo, hi)
            forged["moments"][key] = vals[key].record()
        at_zero = vals["B0"] * vals["B2"]
        second = vals["B0"] * vals["B4"] - vals["B2"] ** 2
        central = at_zero - second / 8
        forged["m0_at_zero_interval"] = at_zero.record()
        forged["g0_second_lag_moment_interval"] = second.record()
        forged["half_band_lower_expression_interval"] = central.record()
        forged["floor_status"] = "CERTIFIED"
        forged["floor_relation"] = moments.FLOOR_RELATION
        report = moments.verify_certificate(forged)
        self.assertEqual(report["status"], "CONSISTENCY_ONLY")
        self.assertTrue(report["conditional_floor_pass"])
        with self.assertRaisesRegex(moments.CertificateError, "source-grid replay mismatch"):
            moments.verify_certificate(forged, replay=True)

    def test_inconsistent_derived_formula_is_rejected(self):
        bad = deepcopy(self.coarse)
        bad["m0_at_zero_interval"][0] = "0e-80"
        with self.assertRaisesRegex(moments.CertificateError, "inconsistent interval formula"):
            moments.verify_certificate(bad)

    def test_metadata_assumption_and_tail_tampering_is_rejected(self):
        changes = {
            "schema": "pretend-Lean-proof",
            "method": "a plot looked positive",
            "arithmetic_digits": 40,
            "cells": True,
            "source_terms_retained": 1,
            "integration_interval": ["0", "1"],
            "higher_source_terms_relative_upper": "0",
            "integration_tail_upper_each_moment": "0",
            "required_written_premises": [],
            "no_Lean_execution": False,
            "RH_used_for_moment_computation": 0,
            "floor_status": "CERTIFIED",
            "arithmetic_reference_sha256": "0" * 64,
        }
        for field, value in changes.items():
            with self.subTest(field=field):
                bad = deepcopy(self.coarse)
                bad[field] = value
                with self.assertRaises(moments.CertificateError):
                    moments.verify_certificate(bad)

    def test_unknown_and_missing_fields_are_rejected(self):
        extra = deepcopy(self.coarse)
        extra["Lean_verified"] = True
        missing = deepcopy(self.coarse)
        del missing["integration_tail_argument"]
        for data in (extra, missing):
            with self.assertRaises(moments.CertificateError):
                moments.verify_certificate(data)

    def test_malformed_noncanonical_or_reversed_endpoints_are_rejected(self):
        for pair in (["NaN", "1"], [0, 1], ["0e-1000000", "1e-80"],
                     ["01e-80", "2e-80"], ["2e-80", "1e-80"], ["1e-80"]):
            with self.subTest(pair=pair):
                bad = deepcopy(self.coarse)
                bad["moments"]["B0"] = pair
                with self.assertRaises(moments.CertificateError):
                    moments.verify_certificate(bad)

    def test_cell_counts_are_explicit_integers(self):
        for cells in (True, 128.0, "128", 0, 127, -1):
            with self.subTest(cells=cells):
                with self.assertRaises(moments.CertificateError):
                    moments.generate_certificate(cells)

    def test_reference_selection_and_replay_flag_are_checked(self):
        with self.assertRaises(moments.CertificateError):
            moments.load_reference_certificate(128)
        with self.assertRaises(moments.CertificateError):
            moments.verify_certificate(self.coarse, replay="yes")

    def test_refinement_reference_intervals_are_nested(self):
        coarse = moments.load_reference_certificate(8192)
        fine = moments.load_reference_certificate(16384)
        for moment in ("B0", "B2", "B4"):
            a, b = map(Fraction, coarse["moments"][moment])
            c, d = map(Fraction, fine["moments"][moment])
            self.assertLessEqual(a, c)
            self.assertLessEqual(c, d)
            self.assertLessEqual(d, b)


if __name__ == "__main__":
    unittest.main()
