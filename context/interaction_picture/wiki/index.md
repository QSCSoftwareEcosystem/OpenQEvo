# Interaction-Picture Evolution

This wiki collection covers interaction-picture quantum evolution strategies.

## Current status

OpenQEvo implements `interaction_picture`, an experimental dense midpoint reference for a split H = H0 + V. By default the diagonal I/Z terms form H0; callers can choose `reference_term_indices`. It provides no circuit, LCU, or asymptotic resource model. Trotterization context flags interaction-picture methods as alternatives when direct Trotter depth is impractical (`interaction-picture-split-hamiltonian`).

## Scope

- Interaction-picture Hamiltonian simulation.
- Splitting dominant exactly simulable terms from residual interactions.
- Hybrid strategies that combine product formulas, qDRIFT, or oracle-based methods.

## Evidence state

A seed raw paper has been added for interaction-picture Hamiltonian simulation. Related evidence also lives in `../trotterization/key_points/trotter_alternatives_and_hybrid_methods.json`.

Current key-point IDs:

- `interaction-picture-split-hamiltonian`

## Source inventory

- [`../source_inventory.md`](../source_inventory.md)
