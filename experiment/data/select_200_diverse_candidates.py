from pathlib import Path
import numpy as np
import pandas as pd
from rdkit import Chem, DataStructs
from rdkit.Chem import rdFingerprintGenerator
from rdkit.Chem.Scaffolds import MurckoScaffold

ROOT = Path(__file__).resolve().parent
inp = ROOT / "srd5a2_ar_candidates_ranked.csv"
out = ROOT / "srd5a2_ar_selected_200_diverse.csv"

df = pd.read_csv(inp)
df = df[df["candidate_pool_60_60"]].copy().reset_index(drop=True)
df = df.drop_duplicates(subset=["smiles"]).reset_index(drop=True)
df["priority_norm"] = (df["priority_score_7_3"] - df["priority_score_7_3"].min()) / (df["priority_score_7_3"].max() - df["priority_score_7_3"].min())
df["murcko_scaffold"] = df["smiles"].map(lambda s: Chem.MolToSmiles(MurckoScaffold.GetScaffoldForMol(Chem.MolFromSmiles(s))) if Chem.MolFromSmiles(s) else "")

gen = rdFingerprintGenerator.GetMorganGenerator(radius=2, fpSize=2048)
mols = [Chem.MolFromSmiles(s) for s in df["smiles"]]
fps = [gen.GetFingerprint(m) for m in mols]

# Stage 1: highest-priority representative from 100 different scaffolds.
ordered = df.sort_values(["priority_score_7_3", "SRD5A2_percentile", "AR_percentile"], ascending=False).index.tolist()
selected = []
scaffold_counts = {}
for i in ordered:
    sc = df.loc[i, "murcko_scaffold"]
    if scaffold_counts.get(sc, 0) == 0:
        selected.append(i)
        scaffold_counts[sc] = 1
    if len(selected) == 100:
        break

# Stage 2: novelty-aware greedy selection, allowing at most two molecules/scaffold.
remaining = set(df.index) - set(selected)
while len(selected) < 200 and remaining:
    best_i, best_value = None, -1.0
    selected_fps = [fps[i] for i in selected]
    for i in remaining:
        sc = df.loc[i, "murcko_scaffold"]
        if scaffold_counts.get(sc, 0) >= 2:
            continue
        max_sim = max(DataStructs.TanimotoSimilarity(fps[i], f) for f in selected_fps)
        novelty = 1.0 - max_sim
        value = 0.5 * float(df.loc[i, "priority_norm"]) + 0.5 * novelty
        if value > best_value:
            best_i, best_value = i, value
    if best_i is None:
        break
    selected.append(best_i)
    remaining.remove(best_i)
    sc = df.loc[best_i, "murcko_scaffold"]
    scaffold_counts[sc] = scaffold_counts.get(sc, 0) + 1
    df.loc[best_i, "novelty_selection_score"] = best_value

result = df.loc[selected].copy()
result["selection_order"] = range(1, len(result) + 1)
result["selection_stage"] = ["priority_scaffold_representative" if n <= 100 else "diversity_greedy" for n in result["selection_order"]]
result.to_csv(out, index=False)

print(f"input_candidates={len(df):,}")
print(f"selected={len(result):,}")
print(f"unique_scaffolds={result['murcko_scaffold'].nunique():,}")
print(f"max_per_scaffold={result['murcko_scaffold'].value_counts().max()}")
print(f"mean_priority={result['priority_score_7_3'].mean():.3f}")
print(f"output={out}")
