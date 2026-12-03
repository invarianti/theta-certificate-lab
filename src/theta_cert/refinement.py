"""Explicit alias and finite alternating-vector bounds, without giant matrices."""
from fractions import Fraction

from .arithmetic import I, cv, pi_interval, rational


def _positive(value, name):
    result = rational(value)
    if result <= 0:
        raise ValueError(f"{name} must be positive")
    return result


def _exponential_ratio(pitch, decay=Fraction(1)):
    pi = pi_interval()
    # Divide exact endpoints by exact h: h need not be representable at the
    # fixed-point scale.  In particular, a tiny positive h never becomes 0.
    argument = I(cv(pi.lower * decay / pitch).lo,
                 cv(pi.upper * decay / pitch).hi)
    return (-argument).exp()


def _nyquist_bounds(pitch, ratio):
    if ratio.upper >= 1:
        return None
    factor = Fraction(2**21) / pitch
    lower = factor * ratio.lower / (1 - ratio.lower**2)
    upper = factor * ratio.upper / (1 - ratio.upper**2)
    return lower, upper


def alias_error(pitch, C=2**20, a=1):
    """Enclose 2 C exp(-a*pi/h)/(1-exp(-2*a*pi/h)).

    This is a continuum-defect comparison bound under a supplied Fourier
    envelope and Poisson-summation hypotheses; it does not assert RH.
    """
    h = _positive(pitch, "pitch")
    constant = _positive(C, "C")
    decay = _positive(a, "a")
    ratio = _exponential_ratio(h, decay)
    report = {
        "schema": "theta-cert-alias-v1",
        "pitch": str(h),
        "envelope_C": str(constant),
        "envelope_a": str(decay),
        "ratio_interval": ratio.record(),
        "statement": "abs(E(h)-D) <= 2*C*exp(-a*pi/h)/(1-exp(-2*a*pi/h))",
        "premises": [
            "uniform envelope abs(m_q(x)) <= C*exp(-a*abs(x))",
            "the stated Poisson identity and convergence hypotheses",
            "D and E(h) defined as in the D2 continuum-defect theorem",
        ],
        "RH_required": False,
        "lean_verified": False,
    }
    if ratio.upper >= 1:
        report.update(status="INCONCLUSIVE", reason="fixed precision cannot separate the denominator from zero")
        return report
    lower = 2 * constant * ratio.lower / (1 - ratio.lower**2)
    upper = 2 * constant * ratio.upper / (1 - ratio.upper**2)
    report.update(status="CERTIFIED_ARITHMETIC_BOUND",
                  upper_bound=str(upper), lower_bound=str(lower),
                  bound_interval=cv(lower).record() if lower == upper else [cv(lower).record()[0], cv(upper).record()[1]])
    return report


def refinement_report(pitch="9/200", error="1e-20", dimension=None):
    """Certify an explicit negative perturbed-reading witness when possible.

    N is only a symbolic dimension.  No NxN matrix or N-entry vector is
    allocated.  The bound concerns G-delta I in the declared reading class,
    not a negative exact theta-source form.
    """
    h = _positive(pitch, "pitch")
    delta = _positive(error, "error")
    if dimension is not None:
        if isinstance(dimension, str):
            if not dimension.isdecimal():
                raise ValueError("dimension must be a positive integer")
            dimension = int(dimension)
        if type(dimension) is not int or dimension <= 0:
            raise ValueError("dimension must be a positive integer")
    ratio = _exponential_ratio(h)
    bounds = _nyquist_bounds(h, ratio)
    root_pi = pi_interval().sqrt()
    A_lower = Fraction(33, 280) * (1 / (4*h*h) + root_pi.lower / (2*h))
    A_upper = Fraction(33, 280) * (1 / (4*h*h) + root_pi.upper / (2*h))
    report = {
        "schema": "theta-cert-refinement-v1",
        "pitch": str(h),
        "error": str(delta),
        "exponential_ratio_interval": ratio.record(),
        "A_lower_bound": str(A_lower),
        "A_upper_bound": str(A_upper),
        "tilt_interval": ["0", "1/4"],
        "vector": "v_j=(-1)^j/sqrt(N), 0 <= j < N",
        "reading_model": "independent downward error delta at zero lag only: G -> G-delta I",
        "finite_matrix_assembled": False,
        "dimension_minimality_claimed": False,
        "physical_instrument_claimed": False,
        "premises": [
            "D2 uniform Fourier envelope abs(m_q(x)) < 2^20*exp(-abs(x)), q in [0,1/4]",
            "D2 Gaussian lag bound abs(g_q(t)) <= (33/280)*exp(-4*t^2)",
            "Poisson summation and the finite alternating-vector identity",
            "external RH for positivity of the exact source (not needed merely to bound the perturbed form from above)",
        ],
        "lean_verified": False,
    }
    if bounds is None:
        report.update(status="INCONCLUSIVE", reason="fixed precision cannot separate the alias denominator from zero")
        return report
    U_lower, U_upper = bounds
    report.update(U_lower_bound=str(U_lower), U_upper_bound=str(U_upper))
    if delta <= U_upper:
        report.update(status="INCONCLUSIVE", dimension=str(dimension) if dimension else None,
                      reason="error is not greater than the certified Nyquist upper bound; this proves no absence of a witness")
        return report
    threshold = A_upper / (delta - U_upper)
    recommended_dimension = threshold.numerator // threshold.denominator + 1
    used_dimension = recommended_dimension if dimension is None else dimension
    rayleigh_upper = U_upper + A_upper / used_dimension - delta
    report.update(
        dimension=str(used_dimension),
        recommended_sufficient_dimension=str(recommended_dimension),
        strict_dimension_threshold=str(threshold),
        rayleigh_upper_bound=str(rayleigh_upper),
        status="CERTIFIED_NEGATIVE_READING_WITNESS" if rayleigh_upper < 0 else "INCONCLUSIVE",
        conclusion="v*(G_q-delta I)v < 0" if rayleigh_upper < 0 else "the supplied dimension does not certify a negative reading",
    )
    return report
