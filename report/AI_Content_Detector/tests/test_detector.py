"""Unit and integration tests for AI Content Detection System."""

import io
import json
from pathlib import Path

import docx
import pandas as pd
import pytest

from app.parsers import extract_text_from_bytes
from app.storage import delete_scan, get_scan_by_id, list_scans, save_scan
from models.stylometry import extract_stylometry

ROOT = Path(__file__).resolve().parent.parent


def test_txt_and_docx_parsers():
    txt = extract_text_from_bytes(b"Hello world from a test file.", "sample.txt")
    assert "Hello world" in txt

    doc = docx.Document()
    doc.add_paragraph("First paragraph in docx.")
    buf = io.BytesIO()
    doc.save(buf)
    extracted = extract_text_from_bytes(buf.getvalue(), "sample.docx")
    assert "First paragraph in docx." in extracted


def test_stylometry_metrics():
    sample = "Short sentence. Here is a much longer sentence with varied vocabulary and structure! Why not?"
    sty = extract_stylometry(sample)
    assert sty["sentence_count"] == 3
    assert sty["word_count"] > 10
    assert 0.0 <= sty["stylometric_ai_index"] <= 1.0


def test_no_dataset_leakage():
    proc = ROOT / "data" / "processed"
    if not (proc / "train.csv").exists():
        pytest.skip("Dataset not prepared yet")
    tr = set(pd.read_csv(proc / "train.csv")["sha256"])
    va = set(pd.read_csv(proc / "val.csv")["sha256"])
    te = set(pd.read_csv(proc / "test.csv")["sha256"])
    assert len(tr & va) == 0
    assert len(tr & te) == 0
    assert len(va & te) == 0


def test_sqlite_scan_storage(tmp_path):
    db = tmp_path / "test_hist.db"
    dummy_res = {
        "label": "Uncertain (Short Text)",
        "ai_probability": 0.51,
        "confidence": 0.50,
        "stylometry": {"word_count": 5, "sentence_count": 1},
    }
    sid = save_scan(dummy_res, "Short sample text.", filename="unit.txt", db_path=db)
    assert sid >= 1
    rows = list_scans(10, db_path=db)
    assert len(rows) == 1
    assert get_scan_by_id(sid, db_path=db)["filename"] == "unit.txt"
    delete_scan(sid, db_path=db)
    assert get_scan_by_id(sid, db_path=db) is None
