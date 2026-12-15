# Example cases

The package includes ten RCSB/PubChem configurations covering kinase,
protease, nuclear-receptor, and cyclooxygenase targets.

Install the repository locally first as described in
[Installation](installation.md).

Download them with:

```bash
python -m MolecularDockingKit.examples.cases \
  --output-dir examples/cases
```

Download one case:

```bash
python -m MolecularDockingKit.examples.cases \
  --output-dir examples/cases \
  --case EGFR-erlotinib
```

Each directory contains:

- A receptor PDB downloaded from RCSB.
- A one-drug `drugs.txt` file whose SMILES is retrieved from PubChem.

The example configuration is data, not a claim that every downloaded PDB is
validated for every docking setup. Inspect receptor chains, waters, cofactors,
and protonation before a scientific study.
