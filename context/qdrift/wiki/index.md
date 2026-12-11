# qDRIFT

This collection adds to the base qDRIFT material in
[`../../randomized_methods/wiki/index.md`](../../randomized_methods/wiki/index.md)
(`qdrift-randomized-scaling`, `randomized-methods-precision-tradeoffs`,
`randomized-trotter-permutation-bounds`). It covers what qDRIFT's bound actually
guarantees, how to size runs, when qDRIFT loses to Trotter, and the hybrid and
importance-sampled variants. The reviewed overview is [`../qdrift.md`](../qdrift.md).

## What the bound guarantees

The standard `2(lambda t)^2/N` bound applies to the expected channel. It holds
only when every run draws a fresh sequence. One fixed sampled unitary is
typically closer to `sqrt(epsilon)` away
(`qdrift-channel-vs-trajectory-error`). In OpenQEvo, `run_ensemble(...)` is the
object to check against the bound, and a seeded `run(...)` trajectory is not.

## Sizing N and the ensemble

The sequence length `N` sets the bias. The number of independent sequences `M`
only reduces fluctuations, which concentrate in `N*M`. More seeds therefore
cannot remove the qDRIFT systematic error
(`qdrift-sample-and-ensemble-sizing`). OpenQEvo's pilot-standard-deviation
ensemble sizing is a heuristic and should not be read as the published
concentration bound.

## When qDRIFT loses

The term count `L` does not appear explicitly in the cost, but it enters through
`lambda`. When `lambda` is close to `Lambda*L`, as in nearest-neighbour lattices,
higher-order Trotter wins. For long times or high precision, Trotter always
wins eventually (`qdrift-lambda-and-time-regimes`).

## Hybrids and importance sampling

When a few terms dominate, simulate them deterministically and sample the weak
tail. This interpolates between qDRIFT and randomized first-order Trotter and
beats both at intermediate budgets (`qdrift-hybrid-deterministic-partition`).
Cost-weighted sampling reduces expected gate cost, at the price of more samples
and experiments (`qdrift-cost-aware-importance-sampling`). Neither variant is an
OpenQEvo method yet.

## Conventions and open conflicts

Published bounds differ by a factor of 2 (diamond distance versus diamond norm).
A 2025 preprint's "linear in lambda" claim counts steps `r`, while its own
theorem applies `r*Gamma` exponentials. This conflict is recorded in
`qdrift-bound-conventions-and-refinements` and left unresolved.

Current key-point IDs:

- `qdrift-channel-vs-trajectory-error`
- `qdrift-sample-and-ensemble-sizing`
- `qdrift-lambda-and-time-regimes`
- `qdrift-hybrid-deterministic-partition`
- `qdrift-cost-aware-importance-sampling`
- `qdrift-bound-conventions-and-refinements`

## Method metadata

- [`../../methods/qdrift.json`](../../methods/qdrift.json)
