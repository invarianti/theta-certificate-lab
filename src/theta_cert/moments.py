"""Reproducible theta-source moment enclosures, with an explicit trust boundary.

The tiny original integer engine is retained unchanged. This module provides
an importable generator and distinguishes algebraic consistency from actual
recomputation of every source-grid value. Neither operation is a Lean proof.
"""

from __future__ import annotations

from fractions import Fraction as F
from hashlib import sha256
from importlib.resources import files
import json
import re
from typing import Any

from .data.reference import certify_source_moments as _engine


SCHEMA = "theta-cert-source-moments-v1"
LEGACY_SCHEMA = "public-theta-source-moments-v1"
REFERENCE_SCRIPT_SHA256 = (
    "d6f077022a56dd5c16ec55a59c1cb444afbddfcf1978c3d38f6a7b3c55fb5c48"
)
METHOD = "outward fixed-point integer intervals; monotone rectangle enclosure"
PREMISES = [
    "exact source and Fourier normalization F=2Xi",
    "K even, positive and decreasing on [0,infinity)",
    "K(t)<2exp(-8t^2)",
    "m0 Fourier representation and exact source-moment identities",
]
SOURCE_TAIL_ARGUMENT = (
    "sum_{n>=3}2n^4 exp(-3(n^2-1)) <=324(3/8)^24; multiply by K1"
)
INTEGRATION_TAIL_ARGUMENT = (
    "K(t)<2 exp(-8t^2); 4 integral_2^infinity t^j exp(-8t^2)dt "
    "<4 exp(-32)<4(3/8)^32, j=0,2,4"
)
FLOOR_RELATION = (
    "m0(x)>9/200 for |x|<=1/2; under RH this holds for mq at every q>=0"
)
INCONCLUSIVE_RELATION = (
    "This mesh does not establish m0(x)>9/200 on |x|<=1/2. "
    "The computed moment enclosures remain available."
)
_NEW_ONLY = {"floor_status", "arithmetic_reference_sha256", "evidence_scope"}
_EVIDENCE_SCOPE = "exact integer computation under written analytic premises"
_ENDPOINT = re.compile(r"-?(?:0|[1-9][0-9]*)e-80\Z")
_MATHEMATICAL_FIELDS = (
    "pi_interval", "moments", "m0_at_zero_interval",
    "g0_second_lag_moment_interval", "half_band_lower_expression_interval",
)


class CertificateError(ValueError):
    """A certificate is malformed or fails an advertised check."""


def _need(condition: bool, message: str) -> None:
    if not condition:
        raise CertificateError(message)


def _validate_cells(cells: Any) -> int:
    _need(type(cells) is int, "cells must be an integer, not a float or boolean")
    _need(cells >= 128, "the supported source mesh has at least 128 cells")
    return cells


def _check_reference() -> None:
    source = files("theta_cert.data.reference").joinpath("certify_source_moments.py")
    _need(
        sha256(source.read_bytes()).hexdigest() == REFERENCE_SCRIPT_SHA256,
        "the bundled reference arithmetic source has changed",
    )


def load_reference_certificate(cells: int = 8192) -> dict[str, Any]:
    """Read the original 8192- or 16384-cell record without verifying it."""
    _need(type(cells) is int and cells in (8192, 16384),
          "bundled records exist only for 8192 and 16384 cells")
    name = ("source_moments_certificate.json" if cells == 8192
            else "source_moments_refined_certificate.json")
    return json.loads(files("theta_cert.data.reference").joinpath(name).read_text())


def _constants(cells: int) -> dict[str, Any]:
    curvature = F(13184) * F(3, 8) ** 9 + F(172) * 3 ** 8 * F(3, 8) ** 24
    return {
        "schema": SCHEMA,
        "method": METHOD,
        "arithmetic_digits": _engine.DIGITS,
        "cells": cells,
        "integration_interval": ["0", "2"],
        "source_terms_retained": 2,
        "higher_source_terms_relative_upper": str(F(324) * F(3, 8) ** 24),
        "source_tail_argument": SOURCE_TAIL_ARGUMENT,
        "integration_tail_upper_each_moment": str(4 * F(3, 8) ** 32),
        "integration_tail_argument": INTEGRATION_TAIL_ARGUMENT,
        "relative_curvature_upper": str(curvature),
        "conservative_central_floor": "9/200",
        "RH_used_for_moment_computation": False,
        "required_written_premises": PREMISES.copy(),
        "no_zero_data": True,
        "no_Lean_execution": True,
        "arithmetic_reference_sha256": REFERENCE_SCRIPT_SHA256,
        "evidence_scope": _EVIDENCE_SCOPE,
    }


def generate_certificate(cells: int = 8192) -> dict[str, Any]:
    """Recompute every mesh enclosure and return a deterministic JSON record.

    A coarse mesh may return ``floor_status=INCONCLUSIVE``. That is not a
    counterexample to the central floor. Work grows linearly with ``cells``;
    callers accepting untrusted input should set their own job budget.
    """
    cells = _validate_cells(cells)
    _check_reference()
    I, cv, scale = _engine.I, _engine.cv, _engine.SCALE
    pi = 16 * _engine.atan_reciprocal(5) - 4 * _engine.atan_reciprocal(239)
    _need(pi.lo > 3 * scale and pi.hi < cv(F(22, 7)).lo,
          "pi enclosure failed its elementary checks")
    curvature = F(13184) * F(3, 8) ** 9 + F(172) * 3 ** 8 * F(3, 8) ** 24
    _need(curvature < 2, "relative curvature budget")
    _need(F(4, 3) ** 8 * F(3, 8) ** 21 < F(1, 2), "curvature tail ratio")
    _need(F(4, 3) ** 4 * F(3, 8) ** 21 < F(1, 2), "source tail ratio")
    tail_factor = F(324) * F(3, 8) ** 24
    dx = F(2, cells)
    step2 = cv(2 * dx).exp()
    step_half = cv(dx / 2).exp()
    etwo = ehalf = cv(1)
    values = []
    for _ in range(cells + 1):
        x = pi * etwo
        eneg = (-x).exp()
        first = 4 * ehalf * x * (2 * x - 3) * eneg
        second = 4 * ehalf * (4 * x) * (8 * x - 3) * eneg ** 4
        prefix = first + second
        tail = cv(tail_factor) * first
        values.append(I(prefix.lo, prefix.hi + tail.hi))
        etwo = etwo * step2
        ehalf = ehalf * step_half

    moments = {}
    tail_budget = cv(4 * F(3, 8) ** 32)
    for power in (0, 2, 4):
        lower = upper = cv(0)
        for i in range(cells):
            lo = F(i) * dx
            hi = lo + dx
            lower = lower + cv(dx * lo ** power) * values[i + 1]
            upper = upper + cv(dx * hi ** power) * values[i]
        moments[power] = I(2 * lower.lo, 2 * upper.hi + tail_budget.hi)

    b0, b2, b4 = (moments[j] for j in (0, 2, 4))
    at_zero = b0 * b2
    lag_second = b0 * b4 - b2 ** 2
    central = at_zero - lag_second / 8
    _need(lag_second.lo > 0, "second lag moment positivity not enclosed")
    passed = central.lo > cv(F(9, 200)).hi
    result = _constants(cells)
    result.update({
        "pi_interval": pi.record(),
        "moments": {"B" + str(j): moments[j].record() for j in (0, 2, 4)},
        "m0_at_zero_interval": at_zero.record(),
        "g0_second_lag_moment_interval": lag_second.record(),
        "half_band_lower_expression_interval": central.record(),
        "floor_status": "CERTIFIED" if passed else "INCONCLUSIVE",
        "floor_relation": FLOOR_RELATION if passed else INCONCLUSIVE_RELATION,
    })
    return result


def _read_interval(record: Any, label: str) -> _engine.I:
    _need(type(record) is list and len(record) == 2, label + " must be two endpoints")
    points = []
    for value in record:
        _need(type(value) is str and len(value) <= 512 and _ENDPOINT.fullmatch(value)
              is not None, label + " must contain canonical fixed-point endpoints")
        points.append(int(value[:-4]))  # strip the literal e-80
    _need(points[0] <= points[1], label + " has reversed endpoints")
    return _engine.I(*points)


def verify_certificate(data: dict[str, Any], replay: bool = False) -> dict[str, Any]:
    """Validate a record, optionally recomputing the complete source mesh.

    Without ``replay=True``, success is only ``CONSISTENCY_ONLY``. It does not
    establish that the claimed input moments enclose the source integrals.
    Malformed, altered or replay-inconsistent records raise CertificateError.
    """
    _need(type(data) is dict, "certificate must be a JSON object")
    _need(type(replay) is bool, "replay must be a boolean")
    _need(data.get("schema") in (SCHEMA, LEGACY_SCHEMA), "unknown moment schema")
    cells = _validate_cells(data.get("cells"))
    _check_reference()
    base = _constants(cells)
    mathematical_keys = set(_MATHEMATICAL_FIELDS)
    expected_keys = set(base) | mathematical_keys | {"floor_relation", "floor_status"}
    if data["schema"] == LEGACY_SCHEMA:
        expected_keys = (expected_keys - _NEW_ONLY) | {"script_sha256"}
    _need(set(data) == expected_keys,
          "unexpected or missing fields: " + str(sorted(set(data) ^ expected_keys)))
    for key, expected in base.items():
        if key == "schema" or (data["schema"] == LEGACY_SCHEMA and key in _NEW_ONLY):
            continue
        # Python treats 1 == True; reject such substitutions explicitly.
        _need(type(data[key]) is type(expected) and data[key] == expected,
              "incorrect certificate metadata: " + key)
    if data["schema"] == LEGACY_SCHEMA:
        _need(data["script_sha256"] == REFERENCE_SCRIPT_SHA256,
              "unrecognized legacy generator hash")

    pi = 16 * _engine.atan_reciprocal(5) - 4 * _engine.atan_reciprocal(239)
    _need(data["pi_interval"] == pi.record(), "incorrect Machin pi enclosure")
    _need(type(data["moments"]) is dict and set(data["moments"]) == {"B0", "B2", "B4"},
          "moments must contain exactly B0, B2, B4")
    m = {key: _read_interval(value, key) for key, value in data["moments"].items()}
    _need(all(value.lo > 0 for value in m.values()), "moment lower endpoints must be positive")
    at_zero = m["B0"] * m["B2"]
    lag_second = m["B0"] * m["B4"] - m["B2"] ** 2
    central = at_zero - lag_second / 8
    _need(lag_second.lo > 0, "second lag moment lower endpoint must be positive")
    for key, expected in (
        ("m0_at_zero_interval", at_zero),
        ("g0_second_lag_moment_interval", lag_second),
        ("half_band_lower_expression_interval", central),
    ):
        _read_interval(data[key], key)
        _need(data[key] == expected.record(), "inconsistent interval formula: " + key)
    floor_pass = central.lo > _engine.cv(F(9, 200)).hi
    if data["schema"] == LEGACY_SCHEMA:
        _need(floor_pass and data["floor_relation"] == FLOOR_RELATION,
              "legacy record does not establish its advertised floor")
    else:
        expected_status = "CERTIFIED" if floor_pass else "INCONCLUSIVE"
        _need(data["floor_status"] == expected_status, "incorrect floor status")
        expected_relation = FLOOR_RELATION if floor_pass else INCONCLUSIVE_RELATION
        _need(data["floor_relation"] == expected_relation, "incorrect floor relation")

    if replay:
        recomputed = generate_certificate(cells)
        for key in _MATHEMATICAL_FIELDS:
            _need(data[key] == recomputed[key], "source-grid replay mismatch: " + key)

    return {
        "schema": "theta-cert-moment-verification-v1",
        "status": ("CERTIFIED" if floor_pass else "INCONCLUSIVE") if replay
                  else "CONSISTENCY_ONLY",
        "cells": cells,
        "source_recomputed": replay,
        "moment_algebra_consistent": True,
        "conditional_floor_pass": floor_pass,
        "central_lower_expression_interval": central.record(),
        "reference_arithmetic_source_hash_matched": True,
        "required_written_premises": PREMISES.copy(),
        "RH_used_for_moment_computation": False,
        "Lean_verified": False,
        "interpretation": (
            "The complete source mesh and tails were recomputed with outward integer "
            "arithmetic; the analytic premises remain written mathematical inputs."
            if replay else
            "Metadata and moment algebra agree. The supplied moment enclosures have "
            "not been recomputed, so this is not source verification."
        ),
    }
