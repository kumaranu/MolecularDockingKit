from __future__ import annotations

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def get_smiles_from_file(
    file_name: str | Path, molecule_lists_dir: str | Path | None = None
) -> tuple[list[str], list[str]]:
    """
    Extracts smiles from the given file.

    Args:
        file_name (str): The name of the file containing smiles.

    Returns:
        Tuple[List[str], List[str]]: A tuple containing lists of molecule names and smiles.
    """
    input_path = Path(file_name)
    output_dir = (
        Path(molecule_lists_dir)
        if molecule_lists_dir is not None
        else PROJECT_ROOT / "moleculeLists"
    )
    lines = input_path.read_text(encoding="utf-8").splitlines()[1:]

    mol_names: list[str] = []
    smiles: list[str] = []

    for line_number, line in enumerate(lines, start=2):
        elements = line.strip().split()
        parsed = _parse_molecule_entry(elements, line_number, line)
        if parsed is not None:
            name, candidate_smiles = parsed
            mol_names.append(name)
            smiles.append(candidate_smiles)

    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "fileList.txt").write_text("\n".join(mol_names), encoding="utf-8")

    return mol_names, smiles


def _parse_molecule_entry(
    elements: list[str], line_number: int, line: str
) -> tuple[str, str] | None:
    if not elements or elements[-1] in {"TRUE", "FALSE"}:
        return None
    if len(elements) > 3:
        name = "_".join(element.replace("/", "-") for element in elements[:-2])
        return name, elements[-1]
    if len(elements) == 3:
        return elements[0].replace("/", "-"), elements[2]
    raise ValueError(f"Malformed molecule entry on line {line_number}: {line!r}")
