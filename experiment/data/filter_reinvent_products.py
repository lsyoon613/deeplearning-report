import csv, sys
from pathlib import Path
from rdkit import Chem, DataStructs
from rdkit.Chem import Descriptors, Crippen, Lipinski, rdMolDescriptors, AllChem
from rdkit.Chem.Scaffolds import MurckoScaffold
from rdkit.Chem.FilterCatalog import FilterCatalog, FilterCatalogParams
from rdkit.Chem import RDConfig
sys.path.append(str(Path(RDConfig.RDContribDir)/'SA_Score')); import sascorer

base=Path(__file__).resolve().parent; inp=base/'reinvent_400'/'sampling_400.csv'; out=base/'reinvent_400'/'filtered_products.csv'; smiout=base/'reinvent_400'/'filtered_products.smi'
seed=[r['smiles'] for r in csv.DictReader((base/'gnina_200'/'selected_40_docking_hits.csv').open(encoding='utf-8-sig'))]
seed_m=[Chem.MolFromSmiles(s) for s in seed]; seed_fp=[AllChem.GetMorganFingerprintAsBitVect(m,2,nBits=2048) for m in seed_m]
params=FilterCatalogParams(); params.AddCatalog(FilterCatalogParams.FilterCatalogs.PAINS); pains=FilterCatalog(params)
rows=list(csv.DictReader(inp.open(encoding='utf-8-sig',newline=''))); seen=set(); scaff={}; result=[]
for i,r in enumerate(rows,1):
    smi=r['SMILES']; m=Chem.MolFromSmiles(smi); d=dict(r); d['generated_index']=i
    if m is None: d.update(valid='False',pass_filter='False',filter_reason='invalid_smiles'); result.append(d); continue
    can=Chem.MolToSmiles(m,True); d['canonical_smiles']=can; d['valid']='True'
    fp=AllChem.GetMorganFingerprintAsBitVect(m,2,nBits=2048); maxsim=max((DataStructs.TanimotoSimilarity(fp,x) for x in seed_fp),default=0)
    sc=Chem.MolToSmiles(MurckoScaffold.GetScaffoldForMol(m)); pain=pains.HasMatch(m); sa=sascorer.calculateScore(m)
    d.update(max_seed_tanimoto=f'{maxsim:.4f}',murcko_scaffold=sc,MW=f'{Descriptors.MolWt(m):.2f}',LogP=f'{Crippen.MolLogP(m):.2f}',TPSA=f'{rdMolDescriptors.CalcTPSA(m):.2f}',HBD=str(Lipinski.NumHDonors(m)),HBA=str(Lipinski.NumHAcceptors(m)),RotB=str(Lipinski.NumRotatableBonds(m)),SA_score=f'{sa:.3f}',PAINS='True' if pain else 'False')
    reason=[]
    if can in seen: reason.append('duplicate')
    if maxsim>=0.95: reason.append('too_close_to_seed')
    if pain: reason.append('PAINS')
    if not 150<=Descriptors.MolWt(m)<=700: reason.append('MW')
    if not -2<=Crippen.MolLogP(m)<=6: reason.append('LogP')
    if not 20<=rdMolDescriptors.CalcTPSA(m)<=180: reason.append('TPSA')
    if sa>6.5: reason.append('SA>6.5')
    if not reason and scaff.get(sc,0)>=3: reason.append('scaffold_cap')
    d['pass_filter']='True' if not reason else 'False'; d['filter_reason']=';'.join(reason)
    if not reason: scaff[sc]=scaff.get(sc,0)+1
    seen.add(can); result.append(d)
fields=list(result[0].keys())
with out.open('w',encoding='utf-8',newline='') as f:
    w=csv.DictWriter(f,fieldnames=fields); w.writeheader(); w.writerows(result)
passed=[r for r in result if r['pass_filter']=='True']
with smiout.open('w',encoding='utf-8') as f:
    f.write('smiles\n'); f.writelines(r['canonical_smiles']+'\n' for r in passed)
print('input',len(rows),'valid',sum(r['valid']=='True' for r in result),'passed',len(passed),'scaffolds',len(scaff))
from collections import Counter
print('rejects',Counter(x for r in result for x in r['filter_reason'].split(';') if x))
