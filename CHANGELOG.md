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
- BSD-3-Clause license and `CITATION.cff`.
