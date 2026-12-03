# Verification scope and formalization plan

## Evidence levels

| Layer | What this release does | What remains outside that check |
| --- | --- | --- |
| File identity | Retains hashes for source, reference inputs and reports | Mathematical correctness |
| Moment consistency | Checks schema, premises, constants and interval algebra | Whether supplied moments actually enclose source integrals |
| Full moment replay | Recomputes every grid enclosure and both tail budgets | Written source monotonicity, normalization, source envelope and Fourier identities |
| Lag verification | Replays every cover bound or an admitted negative symbol witness | Authenticity of experimental inputs and a formal proof-kernel implementation |
| Geometry/refinement | Recomputes all stated bounds using exact arithmetic | The stated source-comparison, envelope and transfer theorems |
| Code review and tests | Check mathematical reasoning, defects and adverse cases | An exhaustive formal proof of the implementation |
| External RH | Retained as a separate dependency where used | No external RH archive is rebuilt or imported here |

The phrase **certified arithmetic** is always limited to this interface. It
does not mean the complete analytic theorem is kernel-checked.

## Normalization that a future formal adapter must preserve

Use

$$
\widehat f(x)=\int_{\mathbb R} f(t)e^{-ixt}\,dt,
\qquad F_a(x)=\widehat{K(t)e^{at}}(x)=2\Xi(x+ia),
$$

$$
\xi(s)=\tfrac12s(s-1)\pi^{-s/2}\Gamma(s/2)\zeta(s),
\qquad \Xi(z)=\xi(\tfrac12+iz),
$$

$$
K(t)=4\sum_{n\ge1}\left(2\pi^2n^4e^{9t/2}-3\pi n^2e^{5t/2}\right)
e^{-\pi n^2e^{2t}}.
$$

The evenness belongs to the full source; it must not be inferred for a literal
finite theta prefix. The inverse Fourier factor is `1/(2*pi)`. With
`q=a**2`, `m_q = d/dq |F_sqrt(q)|**2`, the central band has width one and yields
`gamma = (9/200)/(2*pi) = 9/(400*pi)` in the unnormalized sinc-Gram convention.

## A focused Lean roadmap

1. Formalize fixed-point interval inclusion and the exact rational certificate
   reader, including rejection of malformed or incomplete records.
2. Prove source convergence, evenness, positivity and monotonicity, then the
   Gaussian upper envelope and both omitted-tail estimates.
3. Prove the source-moment identities and cosine lower bound with the exact
   Fourier normalization. Connect the executable certificate to that theorem.
4. Prove the finite Gram comparison and the one-radius/two-radius perturbation
   lemmas. Import the precise external theorem only where actually used.
5. Formalize the finite-lag interval minimum, Lipschitz cover, Toeplitz transfer,
   and finite alternating-vector refinement estimate.

This repository deliberately contains no placeholder `.lean` files that might
be mistaken for completed formalization. A contributor should supply actual
kernel-checked declarations before adding a Lean verification badge.

## Axiom audit requirements

A future Lean package should pin its Lean/Mathlib versions and expose the
public theorem statements together with `#print axioms` output, definition
correspondence, complete replay and separate artifact identity.

Standard foundational dependencies such as `propext`, `Classical.choice` and
`Quot.sound` are different from a new ad hoc axiom asserting the desired
theorem. `sorryAx` or an unexplained additional axiom must be reported, not
hidden by a source-text scan. Hypotheses in a conditional theorem remain part
of its mathematical scope even when the proof is accepted by the kernel.

The external verification page inspected during preparation reports the RH
theorems and GRH for Dirichlet L-functions, with independent checkers and those
standard foundational axioms. It does not automatically verify this tool's
source formulas or calibration bounds:

- https://math.mit.edu/~drew/grh/

No claim is made here about newly establishing RH, general automorphic GRH,
zeta-zero spacing, prime error terms, or a physical instrument model.

## Broader usefulness

The independent-lag checker can be used with other real-even kernels whenever
the input interpretation and tail bounds are justified. The report format can
also serve as an interchange boundary between an experimental/numerical tool
and a later formal verifier. That is a software architecture choice, not a
proof that a particular physical device satisfies the calibration model.
