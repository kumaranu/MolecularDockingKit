from __future__ import annotations

import io
import json
from typing import TYPE_CHECKING

from MolecularDockingKit.examples import cases

if TYPE_CHECKING:
    from pathlib import Path


def test_example_cases_contains_ten_online_database_examples() -> None:
    loaded = cases.load_cases()

    assert len(loaded) == 10
    assert {case["pdb_id"] for case in loaded} == {
        "1M17",
        "1XKK",
        "3ERT",
        "1HVR",
        "1OHR",
        "3POZ",
        "2HYY",
        "4U5J",
        "3G0E",
        "5KIR",
    }
    assert all(case["pubchem_cid"] for case in loaded)
    assert all(case["smiles"] for case in loaded)


def test_download_case_writes_pdb_and_drugs_file(monkeypatch, tmp_path: Path) -> None:
    case = cases.load_cases()[0]
    pubchem_response = json.dumps(
        {
            "PropertyTable": {
                "Properties": [
                    {
                        "ConnectivitySMILES": (
                            "COCCOC1=C(C=C2C(=C1)C(=NC=N2)NC3=CC=CC(=C3)C#C)OCCOC"
                        )
                    }
                ]
            }
        }
    ).encode()

    def fake_urlopen(url: str) -> io.BytesIO:
        if "files.rcsb.org" in url:
            return io.BytesIO(b"ATOM\n")
        return io.BytesIO(pubchem_response)

    monkeypatch.setattr(cases, "urlopen", fake_urlopen)

    case_dir = cases.download_case(case, tmp_path)

    assert (case_dir / "1M17.pdb").read_bytes() == b"ATOM\n"
    assert (case_dir / "drugs.txt").read_text(encoding="utf-8") == (
        "generic_name\tcns_drug\tsmiles\n"
        "Erlotinib\tFALSE\t"
        "COCCOC1=C(C=C2C(=C1)C(=NC=N2)NC3=CC=CC(=C3)C#C)OCCOC\n"
    )
