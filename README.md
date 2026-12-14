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
  entries, many with SMILES strings, including dasatinib.
- [`3sxr_dasatinib_removed.pdb`](src/MolecularDockingKit/3sxr_dasatinib_removed.pdb)
  contains the BMX kinase target from [RCSB PDB 3SXR](https://www.rcsb.org/structure/3SXR)
  with its original dasatinib ligand removed.

The intended workflow is to screen the candidate drug library against the
kinase target, rank the candidates by docking score and estimated binding
energy, and prioritize compounds for further investigation.

```mermaid
flowchart LR
    A["Drug catalog<br/>drugs.txt"] --> B["Parse names and SMILES"]
    B --> C["Generate 3D ligand conformers"]
    D["BMX kinase target<br/>3SXR, dasatinib removed"] --> E["Prepare receptor"]
    C --> F["rDock virtual screening"]
    E --> F
    F --> G["Docking scores"]
    F --> H["Ligand + protein geometries"]
    H --> I["MMFF energy calculations"]
    G --> J["Rank candidates"]
    I --> J
    J --> K["Prioritize compounds for follow-up"]
```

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
