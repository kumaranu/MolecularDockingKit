from __future__ import annotations

import argparse
import subprocess
from pathlib import Path

from rdkit import Chem
from rdkit.Chem import AllChem

from .combine import calculate_energy
from .getEnergy import calculate_binding_energy
from .main import generate_docking_inputs


def prepare_receptor(receptor_pdb: Path, receptor_mol2: Path) -> None:
    """Convert a receptor PDB to MOL2 with Open Babel."""
    receptor_mol2.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        ["babel", "-ipdb", str(receptor_pdb), "-omol2", str(receptor_mol2)], check=True
    )


def run_rdock(
    *, input_dir: Path, receptor_mol2: Path, dock_prm: Path, runs: int = 10
) -> None:
    """Run rbcavity/rbdock for every molecule directory and sort poses."""
    for molecule_dir in sorted(path for path in input_dir.iterdir() if path.is_dir()):
        molecule_name = molecule_dir.name
        prm_file = molecule_dir / f"{molecule_name}_rdock.prm"
        receptor_copy = molecule_dir / f"{molecule_name}_rdock.mol2"
        receptor_copy.write_bytes(receptor_mol2.read_bytes())
        cavity_log = molecule_dir / f"{molecule_name}_cavity.log"
        docking_log = molecule_dir / f"{molecule_name}_docking_out.log"
        docking_output = molecule_dir / f"{molecule_name}_docking_out.sd"
        sorted_output = molecule_dir / f"{molecule_name}_docking_out_sorted.sd"

        with cavity_log.open("w", encoding="utf-8") as log:
            subprocess.run(
                ["rbcavity", "-r", str(prm_file), "-W"], check=True, stdout=log
            )
        with docking_log.open("w", encoding="utf-8") as log:
            subprocess.run(
                [
                    "rbdock",
                    "-r",
                    str(prm_file),
                    "-p",
                    str(dock_prm),
                    "-n",
                    str(runs),
                    "-i",
                    str(molecule_dir / f"{molecule_name}.sd"),
                    "-o",
                    str(docking_output.with_suffix("")),
                ],
                check=True,
                stdout=log,
            )

        supplier = Chem.SDMolSupplier(str(docking_output))
        molecules = [mol for mol in supplier if mol is not None]
        molecules.sort(key=lambda mol: float(mol.GetProp("SCORE")))
        writer = Chem.SDWriter(str(sorted_output))
        try:
            for mol in molecules:
                writer.write(mol)
        finally:
            writer.close()


def extract_scores(input_dir: Path) -> list[tuple[str, float]]:
    """Read the best rDock score from every molecule directory."""
    scores: list[tuple[str, float]] = []
    for molecule_dir in sorted(path for path in input_dir.iterdir() if path.is_dir()):
        output = molecule_dir / f"{molecule_dir.name}_docking_out_sorted.sd"
        molecules = [
            mol
            for mol in Chem.SDMolSupplier(str(output))
            if mol is not None and mol.HasProp("SCORE")
        ]
        if molecules:
            scores.append((molecule_dir.name, float(molecules[0].GetProp("SCORE"))))
    return scores


def split_molecule_list(
    molecule_names: list[str], split_dir: Path, *, parts: int = 5
) -> list[Path]:
    """Split molecule names into approximately equal text files."""
    split_dir.mkdir(parents=True, exist_ok=True)
    paths: list[Path] = []
    chunk_size = (len(molecule_names) + parts - 1) // parts
    for index in range(parts):
        chunk = molecule_names[index * chunk_size : (index + 1) * chunk_size]
        path = split_dir / f"file{index:03d}.txt"
        path.write_text("\n".join(chunk), encoding="utf-8")
        paths.append(path)
    return paths


def calculate_protein_energy(receptor_pdb: Path) -> float:
    """Calculate the receptor MMFF energy for binding-energy subtraction."""
    mol = Chem.rdmolfiles.MolFromPDBFile(str(receptor_pdb))
    if mol is None:
        raise ValueError(f"Could not load enzyme PDB: {receptor_pdb}")
    mol = Chem.AddHs(mol, addCoords=True)
    result = AllChem.MMFFOptimizeMoleculeConfs(  # type: ignore[attr-defined]
        mol, maxIters=0, numThreads=0
    )
    return float(result[0][1])


def run_workflow(
    *,
    drugs_file: Path,
    receptor_pdb: Path,
    prm_template: Path,
    dock_prm: Path,
    output_dir: Path,
    molecule_lists_dir: Path,
    runs: int = 10,
    apply_drug_likeness_filter: bool = True,
) -> list[tuple[str, float]]:
    """Run preparation, docking, energy analysis, and result extraction."""
    generate_docking_inputs(
        drugs_file,
        prm_template,
        output_dir,
        molecule_lists_dir,
        apply_drug_likeness_filter,
    )
    receptor_mol2 = output_dir.parent / "receptorFile.mol2"
    prepare_receptor(receptor_pdb, receptor_mol2)
    run_rdock(
        input_dir=output_dir, receptor_mol2=receptor_mol2, dock_prm=dock_prm, runs=runs
    )
    scores = extract_scores(output_dir)
    molecule_names = [name for name, _ in scores]
    split_dir = molecule_lists_dir / "fiveSplits"
    split_paths = split_molecule_list(molecule_names, split_dir)
    for split_path in split_paths:
        calculate_energy(
            split_path.stem.removeprefix("file"),
            receptor_pdb=receptor_pdb,
            input_dir=output_dir,
            split_dir=split_dir,
        )
    protein_energy = calculate_protein_energy(receptor_pdb)
    calculate_binding_energy(molecule_names, protein_energy, input_dir=output_dir)
    return scores


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser()
    parser.add_argument("--drugs-file", type=Path, required=True)
    parser.add_argument("--receptor-pdb", type=Path, required=True)
    parser.add_argument("--prm-template", type=Path, required=True)
    parser.add_argument("--dock-prm", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, default=Path("rDock_inputs"))
    parser.add_argument("--molecule-list-dir", type=Path, default=Path("moleculeLists"))
    parser.add_argument("--runs", type=int, default=10)
    parser.add_argument("--skip-drug-likeness-filter", action="store_true")
    return parser


def main() -> None:
    args = build_parser().parse_args()
    scores = run_workflow(
        drugs_file=args.drugs_file,
        receptor_pdb=args.receptor_pdb,
        prm_template=args.prm_template,
        dock_prm=args.dock_prm,
        output_dir=args.output_dir,
        molecule_lists_dir=args.molecule_list_dir,
        runs=args.runs,
        apply_drug_likeness_filter=not args.skip_drug_likeness_filter,
    )
    output = "\n".join(f"{name} {score:.6f}" for name, score in scores)
    (args.output_dir.parent / "all_scores.txt").write_text(output, encoding="utf-8")


if __name__ == "__main__":
    main()
