import csv
from pathlib import Path
from rdkit import Chem

base=Path(__file__).resolve().parent
run=base/'reinvent_400'; run.mkdir(exist_ok=True)
rows=list(csv.DictReader((base/'gnina_200'/'selected_40_docking_hits.csv').open(encoding='utf-8-sig',newline='')))
original_count=len(rows)
def compatible(r):
    s=r['smiles']
    return ('B' not in s and '[S@@+]' not in s and '.' not in s)
rows=[r for r in rows if compatible(r)]
if len(rows) < original_count:
    selected_ids={r['chembl_id'] for r in rows}
    allrows=list(csv.DictReader((base/'gnina_200'/'docking_results.csv').open(encoding='utf-8-sig',newline='')))
    extras=[r for r in allrows if r['chembl_id'] not in selected_ids and compatible(r)]
    extras.sort(key=lambda r: float(r['affinity']))
    rows.extend(extras[:original_count-len(rows)])
seed_rows=[]
for r in rows:
    m=Chem.MolFromSmiles(r['smiles'])
    frags=Chem.GetMolFrags(m,asMols=True, sanitizeFrags=True)
    m=max(frags,key=lambda x:x.GetNumHeavyAtoms()) if frags else m
    seed_rows.append({'chembl_id':r['chembl_id'],'original_smiles':r['smiles'],'reinvent_smiles':Chem.MolToSmiles(m,isomericSmiles=True)})
(run/'seed_40.smi').write_text('\n'.join(r['reinvent_smiles'] for r in seed_rows)+'\n',encoding='utf-8')
with (run/'seed_40_mapping.csv').open('w',encoding='utf-8',newline='') as f:
    w=csv.DictWriter(f,fieldnames=seed_rows[0].keys()); w.writeheader(); w.writerows(seed_rows)
prior=(base.parent/'REINVENT4'/'priors'/'mol2mol_medium_similarity.prior').as_posix()
cfg='run_type = "sampling"\ndevice = "cpu"\njson_out_config = "sampling_400.json"\n\n[parameters]\nmodel_file = "'+prior+'"\nsmiles_file = "seed_40.smi"\noutput_file = "sampling_400.csv"\nnum_smiles = 10\nunique_molecules = true\nrandomize_smiles = true\n'
(run/'sampling_400.toml').write_text(cfg,encoding='utf-8')
print('prepared',len(rows),'seeds,',len(rows)*10,'requested samples; excluded unsupported seeds:',original_count-len(rows))
