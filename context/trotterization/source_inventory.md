# Trotterization Source Inventory

OpenQEvo keeps converted paper markdown in `raw_data/` so the local context is usable without QAppsWiki. Extracted concepts from those sources live in `key_points/`. Method metadata and selection rules live at `../../methods/` and `../../selection/`. Raw PDFs remain in `../../../QAppsWiki/raw/pdf/` from this file.

## Converted raw sources

| Topic | Raw PDF | Local markdown | Notes |
| :--- | :--- | :--- | :--- |
| Trotter ordering in electronic structure | `QAppsWiki/raw/pdf/openqevo-trotter-tranter-2019-1912.07555.pdf` | [`raw_data/openqevo-trotter-tranter-2019-1912.07555.md`](raw_data/openqevo-trotter-tranter-2019-1912.07555.md) | arXiv copy used because the publisher PDF endpoint was blocked; converted with `mid`/Marker using GPU. |
| Hamiltonian partitioning and Trotter error estimates | `QAppsWiki/raw/pdf/openqevo-trotter-mehendale-2025-2312.13282.pdf` | [`raw_data/openqevo-trotter-mehendale-2025-2312.13282.md`](raw_data/openqevo-trotter-mehendale-2025-2312.13282.md) | arXiv source; converted with `mid`/Marker using GPU. |
| Interaction-picture hybrid simulation | `QAppsWiki/raw/pdf/openqevo-trotter-rajput-2022-q-2022-08-17-780.pdf` | [`raw_data/openqevo-trotter-rajput-2022-q-2022-08-17-780.md`](raw_data/openqevo-trotter-rajput-2022-q-2022-08-17-780.md) | Quantum journal source; converted with `mid`/Marker using GPU. |
| Symmetry-based noise-robust Trotter decomposition | `QAppsWiki/raw/pdf/openqevo-trotter-yang-2025-2505.04552.pdf` | [`raw_data/openqevo-trotter-yang-2025-2505.04552.md`](raw_data/openqevo-trotter-yang-2025-2505.04552.md) | arXiv source; converted with `mid`/Marker using GPU. |
| Dissipative non-Gaussian many-body dynamics | `QAppsWiki/raw/pdf/openqevo-trotter-gonzalez-garcia-2025-2502.05658.pdf` | [`raw_data/openqevo-trotter-gonzalez-garcia-2025-2502.05658.md`](raw_data/openqevo-trotter-gonzalez-garcia-2025-2502.05658.md) | arXiv source; converted with `mid`/Marker using GPU. |
| Trotterized UCCSD chemical well-definedness | `QAppsWiki/raw/pdf/openqevo-trotter-grimsley-2020-1910.10329.pdf` | [`raw_data/openqevo-trotter-grimsley-2020-1910.10329.md`](raw_data/openqevo-trotter-grimsley-2020-1910.10329.md) | DOI/title in `trotter.md` corrected to match this paper; converted with `mid`/Marker using GPU. |
| VQE-UCCSD size consistency with FMO | `QAppsWiki/raw/pdf/openqevo-trotter-sugisaki-fmo-2024-2402.17993.pdf` | [`raw_data/openqevo-trotter-sugisaki-fmo-2024-2402.17993.md`](raw_data/openqevo-trotter-sugisaki-fmo-2024-2402.17993.md) | DOI in `trotter.md` corrected to `10.1002/jcc.27438`; converted with `mid`/Marker using GPU. |
| QPE full-CI size consistency with Trotter decomposition | `QAppsWiki/raw/pdf/openqevo-trotter-sugisaki-qpe-2024-2406.09830.pdf` | [`raw_data/openqevo-trotter-sugisaki-qpe-2024-2406.09830.md`](raw_data/openqevo-trotter-sugisaki-qpe-2024-2406.09830.md) | Converted with `mid`/Marker using GPU page-by-page after whole-document conversion exceeded GPU memory. |
| Suzuki generalized Trotter formula | `QAppsWiki/raw/pdf/openqevo-trotter-suzuki-1976-10.1007-BF01609348.pdf` | [`raw_data/openqevo-trotter-suzuki-1976-10.1007-BF01609348.md`](raw_data/openqevo-trotter-suzuki-1976-10.1007-BF01609348.md) | Springer source; converted with `mid`/Marker using GPU. |

## Ingested with `scripts/ingest_paper.py`

Metadata is committed; full text is local only (`python scripts/ingest_paper.py hydrate`). See [`../INGESTING.md`](../INGESTING.md).

| Topic | Paper | Metadata | arXiv version |
| :--- | :--- | :--- | :--- |
| Error theory | Childs et al., "A Theory of Trotter Error" — Phys. Rev. X 11, 011020 (2021) | [`raw_data/arxiv_1912.08854/source.json`](raw_data/arxiv_1912.08854/source.json) | `1912.08854v3` |
| Error theory | Su et al., "Nearly tight Trotterization of interacting electrons" — Quantum 5, 495 (2021) | [`raw_data/arxiv_2012.09194/source.json`](raw_data/arxiv_2012.09194/source.json) | `2012.09194v2` |
| Typical-case error | Zhao et al., "Hamiltonian simulation with random inputs" — Physical Review Letters 129, 270502 (2022) | [`raw_data/arxiv_2111.04773/source.json`](raw_data/arxiv_2111.04773/source.json) | `2111.04773v1` |
| Typical-case error | Chen & Brandão, "Average-case Speedup for Product Formulas" — arXiv preprint | [`raw_data/arxiv_2111.05324/source.json`](raw_data/arxiv_2111.05324/source.json) | `2111.05324v2` |
| Typical-case error | Heyl et al., "Quantum localization bounds Trotter errors in digital quantum simulation" — Science Advances 5, eaau8342 (2019) | [`raw_data/arxiv_1806.11123/source.json`](raw_data/arxiv_1806.11123/source.json) | `1806.11123v4` |
| Typical-case error | Tran et al., "Destructive Error Interference in Product-Formula Lattice Simulation" — Phys. Rev. Lett. 124, 220502 (2020) | [`raw_data/arxiv_1912.11047/source.json`](raw_data/arxiv_1912.11047/source.json) | `1912.11047v1` |
| Improved formulas | Low et al., "Well-conditioned multiproduct Hamiltonian simulation" — arXiv preprint | [`raw_data/arxiv_1907.11679/source.json`](raw_data/arxiv_1907.11679/source.json) | `1907.11679v2` |
| Improved formulas | Zhuk et al., "Trotter error bounds and dynamic multi-product formulas for Hamiltonian simulation" — arXiv preprint | [`raw_data/arxiv_2306.12569/source.json`](raw_data/arxiv_2306.12569/source.json) | `2306.12569v2` |
| Improved formulas | Morales et al., "Selection and improvement of product formulae for best performance of quantum simulation" — Quantum Information & Computation Volume 25. 1 (2025) | [`raw_data/arxiv_2210.15817/source.json`](raw_data/arxiv_2210.15817/source.json) | `2210.15817v3` |
| Improved formulas | Ostmeyer, "Optimised Trotter Decompositions for Classical and Quantum Computing" — arXiv preprint | [`raw_data/arxiv_2211.02691/source.json`](raw_data/arxiv_2211.02691/source.json) | `2211.02691v4` |
| Extrapolation | Endo et al., "Mitigating algorithmic errors in Hamiltonian simulation" — Phys. Rev. A 99, 012334 (2019) | [`raw_data/arxiv_1808.03623/source.json`](raw_data/arxiv_1808.03623/source.json) | `1808.03623v1` |
| Extrapolation | Watson & Watkins, "Exponentially Reduced Circuit Depths Using Trotter Error Mitigation" — arXiv preprint | [`raw_data/arxiv_2408.14385/source.json`](raw_data/arxiv_2408.14385/source.json) | `2408.14385v2` |
| Improved formulas | Maležič & Ostmeyer, "Optimised 8th-Order Trotter-Suzuki Schemes for Quantum Simulation" — arXiv preprint | [`raw_data/arxiv_2611.27896/source.json`](raw_data/arxiv_2611.27896/source.json) | `2611.27896v1` |
| Improved formulas | Murota et al., "Product Formulae with Exponentially Improved Overhead" — arXiv preprint | [`raw_data/arxiv_2611.37887/source.json`](raw_data/arxiv_2611.37887/source.json) | `2611.37887v1` |
| Error theory | Ennes, "Theory of Trotter Error with Variable-Weight Schedules" — arXiv preprint | [`raw_data/arxiv_2610.18202/source.json`](raw_data/arxiv_2610.18202/source.json) | `2610.18202v1` |
| Perturbed splittings | Piñeiro Moreno et al., "Norm-Aware Product Formulas for Hamiltonian Simulations" — arXiv preprint | [`raw_data/arxiv_2610.31070/source.json`](raw_data/arxiv_2610.31070/source.json) | `2610.31070v1` |
| Perturbed splittings | Bagherimehrab et al., "Faster Algorithmic Quantum and Classical Simulations by Corrected Product Formulas" — PRX Quantum 7, 033018 (2026) | [`raw_data/arxiv_2409.08265/source.json`](raw_data/arxiv_2409.08265/source.json) | `2409.08265v4` |
| Improved formulas | Faehrmann et al., "Randomizing multi-product formulas for Hamiltonian simulation" — Quantum 6, 806 (2022) | [`raw_data/arxiv_2101.07808/source.json`](raw_data/arxiv_2101.07808/source.json) | `2101.07808v5` |

## Not yet acquired

| Source | Reason |
| :--- | :--- |
| Suzuki 1991, DOI `10.1063/1.529425` | Publisher PDF endpoint returned HTTP 403. |
| Moler and Van Loan matrix exponential paper, DOI `10.1137/S00361445024180` | Publisher PDF endpoint returned HTTP 403. |
