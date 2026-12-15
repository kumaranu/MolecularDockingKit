# Results and interpretation

The workflow produces both a candidate shortlist and supporting descriptors.
Use the files together rather than treating one docking score as a final answer.

The workflow writes reports in the selected output directories. It does not
automatically perform experimental validation or ADMET prediction.

## Candidate report

`all_scores.txt` contains one line per successfully docked molecule:

```text
<molecule-name> <rDock-score>
```

The score is a ranking value from the selected rDock configuration. A more
negative score usually indicates a better predicted pose, but it is not an
experimental binding affinity.

## Drug-likeness report

`moleculeLists/drug_properties.csv` contains RDKit descriptors for every
parsed candidate:

- Molecular weight
- logP
- Hydrogen-bond donors
- Hydrogen-bond acceptors
- Topological polar surface area
- Rotatable bonds
- Lipinski violation count
- Lipinski-pass status

The default filter allows at most one Lipinski Rule-of-Five violation. This is
a screening aid, not proof of oral bioavailability or safety.

## Energy report

The per-molecule `energies.txt` file contains:

1. Combined ligand-and-protein MMFF energy.
2. Ligand-only MMFF energy.

The workflow subtracts the receptor energy and ligand-only energy to estimate a
binding-energy term. This estimate depends on the selected pose, receptor
preparation, protonation, and force-field settings.

## Recommended review

For each top candidate:

1. Inspect the docked pose in a molecular viewer.
2. Check interactions with the active-site residues.
3. Compare docking scores across multiple poses.
4. Review Lipinski and other medicinal-chemistry properties.
5. Check PAINS, toxicity, selectivity, and ADMET risks with suitable tools.
6. Validate promising candidates experimentally.

No docking result should be presented as a clinical, toxicological, or
experimental conclusion without additional evidence.
