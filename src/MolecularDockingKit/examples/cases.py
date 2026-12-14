from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path
from urllib.request import urlopen

CASES_FILE = Path(__file__).with_name("cases.json")


def load_cases(cases_file: str | Path = CASES_FILE) -> list[dict[str, object]]:
    """Load RCSB/PubChem example configurations from JSON."""
    with Path(cases_file).open(encoding="utf-8") as stream:
        cases = json.load(stream)
    if not isinstance(cases, list):
        raise ValueError("Cases file must contain a JSON list")
    return cases


def download_case(case: dict[str, object], output_dir: str | Path) -> Path:
    """Download one example PDB and write a one-drug SMILES catalog."""
    case_dir = Path(output_dir) / str(case["name"])
    case_dir.mkdir(parents=True, exist_ok=True)
    pdb_id = str(case["pdb_id"])
    pdb_url = f"https://files.rcsb.org/download/{pdb_id}.pdb"
    pdb_path = case_dir / f"{pdb_id}.pdb"
    with urlopen(pdb_url) as response, pdb_path.open("wb") as destination:
        shutil.copyfileobj(response, destination)

    pubchem_url = (
        "https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/cid/"
        f"{case['pubchem_cid']}/property/ConnectivitySMILES/JSON"
    )
    with urlopen(pubchem_url) as response:
        pubchem_data = json.load(response)
    smiles = pubchem_data["PropertyTable"]["Properties"][0]["ConnectivitySMILES"]

    drugs_path = case_dir / "drugs.txt"
    drugs_path.write_text(
        f"generic_name\tcns_drug\tsmiles\n{case['drug']}\tFALSE\t{smiles}\n",
        encoding="utf-8",
    )
    return case_dir


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--case", action="append")
    args = parser.parse_args()
    cases = load_cases()
    selected = (
        cases
        if args.case is None
        else [case for case in cases if case["name"] in args.case]
    )
    for case in selected:
        download_case(case, args.output_dir)


if __name__ == "__main__":
    main()
