# Contributing to LabelLint

Thanks for considering a contribution.

## Before opening a pull request

1. Open an issue for significant changes so the approach can be discussed.
2. Keep changes focused and explain the user problem they solve.
3. Add or update tests.
4. Run `pytest` and `ruff check .`.
5. Update documentation when behaviour or CLI options change.

## Development setup

```bash
python -m pip install -e ".[dev]"
pytest
ruff check .
```

## Pull request checklist

- [ ] The change is focused and documented.
- [ ] Tests cover the change.
- [ ] Existing tests pass.
- [ ] No private or sensitive dataset examples are included.
