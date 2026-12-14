from __future__ import annotations

from pathlib import Path

import pytest

from MolecularDockingKit.getSmilesFromFile import get_smiles_from_file


def test_get_smiles_from_file_preserves_working_directory(tmp_path: Path) -> None:
    input_path = tmp_path / "drugs.txt"
    output_dir = tmp_path / "moleculeLists"
    input_path.write_text(
        "name smiles\n"
        "molecule 1 CC\n"
        "molecule/2 2 O\n"
        "ignored TRUE\n",
        encoding="utf-8",
    )
    original_cwd = Path.cwd()

    names, smiles = get_smiles_from_file(input_path, output_dir)

    assert names == ["molecule", "molecule-2"]
    assert smiles == ["CC", "O"]
    assert Path.cwd() == original_cwd
    assert (output_dir / "fileList.txt").read_text(encoding="utf-8") == (
        "molecule\nmolecule-2"
    )


def test_get_smiles_from_file_rejects_malformed_entry(tmp_path: Path) -> None:
    input_path = tmp_path / "drugs.txt"
    input_path.write_text("name smiles\nmalformed\n", encoding="utf-8")

    with pytest.raises(ValueError, match="Malformed molecule entry"):
        get_smiles_from_file(input_path, tmp_path / "moleculeLists")
