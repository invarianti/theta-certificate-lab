"""Observation-geometry and calibration bounds in the D2 normalization.

The matrix H is a band-limited exponential Gram matrix.  Its observation
sites are not zeta-zero ordinates.  The comparison G >= gamma H additionally
uses the paper's written theorems and the external RH premise.
"""
from fractions import Fraction

from .arithmetic import I, SCALE, cv, pi_interval, rational


def _nonnegative(value, name):
    result = rational(value)
    if result < 0:
        raise ValueError(f"{name} must be nonnegative")
    return result


def _margin_status(interval):
    if interval.lo > 0:
        return "CERTIFIED_POSITIVE_LOWER_BOUND"
    if interval.lo == 0:
        return "CERTIFIED_NONNEGATIVE_LOWER_BOUND"
    return "INCONCLUSIVE"


def geometry_report(sites, relative_error="0", absolute_error="0"):
    """Enclose H, its smallest eigenvalue, and conditional reading margins.

    For one/two sites the exact eigenvalue formula is enclosed.  For more
    sites Gershgorin gives a conservative lower bound, improved to zero by
    the independently known Gram-matrix positivity.  A nonpositive bound
    means this estimator supplies no positive margin, not that G is negative.
    """
    if not isinstance(sites, (list, tuple)) or not sites:
        raise ValueError("sites must be a nonempty list of exact rational inputs")
    if len(sites) > 64:
        raise ValueError("at most 64 sites are supported by this explicit-matrix report")
    locations = [rational(site) for site in sites]
    epsilon = _nonnegative(relative_error, "relative_error")
    eta = _nonnegative(absolute_error, "absolute_error")
    n = len(locations)
    matrix = [[cv(0) for _ in locations] for _ in locations]
    for i in range(n):
        for j in range(i, n):
            entry = cv((locations[j] - locations[i]) / 2).sinc()
            # The exact sinc is in [-1, 1].
            entry = I(max(-SCALE, entry.lo), min(SCALE, entry.hi))
            matrix[i][j] = matrix[j][i] = entry
    distinct = len(set(locations)) == n
    if not distinct:
        eigenvalue = cv(0)
        method = "exact singularity from repeated sites"
    elif n == 1:
        eigenvalue = cv(1)
        method = "one-site exact eigenvalue"
    elif n == 2:
        raw = 1 - matrix[0][1].abs()
        eigenvalue = I(max(0, raw.lo), max(0, raw.hi))
        method = "exact two-site formula 1 - abs(sinc((t1-t0)/2))"
    else:
        row_bounds = []
        for i in range(n):
            radius_upper = sum(matrix[i][j].abs().hi for j in range(n) if j != i)
            row_bounds.append(SCALE - radius_upper)
        lower = max(0, min(row_bounds))
        # Every diagonal entry is one, so the least eigenvalue is <= 1.
        eigenvalue = I(lower, SCALE)
        method = "Gershgorin lower bound with Gram positivity; diagonal Rayleigh upper bound"
    gamma = cv(Fraction(9, 400)) / pi_interval()
    relative_one = gamma - epsilon
    relative_two = gamma - 2 * epsilon
    raw_margin = gamma * eigenvalue - eta
    return {
        "schema": "theta-cert-geometry-v1",
        "status": "CERTIFIED_ARITHMETIC_BOUNDS",
        "sites": [str(x) for x in locations],
        "site_count": n,
        "sites_distinct": distinct,
        "matrix_definition": "H_ij = sinc((t_j-t_i)/2), sinc(0)=1",
        "matrix_intervals": [[entry.record() for entry in row] for row in matrix],
        "lambda_min_interval": eigenvalue.record(),
        "lambda_min_method": method,
        "gamma_interval": gamma.record(),
        "relative_error_radius": str(epsilon),
        "relative_one_radius_coefficient": relative_one.record(),
        "relative_one_radius_status": _margin_status(relative_one),
        "relative_two_radius_coefficient": relative_two.record(),
        "relative_two_radius_status": _margin_status(relative_two),
        "absolute_operator_error_radius": str(eta),
        "ordinary_coefficient_margin_interval": raw_margin.record(),
        "ordinary_coefficient_margin_status": _margin_status(raw_margin),
        "geometry_evidence": "integer interval arithmetic and the exponential Gram identity",
        "conditional_G_comparison": {
            "statement": "G_q(t) >= (9/(400*pi)) H_t for q >= 0",
            "premises": [
                "Riemann Hypothesis, kept as an external dependency",
                "D2 exact source/Fourier normalization and all-tilt reserve theorem",
                "the source-moment certificate and its stated written analytic premises",
            ],
            "one_radius_model": "-epsilon H <= reported_G - exact_G <= epsilon H",
            "two_radius_model": "an alternative G is also within epsilon H of the same report",
            "absolute_model": "operator norm of reported_G - exact_G is at most eta",
            "error_models_combined": False,
            "q_scope": "q >= 0",
        },
        "notes": [
            "Relative-error and absolute-error outputs are separate models, not accumulated errors.",
            "A nonpositive lower bound is inconclusive and does not prove a negative exact source.",
            "Repeated sites give a null direction in ordinary coordinates; relative bounds still apply.",
            "The sites are chosen observation coordinates, not Riemann Xi zero locations.",
            "No Lean proof, numerical eigensolver, or physical calibration is claimed.",
        ],
        "lean_verified": False,
    }
