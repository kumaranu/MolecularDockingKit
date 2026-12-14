from __future__ import annotations

# pyright: reportAttributeAccessIssue=false
from pathlib import Path

import numpy as np
from rdkit import Chem
from rdkit.Chem import AllChem

enzyme_file = (
    Path(__file__).resolve().parents[1]
    / "src"
    / "MolecularDockingKit"
    / "3sxr_dasatinib_removed.pdb"
)
m = Chem.rdmolfiles.MolFromPDBFile(str(enzyme_file))
if m is None:
    raise ValueError(f"Could not load enzyme PDB: {enzyme_file}")
m = Chem.AddHs(m, addCoords=True)
res = AllChem.MMFFOptimizeMoleculeConfs(m, maxIters=0, numThreads=0)
np.savetxt(Path(__file__).resolve().parent / "energies.txt", [res[0][1]])

