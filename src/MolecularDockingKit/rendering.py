from __future__ import annotations

import argparse
from pathlib import Path


def render_molecule_sheet(
    drugs_file: str | Path,
    output_path: str | Path,
    *,
    limit: int = 20,
    columns: int = 5,
) -> None:
    """Render a clear 2D sheet of valid small-molecule candidates."""
    from PIL import Image, ImageChops, ImageDraw, ImageFont, ImageOps  # noqa: PLC0415
    from rdkit import Chem  # noqa: PLC0415
    from rdkit.Chem import Draw  # noqa: PLC0415

    if limit <= 0 or columns <= 0:
        raise ValueError("limit and columns must be positive")

    candidates: list[tuple[str, Chem.Mol]] = []
    for line in Path(drugs_file).read_text(encoding="utf-8").splitlines()[1:]:
        parts = line.split()
        if len(parts) != 3 or parts[-1] in {"TRUE", "FALSE"}:
            continue
        mol = Chem.MolFromSmiles(parts[-1])
        if mol is not None:
            candidates.append((parts[0], mol))
        if len(candidates) == limit:
            break
    if not candidates:
        raise ValueError(f"No valid SMILES candidates found in {drugs_file}")

    for _, mol in candidates:
        Chem.rdDepictor.Compute2DCoords(mol)

    options = Draw.MolDrawOptions()
    options.bondLineWidth = 3  # type: ignore[assignment]
    options.baseFontSize = 1.6  # type: ignore[assignment]

    panel_width = 600
    panel_height = 520
    row_count = (len(candidates) + columns - 1) // columns
    sheet = Image.new(
        "RGB", (columns * panel_width, row_count * panel_height), (248, 250, 252)
    )
    for index, (name, mol) in enumerate(candidates):
        panel = Draw.MolToImage(
            mol, size=(panel_width, panel_height), drawOptions=options
        ).convert("RGB")
        background = Image.new("RGB", panel.size, (255, 255, 255))
        bounds = ImageChops.difference(panel, background).getbbox()
        if bounds is not None:
            panel = panel.crop(bounds)
        panel = ImageOps.contain(panel, (560, 400))
        panel_canvas = Image.new("RGB", (panel_width, panel_height), (248, 250, 252))
        panel_canvas.paste(panel, ((panel_width - panel.width) // 2, 20))
        font = ImageFont.load_default(size=50)
        draw = ImageDraw.Draw(panel_canvas)
        text_bbox = draw.textbbox((0, 0), name, font=font)
        text_width = text_bbox[2] - text_bbox[0]
        text_x = (panel_width - text_width) // 2
        draw.text((text_x, 455), name, fill=(15, 23, 42), font=font)
        sheet.paste(
            panel_canvas,
            ((index % columns) * panel_width, (index // columns) * panel_height),
        )

    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(output, optimize=True)


def crop_to_content(image_path: str | Path) -> None:
    """Trim a rendered image's uniform white border."""
    from PIL import Image, ImageChops  # noqa: PLC0415

    path = Path(image_path)
    with Image.open(path).convert("RGB") as image:
        background = Image.new("RGB", image.size, image.getpixel((0, 0)))
        bounds = ImageChops.difference(image, background).getbbox()
        if bounds is not None:
            image.crop(bounds).save(path, optimize=True)


def render_protein(pdb_path: str | Path, output_path: str | Path) -> None:
    """Render a publication-quality ribbon image of a PDB structure."""
    from pymol import cmd  # noqa: PLC0415

    cmd.reinitialize()
    cmd.load(str(pdb_path), "protein")
    cmd.remove("resn HOH")
    cmd.remove("resn SO4")
    cmd.hide("everything", "protein")
    cmd.show("cartoon", "protein")
    cmd.color("gray70", "protein")
    cmd.set("cartoon_fancy_helices", 1)
    cmd.set("cartoon_smooth_loops", 1)
    cmd.set("ray_opaque_background", 0)
    cmd.set("ray_shadows", "on")
    cmd.set("antialias", 2)
    cmd.bg_color("white")
    cmd.zoom("protein", buffer=4)
    cmd.orient("protein")
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    cmd.ray(1800, 1400)
    cmd.png(str(output), width=1800, height=1400, dpi=300, ray=1)
    crop_to_content(output)


def render_active_site(
    pdb_path: str | Path,
    output_path: str | Path,
    *,
    chain: str = "A",
    ligand_residue: str = "1N1",
    pocket_radius: float = 8.0,
    residue_labels: dict[int, str] | None = None,
) -> None:
    """Render a zoomed active-site image with ligand and nearby residues."""
    from pymol import cmd  # noqa: PLC0415

    cmd.reinitialize()
    cmd.load(str(pdb_path), "complex")
    cmd.remove("resn HOH")
    cmd.remove("resn SO4")

    ligand_selection = f"resn {ligand_residue} and chain {chain}"
    pocket_selection = (
        f"chain {chain} and byres ({ligand_selection} around {pocket_radius})"
    )
    cmd.select("ligand", ligand_selection)
    cmd.select("pocket", pocket_selection)
    cmd.hide("everything", "complex")
    cmd.show("cartoon", f"chain {chain}")
    cmd.set("cartoon_transparency", 0.35, f"chain {chain}")
    cmd.color("gray70", f"chain {chain}")
    cmd.show("sticks", "ligand")
    cmd.set("stick_radius", 0.12, "ligand")
    cmd.color("tv_orange", "ligand")
    cmd.show("sticks", "pocket")
    cmd.set("stick_radius", 0.08, "pocket")
    cmd.color("lightblue", "pocket")
    labels = residue_labels or {
        445: "Lys445",
        489: "Thr489",
        490: "Met490",
        555: "Phe555",
    }
    for residue, label in labels.items():
        cmd.label(f"chain {chain} and resi {residue} and name CA", f'"{label}"')
    cmd.set("label_size", 18)
    cmd.set("label_color", "black")
    cmd.set("ray_opaque_background", 0)
    cmd.set("ray_shadows", "on")
    cmd.set("antialias", 2)
    cmd.set("transparency_mode", 1)
    cmd.bg_color("white")
    cmd.zoom("ligand", buffer=16)
    cmd.orient("ligand")
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    cmd.ray(1800, 1400)
    cmd.png(str(output), width=1800, height=1400, dpi=300, ray=1)
    crop_to_content(output)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Render publication-quality molecular images with PyMOL."
    )
    parser.add_argument("--pdb", type=Path)
    parser.add_argument("--output-dir", type=Path, default=Path("docs/media"))
    parser.add_argument("--protein-output", default="bmx-kinase-3d.png")
    parser.add_argument("--active-site-output", default="bmx-active-site-zoom.png")
    parser.add_argument("--ligand-residue", default="1N1")
    parser.add_argument("--chain", default="A")
    parser.add_argument("--pocket-radius", type=float, default=8.0)
    parser.add_argument("--drugs-file", type=Path)
    parser.add_argument("--molecule-sheet-output", type=Path)
    parser.add_argument("--molecule-limit", type=int, default=20)
    parser.add_argument("--molecule-columns", type=int, default=5)
    return parser


def main() -> None:
    args = build_parser().parse_args()
    if args.drugs_file is not None and args.molecule_sheet_output is not None:
        render_molecule_sheet(
            args.drugs_file,
            args.molecule_sheet_output,
            limit=args.molecule_limit,
            columns=args.molecule_columns,
        )
        return
    if args.pdb is None:
        raise SystemExit(
            "--pdb is required unless --drugs-file and "
            "--molecule-sheet-output are provided"
        )
    render_protein(args.pdb, args.output_dir / args.protein_output)
    render_active_site(
        args.pdb,
        args.output_dir / args.active_site_output,
        chain=args.chain,
        ligand_residue=args.ligand_residue,
        pocket_radius=args.pocket_radius,
    )


if __name__ == "__main__":
    main()
