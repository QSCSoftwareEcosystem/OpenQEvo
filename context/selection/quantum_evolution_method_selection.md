# Quantum Evolution Method Selection

This file defines how OpenQEvo should recommend an evolution method from a user query, application goal, Hamiltonian structure, and backend constraints.

## Evidence chain

Recommendations must use the three-layer context stack:

1. Raw evidence: paper markdown in method-family `raw_data/` directories.
2. Extracted knowledge: compact key points in method-family `key_points/` directories.
3. Method selection: method capability metadata in `../methods/` and rules in `rules.json`.

Selection rules should cite key-point IDs instead of citing papers directly. Key points carry the raw evidence links.

## Input classes

### HamiltonianProfile

Describes the Hamiltonian to be evolved.

Fields:

- `representation`: matrix, Pauli sum, sparse operator, fermionic second quantized, bosonic model, lattice model, or unknown.
- `num_qubits`: known qubit count, if available.
- `num_terms`: number of terms after decomposition, if available.
- `locality`: local, nearest-neighbor, sparse non-local, dense non-local, or unknown.
- `commutation_structure`: commuting groups known, mostly commuting, strongly non-commuting, or unknown.
- `time_dependence`: time independent, time dependent, or unknown.
- `domain`: quantum chemistry, lattice dynamics, benchmarking, algorithm development, or unknown.

### EvolutionTask

Describes the user objective.

Fields:

- `goal`: benchmark, production simulation, ansatz evolution block construction, QPE time evolution, convergence study, annealing schedule evolution, or exploratory.
- `accuracy_target`: exact/reference, high, moderate, low, or unknown.
- `time_horizon`: short, moderate, long, or unknown.
- `backend`: classical simulator, ideal quantum simulator, noisy simulator, hardware, or unknown.
- `depth_budget`: strict, moderate, relaxed, or unknown.
- `property_constraints`: size consistency, orbital invariance, symmetry preservation, noise robustness, or none specified.

### MethodRecommendation

Describes the output.

Fields:

- `method`: OpenQEvo method name, such as `exact`, `trotter_s1`, or `trotter_s2`.
- `confidence`: high, medium, or low.
- `parameters`: suggested parameter values or ranges.
- `rationale`: short reasons linked to key-point IDs.
- `questions`: missing inputs that materially affect the choice.
- `warnings`: known risks or limitations.

Executable recommendations should include this minimal payload:

```json
{
  "method_name": "trotter_s2",
  "executable": true,
  "terms": "<provided by caller>",
  "t": "<provided by caller>",
  "parameters": {
    "steps": 10
  }
}
```

If a recommendation is theoretically suitable but not implemented, set
`executable` to `false` and include `non_executable_reason`. Do not emit a
planned method as an executable call.

## OpenQEvo scope

OpenQEvo recommends and implements quantum state/time-evolution strategies and
primitives. In scope families include product formulas, randomized evolution
such as qDRIFT, interaction-picture evolution, Krylov-subspace propagation,
annealing or adiabatic evolution, and exact reference evolution. Imaginary-time
and other non-unitary state-preparation methods such as QITE are out of scope.

Full variational workflows such as VQE and ADAPT-VQE are external consumers,
not OpenQEvo-owned methods. If a user asks about VQE, interpret the OpenQEvo
task as selecting an evolution primitive or ansatz evolution block, not running
the optimization workflow.

## Decision policy

Use `exact` for small classical reference problems, validation, and convergence studies when the matrix size is tractable. Do not present it as a quantum algorithm.

Use `trotter_s1` for shallow baseline circuits, exploratory runs, local or sparse Hamiltonians, and cases where low depth matters more than high precision.

Use `trotter_s2` when the task needs better accuracy than first order and the backend has enough depth budget for the symmetric formula. Use `trotter_s2_corrected`, or `trotter_s4_corrected` at higher precision, for H = A + V with a small perturbation V when each group commutes internally. Use `trotter_s8` when the target error is well below 1e-4 in a noiseless or fault-tolerant setting. Use `trotter_s4` when the accuracy target is high or the evolution long enough that fourth order wins at equal Pauli-exponential count. For orders 1 and 2, and for order 4 when the terms split into two consecutive internally commuting groups, `openqevo.estimate_trotter_steps` gives a worst-case starting step count from commutator bounds.

For quantum chemistry tasks involving VQE-UCCSD, QPE full-CI, size consistency, or orbital invariance, do not recommend low-order Trotterization without warnings and benchmarking guidance.

When commutation structure is unknown, recommend profiling the Hamiltonian terms or benchmarking against `exact` for small instances before choosing final Trotter steps.

Use `qdrift` for Hamiltonians with many terms whose total weight lambda is much smaller than the largest coefficient times the term count (many weak terms). Compare ensembles, not single trajectories, against its expected-channel bound, and prefer higher-order Trotter for comparable term strengths, long times, or high precision.

When the Hamiltonian has a dominant exactly simulable component and direct Trotter depth is impractical, use the experimental dense `interaction_picture` reference for small systems. Interaction-picture circuits and resource estimates are not executable.

Use the experimental dense `krylov` reference for small-system real-time propagation, choosing `krylov_dim` above the spreading scale of the requested time. Do not use it for eigenvalue or energy estimation; quantum Krylov eigensolvers are not OpenQEvo methods.

Use the experimental dense `annealing` reference for small-system adiabatic evolution along a linear schedule, sweeping total time to check adiabaticity.

Separate scope suitability from implementation availability: hybrid qDRIFT-Trotter splits, randomized permuted product formulas, non-linear annealing schedules, and circuit-level interaction-picture or Krylov methods are in scope but not executable.

When the backend is noisy hardware or a noisy simulator, recommend error
mitigation as an optional wrapper around the selected base evolution method.
`mitiq_zne` is planned metadata for Mitiq-backed zero-noise extrapolation; it
should not be treated as a standalone evolution strategy until a compatible
adapter implementation exists.

## Execution bridge

The context layer selects and explains methods. The software execution bridge
should use `method_name` as the registry key accepted by `openqevo.get(name)`.

For v0.1.0, the executable call shape is:

```python
openqevo.get(method_name).evolve(terms, t, **parameters)
```

Hamiltonian profiles guide selection only. They should not be required by the
execution helper. Backend-specific payloads and serialized circuits should stay
outside the core execution helper until adapters expose a stable contract.

## Minimum questions before a high-confidence recommendation

Ask for missing values only when they materially change the method choice:

- Hamiltonian representation and size.
- Accuracy target or acceptable error.
- Backend and depth/noise constraints.
- Whether the task is benchmarking, QPE, annealing, ansatz-block construction, or production simulation.
- Whether quantum chemistry invariants such as size consistency matter.
