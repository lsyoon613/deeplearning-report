import pandas as pd
from pathlib import Path
base=Path(__file__).resolve().parent; d=base/'reinvent_400'
orig_all=pd.read_csv(base/'srd5a2_ar_selected_200_diverse.csv'); orig_ids=set(pd.read_csv(base/'gnina_200'/'selected_40_docking_hits.csv').chembl_id)
o=orig_all[orig_all.chembl_id.isin(orig_ids)].copy(); od=pd.read_csv(base/'gnina_200'/'docking_results.csv'); o=o.merge(od[['chembl_id','affinity','CNNscore','CNNaffinity']],on='chembl_id'); o['candidate_id']=o.chembl_id; o['source']='original_40'; o['SRD5A2_activity']=o.SRD5A2_score; o['AR_activity']=o.AR_score; o['ADMET_status']='preexisting_ADMET_pass'
n=pd.read_csv(d/'final_exact_ro5_admet_activity.csv'); nd=pd.read_csv(d/'docking_45'/'docking_results.csv'); n=n.merge(nd[['generated_id','affinity','CNNscore','CNNaffinity']],left_on='generated_id_x',right_on='generated_id'); n['candidate_id']=n.generated_id_x; n['source']='REINVENT_new_45'; n['SRD5A2_activity']=n.pred_SRD5A2; n['AR_activity']=n.pred_AR; n['ADMET_status']='exact_ADMET_pass'
cols=['candidate_id','source','smiles','affinity','CNNscore','CNNaffinity','SRD5A2_activity','AR_activity','ADMET_status']
n2=n.copy(); n2['smiles']=n2['canonical_smiles']; all=pd.concat([o[cols],n2[cols]],ignore_index=True)
def pct(s, higher=True):
 r=s.rank(method='average',ascending=not higher); return 100*(len(s)-r)/(len(s)-1)
all['affinity_pct']=pct(all.affinity,higher=False); all['CNNscore_pct']=pct(all.CNNscore); all['SRD5A2_pct']=pct(all.SRD5A2_activity); all['AR_pct']=pct(all.AR_activity)
all['integrated_score']=0.35*all.affinity_pct+0.15*all.CNNscore_pct+0.30*all.SRD5A2_pct+0.20*all.AR_pct
all=all.sort_values('integrated_score',ascending=False).reset_index(drop=True); all.insert(0,'integrated_rank',range(1,len(all)+1)); all.to_csv(d/'integrated_original40_new45_ranking.csv',index=False); all.head(20).to_csv(d/'integrated_top20.csv',index=False)
with (d/'integrated_original40_new45_report.md').open('w',encoding='utf-8') as f:
 f.write('# Integrated original 40 vs REINVENT 45 ranking\n\n'); f.write('Weights: affinity 35%, CNNscore 15%, SRD5A2 activity prediction 30%, AR activity prediction 20%. Each metric was converted to a percentile across all 85 compounds before combination. This is a prioritization score, not potency or mechanism evidence.\n\n'); f.write('|rank|candidate|source|affinity|CNNscore|SRD5A2|AR|integrated|\n|---:|---|---|---:|---:|---:|---:|---:|\n')
 for _,r in all.head(20).iterrows(): f.write(f"|{int(r.integrated_rank)}|{r.candidate_id}|{r.source}|{r.affinity:.2f}|{r.CNNscore:.4f}|{r.SRD5A2_activity:.2f}|{r.AR_activity:.2f}|{r.integrated_score:.2f}|\n")
print(all.head(20)[['integrated_rank','candidate_id','source','affinity','CNNscore','SRD5A2_activity','AR_activity','integrated_score']].to_string(index=False)); print('source_counts'); print(all.groupby('source').size())
