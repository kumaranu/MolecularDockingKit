# MolecularDockingKit

MolecularDockingKit is a Python tool designed for molecular docking computations. It provides a simple and efficient way to perform docking simulations and analyze the results.

## Overview

The repository contains scripts and supplementary files necessary for running molecular docking simulations and analyzing the output data. Below is a brief overview of the main components:

- **Main Script**: `make.bash`
- **Supplementary Scripts**:
  - `main.py`
  - `getSmilesFromFile.py`
  - `xyzFromSmiles.py`
  - `getScores.tcsh`
  - `call_combine.tcsh`
  - `combine.py`
  - `run.slurm` (inside the `energy_protein` directory)
  - `getEnergy.py`
  - `run_template.slurm`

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

![MolecularDockingKit real-world virtual screening workflow](docs/media/virtual-screening-workflow.svg)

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
compound is active. Experimental validation is still required. The full
`make.bash` workflow additionally requires rDock, Open Babel, rDock parameter
templates (`prm-template.prm` and `dock.prm`), and, for the parallel energy
stage, a SLURM environment.

## Usage

To use MolecularDockingKit, follow these steps:

1. Prepare input files:
   - Create a `drugs.txt` file containing initial data.
   - Obtain a `3sxr_dasatinib_removed.pdb` file representing the protein without dasatinib.
   - Set up a directory named `energy_protein` with a `run.py` script for submitting protein jobs.
   - Provide a template file named `prm-template.prm` for the prm input file used in docking calculations.

2. Execute the main script `make.bash` to initiate the docking computations.

3. Follow the instructions provided in the comments of each script to understand their specific functions and requirements.

## Contributing

Contributions to MolecularDockingKit are welcome! If you encounter any issues or have suggestions for improvement, please feel free to open an issue or submit a pull request.

## License

This project is licensed under the [MIT License](LICENSE).

## Author
Anup Kumar
