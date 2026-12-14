from __future__ import annotations

from pathlib import Path

try:
    from .getSmilesFromFile import get_smiles_from_file
    from .xyzFromSmiles import xyz_from_smiles
except ImportError:
    from getSmilesFromFile import get_smiles_from_file  # type: ignore[no-redef]
    from xyzFromSmiles import xyz_from_smiles  # type: ignore[no-redef]


PROJECT_ROOT = Path(__file__).resolve().parents[2]
PACKAGE_DIR = Path(__file__).resolve().parent


def generate_docking_inputs() -> None:
    """
    Generates the xyz coordinates and rDock inputs for drug molecules.

    This function extracts names and SMILES for all drug molecules from a file,
    creates separate directories for docking calculations, generates xyz coordinates
    from SMILES for each drug molecule, and generates rDock input files.

    Returns:
    None.
    """

    # Extract names and SMILES for all drug molecules
    mol_names, smiles = get_smiles_from_file(
        PACKAGE_DIR / "drugs.txt", PROJECT_ROOT / "moleculeLists"
    )

    # Create a separate directory for docking calculations
    output_dir = PROJECT_ROOT / "rDock_inputs"
    output_dir.mkdir(exist_ok=True)

    # Load a prm file template to be edited later for each molecule
    template = (PROJECT_ROOT / "prm-template.prm").read_text(encoding="utf-8")

    for i in range(len(mol_names)):
        # Create a separate directory for each drug's calculation
        molecule_dir = output_dir / mol_names[i]
        molecule_dir.mkdir(exist_ok=True)

        # Generate xyz coordinates from SMILES for the drug molecule
        # and write to a file in the sdf format
        xyz_from_smiles(smiles[i], molecule_dir / mol_names[i])

        # Generate prm file using the loaded template
        prm_content = template.replace("YYYYY", mol_names[i])
        (molecule_dir / f"{mol_names[i]}_rdock.prm").write_text(
            prm_content, encoding="utf-8"
        )


if __name__ == "__main__":
    generate_docking_inputs()
