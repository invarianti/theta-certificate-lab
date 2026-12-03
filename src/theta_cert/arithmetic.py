"""Outward fixed-point intervals with integer endpoints.

Values are enclosed in [lo/10**80, hi/10**80].  All rounding uses integer
division.  Transcendentals use explicit series remainders, never float signs.
This is executable arithmetic with a documented argument, not a Lean proof.
"""
from dataclasses import dataclass
from fractions import Fraction
from functools import lru_cache
from math import factorial, isqrt

DIGITS = 80
SCALE = 10**DIGITS


def rational(value):
    """Accept exact integers, rational/decimal strings, and Fractions."""
    if isinstance(value, bool) or isinstance(value, float):
        raise ValueError("use an integer or a rational/decimal string, not a float or bool")
    if not isinstance(value, (str, int, Fraction)):
        raise ValueError("expected an exact rational input")
    try:
        return Fraction(value)
    except (ValueError, ZeroDivisionError) as exc:
        raise ValueError("expected a finite rational input") from exc


def ceildiv(a, b):
    if b <= 0:
        raise ValueError("ceildiv requires a positive denominator")
    return -((-a) // b)


@dataclass(frozen=True)
class I:
    lo: int
    hi: int

    def __post_init__(self):
        if type(self.lo) is not int or type(self.hi) is not int or self.lo > self.hi:
            raise ValueError("interval endpoints must be ordered integers")

    @staticmethod
    def exact(value):
        x = rational(value)
        return I(x.numerator * SCALE // x.denominator,
                 ceildiv(x.numerator * SCALE, x.denominator))

    @property
    def lower(self):
        return Fraction(self.lo, SCALE)

    @property
    def upper(self):
        return Fraction(self.hi, SCALE)

    def __add__(self, other):
        y = cv(other)
        return I(self.lo + y.lo, self.hi + y.hi)

    __radd__ = __add__

    def __neg__(self):
        return I(-self.hi, -self.lo)

    def __sub__(self, other):
        return self + (-cv(other))

    def __rsub__(self, other):
        return cv(other) + (-self)

    def __mul__(self, other):
        y = cv(other)
        products = [a * b for a in (self.lo, self.hi) for b in (y.lo, y.hi)]
        return I(min(products) // SCALE, ceildiv(max(products), SCALE))

    __rmul__ = __mul__

    def __truediv__(self, other):
        y = cv(other)
        if y.hi < 0:
            return (-self) / (-y)
        if y.lo <= 0:
            raise ValueError("division interval contains zero")
        pairs = [(a, b) for a in (self.lo, self.hi) for b in (y.lo, y.hi)]
        return I(min(a * SCALE // b for a, b in pairs),
                 max(ceildiv(a * SCALE, b) for a, b in pairs))

    def __rtruediv__(self, other):
        return cv(other) / self

    def __pow__(self, power):
        if type(power) is not int or power < 0:
            raise ValueError("power must be a nonnegative integer")
        result, base = cv(1), self
        while power:
            if power & 1:
                result = result * base
            power //= 2
            if power:
                base = base * base
        return result

    def abs(self):
        if self.lo >= 0:
            return self
        if self.hi <= 0:
            return -self
        return I(0, max(-self.lo, self.hi))

    __abs__ = abs

    def sqrt(self):
        if self.lo < 0:
            raise ValueError("negative square-root interval")
        low = isqrt(self.lo * SCALE)
        high = isqrt(self.hi * SCALE)
        if high * high != self.hi * SCALE:
            high += 1
        return I(low, high)

    def exp(self):
        # e > 8/3, so e^-200 < (3/8)^200 < 10^-80.  Preserve a
        # positive upper bound instead of rounding a tiny exponential to zero.
        if self.hi <= -200 * SCALE:
            return I(0, 1)
        if max(abs(self.lo), abs(self.hi)) > 100000 * SCALE:
            raise ValueError("exponential argument exceeds the documented arithmetic budget")
        if self.hi < 0:
            return cv(1) / (-self).exp()
        if self.lo < 0:
            return I(I(self.lo, self.lo).exp().lo, I(self.hi, self.hi).exp().hi)
        x, squarings = self, 0
        while x.hi > SCALE:
            x, squarings = x / 2, squarings + 1
        term = total = cv(1)
        for n in range(1, 141):
            term = term * x / n
            total = total + term
        # After term 140 the successive ratios are <= x/142 < 1.
        remainder = (term * x / 141) / (1 - x / 142)
        total = I(total.lo, total.hi + remainder.hi)
        for _ in range(squarings):
            total = total * total
        return total

    def _trig(self, sine):
        if self.lo == self.hi == 0:
            return cv(0 if sine else 1)
        midpoint = Fraction(self.lo + self.hi, 2 * SCALE)
        radius = Fraction(self.hi - self.lo, 2 * SCALE)
        if radius >= 2:
            return I(-SCALE, SCALE)
        pi = pi_interval()
        pi_mid = Fraction(pi.lo + pi.hi, 2 * SCALE)
        turns = (midpoint + pi_mid) // (2 * pi_mid)
        x = cv(midpoint) - 2 * turns * pi
        if max(abs(x.lo), abs(x.hi)) > 4 * SCALE:
            # Very large inputs may lose a useful reduction at fixed precision.
            return I(-SCALE, SCALE)
        square = x * x
        term = x if sine else cv(1)
        total = term
        for n in range(1, 60):
            denominator = (2*n) * (2*n+1) if sine else (2*n-1) * (2*n)
            term = -term * square / denominator
            total = total + term
        order = 121 if sine else 120
        magnitude = Fraction(max(abs(x.lo), abs(x.hi)), SCALE)
        remainder = magnitude**order / factorial(order)
        pad = cv(remainder + radius).hi
        return I(max(-SCALE, total.lo - pad), min(SCALE, total.hi + pad))

    def sin(self):
        return self._trig(True)

    def cos(self):
        return self._trig(False)

    def sinc(self):
        """Enclose sin(x)/x, with the continuous value 1 at zero."""
        if max(abs(self.lo), abs(self.hi)) <= 2 * SCALE:
            square, term, total = self * self, cv(1), cv(1)
            for n in range(1, 60):
                term = -term * square / ((2*n) * (2*n+1))
                total = total + term
            # sinc(x) = integral_0^1 cos(tx) dt; integrate the cos remainder.
            magnitude = Fraction(max(abs(self.lo), abs(self.hi)), SCALE)
            pad = cv(magnitude**120 / factorial(121)).hi
            return I(max(-SCALE, total.lo - pad), min(SCALE, total.hi + pad))
        if self.lo <= 0 <= self.hi:
            return I(-SCALE, SCALE)
        return self.sin() / self

    def record(self):
        return [f"{self.lo}e-{DIGITS}", f"{self.hi}e-{DIGITS}"]


def cv(value):
    return value if isinstance(value, I) else I.exact(value)


def atan_reciprocal(n, terms=140):
    if type(n) is not int or n <= 1 or type(terms) is not int or terms < 1:
        raise ValueError("invalid arctangent series")
    value = sum((Fraction((-1)**k, (2*k+1)*n**(2*k+1)) for k in range(terms)), Fraction(0))
    remainder = Fraction((-1)**terms, (2*terms+1)*n**(2*terms+1))
    low, high = sorted((value, value + remainder))
    return I(cv(low).lo, cv(high).hi)


@lru_cache(maxsize=1)
def pi_interval():
    """Machin's identity with alternating-series remainder enclosures."""
    return 16 * atan_reciprocal(5) - 4 * atan_reciprocal(239)
