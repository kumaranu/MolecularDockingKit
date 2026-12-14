from __future__ import annotations

# pyright: reportAttributeAccessIssue=false
from pathlib import Path

from rdkit import Chem
from rdkit.Chem import AllChem


def xyz_from_smiles(smiles: str, file_name: str | Path) -> None:
    """
    Generates the xyz coordinates for molecules using SMILES.

    Parameters:
    smiles (str): The SMILES string of the molecule.
    file_name (str): The name of the output file to save the molecule coordinates.

    Returns:
    None. Saves the coordinates to a file in SD format.
    """

    # Convert SMILES to RDKit molecule object
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        raise ValueError(f"Invalid SMILES string: {smiles!r}")

    # Add hydrogen atoms to the molecule
    mol = Chem.AddHs(mol)

    # Embed the molecule and optimize using the MMFF force field
    if (
        AllChem.EmbedMolecule(mol, useRandomCoords=True)  # type: ignore[attr-defined]
        != 0
    ):
        raise ValueError(f"Could not embed molecule: {smiles!r}")
    if (
        AllChem.MMFFOptimizeMolecule(mol, maxIters=20)  # type: ignore[attr-defined]
        != 0
    ):
        raise ValueError(f"Could not optimize molecule: {smiles!r}")

    # Write the molecule to an SD file
    output_path = Path(file_name).with_suffix(".sd")
    writer = Chem.rdmolfiles.SDWriter(str(output_path))
    try:
        writer.write(mol)
    finally:
        writer.close()
