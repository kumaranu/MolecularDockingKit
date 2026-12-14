from __future__ import annotations

# pyright: reportAttributeAccessIssue=false
import argparse
from pathlib import Path

import numpy as np
from rdkit import Chem
from rdkit.Chem import AllChem

def calculate_protein_energy(receptor_pdb: str | Path) -> float:
    enzyme_file = Path(receptor_pdb)
    mol = Chem.rdmolfiles.MolFromPDBFile(str(enzyme_file))
    if mol is None:
        raise ValueError(f"Could not load enzyme PDB: {enzyme_file}")
    mol = Chem.AddHs(mol, addCoords=True)
    result = AllChem.MMFFOptimizeMoleculeConfs(mol, maxIters=0, numThreads=0)
    return float(result[0][1])


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--receptor-pdb", required=True)
    parser.add_argument("--output", default="energies.txt")
    args = parser.parse_args()
    np.savetxt(args.output, [calculate_protein_energy(args.receptor_pdb)])


if __name__ == "__main__":
    main()
