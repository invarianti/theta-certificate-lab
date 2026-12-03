# What the source-moment certificate checks

This component reproduces the finite integer calculation from Khalig
Isgandarov's *Positive Hermite–Biehler Gap Densities and Spectral-Tilt
Representations for the Riemann Xi-Function*, R9/D2, 22 November 2026,
paper ID `RH-SPECTRAL-TILT-03-R9-D2`, section “A central spectral reserve from
three source moments.” The original generator and its 8192- and 16384-cell
records are retained unchanged under `theta_cert/data/reference/`. The
provenance record binds their bytes to the source archive.

The complete article and its media are not included or relicensed by this
repository. The repository license covers the explicitly included code and
data in this new distribution. Hashes establish file identity; the arithmetic
and written mathematics supply the mathematical argument.

## Mathematical input and conclusion

The source and Fourier normalization are

$$
K(t)=4\sum_{n\ge1}
\bigl(2\pi^2n^4e^{9t/2}-3\pi n^2e^{5t/2}\bigr)
e^{-\pi n^2e^{2t}},\qquad
F(x)=\widehat K(x)=2\Xi(x).
$$

Set $B_j=\int_{\mathbb R}|t|^jK(t)\,dt$ for $j=0,2,4$.
The written Fourier and source-moment identities imply

$$
\int g_0=B_0B_2,\qquad
\int \tau^2g_0(\tau)\,d\tau=B_0B_4-B_2^2.
$$

Because $g_0\ge0$ and $\cos u\ge1-u^2/2$,

$$
m_0(x)\ge B_0B_2-\frac{x^2}{2}(B_0B_4-B_2^2).
$$

The 8192-cell calculation gives a lower endpoint approximately
`0.0451000224282908942450409432253` for

$$
B_0B_2-\tfrac18(B_0B_4-B_2^2),
$$

which is strictly greater than $9/200$. Thus, under the explicitly listed
analytic inputs, $m_0(x)>9/200$ on $|x|\le1/2$. **RH is not used in this
moment calculation.** Extending the reserve to every squared tilt and to
unrestricted finite Gram forms uses separate theorems and their RH premise.

## Enclosures and omitted terms

The generator divides $[0,2]$ into the requested equal cells. For a cell
$[a,b]$, positivity and monotonicity of $K$ give lower and upper bounds
$(b-a)a^jK(b)$ and $(b-a)b^jK(a)$. The first two positive theta summands
are enclosed, and the remaining relative source tail is bounded by

$$
\sum_{n\ge3}2n^4e^{-3(n^2-1)}\le324(3/8)^{24}.
$$

The unbounded integration domain is accounted for separately. The written
envelope $K(t)<2e^{-8t^2}$ gives, for all three moment indices,

$$
4\int_2^\infty t^je^{-8t^2}\,dt<4(3/8)^{32}.
$$

The implementation uses outward fixed-point integer intervals at scale
$10^{80}$. Machin's formula and alternating-series remainders enclose
$\pi$. Exponentials use argument reduction to $[0,1]$, a degree-140
positive Taylor sum, a geometric tail bound, repeated squaring and
reciprocation. No binary floating-point sign decision or quadrature library
enters this computation.

The calculation assumes the written source reflection, positivity,
monotonicity, envelope and Fourier identities. It does not prove these
analytic statements in a theorem prover.

## API and evidence levels

```python
from theta_cert.moments import (
    generate_certificate, load_reference_certificate, verify_certificate,
)

certificate = generate_certificate(cells=8192)
quick = verify_certificate(certificate)
full = verify_certificate(certificate, replay=True)
original = load_reference_certificate(16384)
```

`generate_certificate` recomputes the source grid. Its `floor_status` is
`CERTIFIED` when the interval proves the chosen floor and `INCONCLUSIVE`
otherwise. An inconclusive coarse mesh is not a negative-source witness.

`verify_certificate(..., replay=False)` checks the schema, constants,
analytic-premise labels, fixed-point endpoints, source-engine hash and
derived moment algebra. Its success status is always `CONSISTENCY_ONLY`.
An attacker could replace the supplied moments and update all derived
formulas coherently; algebraic consistency would still hold. This mode
therefore does not verify that the supplied moments enclose the source.

`verify_certificate(..., replay=True)` additionally recomputes every source
grid value and requires every mathematical interval to match exactly. Its
result is `CERTIFIED` or `INCONCLUSIVE`, still under the written analytic
premises. A malformed or mismatching record raises `CertificateError`.
There is no automatic fallback from failed full replay to a weaker pass.

Both the original `public-theta-source-moments-v1` schema and the new
`theta-cert-source-moments-v1` schema are supported. The new schema records
inconclusive computations honestly and identifies the original arithmetic
as a reference, rather than claiming its unchanged script generated the
new-format JSON. Results are deterministic; timing is not part of the
certificate identity.

The supported mesh has at least 128 cells. Work and memory grow linearly
with the requested cell count. Service integrations should impose an
explicit job budget before accepting untrusted cell counts.

## Formalization status

These are executable arithmetic certificates, **not Lean-checked analytic
proofs**. The remaining formal bridge must connect the integer enclosures
to real integrals, prove the source and Fourier premises in the same
normalization, and then establish the finite-form transfer. No `sorry`
stub, undeclared axiom, declaration count or unrelated external proof is
presented as completion of that bridge.
