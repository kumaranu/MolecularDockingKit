from __future__ import annotations

from pathlib import Path

import pytest

from MolecularDockingKit import combine


def test_load_molecules_returns_last_valid_ligand(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    ligand = object()
    enzyme = object()
    monkeypatch.setattr(
        combine.Chem,
        "SDMolSupplier",
        lambda _path: [object(), ligand],
    )
    monkeypatch.setattr(
        combine.Chem.rdmolfiles,
        "MolFromPDBFile",
        lambda _path: enzyme,
    )

    result = combine.load_molecules("ligand.sd", "enzyme.pdb")

    assert result == (ligand, enzyme)


@pytest.mark.parametrize(
    ("supplier_result", "pdb_result", "message"),
    [
        ([], object(), "No valid molecule"),
        ([object()], None, "Could not load enzyme PDB"),
    ],
)
def test_load_molecules_rejects_invalid_input(
    monkeypatch: pytest.MonkeyPatch,
    supplier_result: list[object],
    pdb_result: object | None,
    message: str,
) -> None:
    monkeypatch.setattr(
        combine.Chem,
        "SDMolSupplier",
        lambda _path: supplier_result,
    )
    monkeypatch.setattr(
        combine.Chem.rdmolfiles,
        "MolFromPDBFile",
        lambda _path: pdb_result,
    )

    with pytest.raises(ValueError, match=message):
        combine.load_molecules("ligand.sd", "enzyme.pdb")


def test_calculate_energy_uses_split_file_and_saves_results(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    project_root = tmp_path / "project"
    package_dir = tmp_path / "package"
    split_dir = project_root / "moleculeLists" / "fiveSplits"
    ligand_dir = project_root / "rDock_inputs" / "molecule"
    split_dir.mkdir(parents=True)
    ligand_dir.mkdir(parents=True)
    package_dir.mkdir()
    (split_dir / "file001.txt").write_text("molecule\n", encoding="utf-8")

    ligand = object()
    enzyme = object()
    combined = object()
    saved: list[tuple[Path, list[float]]] = []

    monkeypatch.setattr(combine, "PROJECT_ROOT", project_root)
    monkeypatch.setattr(combine, "PACKAGE_DIR", package_dir)
    monkeypatch.setattr(
        combine,
        "load_molecules",
        lambda *_args: (ligand, enzyme),
    )
    monkeypatch.setattr(combine.Chem, "CombineMols", lambda *_args: combined)
    monkeypatch.setattr(combine.Chem, "AddHs", lambda *_args, **_kwargs: combined)
    monkeypatch.setattr(combine.Chem.rdmolfiles, "MolToPDBFile", lambda *_args: None)
    monkeypatch.setattr(
        combine.AllChem,
        "MMFFOptimizeMoleculeConfs",
        lambda molecule, **_kwargs: [(0, 10.0)] if molecule is combined else [(0, 3.0)],
    )
    monkeypatch.setattr(
        combine.np,
        "savetxt",
        lambda path, values: saved.append((Path(path), values)),
    )

    combine.calculate_energy("001")

    assert saved == [(ligand_dir / "energies.txt", [10.0, 3.0])]
