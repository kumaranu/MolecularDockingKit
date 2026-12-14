from __future__ import annotations

from dataclasses import dataclass

from rdkit import Chem
from rdkit.Chem import Crippen, Descriptors, Lipinski, rdMolDescriptors


@dataclass(frozen=True)
class DrugProperties:
    molecular_weight: float
    logp: float
    hbd: int
    hba: int
    tpsa: float
    rotatable_bonds: int
    lipinski_violations: int

    @property
    def passes_lipinski(self) -> bool:
        return self.lipinski_violations <= 1


def calculate_drug_properties(smiles: str) -> DrugProperties:
    """Calculate RDKit descriptors and Lipinski Rule-of-Five violations."""
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        raise ValueError(f"Invalid SMILES string: {smiles!r}")

    molecular_weight = float(Descriptors.MolWt(mol))  # type: ignore[attr-defined]
    logp = float(Crippen.MolLogP(mol))  # type: ignore[attr-defined]
    hbd = int(Lipinski.NumHDonors(mol))  # type: ignore[attr-defined]
    hba = int(Lipinski.NumHAcceptors(mol))  # type: ignore[attr-defined]
    violations = sum((molecular_weight > 500, logp > 5, hbd > 5, hba > 10))

    return DrugProperties(
        molecular_weight=molecular_weight,
        logp=logp,
        hbd=hbd,
        hba=hba,
        tpsa=float(rdMolDescriptors.CalcTPSA(mol)),
        rotatable_bonds=int(
            Lipinski.NumRotatableBonds(mol)  # type: ignore[attr-defined]
        ),
        lipinski_violations=violations,
    )


def filter_drug_candidates(
    mol_names: list[str], smiles: list[str]
) -> tuple[list[str], list[str], list[DrugProperties]]:
    """Return Lipinski-pass candidates and properties for every input."""
    filtered_names: list[str] = []
    filtered_smiles: list[str] = []
    properties: list[DrugProperties] = []
    for name, candidate_smiles in zip(mol_names, smiles):
        candidate_properties = calculate_drug_properties(candidate_smiles)
        properties.append(candidate_properties)
        if candidate_properties.passes_lipinski:
            filtered_names.append(name)
            filtered_smiles.append(candidate_smiles)
    return filtered_names, filtered_smiles, properties
