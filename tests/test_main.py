from __future__ import annotations

from typing import TYPE_CHECKING

from MolecularDockingKit import main

if TYPE_CHECKING:
    from pathlib import Path


def test_generate_docking_inputs_creates_prm_and_coordinates(
    monkeypatch, tmp_path: Path
) -> None:
    project_root = tmp_path / "project"
    package_dir = tmp_path / "package"
    project_root.mkdir()
    package_dir.mkdir()
    (project_root / "prm-template.prm").write_text("name=YYYYY", encoding="utf-8")
    calls: list[tuple[str, Path]] = []

    monkeypatch.setattr(main, "PROJECT_ROOT", project_root)
    monkeypatch.setattr(main, "PACKAGE_DIR", package_dir)
    monkeypatch.setattr(
        main, "get_smiles_from_file", lambda *_args, **_kwargs: (["molecule"], ["CC"])
    )

    def record_coordinates(smiles: str, output_path: Path) -> None:
        calls.append((smiles, output_path))

    monkeypatch.setattr(main, "xyz_from_smiles", record_coordinates)

    main.generate_docking_inputs()

    molecule_dir = project_root / "rDock_inputs" / "molecule"
    assert calls == [("CC", molecule_dir / "molecule")]
    assert (molecule_dir / "molecule_rdock.prm").read_text(
        encoding="utf-8"
    ) == "name=molecule"
    report = (project_root / "moleculeLists" / "drug_properties.csv").read_text(
        encoding="utf-8"
    )
    assert "name,molecular_weight" in report
    assert "molecule," in report
