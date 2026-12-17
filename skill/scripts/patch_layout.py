from pathlib import Path
p=Path(__file__).parents[2]/'report/rebuild_report.py'
s=p.read_text(encoding='utf-8')
s=s.replace("width=Inches(3)); side.cell(0,1)","width=Inches(2)); side.cell(0,1)")
s=s.replace("s2a_ar_percentile_cutoff_transition.png'),width=Inches(3))","s2a_ar_percentile_cutoff_transition.png'),width=Inches(4))")
s=s.replace("image(d,'7BW1_protein_user.png',5.8)","image(d,'7BW1_protein_user.png',3.0)")
lines=s.splitlines()
new=[]
for line in lines:
    if "r['integrated_rank']" in line:
        line="table(d,['rank','ID','source','affinity','CNNscore','integrated_score'],[[r['integrated_rank'],r['candidate_id'],'1st' if r['source']=='original_40' else '2nd',r['affinity'],r['CNNscore'],r['integrated_score']] for r in rows]); image(d,'integrated_top10_structures.png',6.1); caption(d,'Top 10 structures.')"
    new.append(line)
p.write_text('\n'.join(new)+'\n',encoding='utf-8')
