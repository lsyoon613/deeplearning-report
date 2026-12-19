"""Data-driven DOCX renderer. Results are read from experiment/, never hard-coded."""
from pathlib import Path
import csv, re
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn

ROOT=Path(__file__).parents[2]; EXP=ROOT/'experiment'; DATA=EXP/'data'; FIG=ROOT/'report'/'figure'; OUT=ROOT/'report'/'example_virtual_screening_report.docx'; BLUE=RGBColor(31,78,121)
def read(p): return p.read_text(encoding='utf-8',errors='replace') if p.exists() else ''
def counts(): return [x.strip().lstrip('- ') for x in read(EXP/'README.md').splitlines() if '->' in x or re.search(r'\b\d[\d,]*\s+(rows|candidates|outputs|successful)',x,re.I)]
def style(p,size=11,bold=False,color=None):
    for r in p.runs:
        r.font.name='Malgun Gothic'; r._element.rPr.rFonts.set(qn('w:eastAsia'),'Malgun Gothic'); r.font.size=Pt(size); r.bold=bold
        if color:r.font.color.rgb=color
def para(d,s,size=11,bold=False,color=None):
    p=d.add_paragraph(str(s)); p.paragraph_format.space_after=Pt(5); style(p,size,bold,color); return p
def head(d,s): return para(d,s,13,True,BLUE)
def table(d,hs,rows):
    t=d.add_table(rows=1,cols=len(hs)); t.style='Table Grid'; t.alignment=WD_TABLE_ALIGNMENT.CENTER
    for i,h in enumerate(hs):t.rows[0].cells[i].text=str(h)
    for row in rows:
        c=t.add_row().cells
        for i,v in enumerate(row):c[i].text=str(v)
    for ri,row in enumerate(t.rows):
        for ci,c in enumerate(row.cells):
            for p in c.paragraphs: style(p,8,ri==0 or ci==0)
    return t
def figure(d,p):
    if p and p.exists():
        q=d.add_paragraph();q.alignment=WD_ALIGN_PARAGRAPH.CENTER;q.add_run().add_picture(str(p),width=Inches(6.1));para(d,'그림: '+str(p.relative_to(ROOT)),9,False,BLUE).alignment=WD_ALIGN_PARAGRAPH.CENTER
def info(p):
    try:
        with p.open(encoding='utf-8',errors='replace',newline='') as f:
            r=csv.DictReader(f); return r.fieldnames or [], list(next(r,None) or {})
    except (OSError,csv.Error):return [],{}

d=Document();s=d.sections[0]
for x in ('top_margin','bottom_margin','left_margin','right_margin'):setattr(s,x,Inches(.6))
para(d,'Virtual screening experiment report',16,True,BLUE).alignment=WD_ALIGN_PARAGRAPH.CENTER
para(d,'experiment 아카이브를 원자료로 사용한 계산 결과 보고서이다. 입력값이 바뀌면 수치와 해석도 함께 바뀌며, 예측 결과는 실험적 활성이 아니라 후보 우선순위로 해석한다.')
head(d,'1. 전체 워크플로우와 보고서 범위');table(d,['experiment 기록'],[[x] for x in counts()] or [['기록된 workflow 없음']])
sections=[('질환 및 표적 선정',['target','disease','pdb']),('원자료와 분자 표현',['chembl','rdkit','descriptor']),('물리화학적 특성과 Ro5 필터',['ro5','lipinski','property']),('구조 경고 및 독성 필터',['tox','pains','admet']),('ADME·약동학 필터',['adme','pk','solubility']),('표적 활성 예측',['deeppurpose','activity','affinity']),('후보 선정과 구조 다양성',['scaffold','diversity','candidate']),('도킹과 기준 화합물',['gnina','docking','receptor']),('생성모델과 추가 도킹',['reinvent','generated']),('통합 순위와 최종 후보',['integrated','ranking','final'])]
for n,(title,keys) in enumerate(sections,2):
    head(d,f'{n}. {title}'); hits=[]
    for p in sorted(DATA.glob('*')):
        if p.suffix.lower() in ('.md','.txt','.csv','.json') and any(k in (p.name+' '+read(p)[:3000]).lower() for k in keys):hits.append(p)
    if not hits: para(d,'해당 분석 결과 파일이 experiment 아카이브에서 확인되지 않았다.'); continue
    p=hits[0];para(d,'현재 입력에서 확인된 원자료: '+', '.join(str(x.relative_to(ROOT)) for x in hits[:8]))
    if p.suffix.lower()=='.csv':
        fields,_=info(p);table(d,['source','detected columns'],[[p.name,', '.join(fields[:15])]])
    else:
        for line in [x.strip() for x in read(p).splitlines() if x.strip() and not x.startswith('#')][:6]:para(d,line)
    f=next((x for x in sorted(FIG.glob('*.png')) if any(k in x.name.lower() for k in keys)),None);figure(d,f)
head(d,'12. 연구 의의·한계·참고문헌');para(d,'모델 예측과 도킹 점수는 IC50, Ki, 억제율, 임상 효과 또는 작용기전의 증명이 아니다. 실행되지 않았거나 실패한 도구와 누락된 입력은 한계로 명시한다.')
for line in read(EXP/'references.txt').splitlines():
    if line.strip():para(d,line)
d.save(OUT)
