"""LabelLint: lightweight dataset quality checks."""

from .core import ValidationReport, validate_csv, validate_jsonl

__all__ = ["ValidationReport", "validate_csv", "validate_jsonl"]
__version__ = "0.1.0"
