"""Command-line interface for LabelLint."""

import json
from pathlib import Path
from typing import Optional

import typer

from .core import validate_csv, validate_jsonl

app = typer.Typer(help="Check CSV and JSONL datasets for common quality problems.")


@app.command()
def check(
    file: Path = typer.Argument(..., exists=True, readable=True, help="CSV or JSONL file."),
    label_column: Optional[str] = typer.Option(None, "--label-column", help="Name of the label field."),
    allowed_labels: Optional[str] = typer.Option(
        None, "--allowed-labels", help="Comma-separated allowed label values."
    ),
    output: Optional[Path] = typer.Option(None, "--output", help="Write JSON report to this path."),
) -> None:
    """Validate a dataset and print a JSON report."""
    suffix = file.suffix.lower()
    allowed = (
        {item.strip() for item in allowed_labels.split(",") if item.strip()}
        if allowed_labels
        else None
    )

    if suffix == ".csv":
        report = validate_csv(file, label_column=label_column, allowed_labels=allowed)
    elif suffix in {".jsonl", ".ndjson"}:
        report = validate_jsonl(file, label_column=label_column, allowed_labels=allowed)
    else:
        typer.echo("Unsupported file type. Use .csv, .jsonl, or .ndjson.", err=True)
        raise typer.Exit(code=2)

    rendered = json.dumps(report.to_dict(), indent=2, ensure_ascii=False)
    typer.echo(rendered)
    if output:
        output.write_text(rendered + "\n", encoding="utf-8")
    if not report.ok:
        raise typer.Exit(code=1)


if __name__ == "__main__":
    app()
