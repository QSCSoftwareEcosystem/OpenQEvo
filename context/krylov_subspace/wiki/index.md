# Krylov Subspace Methods

This wiki collection covers Krylov-subspace time propagation and the quantum Krylov
eigensolver literature, and separates the two for method selection.

## Current status

OpenQEvo implements `krylov`, an experimental dense Lanczos-Krylov reference
propagator (`KrylovEvolution`, metadata in `../../methods/krylov.json`). It builds the
dense Hamiltonian, runs one Lanczos propagation per computational-basis column with a
capped `krylov_dim`, and returns an approximate dense unitary. It is a classical
small-system reference: it does not produce circuits or resource counts, and it is not
a quantum Krylov algorithm or a scalable sparse solver.

## Time propagation

A Krylov space of a time-independent Hamiltonian turns evolution into hopping on a
tridiagonal chain. The weight outside the first n+1 Krylov vectors is
super-exponentially small once n+1 exceeds a spreading scale v t set by the Lanczos
coefficients, so the needed Krylov dimension grows with evolution time
(`krylov-time-propagation-spreading`). Classical Krylov costs scale as exp(O(N)) in
memory and time for N qubits, even though the subspace itself is often small
(`krylov-classical-cost-and-scope`).

## Quantum Krylov methods target eigenstates

QLanczos, QFD/QKSD, MRSQK, QKUD, QDavidson and SKQD/SqDRIFT estimate ground and
excited states by solving a generalized eigenproblem in a non-orthogonal basis; real-time
evolution, when used at all, only generates basis vectors
(`krylov-quantum-targets-eigenstates`). Their main numerical problem is an
ill-conditioned overlap matrix, with a time-step trade-off between reproducing the
classical Krylov space and keeping basis vectors independent
(`krylov-quantum-overlap-ill-conditioning`). Their cost is dominated by Hadamard-test
ancillas, O(L M^2) measurement calls and time-evolution circuit depth
(`krylov-quantum-resource-costs`), and convergence needs a good initial-state overlap
(`krylov-initial-state-overlap`).

## Evidence conflicts

Asthana2026_a argues that overlap conditioning, not time-evolution fidelity, limits
quantum Krylov convergence; Stair2020_e finds that low Trotter numbers give errors that
are too large. Both claims are kept in `krylov-quantum-overlap-ill-conditioning`.

## Selection notes

- Recommend `krylov` only as a dense classical reference for small Hilbert spaces, with
  `krylov_dim` well above the spreading scale of the requested time, and check it
  against `exact` (`krylov-time-propagation-spreading`, `krylov-classical-cost-and-scope`).
- Do not recommend `krylov` for eigenvalue or energy-estimation requests, or for
  hardware circuits; use `trotter_s1`, `trotter_s2` or `qdrift` for circuits
  (`krylov-quantum-targets-eigenstates`, `krylov-quantum-resource-costs`).

## Evidence state

Seven raw papers are in `../raw_data/`. Only Takahashi2024_f treats Krylov propagation
of a state in time; the other six are quantum Krylov eigensolver papers.

Current key-point IDs:

- `krylov-time-propagation-spreading`
- `krylov-classical-cost-and-scope`
- `krylov-quantum-targets-eigenstates`
- `krylov-quantum-overlap-ill-conditioning`
- `krylov-quantum-resource-costs`
- `krylov-initial-state-overlap`
