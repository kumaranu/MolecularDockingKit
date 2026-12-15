from __future__ import annotations

from typing import TYPE_CHECKING

from PIL import Image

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


def test_rendering_parser_accepts_molecule_sheet_without_pdb(tmp_path: Path) -> None:
    args = rendering.build_parser().parse_args(
        [
            "--drugs-file",
            str(tmp_path / "drugs.txt"),
            "--molecule-sheet-output",
            str(tmp_path / "molecules.png"),
        ]
    )

    assert args.pdb is None
    assert args.drugs_file == tmp_path / "drugs.txt"
    assert args.molecule_sheet_output == tmp_path / "molecules.png"


def test_render_molecule_sheet_writes_large_grid(tmp_path: Path) -> None:
    drugs_file = tmp_path / "drugs.txt"
    output_path = tmp_path / "molecules.png"
    drugs_file.write_text(
        "name\tflag\tsmiles\nethanol\tFALSE\tCCO\nacetamide\tFALSE\tCC(N)=O\n",
        encoding="utf-8",
    )

    rendering.render_molecule_sheet(drugs_file, output_path, limit=2, columns=2)

    assert output_path.is_file()
    assert output_path.stat().st_size > 1_000
    with Image.open(output_path) as image:
        assert image.size == (1200, 520)
