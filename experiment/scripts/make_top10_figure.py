from pathlib import Path
import pandas as pd
from rdkit import Chem
from rdkit.Chem import Draw
root=Path(__file__).resolve().parents[2]
df=pd.read_csv(root/'experiment'/'data'/'integrated_original40_new45_ranking.csv').head(10)
mols=[Chem.MolFromSmiles(s) for s in df['smiles']]
legends=[f"#{int(r.integrated_rank)} {r.candidate_id}\n{r.smiles}" for _,r in df.iterrows()]
img=Draw.MolsToGridImage(mols,molsPerRow=2,subImgSize=(900,520),legends=legends,useSVG=False)
img.save(root/'report'/'figure'/'integrated_top10_structures.png')
df.to_csv(root/'report'/'figure'/'integrated_top10_structures.csv',index=False)
