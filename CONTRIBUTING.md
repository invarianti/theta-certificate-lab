# Contributing

Use Python 3.10 or newer. The runtime and test suite require only the standard
library. Install with `python -m pip install -e .` and run
`python -m unittest discover -s tests -v`.

For mathematical changes, supply the precise statement, domain, analytic
premises, normalization, enclosure argument, and an adverse example. Preserve
the distinction between a sampled value and a continuum certificate. A result
that the current enclosure cannot decide must remain inconclusive.

For numerical changes, test a case that would expose an inward rounding error,
an omitted tail, a reused hypothesis, or a normalization mismatch. Runtime
measurements and high-precision floating-point comparisons can find defects;
they do not replace the enclosure proof.

Keep generated reports reproducible. A new formula or new algorithm gets its
own schema/version if the old verifier cannot interpret it exactly. Do not
overwrite reference certificates to make a failing comparison pass.

Future Lean additions need exact declarations, pinned toolchain/dependencies,
kernel replay, an axiom census, and definition correspondence. A source scan
for `sorry` is insufficient. See `docs/VERIFICATION_SCOPE.md`.
