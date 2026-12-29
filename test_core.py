import json

from labellint import validate_csv, validate_jsonl


def test_csv_detects_duplicates_missing_and_invalid_labels(tmp_path):
    path = tmp_path / "data.csv"
    path.write_text(
        "text,label\nhello,positive\nhello,positive\n,unknown\n",
        encoding="utf-8",
    )

    report = validate_csv(
        path,
        label_column="label",
        allowed_labels={"positive", "negative"},
    )

    assert report.total_records == 3
    assert report.duplicate_records == 1
    assert report.missing_values["text"] == 1
    assert report.invalid_labels[0]["label"] == "unknown"
    assert report.ok is False


def test_jsonl_reports_malformed_lines(tmp_path):
    path = tmp_path / "data.jsonl"
    path.write_text(
        json.dumps({"text": "hello", "label": "yes"}) + "\n" + "{bad json}\n",
        encoding="utf-8",
    )

    report = validate_jsonl(path, label_column="label", allowed_labels={"yes"})
    assert report.total_records == 1
    assert len(report.errors) == 1
    assert report.ok is False


def test_empty_csv_is_valid_empty_report(tmp_path):
    path = tmp_path / "empty.csv"
    path.write_text("text,label\n", encoding="utf-8")

    report = validate_csv(path)
    assert report.total_records == 0
    assert report.ok is True
