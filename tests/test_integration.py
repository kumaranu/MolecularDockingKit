from __future__ import annotations

from shutil import copyfile
from typing import TYPE_CHECKING

import pytest

from MolecularDockingKit import combine, getEnergy, main

if TYPE_CHECKING:
    from pathlib import Path


def test_python_docking_pipeline(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    project_root = tmp_path / "project"
    package_dir = tmp_path / "package"
    project_root.mkdir()
    package_dir.mkdir()
    (package_dir / "drugs.txt").write_text("name smiles\nwater 1 O\n", encoding="utf-8")
    (project_root / "prm-template.prm").write_text("name=YYYYY", encoding="utf-8")
    (package_dir / "3sxr_dasatinib_removed.pdb").write_text(
        "ATOM      1  C1  UNK A   1       0.000   0.000   0.000  "
        "1.00  0.00           C  \nEND\n",
        encoding="utf-8",
    )

    monkeypatch.setattr(main, "PROJECT_ROOT", project_root)
    monkeypatch.setattr(main, "PACKAGE_DIR", package_dir)
    main.generate_docking_inputs()

    molecule_dir = project_root / "rDock_inputs" / "water"
    copyfile(molecule_dir / "water.sd", molecule_dir / "water_docking_out_sorted.sd")
    split_dir = project_root / "moleculeLists" / "fiveSplits"
    split_dir.mkdir(parents=True)
    (split_dir / "file000.txt").write_text("water\n", encoding="utf-8")

    monkeypatch.setattr(combine, "PROJECT_ROOT", project_root)
    monkeypatch.setattr(combine, "PACKAGE_DIR", package_dir)
    energies = iter([10.0, 3.0])
    monkeypatch.setattr(
        combine.AllChem,
        "MMFFOptimizeMoleculeConfs",
        lambda *_args, **_kwargs: [(0, next(energies))],
    )
    combine.calculate_energy("000")

    monkeypatch.setattr(getEnergy, "PROJECT_ROOT", project_root)
    getEnergy.calculate_binding_energy(["water"], 2.0)

    output = capsys.readouterr().out.strip().split(", ")
    assert output[:5] == ["water", "10.0", "3.0", "2.0", "5.0"]
    assert float(output[5]) == pytest.approx(3137.515)
    assert (project_root / "moleculeLists" / "fileList.txt").read_text(
        encoding="utf-8"
    ) == "water"
    assert (molecule_dir / "water_rdock.prm").read_text(
        encoding="utf-8"
    ) == "name=water"
    assert (molecule_dir / "combo.pdb").is_file()
    assert (molecule_dir / "energies.txt").is_file()
