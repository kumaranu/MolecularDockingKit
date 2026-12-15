# MolecularDockingKit

MolecularDockingKit is a Python tool designed for molecular docking computations. It provides a simple and efficient way to perform docking simulations and analyze the results.

**[Read the full documentation and API reference](https://kumaranu.github.io/MolecularDockingKit/)**

## Installation

MolecularDockingKit is not currently published on PyPI. Clone this repository
and install it locally from the repository root:

```bash
git clone https://github.com/kumaranu/MolecularDockingKit.git
cd MolecularDockingKit
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e '.[dev]'
```

The core workflow requires rDock and Open Babel executables on `PATH`.
`prm-template.prm` and `dock.prm` are user-provided rDock parameter files.

See the [installation guide](https://kumaranu.github.io/MolecularDockingKit/installation.html)
for optional extras and verification commands.

## Scientific portfolio highlights

This repository demonstrates the capabilities expected in a senior
computational-chemistry or MLCS role:

- **Chemistry data enablement:** structured RCSB/PubChem example data and a
  reproducible downloader.
- **Cheminformatics:** RDKit SMILES parsing, 3D conformers, descriptors,
  Lipinski triage, similarity-ready molecular representations.
- **Virtual screening:** target-agnostic rDock workflow with configurable
  receptor, ligand catalog, templates, and pose count.
- **Scientific software:** Python CLI, tests, type checks, linting, pre-commit,
  CI, generated API docs, and GitHub Pages deployment.
- **Scientific communication:** protein, active-site, molecule, and workflow
  images with clear limitations and interpretation guidance.

### Recreate the molecular images

The protein and active-site images are generated reproducibly with PyMOL:

```bash
pip install -e '.[visualization]'
python -m MolecularDockingKit.rendering \
  --pdb 3SXR.pdb \
  --output-dir docs/media
```

The command renders the ribbon protein and a labeled active-site close-up.
The source PDB should contain the co-crystal ligand for the active-site image.

To generate only the small-molecule candidate sheet, no PDB is required:

```bash
python -m MolecularDockingKit.rendering \
  --drugs-file src/MolecularDockingKit/drugs.txt \
  --molecule-sheet-output docs/media/small-molecule-candidates.png \
  --molecule-limit 20 \
  --molecule-columns 5
```

The current project intentionally separates docking from clinical claims.
The next scientific milestone is a validated redocking benchmark with RMSD,
pose success rate, and known-active enrichment.

## Overview

The repository contains scripts and supplementary files necessary for running molecular docking simulations and analyzing the output data. Below is a brief overview of the main components:

- **Main Script**: `MolecularDockingKit.workflow`
- **Supplementary Scripts**:
  - `main.py`
  - `getSmilesFromFile.py`
  - `xyzFromSmiles.py`
  - `combine.py`
  - `getEnergy.py`

## Real-world example: virtual screening against a kinase

The repository includes a real-world virtual screening case rather than only a
toy example:

- [`drugs.txt`](src/MolecularDockingKit/drugs.txt) contains 1,691 generic drug
  entries, with 1,564 rows containing SMILES strings. The image shows a
  representative subset: Abacavir, Acamprosate, Acetaminophen, and dasatinib.
- [`3sxr_dasatinib_removed.pdb`](src/MolecularDockingKit/3sxr_dasatinib_removed.pdb)
  contains the BMX kinase target from [RCSB PDB 3SXR](https://www.rcsb.org/structure/3SXR)
  with its original dasatinib ligand removed.

The intended workflow is to screen the candidate drug library against the
kinase target, rank the candidates by docking score and estimated binding
energy, and prioritize compounds for further investigation.

<table>
  <tr>
    <td width="50%" align="center">
      <img src="docs/media/virtual-screening-preparation.svg" alt="Prepare and dock workflow">
    </td>
    <td width="50%" align="center">
      <img src="docs/media/virtual-screening-analysis.svg" alt="Analyze and prioritize workflow">
    </td>
  </tr>
</table>

### Drug-likeness triage

The workflow now includes a lightweight, RDKit-based Lipinski triage stage
before docking. It calculates molecular weight, logP, hydrogen-bond donors,
hydrogen-bond acceptors, TPSA, and rotatable bonds, then allows at most one
Lipinski Rule-of-Five violation.

The report is written to `moleculeLists/drug_properties.csv`. This is a
filtering aid, not an ADMET or toxicity prediction. A complete drug-discovery
pipeline would additionally need:

- ADMET and pharmacokinetic prediction
- Off-target and selectivity assessment
- Toxicity and PAINS alerts
- Synthetic accessibility and medicinal-chemistry review
- Experimental validation

These later stages require either external models/databases or experimental
data and are not represented as facts by the current docking scores.

### 3D target image

The image below is a ribbon-style static 3D projection of the 3SXR BMX kinase.
Blue sections are helices, green sections are beta sheets, gray sections are
loops, and the orange marker shows the ATP-binding pocket. The bundled PDB has
the original dasatinib ligand removed.

![Ribbon-style 3D BMX kinase from 3SXR](docs/media/bmx-kinase-3d.png)

### Active-site close-up

The close-up uses the original 3SXR co-crystal structure to show dasatinib in
the ATP-binding cleft. The 13 chain-A pocket residues shown here come from the
PDB `SITE` record:

- **Thr489** is the gatekeeper residue that helps control access to the pocket.
- **Met490** is a hinge-region residue involved in the kinase's ligand-binding
  interface.
- **Lys445** is a conserved catalytic lysine that helps position ATP and
  ATP-competitive ligands.
- **Phe555** contributes a hydrophobic part of the pocket.

![Zoomed 3D active-site details for 3SXR BMX kinase](docs/media/bmx-active-site-zoom.png)

### Small-molecule candidate sheet

The catalog can supply a large library of small-molecule candidates. This sheet
shows 20 representatives as 2D structures generated directly from the bundled
SMILES strings.

![20 small-molecule candidates from drugs.txt](docs/media/small-molecule-candidates.png)

This example is a computational triage workflow, not proof that a top-ranked
compound is active. Experimental validation is still required. The Python
workflow additionally requires rDock, Open Babel, and rDock parameter templates
(`prm-template.prm` and `dock.prm`).

## Usage

To use MolecularDockingKit, follow these steps:

1. Prepare input files:
   - Create a `drugs.txt` file containing molecule names and SMILES strings.
   - Obtain a receptor PDB file for the protein target.
   - Provide `prm-template.prm` and `dock.prm` rDock parameter files.

2. Run the Python workflow:

   ```bash
   molecular-docking-kit \
     --drugs-file drugs.txt \
     --receptor-pdb 3sxr_dasatinib_removed.pdb \
     --prm-template prm-template.prm \
     --dock-prm dock.prm
   ```

3. The workflow converts the receptor, prepares ligand inputs, runs rDock,
   extracts scores, calculates energies, and writes `all_scores.txt`.
   Add `--skip-drug-likeness-filter` to keep every valid SMILES candidate.

## Additional online examples

The package includes ten RCSB/PubChem example configurations in
[`cases.json`](src/MolecularDockingKit/examples/cases.json). Each case pairs a
PDB protein structure with a PubChem drug identifier and SMILES.

Download all ten example directories with:

```bash
python -m MolecularDockingKit.examples.cases --output-dir examples/cases
```

The downloader writes each case's receptor PDB and a one-drug `drugs.txt` file.

## Contributing

Contributions to MolecularDockingKit are welcome! If you encounter any issues or have suggestions for improvement, please feel free to open an issue or submit a pull request.

## License

This project is licensed under the [BSD 3-Clause License](LICENSE.md).

## Author
Anup Kumar
