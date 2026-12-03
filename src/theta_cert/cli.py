"""Command-line interface. All proof-bearing numeric inputs are exact strings."""
from __future__ import annotations

import argparse
import hashlib
from importlib.resources import files
import json
from pathlib import Path
import sys

from . import __version__
from .geometry import geometry_report
from .lags import certify_lags, verify_lag_certificate
from .moments import generate_certificate, load_reference_certificate, verify_certificate
from .refinement import alias_error, refinement_report


def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def _bad_constant(value):
    raise ValueError(f"nonfinite JSON constant: {value}")


def read_json(path):
    data = json.loads(Path(path).read_text(encoding="utf-8"),
                      object_pairs_hook=_unique_object, parse_constant=_bad_constant)
    if not isinstance(data, dict):
        raise ValueError("the JSON document must be an object")
    return data


def _status(report):
    return report.get("status", report.get("floor_status", "REFERENCE_DATA"))


def _emit(report, output=None):
    raw = (json.dumps(report, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()
    if output is None:
        print(raw.decode(), end="")
    else:
        path = Path(output)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(raw)
        print(json.dumps({"status": _status(report), "report": str(path),
                          "sha256": hashlib.sha256(raw).hexdigest()}))


def verify_report(report, algebra_only=False):
    schema = report.get("schema")
    if schema in ("theta-cert-source-moments-v1", "public-theta-source-moments-v1"):
        return verify_certificate(report, replay=not algebra_only)
    if algebra_only:
        raise ValueError("--algebra-only applies only to source-moment records")
    if schema == "theta-cert-lag-certificate-v1":
        return verify_lag_certificate(report)
    if schema == "theta-cert-geometry-v1":
        expected = geometry_report(report.get("sites"), report.get("relative_error_radius"),
                                   report.get("absolute_operator_error_radius"))
    elif schema == "theta-cert-refinement-v1":
        expected = refinement_report(report.get("pitch"), report.get("error"), report.get("dimension"))
    elif schema == "theta-cert-alias-v1":
        expected = alias_error(report.get("pitch"), report.get("envelope_C"), report.get("envelope_a"))
    else:
        raise ValueError("unsupported certificate schema; verification receipts are not source certificates")
    # Python compares True == 1 and 1 == 1.0.  Exact JSON records must not.
    if json.dumps(report, sort_keys=True, allow_nan=False) != json.dumps(expected, sort_keys=True, allow_nan=False):
        raise ValueError("report differs from complete arithmetic recomputation")
    return {"schema": "theta-cert-calculation-verification-v1", "status": "VERIFIED_REPORT",
            "verified_schema": schema, "calculation_status": _status(expected),
            "scope": "Complete arithmetic recomputation; mathematical premises remain explicit in the original report.",
            "lean_verified": False}


def _demo(directory):
    folder = Path(directory)
    folder.mkdir(parents=True, exist_ok=True)
    original = load_reference_certificate(8192)
    jobs = {
        "source_moments_8192.json": original,
        "source_replay.json": verify_certificate(original, replay=True),
        "geometry_two_sites.json": geometry_report(["0", "9/100"], "1/1000", "1/10000000"),
        "refinement_paper_example.json": refinement_report("9/200", "1e-20", "10000000000000000000000"),
        "alias_error.json": alias_error("9/200"),
    }
    for name in ("lag_positive", "lag_negative", "lag_with_tails"):
        model = json.loads(files("theta_cert").joinpath(f"data/examples/{name}.json").read_text())
        report = certify_lags(model)
        jobs[name + ".json"] = report
        jobs[name + "_verification.json"] = verify_lag_certificate(report)
    records = []
    for name, report in jobs.items():
        path = folder / name
        raw = (json.dumps(report, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()
        path.write_bytes(raw)
        records.append({"file": name, "status": _status(report),
                        "sha256": hashlib.sha256(raw).hexdigest()})
    overview = ["# Theta Certificate Lab demonstration", "",
                "Source replay recomputed all 8192 cells. The lag examples include a robust", 
                "pass and a negative calibration witness. Geometry and refinement retain", 
                "their stated analytic and external theorem dependencies. No Lean run occurred.", "",
                "| File | Outcome |", "| --- | --- |"]
    overview += [f"| [{x['file']}]({x['file']}) | {x['status']} |" for x in records]
    (folder / "README.md").write_text("\n".join(overview) + "\n", encoding="utf-8")
    return {"schema": "theta-cert-demo-v1", "status": "DEMO_COMPLETED", "version": __version__,
            "directory": str(folder), "records": records,
            "meaning": "Different example outcomes are intentional; no aggregate mathematical theorem is inferred.",
            "lean_verified": False}


class _Parser(argparse.ArgumentParser):
    def error(self, message):
        raise ValueError(message)


def parser():
    ap = _Parser(prog="theta-cert", description="Exact theta-source and calibration certificates")
    ap.add_argument("--version", action="version", version=__version__)
    sub = ap.add_subparsers(dest="command", required=True)

    def command(name, help_text):
        child = sub.add_parser(name, help=help_text)
        child.add_argument("--output", type=Path, help="save complete JSON report here")
        return child

    p = command("moments", "recompute the theta-source moment certificate")
    p.add_argument("--cells", type=int, default=8192)
    p = command("reference", "copy a bundled original certificate without recomputation")
    p.add_argument("--cells", type=int, choices=(8192, 16384), default=8192)
    p = command("verify", "fully recompute a certificate (default) or verify its continuum cover")
    p.add_argument("certificate", type=Path)
    p.add_argument("--algebra-only", action="store_true", help="moments only: consistency check; no source-grid validation")
    p = command("geometry", "compute geometry-aware error bounds for exact observation sites")
    p.add_argument("--sites", nargs="+", required=True, help="rational strings separated by spaces or commas; signed fractions: --sites=-1/2,0,1/2")
    p.add_argument("--relative-error", default="0")
    p.add_argument("--absolute-error", default="0")
    p = command("lags", "certify every angle, find a negative witness, or return inconclusive")
    p.add_argument("input", type=Path)
    p.add_argument("--max-cells", type=int, default=4096)
    p = command("refinement", "bound a finite alternating-vector reading without assembling it")
    p.add_argument("--pitch", default="9/200")
    p.add_argument("--error", default="1e-20")
    p.add_argument("--dimension", help="positive integer; omitted selects a sufficient dimension")
    p = command("alias", "bound the continuum-to-lattice defect difference")
    p.add_argument("--pitch", required=True)
    p.add_argument("--envelope-C", dest="envelope_C", default=str(2**20))
    p.add_argument("--decay", default="1")
    p = command("demo", "run the source replay and supplied calibration examples")
    p.add_argument("--output-dir", type=Path, default=Path("local-results/demo"))
    command("about", "show software and verification scope")
    return ap


def main(argv=None):
    try:
        args = parser().parse_args(argv)
        if args.command == "moments":
            report = generate_certificate(args.cells)
        elif args.command == "reference":
            report = load_reference_certificate(args.cells)
        elif args.command == "verify":
            report = verify_report(read_json(args.certificate), args.algebra_only)
        elif args.command == "geometry":
            sites = [piece for token in args.sites for piece in token.split(",")]
            report = geometry_report(sites, args.relative_error, args.absolute_error)
        elif args.command == "lags":
            report = certify_lags(read_json(args.input), args.max_cells)
        elif args.command == "refinement":
            report = refinement_report(args.pitch, args.error, args.dimension)
        elif args.command == "alias":
            report = alias_error(args.pitch, args.envelope_C, args.decay)
        elif args.command == "demo":
            report = _demo(args.output_dir)
        else:
            report = {"schema": "theta-cert-about-v1", "status": "SOFTWARE_INFORMATION",
                      "name": "Theta Certificate Lab", "version": __version__, "license": "MIT",
                      "runtime_dependencies": "Python standard library only",
                      "arithmetic": "80-decimal-digit outward integer intervals and exact rational bounds",
                      "verification_scope": "Arithmetic checks under explicitly stated analytic premises",
                      "lean_verified": False,
                      "source": "Khalig Isgandarov, Positive HB Gap Densities R9/D2 (2026)"}
        _emit(report, args.output)
        # Verification asks whether the stated record is correct.  A correctly
        # recorded inconclusive result or negative witness can verify cleanly.
        if args.command == "verify":
            return 0
        status = _status(report)
        if status == "INCONCLUSIVE":
            return 2
        if status == "NEGATIVE_WITNESS":
            return 3
        return 0
    except (ValueError, ArithmeticError, OSError, UnicodeError, KeyError, TypeError) as exc:
        print(json.dumps({"status": "INVALID", "error": str(exc)}), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
