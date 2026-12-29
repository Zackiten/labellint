# LabelLint

**A lightweight quality checker for machine-learning datasets.**

LabelLint helps you catch common dataset problems before training or evaluation: missing values, duplicate records, inconsistent labels, malformed JSONL rows, and unexpected columns.

> Status: early development (v0.1.0). This is a small, transparent validation tool—not a guarantee that a dataset is unbiased, representative, or safe.

## Features

- Validate CSV and JSONL files.
- Detect blank/missing values.
- Detect duplicate rows or JSON objects.
- Check labels against an allowed set.
- Report row counts and label distributions.
- Use as a Python library or command-line tool.
- Return a non-zero exit code when errors are found (useful in CI).

## Install

Python 3.9 or newer:

```bash
python -m pip install -e .
```

For development:

```bash
python -m pip install -e ".[dev]"
```

## Quick start

```bash
labellint check data.csv
labellint check data.jsonl
labellint check data.csv --label-column label --allowed-labels positive,negative,neutral
```

The command prints a JSON report. Use `--output report.json` to save it.

## Python API

```python
from labellint import validate_csv

report = validate_csv(
    "data.csv",
    label_column="label",
    allowed_labels={"positive", "negative", "neutral"},
)

print(report.to_dict())
if not report.ok:
    raise SystemExit(1)
```

For JSONL:

```python
from labellint import validate_jsonl

report = validate_jsonl("data.jsonl", label_column="label")
```

## What is checked?

| Check | CSV | JSONL |
|---|---:|---:|
| File can be parsed | Yes | Yes |
| Empty values | Yes | Yes |
| Duplicate records | Yes | Yes |
| Label distribution | Yes | Yes |
| Allowed-label validation | Yes | Yes |

For CSV, an empty cell is considered missing. For JSONL, `null`, an empty string, or a missing key in a record is considered missing for the relevant field. Duplicate detection compares complete records.

## Example output

```json
{
  "format": "csv",
  "total_records": 3,
  "duplicate_records": 1,
  "missing_values": {"text": 1},
  "label_counts": {"positive": 2},
  "invalid_labels": [],
  "errors": [],
  "ok": false
}
```

## Development

```bash
git clone https://github.com/Zackiten/labellint.git
cd labellint
python -m pip install -e ".[dev]"
pytest
ruff check .
```

## Contributing

Issues and pull requests are welcome. Please include tests for bug fixes and new checks. See [CONTRIBUTING.md](CONTRIBUTING.md).

## Scope and limitations

LabelLint performs structural and basic consistency checks. It does not determine whether labels are semantically correct, detect all forms of bias, verify consent or licensing, or guarantee model performance. Review datasets with domain experts and follow applicable privacy and data-protection requirements.

## License

MIT. See [LICENSE](LICENSE).
