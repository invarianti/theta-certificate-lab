# Lag interval certificates

This module answers a specific calibration question: **does every real-even lag sequence allowed by these intervals have a positive semidefinite half-step Toeplitz form?** It accepts arbitrary rational interval models. It does not infer that a supplied model is a physical measurement or the theta source.

## Model and input

The entries `a[k]` are centers at coarse lags `k*d`, including lag zero. The entries `b[k]` are centers at half-offset lags `(k+1/2)*d`. Arrays `epsilon` and `delta` are independent nonnegative interval radii of the same respective lengths. Every listed interval is closed. JSON numbers must be integers; use strings such as `"1/10"` or `"0.1"` for nonintegral rationals. Binary floating-point inputs are rejected.

Omitted lags require an explicit declaration:

```json
"tails": {"mode": "zero"}
```

means all omitted coefficients equal zero. Alternatively,

```json
"tails": {"mode": "l1_bounds", "even": "1/100", "odd": "1/200"}
```

defines a family in which the sum of the absolute values of omitted positive coarse-lag coefficients is at most `1/100`, and the sum of omitted positive half-offset coefficients is at most `1/200`. These are bounds on actual omitted coefficients, including any uncertainty. They are **not** radii about unknown nonzero centers. Zero omitted coefficients belong to this family. Missing tail information is an error.

## Exact pointwise worst case

After the standard unitary phase gauge, the block symbol is a real symmetric two-by-two matrix with equal diagonal entries

$$
D(\theta)=a_0+2\sum_{k\ge1}a_k\cos(k\theta)
$$

and off-diagonal entry

$$
C(\theta)=2\sum_{k\ge0}b_k\cos((k+1/2)\theta).
$$

Its smaller eigenvalue is `D - |C|`. At a **fixed angle**, independent interval endpoints attain the worst value

$$
L(\theta)=\widehat D(\theta)-|\widehat C(\theta)|
-\epsilon_0-2\sum_{k\ge1}\epsilon_k|\cos(k\theta)|
-2\sum_{k\ge0}\delta_k|\cos((k+1/2)\theta)|.
$$

For the diagonal, choose each endpoint against its cosine. For the off-diagonal, choose endpoints to increase its magnitude in a selected sign direction. This is an attained minimum at each angle. It does not assert that one sequence attains every angle's minimum simultaneously.

For absolutely summable sequences, positivity of this block symbol at every angle is equivalent to positivity of all corresponding finite Toeplitz quadratic forms. The phase gauge does not change the eigenvalues. This is a written Fourier/Toeplitz argument, not a Lean proof bundled with the tool.

## How a positive certificate covers the continuum

The finite part of `L` is Lipschitz with constant

$$
J=2\sum_{k\ge1} k(|a_k|+\epsilon_k)
+2\sum_{k\ge0}(k+1/2)(|b_k|+\delta_k).
$$

This follows from `|cos(u)-cos(v)| <= |u-v|` and the fact that absolute value is 1-Lipschitz. The omitted-lag penalty is the constant

$$
T=2(T_{\rm even}+T_{\rm odd}).
$$

Consider a cell with endpoints `pi*l` and `pi*r`. If outward integer arithmetic encloses the midpoint value in `[A,B]`, then the **whole cell** has margin at least

$$
A-J\,\pi_{\rm upper}(r-l)/2-T.
$$

Every PASS certificate contains a gap-free, nonoverlapping cover of `[0,pi]` with a nonnegative bound for each cell. Reflection covers the remaining half-circle: the diagonal is unchanged under `theta -> 2*pi-theta`, while the half-offset sum changes sign and its absolute value is unchanged.

The checker replays every midpoint enclosure and bound and verifies exact rational coverage. A finite collection of positive sample values, on its own, can never earn PASS. An exhausted subdivision budget produces INCONCLUSIVE. This conservative algorithm can remain inconclusive for a nonnegative symbol that touches zero.

## Negative witnesses

When possible, the tool supplies an actual admitted choice of rational interval endpoints and an exact angle `pi*r`. All omitted coefficients are set to zero. It records interval enclosures of the gauged two-by-two symbol and a rational vector `[1,-1]`, `[1,1]`, or `[1,0]` whose **Rayleigh quotient has a strictly negative upper bound**.

This proves that the interval family admits a negative symbol. The report is an explicit symbol witness, not a claim that the true theta source is negative and not an explicit finite-train vector. Continuity and the Toeplitz theorem imply failure of positivity for some finite form, but this module does not construct the finite train.

## Result meanings

| Result | Meaning |
|---|---|
| `PASS` | All sequences admitted by the declared model have a positive semidefinite symbol at every angle. |
| `NEGATIVE_WITNESS` | One admitted sequence has a rigorously negative Rayleigh quotient at one angle. |
| `INCONCLUSIVE` | The current cover budget proves neither conclusion. |

`verify_lag_certificate(report)` returns `VERIFIED_REPORT` with the checked conclusion or raises `ValueError`. It verifies the mathematical enclosure relative to the embedded input; it does not authenticate experimental data. None of these computations requires RH, and none is represented as new Lean verification.

## Attribution

The interval-margin formula and its calibration interpretation follow the independent-lag uncertainty theorem in Khalig Isgandarov, *Positive Hermite–Biehler Gap Densities and Spectral-Tilt Representations for the Riemann Xi-Function*, R9/D2 (2026). The adaptive continuum cover and machine-readable certificate interface are implementations for Theta Certificate Lab.
