from __future__ import annotations

# pyright: reportAttributeAccessIssue=false
import sys
from pathlib import Path

import numpy as np
from rdkit import Chem
from rdkit.Chem import AllChem

PROJECT_ROOT = Path(__file__).resolve().parents[2]
PACKAGE_DIR = Path(__file__).resolve().parent


def calculate_energy(
    file_index: str,
    *,
    receptor_pdb: str | Path | None = None,
    input_dir: str | Path | None = None,
    split_dir: str | Path | None = None,
) -> None:
    """
    Perform energy calculations for a list of drugs specified in the file indexed by `file_index`.

    Args:
        file_index (str): Index of the file containing the list of drugs.

    Returns:
        None
    """
    split_path = (
        Path(split_dir)
        if split_dir is not None
        else PROJECT_ROOT / "moleculeLists" / "fiveSplits"
    )
    mol_list_path = split_path / f"file{file_index}.txt"
    mol_list = [
        molecule.strip()
        for molecule in mol_list_path.read_text(encoding="utf-8").splitlines()
        if molecule.strip()
    ]
    enzyme_file = (
        Path(receptor_pdb)
        if receptor_pdb is not None
        else PACKAGE_DIR / "3sxr_dasatinib_removed.pdb"
    )
    docking_input_dir = (
        Path(input_dir) if input_dir is not None else PROJECT_ROOT / "rDock_inputs"
    )

    for ligand_name in mol_list:
        ligand_dir = docking_input_dir / ligand_name
        m1, m2 = load_molecules(
            ligand_dir / f"{ligand_name}_docking_out_sorted.sd", enzyme_file
        )

        # Generate the ligand + protein geometry
        combo = Chem.CombineMols(m1, m2)
        combo = Chem.AddHs(combo, addCoords=True)
        Chem.rdmolfiles.MolToPDBFile(combo, str(ligand_dir / "combo.pdb"))

        # Calculate the energy for the (ligand + protein) geometry
        res = AllChem.MMFFOptimizeMoleculeConfs(  # type: ignore[attr-defined]
            combo, maxIters=0, numThreads=0
        )

        # Calculate the energies for the ligand only geometry
        res1 = AllChem.MMFFOptimizeMoleculeConfs(  # type: ignore[attr-defined]
            m1, maxIters=0, numThreads=0
        )

        # Save the combined and ligand-only energies in a file
        np.savetxt(ligand_dir / "energies.txt", [res[0][1], res1[0][1]])


def load_molecules(
    ligand_file: str | Path, enzyme_file: str | Path
) -> tuple[Chem.Mol, Chem.Mol]:
    """
    Load ligand and enzyme molecules from SD and PDB files, respectively.

    Args:
        ligand_name (str): Name of the ligand molecule.
        enzyme_file (str): Path to the enzyme PDB file.

    Returns:
        Tuple containing the ligand and enzyme molecules.
    """
    suppl = Chem.SDMolSupplier(str(ligand_file))
    mols = list(suppl)
    if not mols or mols[-1] is None:
        raise ValueError(f"No valid molecule found in {ligand_file}")
    m1 = mols[-1]
    m2 = Chem.rdmolfiles.MolFromPDBFile(str(enzyme_file))
    if m2 is None:
        raise ValueError(f"Could not load enzyme PDB: {enzyme_file}")
    return m1, m2


# Example usage
if __name__ == "__main__":
    file_index = sys.argv[1]
    calculate_energy(file_index)
