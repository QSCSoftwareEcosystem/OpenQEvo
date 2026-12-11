# Annealing And Adiabatic Evolution

This wiki collection covers annealing and adiabatic quantum evolution strategies.

## Current status

OpenQEvo implements `annealing`, an experimental dense reference for the linear interpolation H(s) = (1-s) H_initial + s H_target, with a transverse-field driver by default. It does not estimate the minimum gap, model open-system effects, or target annealing hardware (`adiabatic-schedule-gap-constraints`, `quantum-annealing-scope`). Optimization workflows built on annealing stay outside OpenQEvo.

## Scope

- Adiabatic state evolution.
- Hamiltonian interpolation schedules.
- Annealing-style evolution primitives and backend constraints.

## Evidence state

Seed raw papers have been added for adiabatic quantum computation, adiabatic quantum computing review material, and quantum annealing. Initial key points now cover schedule/gap constraints and quantum annealing scope.

Current key-point IDs:

- `adiabatic-schedule-gap-constraints`
- `quantum-annealing-scope`

## Source inventory

- [`../source_inventory.md`](../source_inventory.md)
