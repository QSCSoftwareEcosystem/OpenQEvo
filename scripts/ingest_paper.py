"""Ingest arXiv papers into an OpenQEvo context collection.

Usage::

    python scripts/ingest_paper.py ingest 1912.08854 --collection trotterization
    python scripts/ingest_paper.py hydrate

``ingest`` writes ``context/<collection>/raw_data/arxiv_<id>/source.json``
(bibliographic metadata and the SHA-256 of the full text, committed) and the
full text next to it as ``fulltext.tex`` or ``fulltext.txt`` (git-ignored: the
repository never redistributes paper text). ``hydrate`` re-downloads every
missing full text and checks it against the recorded hash.

The full text is the arXiv LaTeX source with ``\\input``/``\\include``
expanded, which keeps equations exact; papers without LaTeX source fall back
to ``pdftotext``. Key-point extraction is a separate, reviewed step: see
``context/INGESTING.md``.
"""

from __future__ import annotations

import argparse
import gzip
import hashlib
import io
import json
import re
import subprocess
import sys
import tarfile
import tempfile
import time
import urllib.request
import xml.etree.ElementTree as ET
from datetime import date
from pathlib import Path

CONTEXT_DIR = Path(__file__).resolve().parent.parent / "context"
USER_AGENT = "openqevo-ingest/0.1"
ATOM = "{http://www.w3.org/2005/Atom}"
ARXIV = "{http://arxiv.org/schemas/atom}"
ARXIV_ID = re.compile(r"^\d{4}\.\d{4,5}$")  # new-style ids only
INPUT = re.compile(r"\\(?:input|include)\{([^}]+)\}")


def _get(url: str) -> bytes:
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=60) as response:
        data = response.read()
    time.sleep(3)  # arXiv asks automated clients to wait 3 s between requests
    return data


def parse_atom(xml: bytes) -> dict:
    """Return bibliographic metadata from an arXiv API Atom response."""
    entry = ET.fromstring(xml).find(f"{ATOM}entry")
    if entry is None or entry.find(f"{ATOM}title") is None:
        raise ValueError("arXiv returned no entry for this id")

    def text(tag: str) -> str | None:
        node = entry.find(tag)
        return " ".join(node.text.split()) if node is not None and node.text else None

    abs_url = text(f"{ATOM}id")
    return {
        "arxiv_id": abs_url.rsplit("/", 1)[-1] if abs_url else None,
        "title": text(f"{ATOM}title"),
        "authors": [
            " ".join(a.find(f"{ATOM}name").text.split())
            for a in entry.findall(f"{ATOM}author")
        ],
        "published": text(f"{ATOM}published"),
        "doi": text(f"{ARXIV}doi"),
        "journal_ref": text(f"{ARXIV}journal_ref"),
        "abs_url": abs_url,
    }


def expand_inputs(files: dict[str, str], name: str, depth: int = 0) -> str:
    """Inline \\input and \\include in ``files[name]`` (in-memory tree)."""
    if depth > 10:
        return files[name]

    def replace(match: re.Match) -> str:
        target = match.group(1).strip()
        for candidate in (target, f"{target}.tex"):
            if candidate in files:
                return expand_inputs(files, candidate, depth + 1)
        return match.group(0)

    return INPUT.sub(replace, files[name])


def latex_from_eprint(data: bytes) -> str | None:
    """Return the expanded main LaTeX file of an arXiv e-print, or None."""
    try:
        archive = tarfile.open(fileobj=io.BytesIO(data), mode="r:*")
    except tarfile.TarError:
        try:  # single-file submissions are a gzipped .tex
            text = gzip.decompress(data).decode("utf-8", "replace")
        except OSError:
            return None
        return text if "\\documentclass" in text else None
    files = {}
    with archive:  # read members in memory; nothing is extracted to disk
        for member in archive.getmembers():
            if member.isfile() and member.name.endswith((".tex", ".bbl")):
                raw = archive.extractfile(member).read()
                files[member.name.lstrip("./")] = raw.decode("utf-8", "replace")
    mains = [n for n, t in files.items() if "\\documentclass" in t]
    if not mains:
        return None
    main = max(mains, key=lambda n: len(files[n]))
    text = expand_inputs(files, main)
    if "\\begin{thebibliography}" not in text:  # resolve citation keys
        text += "".join(f"\n{t}" for n, t in files.items() if n.endswith(".bbl"))
    return text


def fetch_fulltext(arxiv_id: str) -> tuple[str, str]:
    """Return (format, text): LaTeX source if available, else pdftotext."""
    latex = latex_from_eprint(_get(f"https://arxiv.org/e-print/{arxiv_id}"))
    if latex is not None:
        return "tex", latex
    with tempfile.TemporaryDirectory() as tmp:
        pdf = Path(tmp) / "paper.pdf"
        pdf.write_bytes(_get(f"https://arxiv.org/pdf/{arxiv_id}"))
        result = subprocess.run(
            ["pdftotext", "-layout", str(pdf), "-"],
            check=True,
            capture_output=True,
            text=True,
        )
    return "txt", result.stdout


def _sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def ingest(arxiv_id: str, collection: str) -> Path:
    if not ARXIV_ID.match(arxiv_id):
        raise SystemExit(f"not a new-style arXiv id: {arxiv_id}")
    raw_dir = CONTEXT_DIR / collection / "raw_data"
    if not raw_dir.is_dir():
        raise SystemExit(f"unknown collection: {collection}")
    meta = parse_atom(_get(f"https://export.arxiv.org/api/query?id_list={arxiv_id}"))
    fmt, text = fetch_fulltext(meta["arxiv_id"])  # pin the exact version
    paper_dir = raw_dir / f"arxiv_{arxiv_id}"
    paper_dir.mkdir(exist_ok=True)
    (paper_dir / f"fulltext.{fmt}").write_text(text)
    meta.update(
        fulltext=f"fulltext.{fmt}",
        sha256=_sha256(text),
        retrieved=date.today().isoformat(),
    )
    (paper_dir / "source.json").write_text(json.dumps(meta, indent=2) + "\n")
    print(f"{arxiv_id}: {meta['title']} ({', '.join(meta['authors'][:3])})")
    return paper_dir


def hydrate() -> int:
    """Download missing full texts; return the number of hash mismatches."""
    mismatches = 0
    for source in sorted(CONTEXT_DIR.glob("*/raw_data/arxiv_*/source.json")):
        meta = json.loads(source.read_text())
        target = source.parent / meta["fulltext"]
        if target.exists():
            continue
        fmt, text = fetch_fulltext(meta["arxiv_id"])
        if _sha256(text) != meta["sha256"]:
            mismatches += 1
            print(f"hash mismatch: {source.parent}")
        target.with_suffix(f".{fmt}").write_text(text)
    return mismatches


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = parser.add_subparsers(dest="command", required=True)
    one = sub.add_parser("ingest", help="ingest arXiv papers into a collection")
    one.add_argument("arxiv_ids", nargs="+")
    one.add_argument("--collection", required=True)
    sub.add_parser("hydrate", help="download missing full texts")
    args = parser.parse_args(argv)
    if args.command == "ingest":
        for arxiv_id in args.arxiv_ids:
            ingest(arxiv_id, args.collection)
        return 0
    return 1 if hydrate() else 0


if __name__ == "__main__":
    sys.exit(main())
