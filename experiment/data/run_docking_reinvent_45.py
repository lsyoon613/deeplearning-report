import csv,re,subprocess,time
from pathlib import Path
from rdkit import Chem
from rdkit.Chem import AllChem
import pandas as pd
base=Path(__file__).resolve().parent; d=base/'reinvent_400'; root=d/'docking_45'; lig=root/'ligands'; poses=root/'poses'; logs=root/'logs'
for x in [lig,poses,logs]: x.mkdir(parents=True,exist_ok=True)
df=pd.read_csv(d/'final_exact_ro5_admet_activity.csv'); df['sr_rank']=df.pred_SRD5A2.rank(ascending=False); df['ar_rank']=df.pred_AR.rank(ascending=False); df['mean_activity_rank']=(df.sr_rank+df.ar_rank)/2; df=df.sort_values(['mean_activity_rank','sr_rank'])
status=[]
for order,(_,r) in enumerate(df.iterrows(),1):
 cid=r.generated_id_x; smi=r.canonical_smiles; out=lig/f'{cid}.sdf'; rec={'order':order,'generated_id':cid,'smiles':smi,'SRD5A2_prediction':r.pred_SRD5A2,'AR_prediction':r.pred_AR,'mean_activity_rank':r.mean_activity_rank,'ligand_file':str(out),'status':'failed','error_message':''}
 try:
  m=Chem.AddHs(Chem.MolFromSmiles(smi)); p=AllChem.ETKDGv3(); p.randomSeed=42; rc=AllChem.EmbedMolecule(m,p)
  if rc!=0: rc=AllChem.EmbedMolecule(m,maxAttempts=100,randomSeed=43,useRandomCoords=True)
  if rc!=0: raise ValueError(f'embed failed {rc}')
  m.SetProp('generated_id',cid); m.SetProp('original_smiles',smi); w=Chem.SDWriter(str(out)); w.write(m); w.close(); rec['status']='prepared'
 except Exception as e: rec['error_message']=str(e)
 status.append(rec)
with (root/'docking_results.csv').open('w',encoding='utf-8',newline='') as f:
 w=csv.DictWriter(f,fieldnames=status[0].keys()); w.writeheader(); w.writerows(status)
for i,rec in enumerate(status,1):
 if rec['status']!='prepared': continue
 cid=rec['generated_id']; pose=poses/f'{cid}_docked.sdf'; log=logs/f'{cid}.log'; t=time.time()
 cmd=['docker','run','--pull=never','--rm','-v',f'{base}:/work','gnina/gnina:v1.3.3','gnina','-r','/work/structures/7BW1_protein.pdb','-l',f'/work/reinvent_400/docking_45/ligands/{cid}.sdf','--autobox_ligand','/work/structures/7BW1_NDX_boxligand.pdb','--autobox_add','4','-o',f'/work/reinvent_400/docking_45/poses/{cid}_docked.sdf','--log',f'/work/reinvent_400/docking_45/logs/{cid}.log','--cpu','8','--exhaustiveness','8','--num_modes','3','--seed','42','--cnn_scoring','rescore','--no_gpu']
 p=subprocess.run(cmd,cwd=base,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True); log.write_text(p.stdout or '',encoding='utf-8'); txt=log.read_text(errors='replace'); m=re.search(r'^\s*1\s+(-?\d+\.\d+)\s+[-\d.]+\s+([\d.]+)\s+([\d.]+)',txt,re.M); rec.update(status='completed' if p.returncode==0 and pose.exists() and m else 'failed',pose_file=str(pose) if pose.exists() else '',affinity=m.group(1) if m else '',CNNscore=m.group(2) if m else '',CNNaffinity=m.group(3) if m else '',error_message='' if m else f'returncode={p.returncode}')
 with (root/'docking_results.csv').open('w',encoding='utf-8',newline='') as f:
  w=csv.DictWriter(f,fieldnames=sorted({k for x in status for k in x})); w.writeheader(); w.writerows(status)
 print(f'{i}/{len(status)} {cid} {rec["status"]} elapsed={time.time()-t:.1f}s',flush=True)
print('finished',sum(x['status']=='completed' for x in status),'/',len(status))
