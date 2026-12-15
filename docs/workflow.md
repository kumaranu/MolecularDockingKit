# Workflow guide

The Python CLI provides the complete virtual-screening workflow:

```text
Drug catalog + receptor PDB
        |
        v
Parse SMILES / prepare receptor
        |
        v
Lipinski drug-likeness triage
        |
        v
rDock virtual screening
        |
        v
Scores + ligand/protein geometries
        |
        v
MMFF energy estimate
        |
        v
Ranked candidate shortlist
```

The CLI is installed from a local clone; the package is not yet on PyPI. See
[Installation](installation.md).

## Inputs

- `--drugs-file`: tab-separated names and SMILES.
- `--receptor-pdb`: receptor structure without the ligand to be screened.
- `--prm-template`: rDock molecule-specific parameter template.
- `--dock-prm`: general rDock parameter file.
- `--output-dir`: generated docking directories.
- `--molecule-list-dir`: split-list and property-report directory.
- `--runs`: rDock poses per candidate.
- `--skip-drug-likeness-filter`: retain every valid SMILES candidate.

## Outputs

- Per-molecule SD coordinates and rDock parameter files.
- Sorted rDock docking poses and scores.
- Combined ligand/protein PDB geometry.
- `energies.txt` for combined and ligand-only energies.
- `moleculeLists/drug_properties.csv` with RDKit descriptors.
- `all_scores.txt` with ranked docking scores.

The workflow requires `babel`, `rbcavity`, and `rbdock` on `PATH`. It also
requires user-provided rDock parameter files.

For a detailed explanation of report fields and scientific interpretation,
see the [results guide](results.md).

## Interpretation

Docking scores rank poses within the selected force-field and receptor
configuration. They are not experimental binding affinities. MMFF estimates
also require careful interpretation and should be considered alongside pose
inspection and experimental validation.
