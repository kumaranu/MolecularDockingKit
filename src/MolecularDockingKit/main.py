from __future__ import annotations

from pathlib import Path

try:
    from .drug_properties import DrugProperties, filter_drug_candidates
    from .getSmilesFromFile import get_smiles_from_file
    from .xyzFromSmiles import xyz_from_smiles
except ImportError:
    from drug_properties import (  # type: ignore[no-redef]
        DrugProperties,
        filter_drug_candidates,
    )
    from getSmilesFromFile import get_smiles_from_file  # type: ignore[no-redef]
    from xyzFromSmiles import xyz_from_smiles  # type: ignore[no-redef]


PROJECT_ROOT = Path(__file__).resolve().parents[2]
PACKAGE_DIR = Path(__file__).resolve().parent


def generate_docking_inputs(
    drugs_file: str | Path | None = None,
    prm_template: str | Path | None = None,
    output_dir: str | Path | None = None,
    molecule_lists_dir: str | Path | None = None,
    apply_drug_likeness_filter: bool = True,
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
    all_names, smiles = get_smiles_from_file(drugs_path, molecule_lists_path)
    mol_names = all_names
    properties: list[DrugProperties] = []
    if apply_drug_likeness_filter:
        mol_names, smiles, properties = filter_drug_candidates(mol_names, smiles)
        molecule_lists_path.mkdir(parents=True, exist_ok=True)
        write_drug_properties_report(
            molecule_lists_path / "drug_properties.csv", all_names, properties
        )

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

    for name, candidate_smiles in zip(mol_names, smiles):
        # Create a separate directory for each drug's calculation
        molecule_dir = docking_output_dir / name
        molecule_dir.mkdir(exist_ok=True)

        # Generate xyz coordinates from SMILES for the drug molecule
        # and write to a file in the sdf format
        xyz_from_smiles(candidate_smiles, molecule_dir / name)

        # Generate prm file using the loaded template
        prm_content = template.replace("YYYYY", name)
        (molecule_dir / f"{name}_rdock.prm").write_text(prm_content, encoding="utf-8")


def write_drug_properties_report(
    output_path: Path, names: list[str], properties: list[DrugProperties]
) -> None:
    """Write molecule descriptors and Lipinski-pass status as CSV."""
    report_lines = [
        (
            "name,molecular_weight,logp,hbd,hba,tpsa,rotatable_bonds,"
            "lipinski_violations,passes_lipinski"
        )
    ]
    report_lines.extend(
        f"{name},{prop.molecular_weight:.3f},{prop.logp:.3f},"
        f"{prop.hbd},{prop.hba},{prop.tpsa:.3f},"
        f"{prop.rotatable_bonds},{prop.lipinski_violations},"
        f"{prop.passes_lipinski}"
        for name, prop in zip(names, properties)
    )
    output_path.write_text("\n".join(report_lines), encoding="utf-8")


if __name__ == "__main__":
    generate_docking_inputs()
