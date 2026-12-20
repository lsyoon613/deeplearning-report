"""Build a report data model from the experiment archive.

This module contains no project-specific result literals. It discovers values
from README, markdown summaries, CSV headers/rows, and supplied figures.
"""
from pathlib import Path
import csv, re

ROOT=Path(__file__).parents[2]; EXP=ROOT/'experiment'; DATA=EXP/'data'; FIG=ROOT/'report'/'figure'

def read(path): return path.read_text(encoding='utf-8',errors='replace') if path.exists() else ''
def count_rows(path):
    try:
        with path.open(encoding='utf-8',errors='replace',newline='') as f: return max(sum(1 for _ in f)-1,0)
    except OSError:return None
def csv_sample(path,limit=40):
    try:
        with path.open(encoding='utf-8',errors='replace',newline='') as f:
            r=csv.DictReader(f); rows=list(r); return r.fieldnames or [],rows[:limit],len(rows)
    except (OSError,csv.Error):return [],[],0
def workflow(readme):
    out=[]
    for line in readme.splitlines():
        s=line.strip().lstrip('>').strip()
        if not s: continue
        nums=re.findall(r'\d[\d,]*(?:/\d[\d,]*)?',s)
        if '->' in line or nums:
            out.append({'raw':s,'count':nums[-1] if nums else ''})
    return out
def load():
    readme=read(EXP/'README.md')
    csvs=[]
    for p in sorted(DATA.glob('*.csv')):
        fields,sample,n=csv_sample(p); csvs.append({'path':p,'name':p.name,'fields':fields,'sample':sample,'rows':n})
    return {'readme':readme,'workflow':workflow(readme),'csvs':csvs,
            'markdown':{p.name:read(p) for p in DATA.glob('*.md')},
            'figures':sorted(FIG.glob('*.png')),
            'references':[x for x in read(EXP/'references.txt').splitlines() if x.strip()]}
def find_csv(data,terms):
    for x in data['csvs']:
        if all(t.lower() in (x['name']+' '+' '.join(x['fields'])).lower() for t in terms): return x
    return None
