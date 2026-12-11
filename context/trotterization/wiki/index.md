# Trotterization Wiki

This wiki summarizes OpenQEvo's current knowledge about Trotter-Suzuki and product-formula quantum evolution methods.

For the broader OpenQEvo method-family scope, see [`../../evolution_strategy_families.md`](../../evolution_strategy_families.md).

## Pages

- [Product formulas](product_formulas.md)
- [Error scaling](error_scaling.md)
- [Hamiltonian partitioning](hamiltonian_partitioning.md)
- [Quantum chemistry cautions](quantum_chemistry_cautions.md)
- [Method selection](method_selection.md)
- [Open questions](open_questions.md)
- [Changelog](changelog.md)

## Evidence model

Wiki pages are synthesized from key points, not directly from papers. Key points link back to raw converted paper markdown.

Current key-point IDs:

- `trotter-error-commutator-scaling`
- `trotter-order-depth-tradeoff`
- `quantum-chemistry-trotter-cautions`
- `trotter-alternatives-and-hybrid-methods`
- `trotter-low-order-commutator-bounds`
- `trotter-commutator-vs-one-norm-regimes`
- `trotter-fermionic-particle-number-seminorm`
- `trotter-random-input-average-error`
- `trotter-typical-input-concentration`
- `trotter-pf1-destructive-interference`
- `trotter-local-observable-step-threshold`
- `trotter-optimized-high-order-formulas`
- `trotter-order-threshold-t-over-epsilon`
- `trotter-multiproduct-lcu-conditioning`
- `trotter-multiproduct-classical-combination`
- `trotter-step-extrapolation-observables`
- `trotter-extrapolation-polylog-depth`
- `trotter-extrapolation-conditioning`
- `trotter-malezic-ostmeyer-8th-order-schemes`
- `trotter-high-order-noise-threshold`
- `trotter-polygon-product-formula`
- `trotter-scheduled-variable-weights`
- `trotter-norm-aware-partial-strang`
- `trotter-norm-aware-lambda-second-order`
- `trotter-symplectic-corrector-perturbed`
- `trotter-corrected-high-order-formulas`
- `trotter-randomized-mpf-sampling`
- `trotter-matching-closed-form-mpf`

## Maintenance rule

When new papers are added, update the evidence chain in this order:

1. Add converted markdown to `../raw_data/`.
2. Add or update structured key points in `../key_points/`.
3. Update these wiki pages from the key points.
4. Update `../../selection/rules.json` only when method recommendations change.
