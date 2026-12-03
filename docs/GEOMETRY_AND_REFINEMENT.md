# Observation geometry and refinement bounds

These calculators implement explicit bounds from Khalig Isgandarov's
*Positive Hermite–Biehler Gap Densities and Spectral-Tilt Representations for
the Riemann Xi-Function*, R9/D2, in its normalization `F=2 Xi`. They provide
integer interval calculations under named written mathematical premises.
They are not new Lean kernel proofs.

## Geometry: what is being compared?

For user-chosen real observation sites `t_i`, define

$$
 H_{ij}=\int_{-1/2}^{1/2} e^{i(t_j-t_i)x}\,dx
       =\operatorname{sinc}((t_j-t_i)/2),\qquad H_{ii}=1.
$$

Here `sinc(u)=sin(u)/u` with its continuous value at zero. These sites are
observation coordinates, **not zeta-zero ordinates**. The Gram identity proves
`H` is positive semidefinite; distinct sites give positive definiteness through
linear independence of the corresponding exponentials on an interval.

The D2 all-tilt reserve, using RH as an external dependency, states

$$
 G_q\succeq\gamma H,\qquad \gamma=\frac9{400\pi},\qquad q\ge0.
$$

The source-only `9/200` central floor does not by itself prove this full
quadratic-form comparison: dropping the spectral exterior needs a global
sign premise. The tool keeps that premise visible even for `q=0`.

For two sites, the least eigenvalue of `H` is exactly

$$
 1-|\operatorname{sinc}((t_1-t_0)/2)|.
$$

For three or more sites, this version returns the conservative Gershgorin
bound, improved to zero by the Gram identity. It can be inconclusive for a
positive definite matrix with closely spaced sites. Repeated sites instead
give an exact null direction. The tool reports which method it used.

## Two distinct calibration models

If a reported matrix `R` obeys `-epsilon H <= R-G <= epsilon H`, then

$$
 R\succeq(\gamma-\epsilon)H.
$$

If another candidate is also within the same radius of that report, the
guarantee is instead `(gamma-2 epsilon) H`. One radius and two radii must not
be interchanged.

For a separate absolute operator-norm error model `||R-G|| <= eta`,

$$
 \lambda_{\min}(R)\ge\gamma\lambda_{\min}(H)-\eta.
$$

The report does not add the relative and absolute error models together.
A negative computed lower bound is an **inconclusive guarantee**, not evidence
of a negative exact source or an actually negative measured matrix. A lower
bound of zero certifies nonnegativity, but supplies no strict tolerance.

## Refinement: an explicit perturbed-reading witness

For `h>0` and `0<=q<=1/4`, D2 supplies

$$
 U(h)=\frac{2^{21}e^{-\pi/h}}{h(1-e^{-2\pi/h})},\qquad
 A(h)=\frac{33}{280}\left(\frac1{4h^2}+\frac{\sqrt\pi}{2h}\right).
$$

Under its Fourier and Gaussian lag envelopes and Poisson/alternating-vector
identities,

$$
 v^*(G_q-\delta I)v<U(h)+A(h)/N-\delta,
 \quad v_j=(-1)^j/\sqrt N.
$$

The exact-source positivity side of the theorem invokes RH. The displayed
upper bound on the perturbed form uses the envelopes and identities, and
does not require positivity as an additional step.

The calculator encloses `U` and `A` with exact rational endpoints. When
`delta>U_upper`, it chooses

$$
 N=\left\lfloor\frac{A_{\rm upper}}{\delta-U_{\rm upper}}\right\rfloor+1.
$$

It then checks the **strict** rational inequality
`U_upper+A_upper/N-delta<0`. A supplied dimension is checked the same way.
This is a sufficient dimension under these constants, with no claim to the
smallest possible witness. Nothing allocates an `N` by `N` matrix.

The altered lag sequence belongs to the declared class allowing an
independent downward zero-lag error. It is not identified with the exact
theta source or with a physical instrument.

The paper's registered example `h=9/200`, `delta=10^-20`, `N=10^22` satisfies
`U<4*10^-21`, `A<17`, and therefore a Rayleigh upper bound below
`-4.3*10^-21`. The calculator also supplies tighter interval endpoints and
an automatically chosen sufficient dimension.

## Alias-to-continuum bound

For a supplied envelope `|m_q(x)|<=C exp(-a|x|)` and the requisite Poisson
identity, the alias command encloses

$$
 |E(h)-D|\le \frac{2Ce^{-a\pi/h}}{1-e^{-2a\pi/h}}.
$$

It does not estimate `E(h)` or `D`; it certifies the displayed error budget
under those premises. RH is not needed for this comparison. With the D2
values `C=2^20`, `a=1`, this budget equals `h U(h)`.

## Arithmetic and practical boundaries

Inputs are integers or exact rational/decimal strings. Binary floating-point
inputs are rejected. The common arithmetic uses fixed 80-decimal-place
outward integer intervals, a Machin-series enclosure for pi, explicit
Taylor remainders, and integer square roots. The `sinc` series avoids an
unstable division near coincident sites. Very small exponentials may be
enclosed by `[0,10^-80]`; this is a safe upper bound, not replacement by zero.

If fixed precision cannot separate a denominator from zero or cannot establish
a strict margin, the report says `INCONCLUSIVE`. That is not a disproval of
the underlying mathematical statement. The explicit geometry matrix supports
up to 64 sites to keep the report and computation bounded; the paper's
relative theorem itself has no such rank restriction.
