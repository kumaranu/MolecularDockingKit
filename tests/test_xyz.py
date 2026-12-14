from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from MolecularDockingKit import xyzFromSmiles

if TYPE_CHECKING:
    from pathlib import Path


def test_xyz_from_smiles_writes_sd_file(tmp_path: Path) -> None:
    output_path = tmp_path / "water"

    xyzFromSmiles.xyz_from_smiles("O", output_path)

    assert output_path.with_suffix(".sd").is_file()


def test_xyz_from_smiles_rejects_invalid_smiles(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="Invalid SMILES"):
        xyzFromSmiles.xyz_from_smiles("not-a-smiles", tmp_path / "invalid")


@pytest.mark.parametrize(
    ("embed_result", "optimize_result", "message"),
    [(-1, 0, "Could not embed"), (0, -1, "Could not optimize")],
)
def test_xyz_from_smiles_rejects_geometry_failures(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    embed_result: int,
    optimize_result: int,
    message: str,
) -> None:
    monkeypatch.setattr(
        xyzFromSmiles.AllChem, "EmbedMolecule", lambda *_args, **_kwargs: embed_result
    )
    monkeypatch.setattr(
        xyzFromSmiles.AllChem,
        "MMFFOptimizeMolecule",
        lambda *_args, **_kwargs: optimize_result,
    )

    with pytest.raises(ValueError, match=message):
        xyzFromSmiles.xyz_from_smiles("O", tmp_path / "failure")
