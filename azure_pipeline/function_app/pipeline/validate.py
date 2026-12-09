"""Validation rules for the DfT/DVLA first-registrations source file.

Pure Python (no pandas) so the same rules run in Azure Functions, in tests and on a laptop.
The rules mirror prepare_registrations.py from Stage 1/2 and add schema, format and
benchmark checks so a malformed or truncated file is rejected before it reaches SQL.
"""
from __future__ import annotations

import csv
import hashlib
import io
import re
from dataclasses import dataclass, field

EXPECTED_HEADER = ["Make", "Fuel", "quarter", "first_registrations"]
QUARTER_RE = re.compile(r"^\d{4} Q[1-4]$")

# Published national totals already checked in the spreadsheet stage (all fuels, BEV).
# A file that contains these quarters must reproduce them exactly.
BENCHMARKS = {
    "2025 Q2": (472_763, 104_770),
    "2026 Q2": (538_867, 147_185),
}
BEV_LABEL = "Battery electric"


@dataclass
class ValidationResult:
    ok: bool
    sha256: str
    byte_size: int
    rows: list = field(default_factory=list)          # (make, fuel, quarter, count)
    errors: list = field(default_factory=list)
    quarter_min: str | None = None
    quarter_max: str | None = None
    total: int = 0
    quarter_totals: dict = field(default_factory=dict)
    quarter_bev: dict = field(default_factory=dict)

    @property
    def reason(self) -> str:
        return "; ".join(self.errors[:10]) + (f" (+{len(self.errors) - 10} more)" if len(self.errors) > 10 else "")


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _quarter_key(q: str) -> int:
    return int(q[:4]) * 4 + int(q[-1]) - 1


def validate_bytes(data: bytes) -> ValidationResult:
    res = ValidationResult(ok=False, sha256=sha256_bytes(data), byte_size=len(data))
    try:
        text = data.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        res.errors.append(f"not UTF-8 text: {exc}")
        return res

    reader = csv.reader(io.StringIO(text))
    try:
        header = next(reader)
    except StopIteration:
        res.errors.append("file is empty")
        return res
    header = [h.strip() for h in header]
    if header != EXPECTED_HEADER:
        res.errors.append(f"schema changed: expected columns {EXPECTED_HEADER}, found {header}")
        return res

    seen = set()
    for line_no, row in enumerate(reader, start=2):
        if not row or all(not c.strip() for c in row):
            continue
        if len(row) != 4:
            res.errors.append(f"line {line_no}: expected 4 fields, found {len(row)}")
            continue
        make, fuel, quarter, raw = (c.strip() for c in row)
        if not make or not fuel or not quarter:
            res.errors.append(f"line {line_no}: blank label")
            continue
        if not QUARTER_RE.match(quarter):
            res.errors.append(f"line {line_no}: bad quarter '{quarter}'")
            continue
        try:
            value = float(raw)
        except ValueError:
            res.errors.append(f"line {line_no}: non-numeric count '{raw}'")
            continue
        if value < 0:
            res.errors.append(f"line {line_no}: negative count {raw}")
            continue
        if value != int(value):
            res.errors.append(f"line {line_no}: fractional count {raw}")
            continue
        key = (quarter, make, fuel)
        if key in seen:
            res.errors.append(f"line {line_no}: duplicate key {key}")
            continue
        seen.add(key)
        count = int(value)
        res.rows.append((make, fuel, quarter, count))
        res.total += count
        res.quarter_totals[quarter] = res.quarter_totals.get(quarter, 0) + count
        if fuel == BEV_LABEL:
            res.quarter_bev[quarter] = res.quarter_bev.get(quarter, 0) + count

    if not res.rows:
        res.errors.append("no data rows")
        return res

    quarters = sorted(res.quarter_totals, key=_quarter_key)
    res.quarter_min, res.quarter_max = quarters[0], quarters[-1]
    expected_span = _quarter_key(quarters[-1]) - _quarter_key(quarters[0]) + 1
    if expected_span != len(quarters):
        res.errors.append(f"quarter coverage has gaps: {len(quarters)} quarters across a span of {expected_span}")

    for q, (total, bev) in BENCHMARKS.items():
        if q in res.quarter_totals:
            actual = (res.quarter_totals[q], res.quarter_bev.get(q, 0))
            if actual != (total, bev):
                res.errors.append(f"benchmark {q}: expected total/BEV {total}/{bev}, found {actual[0]}/{actual[1]}")

    res.ok = not res.errors
    return res
