# Changelog

## 0.1.0 — 2026-12-10

First tagged release of the MPV.

- Canonical Pauli Hamiltonian contract, structured evolution results,
  operation sequences, and reference circuits with versioned JSON schemas.
- Native methods: exact evolution; first- and second-order Trotter and qDRIFT
  (reference implementations pending Algorithms Thrust review); experimental
  dense Krylov, interaction-picture, and annealing references.
- Qiskit and PennyLane adapters with shared conformance tests; experimental
  Qrack adapter (GPU/OpenCL not validated).
- Schema-validated method context, selection rules, and executable
  recommendation payloads via `openqevo.execute_recommendation(...)`.
- Method context now ships inside the wheel, so installed packages load it.
- Context layer completed for every implemented method: Krylov and qDRIFT
  key points and wiki pages extracted from their raw papers; Krylov and
  annealing selection rules; qDRIFT rule regimes; stale annealing and
  interaction-picture status corrected. QITE removed as out of scope.
- Trotterization context extended with 12 state-of-the-art papers (error
  theory, typical-case error, improved and multi-product formulas, step-size
  extrapolation), 14 key points, and updated selection rules.
- `trotter_s4` (Suzuki fourth order, cross-checked against Qiskit and
  PennyLane order 4) and `estimate_trotter_steps` / `trotter_error_bound`
  (Childs et al. commutator bounds for orders 1 and 2, and order 4 for
  two internally commuting term groups).
- `trotter_s8`: Maležič–Ostmeyer 21-stage eighth-order composition, and
  `trotter_s8_q30`, their generic 30-cycle scheme for two-group orderings.
- `trotter_s2_corrected`: second-order formula with the Bagherimehrab et al.
  symplectic corrector for perturbed two-group Hamiltonians, and
  `trotter_s4_corrected` (their Proposition 2 fourth-order corrector).
- Six further 2022–2026 product-formula papers ingested (optimised 8th
  order, noisy order threshold, corrected and norm-aware formulas,
  randomized multi-product formulas) with 10 key points.
- `scripts/ingest_paper.py` and `context/INGESTING.md`: ingest arXiv papers
  with committed metadata only; full text stays local.
- BSD-3-Clause license and `CITATION.cff`.
