# Product Formulas

Product formulas approximate time evolution under a decomposed Hamiltonian by applying simpler term evolutions in sequence.

For a Hamiltonian split into terms, first-order Trotterization gives the shallowest product formula currently represented in OpenQEvo. Second-order symmetric Trotterization increases per-step depth but cancels lower-order error terms.

## OpenQEvo methods

- `trotter_s1`: first-order product formula.
- `trotter_s2`: second-order symmetric product formula.
- `exact`: classical reference evolution, not a scalable quantum algorithm.

## Practical implication

Use first-order formulas for shallow baselines or exploratory runs. Use second-order formulas when first-order error is too large and the depth budget allows more gates per step.

## Beyond second order

OpenQEvo executes only first- and second-order formulas. In the literature,
higher order should not mean fractal Suzuki recursions: optimized
fourth- to eighth-order formulas reach the same order with far fewer stages
and lower error (`trotter-optimized-high-order-formulas`), and the best order
depends on the ratio of simulation time to target error
(`trotter-order-threshold-t-over-epsilon`). Multi-product formulas combine
several step counts: as well-conditioned LCU circuits
(`trotter-multiproduct-lcu-conditioning`), or, for observables, as classical
combinations of second-order runs at unchanged depth with amplified shot noise
(`trotter-multiproduct-classical-combination`). None of these is an
OpenQEvo method; the classical combination can be assembled by the user from
`trotter_s2` runs.

## Step-size extrapolation

Trotter error in a measured observable can be reduced by running the same
formula at several step counts and extrapolating the expectation values to
zero step size (`trotter-step-extrapolation-observables`). For symmetric
formulas such as `trotter_s2`, Richardson extrapolation at well-chosen integer
step counts reaches polylogarithmic depth in the precision in noiseless
analysis (`trotter-extrapolation-polylog-depth`); the extra shots depend on the
conditioning of the chosen step counts (`trotter-extrapolation-conditioning`).
On noisy hardware, extrapolation helped only together with physical-noise
mitigation. OpenQEvo has no built-in extrapolation; users assemble it from
`trotter_s1`/`trotter_s2` runs.

## Key points

- `trotter-order-depth-tradeoff`
- `trotter-error-commutator-scaling`
- `trotter-optimized-high-order-formulas`
- `trotter-order-threshold-t-over-epsilon`
- `trotter-multiproduct-lcu-conditioning`
- `trotter-multiproduct-classical-combination`
- `trotter-step-extrapolation-observables`
- `trotter-extrapolation-polylog-depth`
- `trotter-extrapolation-conditioning`
