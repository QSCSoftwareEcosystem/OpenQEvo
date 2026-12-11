# Product Formulas

Product formulas approximate time evolution under a decomposed Hamiltonian by applying simpler term evolutions in sequence.

For a Hamiltonian split into terms, first-order Trotterization gives the shallowest product formula currently represented in OpenQEvo. Second-order symmetric Trotterization increases per-step depth but cancels lower-order error terms.

## OpenQEvo methods

- `trotter_s1`: first-order product formula.
- `trotter_s2`: second-order symmetric product formula.
- `exact`: classical reference evolution, not a scalable quantum algorithm.

## Practical implication

Use first-order formulas for shallow baselines or exploratory runs. Use second-order formulas when first-order error is too large and the depth budget allows more gates per step. For both, `openqevo.estimate_trotter_steps` turns the Childs et al. commutator bounds into a worst-case starting step count (`trotter-low-order-commutator-bounds`).

## Beyond second order

OpenQEvo executes first, second, fourth and eighth order. `trotter_s4` is
Suzuki's fractal fourth-order formula, five `trotter_s2` stages per step;
`trotter_s8` is Maležič and Ostmeyer's 21-stage composition
(`trotter-malezic-ostmeyer-8th-order-schemes`), which pays off below an error
of about 1e-4. That is
Ostmeyer's best unitary fourth-order scheme when the number of stages grows
with system size, but for two-term splittings, and beyond fourth order,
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

Newer work: Maležič and Ostmeyer publish 8th-order compositions with full
coefficients; the 21-stage composition of second-order steps is `trotter_s8`
and does best when many terms are applied one
by one (`trotter-malezic-ostmeyer-8th-order-schemes`). In their noisy
simulation, second order stays best at two-qubit error around 1e-3 even with
zero-noise extrapolation; higher order pays from about 1e-4
(`trotter-high-order-noise-threshold`). A polygon product of second-order
sweeps reaches polylogarithmic overhead without ancillas, but only
asymptotically and without practical constants
(`trotter-polygon-product-formula`). Operator-level multi-product formulas can
be sampled with one control qubit instead of LCU, at a shot cost growing as the
fourth power of the coefficient 1-norm (`trotter-randomized-mpf-sampling`);
short-time variants favour fermionic models with few commuting terms
(`trotter-matching-closed-form-mpf`). None of these is an OpenQEvo method.

## Perturbed two-group Hamiltonians

For H = A + αB with α ≪ 1 and each part cheap to exponentiate, a corrector
applied once at each end of the run lowers the second-order error from linear
to quadratic in α without ancillas (`trotter-symplectic-corrector-perturbed`);
corrected formulas extend this to higher order
(`trotter-corrected-high-order-formulas`). Norm-aware splittings that put the
dominant part outside reach similar per-step orders at a higher per-step cost
(`trotter-norm-aware-partial-strang`,
`trotter-norm-aware-lambda-second-order`). OpenQEvo executes the second-order
corrector as `trotter_s2_corrected` and the fourth-order one (Proposition 2)
as `trotter_s4_corrected`; the other formulas are user-built from
Pauli rotations. This is
the product-formula alternative to the `interaction_picture` reference on the
same H0/V split.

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
