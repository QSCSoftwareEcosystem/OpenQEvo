"""Offline tests for scripts/ingest_paper.py parsing helpers."""

import gzip
import importlib.util
import io
import tarfile
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "ingest_paper.py"
spec = importlib.util.spec_from_file_location("ingest_paper", SCRIPT)
ingest_paper = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ingest_paper)

ATOM = b"""<?xml version="1.0"?>
<feed xmlns="http://www.w3.org/2005/Atom" xmlns:arxiv="http://arxiv.org/schemas/atom">
  <entry>
    <id>http://arxiv.org/abs/1912.08854v3</id>
    <published>2019-12-18T00:00:00Z</published>
    <title>Theory of Trotter
      Error</title>
    <author><name>Andrew M. Childs</name></author>
    <author><name>Yuan Su</name></author>
    <arxiv:doi>10.1103/PhysRevX.11.011020</arxiv:doi>
  </entry>
</feed>"""


def test_parse_atom_reads_versioned_id_and_metadata():
    meta = ingest_paper.parse_atom(ATOM)
    assert meta["arxiv_id"] == "1912.08854v3"
    assert meta["title"] == "Theory of Trotter Error"
    assert meta["authors"] == ["Andrew M. Childs", "Yuan Su"]
    assert meta["doi"] == "10.1103/PhysRevX.11.011020"
    assert meta["journal_ref"] is None


def _tarball(files: dict[str, str]) -> bytes:
    buffer = io.BytesIO()
    with tarfile.open(fileobj=buffer, mode="w:gz") as archive:
        for name, text in files.items():
            data = text.encode()
            info = tarfile.TarInfo(name)
            info.size = len(data)
            archive.addfile(info, io.BytesIO(data))
    return buffer.getvalue()


def test_latex_from_tarball_expands_inputs_into_main_file():
    data = _tarball(
        {
            "main.tex": "\\documentclass{article}\n\\input{sec/intro}\nEnd",
            "sec/intro.tex": "Intro with $e^{-iHt}$",
            "unused.tex": "not included",
            "main.bbl": "\\begin{thebibliography}\\bibitem{Campbell18} qDRIFT",
        }
    )
    text = ingest_paper.latex_from_eprint(data)
    assert "Intro with $e^{-iHt}$" in text and "\\input" not in text
    assert "\\bibitem{Campbell18}" in text


def test_latex_from_single_gzipped_file_and_non_latex():
    single = gzip.compress(b"\\documentclass{article} body")
    assert ingest_paper.latex_from_eprint(single).endswith("body")
    assert ingest_paper.latex_from_eprint(b"%PDF-1.5 not latex") is None
