# Cross-project workflow

openQEvo is now maintained directly by the project owner. The Agentic
Software (AS) team is not contributing, and MCP/RAG orchestration is out of
scope.
The original cross-thrust map below is historical context, not an active
handoff model.

## Workflow

```mermaid
flowchart LR
    subgraph ALGO ["Algorithms Thrust"]
        SRC["Scientific scripts\n(raw research code)"]
    end

    subgraph SW ["Software Thrust"]
        HW["HW — Hybrid Workflows\nContext files, how-to\nguides, test examples"]
        DS["DS — Data Schema\nJSON schema for\nmethod context"]
        AS["AS — Agentic Software\nAI orchestration\nlayer (MCP/RAG)"]
        SE["SE — Software Engineering\nPackaging, CI/CD\ndocs, testing"]
    end

    subgraph OUT ["openQEvo"]
        LIB["Packaged library\nwith structured context"]
    end

    SRC -->|"raw code"| HW
    DS -->|"schema"| HW
    HW -->|"methods +\ncontext JSON"| LIB
    SE -->|"CI/CD +\npackaging"| LIB
    AS -->|"AI tooling"| LIB

    click HW "https://github.com/QSCSoftwareEcosystem/OpenQEvo/issues/4"
    click DS "https://github.com/QSCSoftwareEcosystem/OpenQEvo/issues/2"
    click AS "https://github.com/QSCSoftwareEcosystem/OpenQEvo/issues/3"
    click SE "https://github.com/QSCSoftwareEcosystem/OpenQEvo/issues/1"

    style ALGO fill:#4a90d9,color:#fff
    style SW fill:#f5f5f5,color:#333
    style OUT fill:#2ecc71,color:#fff
```

## Historical responsibilities

The HW, DS, and SE work items are closed. Their descriptions remain as a
record of the repository capabilities now maintained by the project owner.

### HW — Hybrid Workflows ([Issue #4](https://github.com/QSCSoftwareEcosystem/OpenQEvo/issues/4))

**What they deliver:**
- One JSON context file per evolution method (metadata, limitations,
  applicable Hamiltonians, complexity, references)
- How-to guides: when to use each strategy and on what types of Hamiltonians
- Test examples for each method
- Integration of the actual Algorithms Thrust code into `methods/`

**Key personnel:** Zack Windom (context and examples), Daniel Claudino (QC)

### DS — Data Schema ([Issue #2](https://github.com/QSCSoftwareEcosystem/OpenQEvo/issues/2))

**What they deliver:**
- JSON schema defining the structure of method context files
- Validation tooling for context files
- Alignment with the broader openQSE data schema

**Key personnel:** Thomas Naughton, Samuel Stein

**Related:** [DataSchema RFC #5 — trotterization schema requirements](https://github.com/QSCSoftwareEcosystem/DataSchema/issues/5)

### AS — Agentic Software ([Issue #3](https://github.com/QSCSoftwareEcosystem/OpenQEvo/issues/3))

**What they deliver:**
- Design for AI-assisted method selection using the structured context
- MCP or RAG integration so AI agents can discover and recommend methods
- Orchestration layer connecting openQEvo to hybrid workflows

**Key personnel:** Tirthankar Ghosal

**Dependency:** Needs the JSON schema (DS, issue #2) to be defined first.

### SE — Software Engineering ([Issue #1](https://github.com/QSCSoftwareEcosystem/OpenQEvo/issues/1))

**What they deliver:**
- Python package structure (`src/` layout, `pyproject.toml`) — done
- CI/CD workflows (GitHub Actions: lint, test, docs build)
- Documentation infrastructure (Sphinx or MkDocs)
- Branch protection rules and PR review setup
- Spack recipe for HPC deployment (Phase 3)

**Key personnel:** Seth Johnson

## Dependency chain

```mermaid
flowchart TD
    SE1["SE: Package structure"] -->|done| DS1["DS: JSON schema design"]
    SE1 --> HW1["HW: Context files + examples"]
    DS1 --> HW1
    DS1 --> AS1["AS: AI orchestration design"]
    HW1 --> AS1
    HW1 --> ALGT["Algorithms Thrust:\ncode integration"]
    ALGT --> PHASE2["Phase 2: Adapters"]
    AS1 --> PHASE3["Phase 3: MCP/RAG"]

    style SE1 fill:#2ecc71,color:#fff
    style DS1 fill:#f39c12,color:#fff
    style HW1 fill:#f39c12,color:#fff
    style AS1 fill:#e74c3c,color:#fff
    style ALGT fill:#e74c3c,color:#fff
    style PHASE2 fill:#95a5a6,color:#fff
    style PHASE3 fill:#95a5a6,color:#fff
```

Legend: green = done, orange = in progress, red = blocked/waiting, gray = future

## Execution plan

### Delivery ownership

The project owner owns implementation, context curation, schema decisions,
validation, documentation, packaging, release coordination, triage, and the
recommendation contract. The closed AS, HW, DS, and SE labels are historical
only and create no delivery dependency.

### Development branch policy

The MPV was merged from `dev` into `main` on 2026-09-14. Further work lands
on `main` through pull requests that pass CI.

### Current execution status — 2026-09-14

- The experimental dense Krylov, interaction-picture, and annealing methods,
  their context metadata, tests, example, and development Spack recipe are
  implemented and validated on `dev`.
- The obsolete non-executable interaction-picture recommendation has been
  removed. The hydrated selection rules now direct qualifying small-system
  cases to the executable dense interaction-picture reference and state its
  limits explicitly.
- The frozen publication-study inputs and result bundle are locally readable.
  Ruff checks, formatting checks, and the complete test suite pass (123 passed,
  2 skipped); the study verifier passes with 903 records, seven workloads, and
  zero retained failures. The bundle is reproducibility and validation evidence
  for the MPV; publication drafting is outside the MVP scope.

### Completed on 2026-09-10

- **[PR #8](https://github.com/QSCSoftwareEcosystem/OpenQEvo/pull/8) merged.**
  AS rebased the stale branch, corrected the embedded-Python formatting in
  `docs/architecture.md`, verified the full CI matrix, and merged the reviewed
  Krylov and qDRIFT research context. The context now supports the experimental
  dense Krylov implementation; it does not imply a scalable solver or
  hardware-ready Krylov method.

### Completed on 2026-12-10

- **AS is not contributing; the owner closed Issues #3 and #7.** The
  recommendation schema is accepted as it stands, and MCP/RAG orchestration is
  out of scope (see `context/selection/recommendation_orchestration.md`).
- **MPV accepted and `0.1.0` prepared:** BSD-3-Clause license, `CITATION.cff`,
  packaged runtime context (the installed wheel previously could not find
  `context/`), CI jobs for the Qiskit/PennyLane adapters and for a clean wheel
  install, and a tag-triggered PyPI workflow.
- **External gates:** Trotter and qDRIFT ship labelled as pending Algorithms
  Thrust review; Qrack ships as experimental until GPU/OpenCL validation on a
  capable host.

### Remaining owner actions for `0.1.0`

1. Configure the PyPI trusted publisher (repository `OpenQEvo`, workflow
   `release.yml`, environment `pypi`), then push tag `v0.1.0`.
2. Add the `0.1.0` version and checksum to `spack/packages/py-openqevo`.
3. Add the approved QSC funding acknowledgment when it is provided.
4. Decide on `main` branch protection.

### After `0.1.0` — Expand methods deliberately

Hardware-aware routing, advanced interaction-picture and annealing schedules,
scalable Krylov solvers, and automated selection remain research or roadmap
work. The current Krylov, interaction-picture, and annealing methods are
experimental dense references. Promote a candidate only after it has reviewed
scientific source, implementation, tests, an example, and validated method
context.
