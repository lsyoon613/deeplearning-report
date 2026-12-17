from pathlib import Path
import csv

root = Path(__file__).parents[2]
src = root / 'experiment' / 'data' / 'integrated_original40_new45_ranking.csv'
dst = root / 'experiment' / 'data' / 'final_top40_integrated.csv'
with src.open(encoding='utf-8-sig', newline='') as f:
    rows = list(csv.DictReader(f))[:40]
fields = ['integrated_rank','candidate_id','source','smiles','affinity','CNNscore','CNNaffinity','SRD5A2_activity','AR_activity','ADMET_status','integrated_score']
with dst.open('w', encoding='utf-8', newline='') as f:
    w = csv.DictWriter(f, fieldnames=fields, extrasaction='ignore')
    w.writeheader(); w.writerows(rows)
print(dst, len(rows))
