"""Tests for pipeline.validate. Run: python -m pytest tests -q (from azure_pipeline/).

The real-source tests need the prepared input CSV (not in the repository); point SOURCE_CSV at it
or place it in tests/data/. Synthetic bad-file tests always run.
"""
import os
import pytest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "function_app"))
from pipeline.validate import validate_bytes  # noqa: E402

SOURCE = Path(os.environ.get("SOURCE_CSV", Path(__file__).resolve().parent / "data" / "first_registrations_all_brands_quarterly.csv"))
HEADER = "Make,Fuel,quarter,first_registrations\n"


def good_bytes():
    if not SOURCE.exists():
        pytest.skip("prepared source CSV not available")
    return SOURCE.read_bytes()


def test_real_source_file_passes():
    r = validate_bytes(good_bytes())
    assert r.ok, r.errors
    assert len(r.rows) == 24_780
    assert (r.quarter_min, r.quarter_max) == ("2019 Q1", "2026 Q2")
    assert len(r.quarter_totals) == 30
    assert r.quarter_totals["2026 Q2"] == 538_867 and r.quarter_bev["2026 Q2"] == 147_185


def test_same_content_same_hash():
    assert validate_bytes(good_bytes()).sha256 == validate_bytes(good_bytes()).sha256


def test_schema_change_rejected():
    r = validate_bytes(b"Make,Fuel,period,count\nBYD,Petrol,2026 Q2,1\n")
    assert not r.ok and "schema changed" in r.reason


def test_duplicate_key_rejected():
    r = validate_bytes((HEADER + "BYD,Petrol,2026 Q2,1\nBYD,Petrol,2026 Q2,2\n").encode())
    assert not r.ok and "duplicate key" in r.reason


def test_negative_fractional_nonnumeric_rejected():
    r = validate_bytes((HEADER + "A,Petrol,2026 Q2,-1\nB,Petrol,2026 Q2,1.5\nC,Petrol,2026 Q2,abc\n").encode())
    assert not r.ok
    assert "negative" in r.reason and "fractional" in r.reason and "non-numeric" in r.reason


def test_bad_quarter_and_blank_label_rejected():
    r = validate_bytes((HEADER + "A,Petrol,2026-Q2,1\n,Petrol,2026 Q2,1\n").encode())
    assert not r.ok and "bad quarter" in r.reason and "blank label" in r.reason


def test_gap_in_quarters_rejected():
    r = validate_bytes((HEADER + "A,Petrol,2026 Q1,1\nA,Petrol,2026 Q3,1\n").encode())
    assert not r.ok and "gaps" in r.reason


def test_benchmark_mismatch_rejected():
    lines = good_bytes().decode("utf-8-sig").splitlines()
    # Drop one 2026 Q2 row with a non-zero count: totals no longer match the benchmark.
    for i, line in enumerate(lines[1:], start=1):
        if ",2026 Q2," in line and not line.endswith(",0"):
            del lines[i]
            break
    r = validate_bytes(("\n".join(lines) + "\n").encode())
    assert not r.ok and "benchmark 2026 Q2" in r.reason


def test_empty_file_rejected():
    assert not validate_bytes(b"").ok
