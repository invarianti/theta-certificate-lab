"""All-angle certificates for independent real-even lag intervals.

The decisions use outward integer intervals.  A sampled positive margin alone
never earns PASS: every point of [0, pi] must be covered by a Lipschitz bound.
The other half of the circle follows by reflection of the half-step symbol.
"""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
import hashlib
import heapq
import json
from typing import Any

from .arithmetic import I, SCALE, cv, pi_interval


INPUT_SCHEMA = "theta-cert-lags-v1"
REPORT_SCHEMA = "theta-cert-lag-certificate-v1"
EVIDENCE = "outward_integer_arithmetic_with_written_symbol_and_Lipschitz_proof"
ANGLE_DOMAIN = "[0, pi]; reflection covers [pi, 2*pi]"
PASS_CONCLUSION = "Every admitted sequence has a positive semidefinite half-step block symbol at every angle."
INCONCLUSIVE_CONCLUSION = "The finite cover did not certify all angles and no checked negative symbol witness was found."


def _fraction(value: Any, label: str) -> Fraction:
    if isinstance(value, bool) or not isinstance(value, (str, int)):
        raise ValueError(f"{label} must be an integer or exact rational string")
    try:
        return Fraction(value)
    except (ValueError, ZeroDivisionError) as exc:
        raise ValueError(f"invalid rational value for {label}") from exc


def _vector(value: Any, label: str, nonnegative: bool = False) -> tuple[Fraction, ...]:
    if not isinstance(value, list):
        raise ValueError(f"{label} must be a list")
    result = tuple(_fraction(x, f"{label}[{k}]") for k, x in enumerate(value))
    if nonnegative and any(x < 0 for x in result):
        raise ValueError(f"{label} cannot contain negative radii")
    return result


@dataclass(frozen=True)
class LagModel:
    a: tuple[Fraction, ...]
    b: tuple[Fraction, ...]
    epsilon: tuple[Fraction, ...]
    delta: tuple[Fraction, ...]
    tail_even: Fraction
    tail_odd: Fraction
    tail_mode: str

    @property
    def lipschitz(self) -> Fraction:
        even = sum((2 * k * (abs(v) + self.epsilon[k])
                    for k, v in enumerate(self.a)), Fraction(0))
        odd = sum(((2 * k + 1) * (abs(v) + self.delta[k])
                   for k, v in enumerate(self.b)), Fraction(0))
        return even + odd

    @property
    def tail_penalty(self) -> Fraction:
        return 2 * (self.tail_even + self.tail_odd)

    def record(self) -> dict[str, Any]:
        tails: dict[str, str] = {"mode": self.tail_mode}
        if self.tail_mode == "l1_bounds":
            tails.update(even=str(self.tail_even), odd=str(self.tail_odd))
        return {
            "schema": INPUT_SCHEMA,
            "a": list(map(str, self.a)),
            "b": list(map(str, self.b)),
            "epsilon": list(map(str, self.epsilon)),
            "delta": list(map(str, self.delta)),
            "tails": tails,
        }


def parse_model(data: dict[str, Any]) -> LagModel:
    """Validate the complete observation model, including its omitted lags."""
    if not isinstance(data, dict) or data.get("schema") != INPUT_SCHEMA:
        raise ValueError(f"input schema must be {INPUT_SCHEMA}")
    extra = set(data) - {"schema", "a", "b", "epsilon", "delta", "tails", "description"}
    if extra:
        raise ValueError("unknown lag input fields: " + ", ".join(sorted(extra)))
    a, b = _vector(data.get("a"), "a"), _vector(data.get("b"), "b")
    eps = _vector(data.get("epsilon"), "epsilon", True)
    delta = _vector(data.get("delta"), "delta", True)
    if not a or len(a) != len(eps) or len(b) != len(delta):
        raise ValueError("a must include lag zero; each coefficient list must match its radius list")
    tails = data.get("tails")
    if not isinstance(tails, dict):
        raise ValueError("tails must explicitly declare mode zero or l1_bounds")
    mode = tails.get("mode")
    if mode == "zero":
        if set(tails) != {"mode"}:
            raise ValueError("zero tails must contain only the mode field")
        even = odd = Fraction(0)
    elif mode == "l1_bounds":
        if set(tails) != {"mode", "even", "odd"}:
            raise ValueError("l1_bounds requires exactly mode, even and odd")
        even = _fraction(tails["even"], "tails.even")
        odd = _fraction(tails["odd"], "tails.odd")
        if even < 0 or odd < 0:
            raise ValueError("tail bounds must be nonnegative")
    else:
        raise ValueError("tails.mode must be zero or l1_bounds")
    return LagModel(a, b, eps, delta, even, odd, mode)


def _abs_interval(value: I) -> I:
    if value.lo >= 0:
        return value
    if value.hi <= 0:
        return -value
    return I(0, max(-value.lo, value.hi))


def _record(value: I) -> list[str]:
    return [str(Fraction(value.lo, SCALE)), str(Fraction(value.hi, SCALE))]


def _cos_pi(multiple: Fraction) -> I:
    # Exact periodic reduction also avoids needless amplification of pi's width.
    multiple %= 2
    if multiple.denominator == 1:
        return cv(1 if multiple.numerator % 2 == 0 else -1)
    if multiple.denominator == 2:
        return cv(0)
    value = (pi_interval() * multiple).cos()
    return I(max(-SCALE, value.lo), min(SCALE, value.hi))


def _margin_at(model: LagModel, theta_pi: Fraction) -> I:
    diagonal = cv(model.a[0] - model.epsilon[0])
    for k in range(1, len(model.a)):
        c = _cos_pi(k * theta_pi)
        diagonal = diagonal + 2 * (model.a[k] * c - model.epsilon[k] * _abs_interval(c))
    off_diagonal = cv(0)
    odd_radius = cv(0)
    for k, coefficient in enumerate(model.b):
        c = _cos_pi(Fraction(2 * k + 1, 2) * theta_pi)
        off_diagonal = off_diagonal + 2 * coefficient * c
        odd_radius = odd_radius + 2 * model.delta[k] * _abs_interval(c)
    return diagonal - _abs_interval(off_diagonal) - odd_radius


def _sign_midpoint(value: I) -> int:
    return -1 if value.lo + value.hi < 0 else 1


def _symbol(a: tuple[Fraction, ...], b: tuple[Fraction, ...], theta_pi: Fraction) -> tuple[I, I]:
    diagonal = cv(a[0])
    for k in range(1, len(a)):
        diagonal = diagonal + 2 * a[k] * _cos_pi(k * theta_pi)
    off_diagonal = cv(0)
    for k, coefficient in enumerate(b):
        off_diagonal = off_diagonal + 2 * coefficient * _cos_pi(Fraction(2 * k + 1, 2) * theta_pi)
    return diagonal, off_diagonal


def _negative_witness(model: LagModel, theta_pi: Fraction) -> dict[str, Any] | None:
    # One fixed, admitted coefficient sequence.  It is not asserted to minimize
    # the margin at every angle simultaneously.
    a = (model.a[0] - model.epsilon[0],) + tuple(
        model.a[k] - model.epsilon[k] * _sign_midpoint(_cos_pi(k * theta_pi))
        for k in range(1, len(model.a))
    )
    _, center_cross = _symbol(model.a, model.b, theta_pi)
    branch = _sign_midpoint(center_cross)
    b = tuple(coefficient + branch * model.delta[k] * _sign_midpoint(
        _cos_pi(Fraction(2 * k + 1, 2) * theta_pi))
        for k, coefficient in enumerate(model.b))
    diagonal, cross = _symbol(a, b, theta_pi)
    if cross.lo > 0:
        vector = [1, -1]
        quotient = diagonal - cross
    elif cross.hi < 0:
        vector = [1, 1]
        quotient = diagonal + cross
    else:
        vector = [1, 0]
        quotient = diagonal
    if quotient.hi >= 0:
        return None
    return {
        "angle_pi_multiple": str(theta_pi),
        "a": list(map(str, a)),
        "b": list(map(str, b)),
        "unmodeled_coefficients": "all_zero",
        "gauged_symbol_diagonal_interval": _record(diagonal),
        "gauged_symbol_off_diagonal_interval": _record(cross),
        "vector": vector,
        "rayleigh_quotient_interval": _record(quotient),
        "scope": "One admitted coefficient sequence and one angle; a symbol witness, not an explicit finite train.",
    }


def _cell(model: LagModel, left: Fraction, right: Fraction) -> dict[str, Any]:
    center = (left + right) / 2
    value = _margin_at(model, center)
    penalty = model.lipschitz * Fraction(pi_interval().hi, SCALE) * (right - left) / 2
    lower = Fraction(value.lo, SCALE) - penalty - model.tail_penalty
    return {
        "left_pi_multiple": str(left),
        "right_pi_multiple": str(right),
        "center_margin_interval": _record(value),
        "uniform_lower_bound": str(lower),
    }


def _input_digest(model: LagModel) -> str:
    return hashlib.sha256(json.dumps(model.record(), sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def certify_lags(data: dict[str, Any], max_cells: int = 4096) -> dict[str, Any]:
    """Certify all admitted half-step sequences, exhibit one, or return inconclusive.

    ``max_cells`` bounds the number of leaves in an adaptive cover, not the
    number of point samples.  Reaching it never upgrades sampling to a proof.
    All-angle PASS uses the declared tail budgets.  Negative witnesses choose
    zero omitted coefficients, which is allowed by both tail model variants.
    """
    if type(max_cells) is not int or max_cells < 1:
        raise ValueError("max_cells must be a positive integer")
    model = parse_model(data)
    base: dict[str, Any] = {
        "schema": REPORT_SCHEMA,
        "evidence": EVIDENCE,
        "new_Lean_verification": False,
        "RH_required": False,
        "input": model.record(),
        "input_sha256": _input_digest(model),
        "angle_domain": ANGLE_DOMAIN,
        "finite_part_lipschitz_constant": str(model.lipschitz),
        "uniform_tail_penalty": str(model.tail_penalty),
        "max_cells": max_cells,
    }
    for endpoint in (Fraction(0), Fraction(1)):
        witness = _negative_witness(model, endpoint)
        if witness:
            return {**base, "status": "NEGATIVE_WITNESS", "witness": witness, "cells": []}

    first = _cell(model, Fraction(0), Fraction(1))
    pending: list[tuple[Fraction, Fraction, Fraction, dict[str, Any]]] = []
    accepted: list[dict[str, Any]] = []

    def retain(cell: dict[str, Any]) -> None:
        lower = Fraction(cell["uniform_lower_bound"])
        if lower >= 0:
            accepted.append(cell)
        else:
            heapq.heappush(pending, (lower, Fraction(cell["left_pi_multiple"]),
                                    Fraction(cell["right_pi_multiple"]), cell))

    retain(first)
    leaf_count = 1
    while pending:
        _, left, right, cell = heapq.heappop(pending)
        center = (left + right) / 2
        witness = _negative_witness(model, center)
        if witness:
            return {**base, "status": "NEGATIVE_WITNESS", "witness": witness, "cells": []}
        if leaf_count >= max_cells:
            heapq.heappush(pending, (Fraction(cell["uniform_lower_bound"]), left, right, cell))
            break
        retain(_cell(model, left, center))
        retain(_cell(model, center, right))
        leaf_count += 1

    cells = sorted(accepted + [entry[3] for entry in pending], key=lambda item: Fraction(item["left_pi_multiple"]))
    result = {**base, "status": "PASS" if not pending else "INCONCLUSIVE",
              "cells": cells, "leaf_count": len(cells),
              "global_lower_bound": str(min(Fraction(cell["uniform_lower_bound"]) for cell in cells)),
              "unresolved_cells": len(pending)}
    result["conclusion"] = PASS_CONCLUSION if not pending else INCONCLUSIVE_CONCLUSION
    return result


def verify_lag_certificate(report: dict[str, Any]) -> dict[str, Any]:
    """Replay every bound and cover, or the admitted negative witness.

    This checker checks arithmetic and coverage against the input embedded in
    the report.  It does not authenticate experimental inputs or run Lean.
    """
    if not isinstance(report, dict) or report.get("schema") != REPORT_SCHEMA:
        raise ValueError("unrecognized lag certificate schema")
    model = parse_model(report.get("input"))
    if report.get("input") != model.record():
        raise ValueError("certificate input is not in canonical exact-rational form")
    if report.get("input_sha256") != _input_digest(model):
        raise ValueError("lag certificate input digest mismatch")
    if report.get("finite_part_lipschitz_constant") != str(model.lipschitz):
        raise ValueError("incorrect Lipschitz constant")
    if report.get("uniform_tail_penalty") != str(model.tail_penalty):
        raise ValueError("incorrect tail penalty")
    if report.get("new_Lean_verification") is not False or report.get("RH_required") is not False:
        raise ValueError("incorrect verification-scope flags")
    if report.get("evidence") != EVIDENCE or report.get("angle_domain") != ANGLE_DOMAIN:
        raise ValueError("incorrect evidence scope or angle domain")
    budget = report.get("max_cells")
    if type(budget) is not int or budget < 1:
        raise ValueError("invalid cover budget")
    base_fields = {"schema", "evidence", "new_Lean_verification", "RH_required", "input",
                   "input_sha256", "angle_domain", "finite_part_lipschitz_constant",
                   "uniform_tail_penalty", "max_cells", "status", "cells"}
    status = report.get("status")
    if status == "NEGATIVE_WITNESS":
        if set(report) != base_fields | {"witness"} or report.get("cells") != []:
            raise ValueError("unexpected negative-witness report fields")
        supplied = report.get("witness")
        if not isinstance(supplied, dict):
            raise ValueError("missing negative witness")
        vector = supplied.get("vector")
        if not isinstance(vector, list) or len(vector) != 2 or any(type(x) is not int for x in vector):
            raise ValueError("witness vector must contain exactly two integer entries")
        theta = _fraction(supplied.get("angle_pi_multiple"), "witness angle")
        if not 0 <= theta <= 1:
            raise ValueError("witness angle is outside the declared domain")
        expected = _negative_witness(model, theta)
        if expected is None or supplied != expected:
            raise ValueError("negative witness does not replay")
        return {"status": "VERIFIED_REPORT", "conclusion": status, "checked_witnesses": 1,
                "new_Lean_verification": False}
    if status not in {"PASS", "INCONCLUSIVE"}:
        raise ValueError("unknown lag conclusion")
    if set(report) != base_fields | {"leaf_count", "global_lower_bound", "unresolved_cells", "conclusion"}:
        raise ValueError("unexpected all-angle report fields")
    if report.get("conclusion") != (PASS_CONCLUSION if status == "PASS" else INCONCLUSIVE_CONCLUSION):
        raise ValueError("incorrect conclusion text")
    cells = report.get("cells")
    if not isinstance(cells, list) or not cells:
        raise ValueError("a complete nonempty cover is required")
    if type(report.get("leaf_count")) is not int or type(report.get("unresolved_cells")) is not int:
        raise ValueError("cover counts must be integers, not booleans or floating-point values")
    if len(cells) > budget:
        raise ValueError("cover exceeds its recorded cell budget")
    previous = Fraction(0)
    unresolved = 0
    minimum: Fraction | None = None
    for cell in cells:
        if not isinstance(cell, dict):
            raise ValueError("invalid cover cell")
        left = _fraction(cell.get("left_pi_multiple"), "cell left")
        right = _fraction(cell.get("right_pi_multiple"), "cell right")
        if left != previous or not left < right <= 1:
            raise ValueError("cover has a gap, overlap or invalid endpoint")
        expected = _cell(model, left, right)
        if cell != expected:
            raise ValueError("cell bound does not replay")
        lower = Fraction(expected["uniform_lower_bound"])
        unresolved += lower < 0
        minimum = lower if minimum is None else min(minimum, lower)
        previous = right
    if previous != 1:
        raise ValueError("cover does not reach pi")
    if report.get("leaf_count") != len(cells) or report.get("unresolved_cells") != unresolved:
        raise ValueError("cover counts disagree")
    if report.get("global_lower_bound") != str(minimum):
        raise ValueError("global bound disagrees with cover")
    if status == "PASS" and unresolved:
        raise ValueError("PASS contains unresolved angles")
    if status == "INCONCLUSIVE" and not unresolved:
        raise ValueError("INCONCLUSIVE contains a complete positive cover")
    return {"status": "VERIFIED_REPORT", "conclusion": status, "checked_cells": len(cells),
            "new_Lean_verification": False}
