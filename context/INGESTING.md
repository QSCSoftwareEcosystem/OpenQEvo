# Ingesting new papers

How to add papers to a context collection so that recommendations stay
traceable to evidence. The tests in `tests/test_context.py` enforce the
structure; the review rules below cover what tests cannot check.

## 1. Fetch the paper

```bash
python scripts/ingest_paper.py ingest <arxiv-id> [<arxiv-id> ...] --collection <collection>
```

This writes `context/<collection>/raw_data/arxiv_<id>/`:

- `source.json` — title, authors, versioned arXiv id, DOI, journal reference,
  and the SHA-256 of the full text. **Committed.**
- `fulltext.tex` (arXiv LaTeX source, `\input` expanded) or `fulltext.txt`
  (`pdftotext` fallback). **Git-ignored:** OpenQEvo never redistributes paper
  text. After cloning, run `python scripts/ingest_paper.py hydrate` to
  download every full text at the recorded version.

Check `source.json` against the paper's title page: arXiv metadata
occasionally splits author names, and those fields can be corrected by hand.
Papers not on arXiv are added by hand in the same layout. The collection must
be listed in `wiki_manifest.json`.

## 2. Extract key points

Read the full text, then write `context/<collection>/key_points/<snake_case>.json`
against `schema/key_point.schema.json`. Each key point is one claim a method
recommendation can rest on.

- **Evidence:** `source` is the path to `source.json` relative to the key-point
  file (`../raw_data/arxiv_<id>/source.json`); `note` says what that passage
  supports.
- **Locators** follow the ingested arXiv version, not the journal version:
  section number or title, theorem/table number as printed, and equations by
  their LaTeX `\label` name, e.g. `Sec. 3.4, Theorem 11, Eq. (one_norm_error_real)`.
  Commented-out LaTeX (`%`, `\iffalse`) is not part of the paper.
- **Only what the paper states.** Copy bounds, constants, and scalings exactly,
  with their assumptions (norms, conventions, regimes, input ensembles). Write
  math as inline LaTeX. Recompute small coefficients where cheap; that is how
  internal errors in papers are found. A statement you derive (e.g. setting
  p = 2 in a general formula) starts with "Derived, not stated in the paper:".
  No claims from memory.
- **Separate literature from OpenQEvo.** `summary` and `applies_to` describe
  the paper's results; `limitations` and `implications` say what they mean for
  OpenQEvo, naming the file they rely on (e.g. `src/openqevo/operations.py`).
  Say whether a technique is *executable* (a registered method),
  *assemblable* (built by the user from executable methods outside OpenQEvo;
  say how), or *not executable*.
- **One claim per key point.** A key point may cite several papers when they
  support the same claim. Keep `summary` short; put details in the lists.
- **Prefer updating an existing key point** over adding a near-duplicate; add
  the new paper to its `evidence`. Drafting agents that must not edit
  existing files propose the change instead.
- **Conflicts:** when papers disagree, or a paper contradicts itself, keep both
  statements, say so in `limitations`, and do not resolve them silently.
- **IDs** are kebab-case and globally unique (the tests check this);
  `related_methods` uses names from `context/methods/` (registered methods and
  planned ones such as `mitiq_zne`).

An LLM agent may draft key points. Give it this file and the paper paths, and
have a person (or a second agent with no access to the draft's reasoning)
check every `locator` against the full text before merging.

## 3. Update the wiki and selection rules

- Add the new key-point IDs to the collection's `wiki/` pages; wiki prose is
  not evidence and must cite key-point IDs.
- If the paper changes when a method should or should not be recommended,
  update `selection/rules.json` (`when`, `avoid`, `key_points`).
- Add a row to the collection's `source_inventory.md`.

## 4. Check

```bash
python -m pytest tests/test_context.py tests/test_ingest.py
```
