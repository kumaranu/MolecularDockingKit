from __future__ import annotations

from typing import TYPE_CHECKING

from MolecularDockingKit import workflow

if TYPE_CHECKING:
    from pathlib import Path


def test_split_molecule_list_creates_five_files(tmp_path: Path) -> None:
    split_dir = tmp_path / "fiveSplits"

    paths = workflow.split_molecule_list(
        ["one", "two", "three", "four", "five", "six"], split_dir
    )

    assert len(paths) == 5
    assert [path.read_text(encoding="utf-8") for path in paths] == [
        "one\ntwo",
        "three\nfour",
        "five\nsix",
        "",
        "",
    ]


def test_run_workflow_uses_parameterized_paths(monkeypatch, tmp_path: Path) -> None:
    calls: list[tuple[str, object]] = []
    drugs_file = tmp_path / "drugs.txt"
    receptor_pdb = tmp_path / "receptor.pdb"
    prm_template = tmp_path / "template.prm"
    dock_prm = tmp_path / "dock.prm"
    output_dir = tmp_path / "rDock_inputs"
    molecule_lists_dir = tmp_path / "moleculeLists"

    monkeypatch.setattr(
        workflow,
        "generate_docking_inputs",
        lambda *args: calls.append(("generate", args)),
    )
    monkeypatch.setattr(
        workflow, "prepare_receptor", lambda *args: calls.append(("prepare", args))
    )
    monkeypatch.setattr(
        workflow, "run_rdock", lambda **kwargs: calls.append(("rdock", kwargs))
    )
    monkeypatch.setattr(workflow, "extract_scores", lambda _path: [("molecule", -8.0)])
    split_path = tmp_path / "file000.txt"
    monkeypatch.setattr(
        workflow, "split_molecule_list", lambda *_args, **_kwargs: [split_path]
    )
    monkeypatch.setattr(
        workflow,
        "calculate_energy",
        lambda *args, **kwargs: calls.append(("energy", (args, kwargs))),
    )
    monkeypatch.setattr(workflow, "calculate_protein_energy", lambda _path: 10.0)
    monkeypatch.setattr(
        workflow,
        "calculate_binding_energy",
        lambda *args, **kwargs: calls.append(("binding", (args, kwargs))),
    )

    scores = workflow.run_workflow(
        drugs_file=drugs_file,
        receptor_pdb=receptor_pdb,
        prm_template=prm_template,
        dock_prm=dock_prm,
        output_dir=output_dir,
        molecule_lists_dir=molecule_lists_dir,
    )

    assert scores == [("molecule", -8.0)]
    assert calls[0] == (
        "generate",
        (drugs_file, prm_template, output_dir, molecule_lists_dir, True),
    )
    assert calls[-2][0] == "energy"
    energy_call = calls[-2][1]
    assert isinstance(energy_call, tuple)
    assert energy_call[0] == ("000",)
