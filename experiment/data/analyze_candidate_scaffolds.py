from pathlib import Path
import pandas as pd
from rdkit import Chem
from rdkit.Chem.Scaffolds import MurckoScaffold
from rdkit.Chem import Draw
import matplotlib.pyplot as plt
import matplotlib as mpl
from PIL import Image
from io import BytesIO

ROOT = Path(__file__).resolve().parent
mpl.rcParams["font.family"] = "Malgun Gothic"
mpl.rcParams["axes.unicode_minus"] = False
inp = ROOT / "srd5a2_ar_candidates_ranked.csv"
out_table = ROOT / "srd5a2_ar_candidate_scaffold_counts.csv"
out_png = ROOT / "srd5a2_ar_top10_scaffolds.png"

df = pd.read_csv(inp)
df = df[df["candidate_pool_60_60"]].copy()

def get_scaffold(smiles):
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        return None
    return Chem.MolToSmiles(MurckoScaffold.GetScaffoldForMol(mol), canonical=True)

df["murcko_scaffold"] = df["smiles"].map(get_scaffold)
invalid = int(df["murcko_scaffold"].isna().sum())
counts = (df.dropna(subset=["murcko_scaffold"])
            .groupby("murcko_scaffold")
            .agg(count=("chembl_id", "size"),
                 best_priority_score=("priority_score_7_3", "max"),
                 mean_priority_score=("priority_score_7_3", "mean"),
                 best_srd5a2_percentile=("SRD5A2_percentile", "max"),
                 best_ar_percentile=("AR_percentile", "max"))
            .reset_index()
            .sort_values(["count", "best_priority_score"], ascending=[False, False]))
counts["fraction_of_candidates_percent"] = counts["count"] / len(df) * 100
counts["scaffold_label"] = counts["murcko_scaffold"].replace("", "(acyclic / no ring scaffold)")
counts.insert(0, "scaffold_rank", range(1, len(counts) + 1))
counts.to_csv(out_table, index=False)

top = counts.head(10).copy()
mols = [Chem.MolFromSmiles(s) if s else Chem.MolFromSmiles("C") for s in top["murcko_scaffold"]]
legends = [f"#{r.scaffold_rank} | n={r.count:,} ({r.fraction_of_candidates_percent:.1f}%)"
           for r in top.itertuples()]
img = Draw.MolsToGridImage(mols, molsPerRow=5, subImgSize=(320, 280), legends=legends,
                           useSVG=False, returnPNG=True)
Image.open(BytesIO(img)).save(out_png)

# Also create a compact bar chart for the ten most frequent scaffolds.
bar_png = ROOT / "srd5a2_ar_top10_scaffold_counts.png"
fig, ax = plt.subplots(figsize=(11, 6), layout="constrained")
labels = [f"#{int(r.scaffold_rank)}" for r in top.itertuples()]
ax.bar(labels, top["count"], color="#4477AA")
ax.set(xlabel="Bemis–Murcko scaffold 순위", ylabel="후보 화합물 수",
       title=f"60/60 후보군의 주요 scaffold 빈도 (n={len(df):,})")
ax.grid(axis="y", color="#D9D9D9", linewidth=0.8)
for i, value in enumerate(top["count"]):
    ax.text(i, value, f"{value:,}", ha="center", va="bottom", fontsize=9)
fig.savefig(bar_png, dpi=300, facecolor="white")
plt.close(fig)

print(f"candidate_rows={len(df):,}")
print(f"unique_scaffolds={len(counts):,}")
print(f"invalid_scaffolds={invalid:,}")
print(top[["scaffold_rank", "murcko_scaffold", "count", "fraction_of_candidates_percent", "best_priority_score"]].to_string(index=False))
print(f"table={out_table}")
print(f"top10_image={out_png}")
print(f"bar_chart={bar_png}")
