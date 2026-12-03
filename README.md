# Theta Certificate Lab

**Reproduce a theta-source bound. Check whether calibration preserves positivity.
Keep the assumptions with the answer.**

Theta Certificate Lab is a small, dependency-free Python toolkit for the
computational parts of *Positive Hermite–Biehler Gap Densities and Spectral-Tilt
Representations for the Riemann Xi-Function*, R9/D2, by Khalig Isgandarov.
It also provides a generic checker for independent real-even lag intervals,
useful beyond that particular theta source.

Every decision uses exact rational bounds or outward integer intervals. A
positive plot or a successful hash check is never used as a sign certificate.

## Accurate Enough?

[![Accurate Enough? An engineer examines a spacecraft component in a vibration lab.](experience/accurate-enough-poster.jpg)](https://huggingface.co/spaces/invariantiorg/theta-certificate-lab)

The film follows a spacecraft vibration model through wider uncertainty and a tighter calibration. [Watch in the private lab](https://huggingface.co/spaces/invariantiorg/theta-certificate-lab) or [open the optimized MP4](experience/accurate-enough.mp4).

## Quick start

Use Python 3.10 or newer. From this repository's root:

```bash
python -m pip install .
theta-cert demo --output-dir local-results/demo
python -m unittest discover -s tests -v
```

The demo fully replays the 8,192-cell source certificate and writes separate
JSON reports for the source, geometry, lag calibration, alias bound, and finite
refinement example. It takes roughly ten seconds for the source replay on the
development host; hardware affects runtime. The core tests use small cases.

No package installation is needed when running directly from a checkout:

```bash
PYTHONPATH=src python -m theta_cert about
```

On Windows, install the package and use `theta-cert` or `python -m theta_cert`.

## What it answers

| Question | Command | Evidence and scope |
| --- | --- | --- |
| Can the stated source moments certify the central $9/200$ reserve? | `moments`, `verify` | Full integer grid recomputation with source and integration tails, under written analytic premises; no RH needed for this computation |
| How much margin remains for my observation sites? | `geometry` | Certified sinc-Gram bounds; the transfer to the theta matrix uses the paper's comparison theorem and external RH dependency |
| Does every admitted lag sequence preserve positivity? | `lags` | Whole-angle certificate, explicit negative symbol witness, or inconclusive result; no RH dependency |
| When can a fixed diagonal error overwhelm a refined lattice reading? | `refinement` | An explicit sufficient finite dimension and negative upper bound, without allocating the large matrix |
| How large can the lattice alias contribution be? | `alias` | Certified bound under a stated exponential spectral envelope and Poisson identity |

Certificate replay uses the generating routines and shared interval arithmetic.
The focused reviews examine that implementation. An independently implemented
mathematical verifier and a new Lean proof of the analytic theorems remain open. See
[verification scope](docs/VERIFICATION_SCOPE.md) for the exact trust boundary.

## 1. Reproduce the source certificate

```bash
theta-cert moments --cells 8192 --output local-results/moments.json
theta-cert verify local-results/moments.json --output local-results/moments-replay.json
```

To replay the unchanged certificate distributed with the paper:

```bash
theta-cert reference --cells 8192 --output local-results/original.json
theta-cert verify local-results/original.json
```

`reference` copies data; it does not validate the source calculation.
`verify` defaults to recomputing every source-grid enclosure. The optional
`--algebra-only` mode produces **CONSISTENCY_ONLY**. Internally consistent
invented moments can pass that cheaper mode; the test suite contains such a
forgery and demonstrates why full replay matters.

For $B_j=\int_{\mathbb R}|t|^jK(t)\,dt$, the calculation encloses

$$
m_0(0)=B_0B_2,\qquad
\int_{\mathbb R}\tau^2g_0(\tau)\,d\tau=B_0B_4-B_2^2.
$$

The written cosine inequality then gives

$$
m_0(x)\ge B_0B_2-\frac{x^2}{2}(B_0B_4-B_2^2).
$$

The 8,192-cell enclosure proves that the right side exceeds $9/200$ for

$$
|x|\le\tfrac12.
$$

The program retains the omitted theta terms and the integral tail. A coarse
mesh that does not establish the floor returns **INCONCLUSIVE**.

Details: [moment calculation and replay](docs/MOMENT_CERTIFICATE.md).

## 2. Make observation geometry explicit

```bash
theta-cert geometry --sites 0 9/100 --relative-error 1/1000 \
  --absolute-error 1/10000000 --output local-results/geometry.json
```

For signed rational sites, use the comma form so the shell/argument parser
does not interpret a negative fraction as an option:

```bash
theta-cert geometry --sites=-1/2,0,1/2
```

The tool computes enclosures for

$$
H_{ij}=\operatorname{sinc}\!\left(\frac{t_j-t_i}{2}\right),
\quad \gamma=\frac{9}{400\pi},
\quad G_q\succeq\gamma H.
$$

For two sites separated by $d$,

$$
\lambda_{\min}(H)=1-|\operatorname{sinc}(d/2)|\sim d^2/24.
$$

The report keeps three guarantees distinct:

- A relative-error report within one radius has coefficient $\gamma-\epsilon$.
- An alternative within the same radius of that report has coefficient
  $\gamma-2\epsilon$.
- An absolute operator error of at most $\eta$ gives the lower bound
  $\gamma\lambda_{\min}(H)-\eta$.

The relative and absolute errors are separate models; the command does not add
them together. An interval for the last expression is an interval for a
**guaranteed lower bound**, not an upper bound on the true perturbed matrix's
smallest eigenvalue.

For three or more sites this release uses a conservative Gershgorin bound,
improved by known Gram positivity. It may fail to certify a positive reserve
for a matrix that is actually positive definite. Repeated sites are detected
as exactly singular. These sites are observation coordinates, not zeta zeros.

## 3. Test an entire calibration interval

```bash
theta-cert lags examples/lag_positive.json --output local-results/lag-pass.json
theta-cert verify local-results/lag-pass.json
theta-cert lags examples/lag_negative.json --output local-results/lag-negative.json
theta-cert verify local-results/lag-negative.json
```

The negative example intentionally returns exit code 3. It starts with

$$
a_0=1,\qquad \widehat b_0=\frac25,\qquad \delta_0=\frac15.
$$

The central symbol has a positive margin. Its interval nevertheless admits

$$
b_0=\frac35,\qquad
\lambda_{\min}(0)=1-2b_0=-\frac15.
$$

The output gives the admitted coefficients, the exact angle, and a checked
Rayleigh quotient. This is a **symbol witness**; this module does not construct
an explicit finite train. The separate refinement command does supply a
finite-dimension theorem bound for its specified source/error model.

For a general independent-interval model the exact fixed-angle worst margin is

$$
L(\theta)=\widehat\Sigma(\theta)-|\widehat c(\theta)|
-\epsilon_0-2\sum_{k\ge1}\epsilon_k|\cos k\theta|
-2\sum_{k\ge0}\delta_k|\cos((k+\tfrac12)\theta)|.
$$

The checker covers every angle with rational subdivisions and a Lipschitz
remainder. Missing tails are rejected. Declare them exactly zero or supply
explicit $\ell^1$ budgets. Exhausting `--max-cells` returns **INCONCLUSIVE**;
you can raise that explicit computation budget without changing the criterion.

Details, JSON schema and derivation: [lag certificates](docs/LAG_CERTIFICATES.md).

## 4. Plan a finite refinement witness

```bash
theta-cert refinement --pitch 9/200 --error 1e-20 \
  --dimension 10000000000000000000000 \
  --output local-results/refinement.json
theta-cert verify local-results/refinement.json
```

Under the documented source and envelope premises, the paper gives

$$
v^*(G_q-\delta I)v\le U(h)+\frac{A(h)}N-\delta,
\qquad v_j=\frac{(-1)^j}{\sqrt N},
$$

where

$$
U(h)=\frac{2^{21}e^{-\pi/h}}{h(1-e^{-2\pi/h})},\qquad
A(h)=\frac{33}{280}\left(\frac1{4h^2}+\frac{\sqrt\pi}{2h}\right).
$$

The registered example certifies a value below $-4.3\times10^{-21}$.
No $10^{22}$-dimensional object is allocated. Omitting `--dimension` selects
a sufficient integer using strict rational bounds and checks the final
inequality. It does not claim the smallest possible witness dimension.

The negative reading is an admitted calibration perturbation. It does not say
that the exact theta-source matrix is negative.

Details: [geometry, aliasing and refinement](docs/GEOMETRY_AND_REFINEMENT.md).

## Python API

```python
from theta_cert.geometry import geometry_report
from theta_cert.lags import certify_lags, verify_lag_certificate
from theta_cert.moments import generate_certificate, verify_certificate
from theta_cert.refinement import refinement_report

source = generate_certificate(cells=8192)
source_check = verify_certificate(source, replay=True)
geometry = geometry_report(["0", "9/100"], relative_error="1/1000")
witness = refinement_report("9/200", "1e-20")
```

Use integers or exact decimal/rational strings for all numeric inputs. Binary
floats are rejected so that the declared model does not acquire an unnoticed
rounding change. Report decimal endpoints are exact strings, not approximate
JSON numbers. Source and general interval arithmetic use 80 decimal digits;
tiny nonzero quantities may yield inconclusive bounds at that precision.

## Outcomes and command-line exit codes

| Code | Meaning |
| --- | --- |
| 0 | Command completed; read its explicitly scoped result. A `verify` command returns 0 for a correctly recorded negative or inconclusive result as well. |
| 1 | Invalid input, a mismatching certificate, or an execution error |
| 2 | Calculation returned INCONCLUSIVE |
| 3 | `lags` constructed a NEGATIVE_WITNESS |

`geometry` can compute valid bounds even when a requested positive margin is
inconclusive; inspect its per-model status. `refinement` certifies a deliberately
negative reading when its stated criterion succeeds. There is no universal
meaning of “positive” shared by every subcommand.

Verifying a report confirms its stated calculation and scope. It does not
authenticate the origin of experimental inputs, make analytic premises true,
or turn an inconclusive calculation into a positivity theorem.

## Verification and provenance

The release includes deterministic reports, focused independent code reviews,
the two unchanged source certificates, and a provenance manifest. The test
suite covers outward arithmetic, coalescing sites, omitted tails, near-boundary
uncertainty, a negative dip missed by initial samples, malformed records, and
an internally consistent forged moment record.

The original 8,192- and 16,384-cell records were fully recomputed and matched
exactly during preparation. [The reproduction report](reports/moment-reproduction.json)
records the source bindings and observed runtimes. The final release report
lists the complete test and installation checks performed for this package.

Hashes establish file identity. The integer programs establish their checked
arithmetic conclusions under the stated mathematical interface. The article's
written theorems and external RH dependency retain their own evidence status.

Read [verification scope and formalization plan](docs/VERIFICATION_SCOPE.md),
[arithmetic argument](docs/ARITHMETIC.md), and
[release instructions](docs/RELEASING.md).

## Research scope

The reusable contribution is an explicit, auditable connection between a source
bound, observation geometry, and a declared uncertainty model. The current
software does not supply a zeta-zero minimum-spacing theorem, improved
prime-counting bound, or general classifier of “arithmetic” versus “smoothing”
zeros. Those applications require additional mathematical transport theorems.

## License and citation

MIT. See [LICENSE](LICENSE), [NOTICE](NOTICE), and [CITATION.cff](CITATION.cff).
The license covers the software, documentation and small explicitly included
reference files in this repository. It does not relicense the complete article,
its films or external mathematical sources. No private campaign archive is
included.
