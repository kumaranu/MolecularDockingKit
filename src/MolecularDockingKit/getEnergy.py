from __future__ import annotations

from pathlib import Path

import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def calculate_binding_energy(
    mol_list: list[str], protein_energy: float, *, input_dir: str | Path | None = None
) -> None:
    """
    Extracts the energies for the three components required in the binding energy calculations,
    which are (protein + ligand), protein, and ligand energies. It calculates the binding energies
    for all the drug molecules and prints them in kcal/mol.

    Args:
        mol_list (list[str]): List of molecules.
        protein_energy (float): Energy of the protein component.

    Returns:
        None
    """
    docking_input_dir = (
        Path(input_dir) if input_dir is not None else PROJECT_ROOT / "rDock_inputs"
    )
    for mol in mol_list:
        try:
            e_combined = np.loadtxt(docking_input_dir / mol / "energies.txt")
            _, binding_energy = calculate_energy_components(e_combined, protein_energy)
            print(  # noqa: T201
                f"{mol}, {e_combined[0]}, {e_combined[1]}, {protein_energy}, "
                f"{binding_energy}, {binding_energy * 627.503}"
            )
        except (OSError, IndexError, ValueError) as e:
            print(f"{mol} skipped due to error: {e}")  # noqa: T201


def calculate_energy_components(
    e_combined: np.ndarray, e_protein: float
) -> tuple[float, float]:
    """
    Calculates the energy of the ligand and binding energy.

    Args:
        e_combined (np.ndarray): Array containing energies for (protein + ligand).
        e_protein (float): Energy of the protein component.

    Returns:
        Tuple containing ligand energy and binding energy.
    """
    if e_combined.size != 2:
        raise ValueError("Expected exactly two combined energies")
    ligand_energy = e_combined[0] - e_combined[1]
    binding_energy = ligand_energy - e_protein
    return ligand_energy, binding_energy


# Example usage
if __name__ == "__main__":
    molList = ["mol1", "mol2"]  # Example list of molecules
    proteinEnergy = 10.0  # Example protein energy
    calculate_binding_energy(molList, proteinEnergy)
