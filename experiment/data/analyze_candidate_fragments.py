from pathlib import Path
from collections import Counter
import pandas as pd
import matplotlib as mpl
import matplotlib.pyplot as plt
from rdkit import Chem
from rdkit.Chem import BRICS
from rdkit.Chem.Scaffolds import MurckoScaffold

ROOT = Path(__file__).resolve().parent
mpl.rcParams["font.family"] = "Malgun Gothic"
mpl.rcParams["axes.unicode_minus"] = False

df = pd.read_csv(ROOT / "srd5a2_ar_candidates_ranked.csv")
df = df[df["candidate_pool_60_60"]].copy()

def scaffold(smiles):
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        return None
    return Chem.MolToSmiles(MurckoScaffold.GetScaffoldForMol(mol), canonical=True) or "(acyclic / no ring)"

def fragments(smiles):
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        return []
    return sorted(BRICS.BRICSDecompose(mol))

df["murcko_scaffold"] = df["smiles"].map(scaffold)
df["brics_fragments"] = df["smiles"].map(fragments)

# Count each fragment once per molecule, avoiding multiple copies inflating molecule counts.
fragment_rows = []
combo_rows = []
for row in df.itertuples():
    frags = row.brics_fragments
    if not frags:
        frags = ["(undivided molecule)"]
    for frag in frags:
        fragment_rows.append({"fragment": frag, "chembl_id": row.chembl_id,
                              "priority_score_7_3": row.priority_score_7_3})
        combo_rows.append({"murcko_scaffold": row.murcko_scaffold, "fragment": frag,
                           "chembl_id": row.chembl_id, "priority_score_7_3": row.priority_score_7_3})

frag_df = pd.DataFrame(fragment_rows)
frag_counts = (frag_df.groupby("fragment")
               .agg(count=("chembl_id", "nunique"),
                    best_priority_score=("priority_score_7_3", "max"),
                    mean_priority_score=("priority_score_7_3", "mean"))
               .reset_index()
               .sort_values(["count", "best_priority_score"], ascending=False))
frag_counts.insert(0, "fragment_rank", range(1, len(frag_counts) + 1))
frag_counts["fraction_of_candidates_percent"] = frag_counts["count"] / len(df) * 100
frag_counts.to_csv(ROOT / "srd5a2_ar_candidate_brics_fragment_counts.csv", index=False)

combo_df = pd.DataFrame(combo_rows)
combo_counts = (combo_df.groupby(["murcko_scaffold", "fragment"])
                .agg(count=("chembl_id", "nunique"),
                     best_priority_score=("priority_score_7_3", "max"),
                     mean_priority_score=("priority_score_7_3", "mean"))
                .reset_index()
                .sort_values(["count", "best_priority_score"], ascending=False))
combo_counts.insert(0, "combination_rank", range(1, len(combo_counts) + 1))
combo_counts.to_csv(ROOT / "srd5a2_candidate_scaffold_fragment_combinations.csv", index=False)

top = frag_counts.head(15)
fig, ax = plt.subplots(figsize=(12, 7), layout="constrained")
labels = [str(x)[:38] for x in top["fragment"]]
ax.barh(labels[::-1], top["count"][::-1], color="#4477AA")
ax.set(xlabel="후보 화합물 수", ylabel="BRICS 잔기/치환기",
       title=f"60/60 후보군의 상위 BRICS 잔기 (n={len(df):,})")
ax.grid(axis="x", color="#D9D9D9", linewidth=0.8)
fig.savefig(ROOT / "srd5a2_candidate_top15_brics_fragments.png", dpi=300, facecolor="white")
plt.close(fig)

print(f"candidate_rows={len(df):,}")
print(f"unique_fragments={len(frag_counts):,}")
print("top_fragments:")
print(frag_counts.head(15).to_string(index=False))
print("top_scaffold_fragment_combinations:")
print(combo_counts.head(15).to_string(index=False))
