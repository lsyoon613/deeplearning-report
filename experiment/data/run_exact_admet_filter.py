import csv
from pathlib import Path
import pandas as pd
from admet_ai import ADMETModel
base=Path(__file__).resolve().parent; d=base/'reinvent_400'
inp=pd.read_csv(d/'exact_ro5_admet_input.csv'); model=ADMETModel(); pred=model.predict(smiles=inp.smiles.tolist()); pred.insert(0,'generated_id',inp.generated_id.tolist()); pred.to_csv(d/'exact_ro5_admet_predictions.csv',index=False)
tox=['AMES','Carcinogens_Lagunin','ClinTox','DILI','hERG','Skin_Reaction','SR-ARE','SR-ATAD5','SR-HSE','SR-MMP','SR-p53']
lower={'Solubility_AqSolDB':-4.38966172,'Bioavailability_Ma':0.382637832,'HIA_Hou':0.18541119,'PAMPA_NCATS':0.0149827341,'Caco2_Wang':-6.4393277}
upper={'CYP1A2_Veith':0.316361542,'CYP2C19_Veith':0.474263954,'CYP2C9_Veith':0.195501363,'CYP2D6_Veith':0.28948844799999994,'CYP3A4_Veith':0.38375791999999996,'Clearance_Hepatocyte_AZ':93.4558276,'Clearance_Microsome_AZ':71.844228}
range1={'Half_Life_Obach':(-24.56048588,52.94764524)}
def ok(r):
 return all(float(r[x])<0.5 for x in tox) and all(float(r[x])>=v for x,v in lower.items()) and all(float(r[x])<=v for x,v in upper.items()) and all(a<=float(r[x])<=b for x,(a,b) in range1.items())
pred['admet_exact_pass']=pred.apply(ok,axis=1); pred.to_csv(d/'exact_ro5_admet_predictions.csv',index=False); final=pred[pred.admet_exact_pass].copy(); final.to_csv(d/'exact_ro5_admet_final_pass.csv',index=False)
print('admet_input',len(pred),'final_pass',len(final)); print(final[['generated_id','AMES','DILI','hERG','Solubility_AqSolDB','CYP3A4_Veith']].head(20).to_string(index=False))
