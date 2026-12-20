from pathlib import Path
import csv, re
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from experiment_data import load

ROOT=Path(__file__).parents[2]; DATA=ROOT/'experiment'/'data'; FIG=ROOT/'report'/'figure'; OUT=ROOT/'report'/'example_virtual_screening_report.docx'; A=load(); BLUE=RGBColor(31,78,121)
def fmt(x): return f'{x:,}' if isinstance(x,int) else str(x)
def para(d,s,size=11,bold=False,color=None):
 p=d.add_paragraph(str(s)); p.paragraph_format.space_after=Pt(4)
 for r in p.runs:r.font.name='Malgun Gothic';r._element.rPr.rFonts.set(qn('w:eastAsia'),'Malgun Gothic');r.font.size=Pt(size);r.bold=bold;r.font.color.rgb=color if color else None
 return p
def head(d,s):return para(d,s,13,True,BLUE)
def table(d,hs,rows):
 t=d.add_table(rows=1,cols=len(hs));t.style='Table Grid';t.alignment=WD_TABLE_ALIGNMENT.CENTER
 for i,h in enumerate(hs):t.rows[0].cells[i].text=str(h)
 for row in rows:
  c=t.add_row().cells
  for i,v in enumerate(row):c[i].text=str(v)
 for row in t.rows:
  for i,c in enumerate(row.cells):
   for p in c.paragraphs:
    for r in p.runs:r.font.name='Malgun Gothic';r._element.rPr.rFonts.set(qn('w:eastAsia'),'Malgun Gothic');r.font.size=Pt(8);r.bold=(i==0 or row==t.rows[0])
 return t
def image(d,name,width=6.1):
 p=FIG/name
 if p.exists():
  q=d.add_paragraph();q.alignment=WD_ALIGN_PARAGRAPH.CENTER;q.add_run().add_picture(str(p),width=Inches(width));para(d,'그림: '+name,9,False,BLUE).alignment=WD_ALIGN_PARAGRAPH.CENTER
def csv_file(term):
 for x in A['csvs']:
  if term.lower() in x['name'].lower():return x
 return None
def md(term):
 for name,value in A['markdown'].items():
  if term.lower() in (name+' '+value).lower():return value
 return ''
def compact_workflow():
 rows=[]; seen={}
 for x in A['workflow']:
  s=x['raw'].lower(); stage='분석'; tool='archive'
  if 'chembl' in s:stage,tool='원본','ChEMBL'
  elif 'rdkit' in s or 'lipinski' in s or 'property' in s:stage,tool='물성','RDKit'
  elif 'toxicity' in s or 'pains' in s:stage,tool='독성','ADMET-AI toxicity'
  elif 'admet' in s:stage,tool='약동학','ADMET-AI'
  elif 'deeppurpose' in s or 'percentile' in s:stage,tool='표적','DeepPurpose'
  elif 'scaffold' in s or 'diversity' in s:stage,tool='구조 다양성','RDKit scaffold/Morgan'
  elif 'gnina' in s:stage,tool='재도킹' if '45/45' in s else '도킹','GNINA'
  elif 'reinvent' in s:stage,tool='생성','REINVENT'
  elif 'integrated' in s:stage,tool='통합','ranking'
  if stage in seen: rows[seen[stage]]=[stage,tool,x['count'] or rows[seen[stage]][2]]
  else:seen[stage]=len(rows);rows.append([stage,tool,x['count']])
 return rows
def section_summary(term, fallback):
 value=md(term)
 if value:
  lines=[x.strip() for x in value.splitlines() if x.strip() and not x.startswith('#') and not x.startswith('|')]
  return ' '.join(lines[:3])[:850]
 return fallback
def markdown_table(term, headers, limit=20):
 value=md(term)
 rows=[]
 for line in value.splitlines():
  if line.count('|')>=2 and not re.match(r'^\s*\|?\s*:?-+',line):
   cells=[x.strip() for x in line.strip().strip('|').split('|')]
   if len(cells)>=len(headers): rows.append(cells[:len(headers)])
 return rows[1:limit+1] if rows else [['확인되지 않음']+['']*(len(headers)-1)]

d=Document();s=d.sections[0]
for a in ('top_margin','bottom_margin','left_margin','right_margin'):setattr(s,a,Inches(.55))
para(d,'Deep learning 기반 virtual screening 실험 보고서',16,True,BLUE).alignment=WD_ALIGN_PARAGRAPH.CENTER
para(d,'이 보고서는 experiment 아카이브에서 읽은 계산 결과를 정리한 문서이다. 수치와 분석 상태는 입력 파일에 따라 달라지며, 예측값은 후보 우선순위로 해석한다.')
table(d,['단계','도구','규모'],compact_workflow())
sections=[('1. 질환 및 표적 선정','target','질환·표적·구조 정보는 experiment 아카이브의 입력과 참고자료에서 확인한다.'),('2. 물성 기반 스크리닝','filter','물성 및 Ro5 필터 결과는 저장된 요약과 후보 파일을 기준으로 기술한다.'),('3. 독성 예측 기반 스크리닝','toxicity','독성 endpoint와 통과 규모는 저장된 ADMET 결과를 기준으로 기술한다.'),('4. 약동학 예측 기반 스크리닝','solubility','흡수·대사·배설·반감기 결과는 저장된 분석 요약을 기준으로 기술한다.'),('5. 표적 활성 예측 및 후보 선정','deeppurpose','표적 활성 예측 모델과 후보 선별 결과는 실제 CSV 컬럼과 행을 기준으로 기술한다.')]
for title,key,fallback in sections:
 head(d,title);para(d,section_summary(key,fallback))
table(d,['분석 파일','상태','규모'],[[x['name'],'확인됨',fmt(x['rows'])] for x in A['csvs'][:8]])
table(d,['물성·필터 항목','기준','결과'],markdown_table('admet',['단계','적용 규칙','결과'],10))
table(d,['독성·약동학 항목','기준','결과'],markdown_table('admet_5pct',['단계','적용 규칙','결과'],14))
table(d,['표적·후보 파일','컬럼 수','행 수'],[[x['name'],len(x['fields']),x['rows']] for x in A['csvs'] if 'rank' in x['name'].lower() or 'candidate' in x['name'].lower()][:8] or [['확인되지 않음','','']])
table(d,['도킹·생성 단계','결과 파일','행 수'],[[x['name'],'확인됨',x['rows']] for x in A['csvs'] if any(k in x['name'].lower() for k in ['docking','sampling','filtered','integrated'])][:8] or [['확인되지 않음','','']])
for name in ['toxicity_distributions_structure_filtered.png','admet_final_candidates_distributions.png','srd5a2_ar_figures_3_4_combined.png','srd5a2_ar_representative_15_molecules.png'] : image(d,name)
head(d,'6. GNINA 도킹');para(d,section_summary('docking','도킹 설정과 성공 여부는 experiment README 및 docking 결과 파일에서 읽는다.'));image(d,'7BW1_protein_user.png',3.0)
head(d,'7. 생성모델 및 재도킹');para(d,section_summary('reinvent','생성 구조와 재스크리닝·재도킹 규모는 생성 결과 및 필터 결과에서 읽는다.'))
head(d,'8. 통합 순위와 최종 후보');para(d,section_summary('integrated','최종 후보는 통합 ranking 파일의 실제 컬럼과 행을 사용한다.'))
x=csv_file('final_top40') or csv_file('integrated_original40');
if x:
 fields=[k for k in ['integrated_rank','candidate_id','source','affinity','CNNscore','integrated_score'] if k in x['fields']]; table(d,fields,[[r.get(k,'unavailable') for k in fields] for r in x['sample']])
image(d,'integrated_top10_structures.png')
head(d,'9. 연구 의의와 한계');para(d,'계산 모델과 docking score는 실험적 IC50, Ki, 억제율 또는 임상 효과의 직접 측정값이 아니다. archive에 없는 분석은 검증되지 않은 것으로 남긴다.')
head(d,'10. 추후 연구 방향');para(d,'실험 활성, 합성 가능성, 실제 용해도와 선택성 검증을 통해 계산 우선순위를 실험 결과와 연결해야 한다.')
head(d,'11. 참고문헌')
for r in A['references']:para(d,r)
d.save(OUT)
