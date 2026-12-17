import csv
from collections import Counter
from pathlib import Path

from rdkit import Chem
from rdkit.Chem import Crippen, Descriptors, Lipinski


path = Path(r"C:\Users\DS\deeplearning\Final_Project\chembl_37_id_smiles.csv")
counts = Counter()
invalid = 0
total = 0

with path.open("r", encoding="utf-8-sig", newline="") as handle:
    reader = csv.DictReader(handle)
    for row in reader:
        total += 1
        molecule = Chem.MolFromSmiles(row["smiles"])
        if molecule is None:
            invalid += 1
            continue

        violations = 0
        violations += Descriptors.MolWt(molecule) > 500
        violations += Crippen.MolLogP(molecule) > 5
        violations += Lipinski.NumHDonors(molecule) > 5
        violations += Lipinski.NumHAcceptors(molecule) > 10
        counts[violations] += 1

print(f"total_rows={total}")
print(f"invalid_smiles={invalid}")
for violations in sorted(counts):
    print(f"violations_{violations}={counts[violations]}")
print(f"ro5_le_1={sum(value for key, value in counts.items() if key <= 1)}")
