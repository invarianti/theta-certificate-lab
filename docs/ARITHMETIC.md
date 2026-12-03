# Arithmetic argument

The shared interval type represents `[lo/S, hi/S]`, with integer endpoints and
`S = 10**80`. Inputs are exact rational strings or integers. The source moment
engine preserves the original fixed-point module to reproduce its exact
historical endpoints; geometry and calibration use the shared extended module.

## Elementary operations

Addition and subtraction use exact integer endpoints. Multiplication takes all
four endpoint products and rounds the minimum down and maximum up after
division by `S`. Division does the corresponding four endpoint quotients when
the denominator excludes zero; a negative denominator is first negated.
An interval containing zero cannot be used as a divisor.

The square root uses integer square roots of `lo*S` and `hi*S`, raising the
upper endpoint by one unless its square is exact. These operations provide
inclusion bounds even when input intervals have dependencies. Such dependencies
can widen a result, never justify narrowing it without an extra argument.

## Pi and exponential

Machin's identity `pi = 16 atan(1/5) - 4 atan(1/239)` is evaluated with 140 terms
of each alternating arctangent series. The next signed term bounds the
remainder. Each rational endpoint is rounded outward.

For `exp(x)` with nonnegative `x`, divide repeatedly by two until the interval
is contained in `[0,1]`. Sum through term 140. The positive remaining tail is
bounded by the first omitted term times `1/(1-x/142)`. Repeated squaring returns
to the original argument. Negative arguments use a reciprocal, and intervals
crossing zero use monotonic endpoint evaluation.

For a wholly negative interval with upper endpoint at most `-200`, the shared
module can return `[0,10**-80]`: `e > 8/3` follows from the first five terms of
its series, and `(3/8)**200 < 10**-80` is a rational inequality. A tiny positive
exponential is never silently replaced by exact zero. Very large positive
arguments exceed the documented arithmetic budget and are rejected; raising a
limit cannot turn an unresolved sign into a certificate.

## Sine, cosine and sinc

Reduce the midpoint by an integer multiple of the enclosed `2*pi`. The reduced
interval contains the true reduced point; pi uncertainty is retained. For
arguments too large to reduce usefully at fixed precision, return `[-1,1]`.

Evaluate 60 terms of the sine or cosine polynomial using interval arithmetic.
Taylor's theorem bounds the remainder by `M**121/121!` for the sine polynomial
and `M**120/120!` for the cosine polynomial, where `M` bounds the absolute
reduced argument. Add the original input radius using the global derivative
bound one. Intersect the result with `[-1,1]`.

Near zero, evaluate `sinc(x)` directly using its even series; its continuous
value at zero is one. The remainder `M**120/121!` follows by integrating the
cosine remainder in `sinc(x) = integral_0^1 cos(tx) dt`. Elsewhere use the sine
interval divided by the argument interval. In the lag checker, exact rational
multiples of pi with integer or half-integer values are handled algebraically
so that structural zeros are exact.

## What is trusted

The written series identities, Taylor estimates, Python integer semantics,
and reviewed code are the trust boundary for these arithmetic conclusions.
Numerical comparisons against mpmath are additional defect detectors. They
do not prove inclusion. There is no new Lean kernel certificate in this release.

Every report states its analytic interface. Correct interval arithmetic alone
cannot prove an incorrect source formula, unproved tail estimate, or false
experimental error allowance.
