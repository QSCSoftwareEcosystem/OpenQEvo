# Wiki Changelog

## 2026-12-10 (second ingestion)

- Ingested six 2022–2026 papers: optimised 8th-order schemes and a noisy
  order threshold, the polygon product formula, scheduled variable weights,
  norm-aware and corrected product formulas, and randomized multi-product
  formulas. Added 10 key points.
- `trotter_s4` (Suzuki fourth order) and `estimate_trotter_steps` are now
  executable; key points that said otherwise were updated.

## 2026-12-10

- Ingested 12 state-of-the-art papers with `scripts/ingest_paper.py` (metadata
  only; full text local): error theory, typical-case error, improved and
  multi-product formulas, and step-size extrapolation.
- Added 14 key points and gave `trotter-error-commutator-scaling` its primary
  source (Childs et al., "A Theory of Trotter Error").
- Expanded the error-scaling and product-formula pages.

## 2026-06-02

- Added persistent wiki maintenance contract in `../../wiki_manifest.json`.
- Added initial trotterization wiki pages.
- Linked wiki pages to the current key-point IDs.
- Established `raw_data -> key_points -> wiki -> selection` as the required evidence chain.
- Added seed raw-paper coverage for randomized/qDRIFT, interaction-picture, and annealing/adiabatic method-family contexts.
- Added initial key points for randomized/qDRIFT, interaction-picture, and annealing/adiabatic contexts.
