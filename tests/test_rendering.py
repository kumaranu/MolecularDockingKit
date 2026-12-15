from __future__ import annotations

from typing import TYPE_CHECKING

import MolecularDockingKit.rendering as rendering

if TYPE_CHECKING:
    from pathlib import Path


def test_rendering_parser_accepts_pdb_and_output(tmp_path: Path) -> None:
    args = rendering.build_parser().parse_args(
        [
            "--pdb",
            str(tmp_path / "complex.pdb"),
            "--output-dir",
            str(tmp_path / "images"),
            "--ligand-residue",
            "LIG",
            "--chain",
            "B",
            "--pocket-radius",
            "6",
            "--protein-output",
            "protein.png",
            "--active-site-output",
            "active.png",
        ]
    )

    assert args.pdb == tmp_path / "complex.pdb"
    assert args.output_dir == tmp_path / "images"
    assert args.ligand_residue == "LIG"
    assert args.chain == "B"
    assert args.pocket_radius == 6
    assert args.protein_output == "protein.png"
    assert args.active_site_output == "active.png"
