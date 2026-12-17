import csv
import time
from pathlib import Path

import pandas as pd
import requests
from DeepPurpose import DTI as models


ROOT = Path(r"C:\Users\DS\deeplearning\Final_Project")
ID_FILE = ROOT / "admet_5pct_filtered_ids.txt"
SMILES_FILE = ROOT / "chembl_37_id_smiles.csv"
OUT = ROOT / "deeppurpose_mpnn_bindingdb_ic50_27025.csv"

TARGETS = {
    "SRD5A2_P31213": "P31213",
    "AR_P10275": "P10275",
}

ids = set(ID_FILE.read_text(encoding="utf-8").splitlines())
records = []
with SMILES_FILE.open(encoding="utf-8-sig", newline="") as handle:
    for row in csv.DictReader(handle):
        if row["chembl_id"] in ids:
            records.append((row["chembl_id"], row["smiles"]))

if len(records) != len(ids):
    raise RuntimeError(f"ID/SMILES mismatch: ids={len(ids)} records={len(records)}")

def get_sequence(uniprot):
    response = requests.get(f"https://rest.uniprot.org/uniprotkb/{uniprot}.fasta", timeout=60)
    response.raise_for_status()
    return "".join(response.text.splitlines()[1:])

smiles = [r[1] for r in records]
names = [r[0] for r in records]
sequences = {name: get_sequence(uid) for name, uid in TARGETS.items()}
model = models.model_pretrained(model="MPNN_CNN_BindingDB_IC50")
result_folder = ROOT / "deeppurpose_mpnn_results"
result_folder.mkdir(exist_ok=True)

all_rows = []
start = time.perf_counter()
for target_name, sequence in sequences.items():
    target_start = time.perf_counter()
    scores = models.virtual_screening(
        smiles,
        sequence,
        model,
        drug_names=names,
        target_names=[target_name] * len(smiles),
        result_folder=str(result_folder),
        verbose=False,
    )
    for chembl_id, score in zip(names, scores):
        all_rows.append({
            "chembl_id": chembl_id,
            "target": target_name,
            "model": "MPNN_CNN_BindingDB_IC50",
            "predicted_binding_score": float(score),
        })
    elapsed = time.perf_counter() - start
    print(f"completed={target_name} target_elapsed_min={(time.perf_counter()-target_start)/60:.2f} total_elapsed_min={elapsed/60:.2f}", flush=True)

pd.DataFrame(all_rows).to_csv(OUT, index=False)
total = time.perf_counter() - start
print(f"records={len(records)}")
print(f"predictions={len(all_rows)}")
print(f"total_elapsed_min={total/60:.2f}")
print(f"output={OUT}")
