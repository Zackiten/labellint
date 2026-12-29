"""Core CSV and JSONL dataset validation."""

from __future__ import annotations

import csv
import json
from collections import Counter
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Iterable


@dataclass
class ValidationReport:
    """Summary of structural dataset checks."""

    format: str
    total_records: int = 0
    duplicate_records: int = 0
    missing_values: dict[str, int] = field(default_factory=dict)
    label_counts: dict[str, int] = field(default_factory=dict)
    invalid_labels: list[dict[str, Any]] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return not self.errors and not self.invalid_labels and self.duplicate_records == 0

    def to_dict(self) -> dict[str, Any]:
        result = asdict(self)
        result["ok"] = self.ok
        return result


def _summarise(
    records: list[dict[str, Any]],
    file_format: str,
    label_column: str | None,
    allowed_labels: set[str] | None,
) -> ValidationReport:
    report = ValidationReport(format=file_format, total_records=len(records))
    if not records:
        return report

    missing: Counter[str] = Counter()
    labels: Counter[str] = Counter()
    seen: set[str] = set()

    for row_number, record in enumerate(records, start=1):
        stable = json.dumps(record, sort_keys=True, ensure_ascii=False, default=str)
        if stable in seen:
            report.duplicate_records += 1
        seen.add(stable)

        for key, value in record.items():
            if value is None or (isinstance(value, str) and not value.strip()):
                missing[str(key)] += 1

        if label_column:
            value = record.get(label_column)
            if value is None or (isinstance(value, str) and not value.strip()):
                missing[label_column] += 0 if label_column in record else 1
                continue
            label = str(value)
            labels[label] += 1
            if allowed_labels is not None and label not in allowed_labels:
                report.invalid_labels.append(
                    {"row": row_number, "label": label, "allowed": sorted(allowed_labels)}
                )

    report.missing_values = dict(sorted(missing.items()))
    report.label_counts = dict(sorted(labels.items()))
    return report


def validate_csv(
    path: str | Path,
    *,
    label_column: str | None = None,
    allowed_labels: Iterable[str] | None = None,
) -> ValidationReport:
    """Validate a CSV file and return a structured report."""
    file_path = Path(path)
    try:
        with file_path.open("r", encoding="utf-8-sig", newline="") as handle:
            reader = csv.DictReader(handle)
            if not reader.fieldnames:
                return ValidationReport(format="csv", errors=["CSV has no header row."])
            records = [dict(row) for row in reader]
    except (OSError, UnicodeError, csv.Error) as exc:
        return ValidationReport(format="csv", errors=[f"Could not read CSV: {exc}"])

    return _summarise(
        records,
        "csv",
        label_column,
        set(allowed_labels) if allowed_labels is not None else None,
    )


def validate_jsonl(
    path: str | Path,
    *,
    label_column: str | None = None,
    allowed_labels: Iterable[str] | None = None,
) -> ValidationReport:
    """Validate a JSON Lines file and return a structured report."""
    file_path = Path(path)
    records: list[dict[str, Any]] = []
    errors: list[str] = []

    try:
        with file_path.open("r", encoding="utf-8") as handle:
            for line_number, line in enumerate(handle, start=1):
                if not line.strip():
                    continue
                try:
                    value = json.loads(line)
                except json.JSONDecodeError as exc:
                    errors.append(f"Line {line_number}: invalid JSON ({exc.msg}).")
                    continue
                if not isinstance(value, dict):
                    errors.append(f"Line {line_number}: each JSONL record must be an object.")
                    continue
                records.append(value)
    except (OSError, UnicodeError) as exc:
        return ValidationReport(format="jsonl", errors=[f"Could not read JSONL: {exc}"])

    report = _summarise(
        records,
        "jsonl",
        label_column,
        set(allowed_labels) if allowed_labels is not None else None,
    )
    report.errors.extend(errors)
    return report
