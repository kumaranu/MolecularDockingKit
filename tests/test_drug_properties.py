from __future__ import annotations

import pytest

from MolecularDockingKit.drug_properties import (
    calculate_drug_properties,
    filter_drug_candidates,
)


def test_calculate_drug_properties() -> None:
    properties = calculate_drug_properties("CCO")

    assert properties.molecular_weight == pytest.approx(46.069)
    assert properties.logp == pytest.approx(-0.0014)
    assert properties.hbd == 1
    assert properties.hba == 1
    assert properties.passes_lipinski


def test_calculate_drug_properties_rejects_invalid_smiles() -> None:
    with pytest.raises(ValueError, match="Invalid SMILES"):
        calculate_drug_properties("not-a-smiles")


def test_filter_drug_candidates_keeps_lipinski_passes() -> None:
    names, smiles, properties = filter_drug_candidates(
        ["ethanol", "large"], ["CCO", "C" * 80]
    )

    assert names == ["ethanol"]
    assert smiles == ["CCO"]
    assert len(properties) == 2
