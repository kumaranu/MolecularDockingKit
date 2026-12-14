from __future__ import annotations

from typing import TYPE_CHECKING

import numpy as np
import pytest

from MolecularDockingKit import getEnergy

if TYPE_CHECKING:
    from pathlib import Path


def test_calculate_energy_components() -> None:
    ligand_energy, binding_energy = getEnergy.calculate_energy_components(
        np.array([10.0, 3.0]), 2.0
    )

    assert ligand_energy == pytest.approx(7.0)
    assert binding_energy == pytest.approx(5.0)


@pytest.mark.parametrize("energies", [np.array([10.0]), np.array([10.0, 3.0, 1.0])])
def test_calculate_energy_components_requires_two_values(energies: np.ndarray) -> None:
    with pytest.raises(ValueError, match="exactly two"):
        getEnergy.calculate_energy_components(energies, 2.0)


def test_calculate_binding_energy_reads_and_reports(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(getEnergy, "PROJECT_ROOT", tmp_path)
    molecule_dir = tmp_path / "rDock_inputs" / "molecule"
    molecule_dir.mkdir(parents=True)
    np.savetxt(molecule_dir / "energies.txt", [10.0, 3.0])

    getEnergy.calculate_binding_energy(["molecule"], 2.0)

    output = capsys.readouterr().out.strip()
    fields = output.split(", ")
    assert fields[:5] == ["molecule", "10.0", "3.0", "2.0", "5.0"]
    assert float(fields[5]) == pytest.approx(3137.515)


def test_calculate_binding_energy_skips_bad_input(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(getEnergy, "PROJECT_ROOT", tmp_path)
    molecule_dir = tmp_path / "rDock_inputs" / "bad"
    molecule_dir.mkdir(parents=True)
    (molecule_dir / "energies.txt").write_text("not numeric", encoding="utf-8")

    getEnergy.calculate_binding_energy(["bad"], 2.0)

    assert "bad skipped due to error:" in capsys.readouterr().out
