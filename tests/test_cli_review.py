"""Independent checks of the CLI's evidence and serialization boundaries."""
from contextlib import redirect_stderr, redirect_stdout
from copy import deepcopy
from io import StringIO
import json
from pathlib import Path
import tempfile
import unittest

from theta_cert.cli import main, read_json, verify_report
from theta_cert.geometry import geometry_report
from theta_cert.lags import certify_lags
from theta_cert.moments import load_reference_certificate
from theta_cert.refinement import refinement_report


class CliReviewTests(unittest.TestCase):
    def invoke(self, args):
        stdout, stderr = StringIO(), StringIO()
        with redirect_stdout(stdout), redirect_stderr(stderr):
            code = main(args)
        return code, stdout.getvalue(), stderr.getvalue()

    def test_signed_fraction_sites_have_documented_cli_route(self):
        code, out, err = self.invoke(["geometry", "--sites=-1/2,0,1/2"])
        self.assertEqual(code, 0, err)
        self.assertEqual(json.loads(out)["sites"], ["-1/2", "0", "1/2"])

    def test_duplicate_and_nonfinite_json_inputs_are_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "bad.json"
            for content in ('{"a":1,"a":2}', '{"a":NaN}', '{"a":Infinity}', '[]'):
                path.write_text(content)
                with self.subTest(content=content), self.assertRaises(ValueError):
                    read_json(path)

    def test_bool_and_float_aliases_do_not_survive_full_report_comparison(self):
        original = geometry_report(["0"])
        for key, value in (("site_count", True), ("site_count", 1.0),
                           ("lean_verified", 0), ("sites_distinct", 1)):
            changed = deepcopy(original)
            changed[key] = value
            with self.subTest(key=key, value=value), self.assertRaises(ValueError):
                verify_report(changed)

    def test_removing_theorem_premises_invalidates_report(self):
        report = geometry_report(["0", "1"])
        report["conditional_G_comparison"]["premises"] = []
        with self.assertRaises(ValueError):
            verify_report(report)

    def test_verify_honest_inconclusive_report_is_not_a_mathematical_pass(self):
        source = refinement_report(pitch="1", error="1e-20")
        self.assertEqual(source["status"], "INCONCLUSIVE")
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "inconclusive.json"
            path.write_text(json.dumps(source))
            code, out, err = self.invoke(["verify", str(path)])
        self.assertEqual(code, 0, err)  # successful integrity/recomputation check
        report = json.loads(out)
        self.assertEqual(report["status"], "VERIFIED_REPORT")
        self.assertEqual(report["calculation_status"], "INCONCLUSIVE")
        self.assertFalse(report["lean_verified"])

    def test_generation_inconclusive_has_distinct_exit_code(self):
        code, out, err = self.invoke(["refinement", "--pitch", "1", "--error", "1e-20"])
        self.assertEqual(code, 2, err)
        self.assertEqual(json.loads(out)["status"], "INCONCLUSIVE")

    def test_negative_lag_generation_and_verification_keep_distinct_meanings(self):
        model = {"schema": "theta-cert-lags-v1", "a": ["0"], "b": ["1"],
                 "epsilon": ["0"], "delta": ["0"], "tails": {"mode": "zero"}}
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "lag.json"
            path.write_text(json.dumps(model))
            code, out, err = self.invoke(["lags", str(path)])
            self.assertEqual(code, 3, err)
            source = json.loads(out)
            self.assertEqual(source["status"], "NEGATIVE_WITNESS")
            path.write_text(json.dumps(source))
            verified_code, verified_out, verified_err = self.invoke(["verify", str(path)])
        self.assertEqual(verified_code, 0, verified_err)
        receipt = json.loads(verified_out)
        self.assertEqual(receipt["status"], "VERIFIED_REPORT")
        self.assertEqual(receipt["conclusion"], "NEGATIVE_WITNESS")

    def test_algebra_only_requires_explicit_flag_and_retains_scope(self):
        original = load_reference_certificate(8192)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "moments.json"
            path.write_text(json.dumps(original))
            code, out, err = self.invoke(["verify", str(path), "--algebra-only"])
        self.assertEqual(code, 0, err)
        report = json.loads(out)
        self.assertEqual(report["status"], "CONSISTENCY_ONLY")
        self.assertFalse(report["source_recomputed"])
        self.assertFalse(report["Lean_verified"])

    def test_verification_receipts_cannot_masquerade_as_certificates(self):
        receipt = verify_report(geometry_report(["0"]))
        with self.assertRaisesRegex(ValueError, "verification receipts are not source certificates"):
            verify_report(receipt)

    def test_invalid_domain_input_returns_machine_readable_error(self):
        code, out, err = self.invoke(["refinement", "--pitch", "0"])
        self.assertEqual(code, 1)
        self.assertEqual(out, "")
        self.assertEqual(json.loads(err)["status"], "INVALID")

    def test_argument_type_and_unknown_flag_errors_are_machine_readable(self):
        for args in (["moments", "--cells", "not-an-integer"],
                     ["about", "--unsupported-flag"]):
            with self.subTest(args=args):
                code, out, err = self.invoke(args)
                self.assertEqual(code, 1)
                self.assertEqual(out, "")
                self.assertEqual(json.loads(err)["status"], "INVALID")


if __name__ == "__main__":
    unittest.main()
