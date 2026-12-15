# Testing and quality checks

Run the test suite from the repository root:

```bash
pytest -q
```

The suite includes unit tests, an integrated Python docking-flow test, and
RCSB/PubChem example checks. The full rDock executable workflow is not run in
CI because rDock and Open Babel are external tools.

## Quality checks

```bash
ruff check src tests
ruff format --check src tests
black --check src tests
mypy src tests
```

Install development dependencies before running these commands:

```bash
python -m pip install -e '.[dev]'
```

## Pre-commit

Install the repository hook:

```bash
pre-commit install
```

Run all configured hooks manually:

```bash
pre-commit run --all-files
```

The hook blocks commits containing failing Ruff, formatting, or whitespace
checks.
