from pathlib import Path
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
import csv

root=Path(__file__).parents[1]; out=root/'report'/'figure'
steps=['ChEMBL-37\n2,897,819','RDKit/Ro5·물성\n2,292,579','독성\n38,669','ADME/PK\n27,025','활성 예측\n9,920','1차 도킹\n200→40','REINVENT·스크리닝\n45','재도킹·통합\n최종 40']
fig,ax=plt.subplots(figsize=(3.0,8.0)); ax.axis('off')
for i,s in enumerate(steps):
    y=1-i/(len(steps)-1); ax.text(.5,y,s,ha='center',va='center',fontsize=8,color='#1f4e79',bbox=dict(boxstyle='round,pad=.45',fc='#eaf3f8',ec='#1f4e79'))
    if i<len(steps)-1: ax.annotate('',xy=(.5,y-.075),xytext=(.5,y-.04),arrowprops=dict(arrowstyle='-|>',color='#1f4e79',lw=1.2))
fig.savefig(out/'workflow_vertical.png',dpi=180,bbox_inches='tight'); plt.close(fig)

rows=list(csv.DictReader((root/'experiment'/'data'/'srd5a2_ar_candidates_ranked.csv').open(encoding='utf-8')))
x=[float(r['SRD5A2_percentile']) for r in rows]; y=[float(r['AR_percentile']) for r in rows]
fig,ax=plt.subplots(figsize=(4.6,4.0)); ax.scatter(x,y,s=3,c='#4f81bd',alpha=.35,edgecolors='none'); ax.axvline(60,c='#1f4e79',ls='--',lw=1); ax.axhline(60,c='#1f4e79',ls='--',lw=1); ax.set(xlabel='SRD5A2 percentile',ylabel='AR percentile',xlim=(0,100),ylim=(0,100)); ax.grid(alpha=.2); fig.tight_layout(); fig.savefig(out/'srd5a2_ar_percentile_scatter_60_60.png',dpi=200); plt.close(fig)

lines=[]
for line in (root/'experiment'/'structures'/'7BW1_protein.pdb').read_text(errors='ignore').splitlines():
    if line.startswith(('ATOM  ','HETATM')):
        try: lines.append([float(line[30:38]),float(line[38:46]),float(line[46:54])])
        except ValueError: pass
xyz=lines[::max(1,len(lines)//2500)]
fig=plt.figure(figsize=(5,4)); ax=fig.add_subplot(111,projection='3d'); a=[p[0] for p in xyz]; b=[p[1] for p in xyz]; c=[p[2] for p in xyz]
ax.scatter(a,b,c,s=1.0,c='#1f4e79',alpha=.45); ax.set_axis_off(); ax.view_init(20,35); fig.tight_layout(); fig.savefig(out/'7BW1_protein_structure.png',dpi=180,bbox_inches='tight',transparent=True); plt.close(fig)
