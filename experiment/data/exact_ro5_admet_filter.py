import csv
from pathlib import Path
from rdkit import Chem,DataStructs
from rdkit.Chem import Descriptors,Crippen,Lipinski,AllChem
from rdkit.Chem.Scaffolds import MurckoScaffold
from rdkit.Chem.FilterCatalog import FilterCatalog,FilterCatalogParams
from rdkit.Chem import RDConfig
import sys
sys.path.append(str(Path(RDConfig.RDContribDir)/'SA_Score')); import sascorer
base=Path(__file__).resolve().parent; outdir=base/'reinvent_400'
seeds=[r['smiles'] for r in csv.DictReader((base/'gnina_200'/'selected_40_docking_hits.csv').open(encoding='utf-8-sig'))]
seedfp=[AllChem.GetMorganFingerprintAsBitVect(Chem.MolFromSmiles(s),2,nBits=2048) for s in seeds]
p=FilterCatalogParams(); p.AddCatalog(FilterCatalogParams.FilterCatalogs.PAINS); pains=FilterCatalog(p)
rows=list(csv.DictReader((outdir/'sampling_400.csv').open(encoding='utf-8-sig',newline=''))); seen=set(); scount={}; allout=[]; passed=[]
for i,r in enumerate(rows,1):
 m=Chem.MolFromSmiles(r['SMILES']); d={'generated_id':f'REINVENT_RAW_{i:04d}','smiles':r['SMILES'],'input_smiles':r['Input_SMILES']}
 reason=[]
 if m is None: reason=['invalid_smiles']
 else:
  can=Chem.MolToSmiles(m,True); fp=AllChem.GetMorganFingerprintAsBitVect(m,2,nBits=2048); sim=max(DataStructs.TanimotoSimilarity(fp,x) for x in seedfp); sc=Chem.MolToSmiles(MurckoScaffold.GetScaffoldForMol(m)); sa=sascorer.calculateScore(m)
  d.update(canonical_smiles=can,max_seed_tanimoto=sim,murcko_scaffold=sc,MW=Descriptors.MolWt(m),LogP=Crippen.MolLogP(m),HBD=Lipinski.NumHDonors(m),HBA=Lipinski.NumHAcceptors(m),SA_score=sa,PAINS=pains.HasMatch(m))
  if can in seen: reason.append('duplicate')
  if sim>=0.95: reason.append('seed_Tanimoto>=0.95')
  if Descriptors.MolWt(m)>500: reason.append('MW>500')
  if Crippen.MolLogP(m)>5: reason.append('LogP>5')
  if Lipinski.NumHDonors(m)>5: reason.append('HBD>5')
  if Lipinski.NumHAcceptors(m)>10: reason.append('HBA>10')
  if pains.HasMatch(m): reason.append('PAINS')
  if sa>6.5: reason.append('SA>6.5')
  if not reason and scount.get(sc,0)>=2: reason.append('scaffold_cap>=2')
  seen.add(can)
 if not reason: scount[sc]=scount.get(sc,0)+1; passed.append(d)
 d['pass_exact']='True' if not reason else 'False'; d['reason']=';'.join(reason); allout.append(d)
with (outdir/'exact_ro5_filter_all.csv').open('w',encoding='utf-8',newline='') as f:
 w=csv.DictWriter(f,fieldnames=allout[0].keys()); w.writeheader(); w.writerows(allout)
with (outdir/'exact_ro5_admet_input.csv').open('w',encoding='utf-8',newline='') as f:
 w=csv.DictWriter(f,fieldnames=['generated_id','smiles']); w.writeheader(); w.writerows({'generated_id':x['generated_id'],'smiles':x['canonical_smiles']} for x in passed)
from collections import Counter
print('raw',len(rows),'exact_structure_pass',len(passed),'scaffolds',len(scount)); print(Counter(x for d in allout for x in d['reason'].split(';') if x))
