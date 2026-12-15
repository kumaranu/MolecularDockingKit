# MolecularDockingKit

MolecularDockingKit is a Python workflow for reproducible, target-agnostic
virtual screening. It combines RDKit molecule preparation, rDock docking,
Lipinski drug-likeness triage, MMFF energy analysis, and ranked result output.

[View the workflow guide](workflow.md) | [Explore example cases](examples.md)
| [Browse the API reference](https://kumaranu.github.io/MolecularDockingKit/reference/MolecularDockingKit/workflow.html)

## Why this project

The repository demonstrates a complete computational drug-discovery triage
pipeline rather than isolated helper functions:

1. Parse names and SMILES from a drug catalog.
2. Generate 3D ligand conformers with RDKit.
3. Apply a configurable Lipinski Rule-of-Five filter.
4. Prepare a receptor PDB for rDock with Open Babel.
5. Run rDock and extract docking scores.
6. Calculate ligand-only and combined MMFF energies.
7. Write a ranked shortlist and a machine-readable property report.

The workflow is target-agnostic. The bundled 3SXR BMX kinase example is a
demonstration; the same CLI accepts other receptor PDB files and drug catalogs.

## Quick start

```bash
pip install -e '.[dev]'
molecular-docking-kit \
  --drugs-file drugs.txt \
  --receptor-pdb receptor.pdb \
  --prm-template prm-template.prm \
  --dock-prm dock.prm
```

The workflow requires rDock and Open Babel executables. Use
`--skip-drug-likeness-filter` to retain every valid SMILES candidate.

## Scientific scope

This project is a computational triage tool, not a clinical or experimental
prediction. Docking scores and MMFF estimates must be interpreted together with
pose inspection, experimental validation, and later ADMET, toxicity,
selectivity, and medicinal-chemistry assessment.

## Quality and reproducibility

- Unit, integration, and online-example tests
- Ruff linting and formatting
- Black formatting
- mypy type checking
- Pre-commit hooks
- GitHub Actions for Python 3.9 and 3.12
- RCSB/PubChem example downloader

## Publication-quality molecular images

Install the optional visualization dependencies and render the protein and
active-site figures reproducibly:

```bash
pip install -e '.[visualization]'
python -m MolecularDockingKit.rendering \
  --pdb 3SXR.pdb \
  --output-dir docs/media
```

PyMOL is optional; the core docking workflow does not require it.

For the small-molecule sheet only, no PDB is needed:

```bash
python -m MolecularDockingKit.rendering \
  --drugs-file src/MolecularDockingKit/drugs.txt \
  --molecule-sheet-output docs/media/small-molecule-candidates.png \
  --molecule-limit 20 \
  --molecule-columns 5
```
