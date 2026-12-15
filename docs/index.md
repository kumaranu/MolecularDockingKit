# MolecularDockingKit

MolecularDockingKit is a Python virtual-screening toolkit for preparing
small-molecule candidates, docking them against a receptor with rDock,
calculating simple MMFF energy terms, and ranking the results.

The repository is designed for reproducible computational triage. It is not a
clinical prediction tool or a substitute for experimental validation.

## Start here

- [Install from a local clone](installation.md)
- [Understand the workflow](workflow.md)
- [Interpret generated reports](results.md)
- [Download example receptor/drug cases](examples.md)
- [Run tests and quality checks](testing.md)
- [Browse the Python API](https://kumaranu.github.io/MolecularDockingKit/reference/MolecularDockingKit/workflow.html)

## What the toolkit does

1. Reads molecule names and SMILES strings from a text catalog.
2. Generates 3D ligand conformers with RDKit.
3. Applies an optional Lipinski Rule-of-Five triage.
4. Converts a receptor PDB to MOL2 with Open Babel.
5. Runs rDock for each candidate.
6. Extracts docking scores and ligand/protein geometries.
7. Calculates ligand-only and combined MMFF energies.
8. Writes ranked scores and descriptor reports.

## Scientific scope

The workflow supports candidate prioritization and method development. Docking
scores are ranking values, not experimental binding affinities. MMFF energy
terms depend on the selected pose, receptor preparation, protonation, and
force-field settings.

For a scientific conclusion, inspect poses, compare multiple candidates,
review medicinal-chemistry properties, and validate promising compounds
experimentally.

## Repository quality

- Unit, integration, and online-example tests
- Ruff linting and formatting
- Black formatting
- mypy type checking
- Pre-commit hooks
- GitHub Actions for Python 3.9 and 3.12
- Generated API documentation
