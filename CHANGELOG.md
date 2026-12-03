# Release notes

## Theta Certificate Lab 0.1.0

The first version provides a dependency-free Python entrypoint for reproducing
theta-source moment bounds and checking calibration margins. The bundled
8,192-cell certificate gives `m0(x) > 9/200` for `|x| <= 1/2` under four
written premises: the source and Fourier normalization, the source's symmetry,
positivity and monotonicity, its Gaussian envelope, and the Fourier and moment
identities. The moment calculation is independent of RH. The all-tilt
theta/Gram transfer retains its separate RH and analytic assumptions.

- Recompute the source certificate with outward integer arithmetic. Algebra-only
  validation reports `CONSISTENCY_ONLY`.
- Check real-even lag intervals across all angles. Results distinguish a
  positivity certificate, an admitted negative symbol witness, and an
  inconclusive calculation.
- Compute rational observation-geometry error bounds and sufficient finite
  refinement dimensions for a specified perturbed reading.
- Install the wheel on Python 3.10 or newer and run `theta-cert about`.
  The README gives commands for reproducing the reference and examples.

See [verification scope](docs/VERIFICATION_SCOPE.md) for the mathematical
assumptions and [NOTICE](NOTICE) for the MIT-licensed files and attribution.
