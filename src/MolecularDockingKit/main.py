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


def generate_docking_inputs(
    drugs_file: str | Path | None = None,
    prm_template: str | Path | None = None,
    output_dir: str | Path | None = None,
    molecule_lists_dir: str | Path | None = None,
) -> None:
    """
    Generates the xyz coordinates and rDock inputs for drug molecules.

    This function extracts names and SMILES for all drug molecules from a file,
    creates separate directories for docking calculations, generates xyz coordinates
    from SMILES for each drug molecule, and generates rDock input files.

    Returns:
    None.
    """

    # Extract names and SMILES for all drug molecules
    drugs_path = (
        Path(drugs_file) if drugs_file is not None else PACKAGE_DIR / "drugs.txt"
    )
    molecule_lists_path = (
        Path(molecule_lists_dir)
        if molecule_lists_dir is not None
        else PROJECT_ROOT / "moleculeLists"
    )
    mol_names, smiles = get_smiles_from_file(drugs_path, molecule_lists_path)

    # Create a separate directory for docking calculations
    docking_output_dir = (
        Path(output_dir) if output_dir is not None else PROJECT_ROOT / "rDock_inputs"
    )
    docking_output_dir.mkdir(parents=True, exist_ok=True)

    # Load a prm file template to be edited later for each molecule
    template_path = (
        Path(prm_template)
        if prm_template is not None
        else PROJECT_ROOT / "prm-template.prm"
    )
    template = template_path.read_text(encoding="utf-8")

    for i in range(len(mol_names)):
        # Create a separate directory for each drug's calculation
        molecule_dir = docking_output_dir / mol_names[i]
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
