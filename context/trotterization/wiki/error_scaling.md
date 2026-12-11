# Error Scaling

Trotter error is not only a function of simulation time, step count, and number of Hamiltonian terms. It is strongly affected by the commutator structure of the decomposed Hamiltonian.

When Hamiltonian terms commute or nearly commute, practical error can be much smaller than conservative worst-case bounds. When terms are dense and strongly non-commuting, shallow product formulas can require many steps.

## Rigorous bounds

The rigorous spectral-norm error of a pth-order product formula scales with
nested commutators of the terms rather than their summed norms
(`trotter-error-commutator-scaling`). For OpenQEvo's `trotter_s1` and
`trotter_s2`, explicit bounds with known constants apply to the exact term
order OpenQEvo uses and can seed a step sweep
(`trotter-low-order-commutator-bounds`). The advantage over 1-norm bounds is
large for local and decaying power-law Hamiltonians and vanishes for dense
all-to-all ones; the near-optimal asymptotic gate counts in the literature
need high-order formulas that OpenQEvo does not implement
(`trotter-commutator-vs-one-norm-regimes`). For number-conserving fermionic
T + V models, error restricted to a fixed electron number depends on that
number rather than the system size (`trotter-fermionic-particle-number-seminorm`).

## Worst case versus typical case

Operator-norm bounds are worst case over input states. For random or typical
inputs the relevant quantity is a Frobenius or local 2-norm of commutators,
which lowers the system-size dependence most for highly connected Hamiltonians
(`trotter-random-input-average-error`, `trotter-typical-input-concentration`).
First-order errors from successive steps can cancel for two-group lattice
Hamiltonians (`trotter-pf1-destructive-interference`), and local observables
stay accurate for all times below a sharp, model-dependent step-size threshold
(`trotter-local-observable-step-threshold`). A step count validated on typical
inputs does not certify a structured input such as a ground state or
`|0...0>`. Re-weighting each first-order step to cancel the accumulated error
improves first order to O(1/N^2), but needs dense classical precomputation and
a commutator-closed term set, so it suits few-qubit control rather than
many-body simulation (`trotter-scheduled-variable-weights`).

## Practical checks

- Identify whether terms form commuting groups.
- Use exact evolution on small instances when possible.
- Sweep Trotter step counts before making final accuracy claims.
- Treat worst-case asymptotic bounds as guidance, not as a substitute for calibration.

## Method implication

Unknown commutator structure should lower recommendation confidence. A robust recommendation should ask for Hamiltonian representation, number of terms, locality, and target accuracy.

## Key points

- `trotter-error-commutator-scaling`
- `trotter-order-depth-tradeoff`
- `trotter-low-order-commutator-bounds`
- `trotter-commutator-vs-one-norm-regimes`
- `trotter-fermionic-particle-number-seminorm`
- `trotter-random-input-average-error`
- `trotter-typical-input-concentration`
- `trotter-pf1-destructive-interference`
- `trotter-local-observable-step-threshold`
