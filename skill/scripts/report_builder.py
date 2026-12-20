from pathlib import Path
import csv
import re
from experiment_data import load, find_csv
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

ROOT=Path(__file__).parents[2]
FIG=ROOT/'report'/'figure'; DATA=ROOT/'experiment'/'data'
OUT=ROOT/'report'/'example_virtual_screening_report.docx'
BLUE=RGBColor(31,78,121)
PALE=RGBColor(234,243,248)
ARCHIVE=load()

def dynamic_summary(terms, fallback):
    hits=[]
    for name,body in ARCHIVE['markdown'].items():
        if any(t.lower() in (name+' '+body).lower() for t in terms): hits.append(body)
    if hits:
        lines=[x.strip() for x in hits[0].splitlines() if x.strip() and not x.startswith('#') and not x.startswith('|---')]
        return ' '.join(lines[:3])[:900]
    return fallback

def dynamic_csv_summary(terms, label):
    x=find_csv(ARCHIVE,terms)
    if not x:return f'{label} 결과 파일이 experiment 아카이브에서 확인되지 않았다.'
    cols=', '.join(x['fields'][:12])
    return f'{label} 결과는 {x["name"]}에서 읽었으며, {x["rows"]:,}행과 다음 컬럼을 포함한다: {cols}.'

def archive_text():
    return (ROOT/'experiment'/'README.md').read_text(encoding='utf-8', errors='replace')

def archive_count(label, fallback='확인되지 않음'):
    """Read a workflow count from the experiment archive, never from report prose."""
    text=archive_text()
    patterns=[rf'{re.escape(label)}[^\n]*?(\d[\d,]*)\s*(?:rows|candidates|outputs|successful|개|개를)?',
              rf'(\d[\d,]*)\s*[^\n]*{re.escape(label)}']
    for pattern in patterns:
        m=re.search(pattern,text,re.I)
        if m:return m.group(1)
    return fallback

def archive_workflow_rows():
    rows=[]
    for raw in archive_text().splitlines():
        is_workflow=raw.strip().startswith('->') or bool(re.search(r'\b\d[\d,]*\s+(rows|candidates|outputs|successful)',raw,re.I))
        line=raw.strip().lstrip('- ').lstrip('>').strip()
        if not line or line.startswith('`') or line.startswith('##'): continue
        if is_workflow:
            line=line.replace('->','',1).strip()
            left,sep,right=line.partition(':')
            description=(right if sep else line).strip()
            numbers=re.findall(r'\d[\d,]*(?:/\d[\d,]*)?', right if sep else line)
            m=numbers[-1] if numbers else None
            if 'additional property filters' in (left+' '+description).lower():
                block=re.search(r'additional property filters.*?(?=\n\s*->|```)', archive_text(), re.I|re.S)
                block_numbers=re.findall(r'\d[\d,]*(?:/\d[\d,]*)?', block.group(0) if block else '')
                m=block_numbers[-1] if block_numbers else m
            low=(left+' '+description).lower()
            if 'chembl' in low: stage,tool='원본','ChEMBL'
            elif 'rdkit' in low or 'lipinski' in low or 'property' in low: stage,tool='물성','RDKit'+(' Ro5' if 'lipinski' in low else '')
            elif 'toxicity' in low or 'pains' in low or 'brenk' in low: stage,tool='독성','ADMET-AI toxicity'
            elif 'admet' in low: stage,tool='약동학','ADMET-AI'
            elif 'deeppurpose' in low or 'percentile' in low: stage,tool='표적','DeepPurpose'
            elif 'scaffold' in low or 'diversity' in low: stage,tool='구조 다양성','RDKit scaffold/Morgan'
            elif 'gnina' in low: stage,tool='도킹','GNINA'
            elif 'reinvent' in low: stage,tool='생성','REINVENT'
            elif 'integrated' in low: stage,tool='통합','ranking'
            else: stage,tool=left if sep else '분석',left if sep else 'archive'
            rows.append([stage,tool,m if m else ''])
    # Compact consecutive workflow stages for the user-facing summary.
    compact=[]
    generated=False
    for row in rows:
        stage,tool,scale=row
        if stage=='생성':
            generated=True
        if generated and stage in ('분석','물성','독성','약동학','표적','구조 다양성'):
            stage,tool='재스크리닝','필터 재적용'
        if generated and stage=='도킹':
            stage,tool='재도킹','GNINA'
        if compact and compact[-1][0]==stage:
            compact[-1]=[stage, compact[-1][1] if compact[-1][1]==tool else compact[-1][1]+' / '+tool, scale or compact[-1][2]]
        else:
            compact.append([stage,tool,scale])
    return compact

def font_runs(p,size=11,bold=False,color=None):
    for r in p.runs:
        r.font.name='맑은 고딕'; r._element.rPr.rFonts.set(qn('w:eastAsia'),'맑은 고딕'); r.font.size=Pt(size); r.bold=bold
        if color: r.font.color.rgb=color
def para(d,text,size=11,bold=False):
    p=d.add_paragraph(text); p.paragraph_format.space_after=Pt(4); font_runs(p,size,bold); return p
def rich(d,parts):
    p=d.add_paragraph(); p.paragraph_format.space_after=Pt(4)
    for text,bold in parts:
        r=p.add_run(text); r.font.name='맑은 고딕'; r._element.rPr.rFonts.set(qn('w:eastAsia'),'맑은 고딕'); r.font.size=Pt(11); r.bold=bold
    return p
p=para
def heading(d,text): return para(d,text,13,True)
def image(d,name,width):
    p=d.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER
    p.add_run().add_picture(str(FIG/name),width=Inches(width))
def caption(d,text):
    p=para(d,text,9); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; font_runs(p,9,False,BLUE)
def table(d,headers,rows):
    # Keep the approved layout while normalizing archive-dependent tables.
    # Workflow: compact stage/tool/scale view.
    if len(headers)==3 and len(rows)>10:
        headers=['단계','도구','규모']
    # Toxicity cutoff and approved-drug percentile are identical for every row;
    # omit those redundant columns from the rendered report.
    if len(headers)==5 and rows and str(rows[0][0])=='AMES':
        headers=['독성 항목','의미','통과 수']
        rows=[[r[0],r[1],r[-1]] for r in rows]
    t=d.add_table(rows=1,cols=len(headers)); t.style='Table Grid'; t.alignment=WD_TABLE_ALIGNMENT.CENTER
    widths=[10000//len(headers)]*len(headers)
    for col,w in zip(t.columns,widths): col.width=w
    for i,v in enumerate(headers):
        t.rows[0].cells[i].text=str(v)
        c=t.rows[0].cells[i]; c.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
        shd=OxmlElement('w:shd'); shd.set(qn('w:fill'),'D9EAF7'); c._tc.get_or_add_tcPr().append(shd)
        for r in c.paragraphs[0].runs: r.font.name='맑은 고딕'; r._element.rPr.rFonts.set(qn('w:eastAsia'),'맑은 고딕'); r.bold=True; r.font.size=Pt(8)
    for row in rows:
        cells=t.add_row().cells
        for i,v in enumerate(row):
            cells[i].text=str(v); cells[i].vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
            for r in cells[i].paragraphs[0].runs: r.font.name='맑은 고딕'; r._element.rPr.rFonts.set(qn('w:eastAsia'),'맑은 고딕'); r.font.size=Pt(8); r.bold=(i==0)
    return t

d=Document(); sec=d.sections[0]; sec.top_margin=Inches(.55); sec.bottom_margin=Inches(.55); sec.left_margin=Inches(.55); sec.right_margin=Inches(.55)
titlep=d.add_paragraph(); titlep.alignment=WD_ALIGN_PARAGRAPH.CENTER; r=titlep.add_run('\ub525\ub7ec\ub2dd \uae30\ubc18 virtual screening\uc744 \uc774\uc6a9\ud55c SRD5A2 \ud6c4\ubcf4\ubb3c\uc9c8 \ubc1c\uad74'); r.bold=True; r.font.size=Pt(16); r.font.color.rgb=BLUE
rich(d,[(dynamic_summary(['deeppurpose','admet','rdkit'],'experiment 아카이브에서 확인 가능한 계산 결과를 단계별로 통합했다.'),False)])
workflow=archive_workflow_rows()
table(d,['단계','스크리닝 기준','잔여 규모'],workflow or [['experiment/README.md에 workflow 기록이 없음','','']])

heading(d,'1. \uc9c8\ud658 \ubc0f \ud45c\uc801 \uc120\uc815'); para(d,'\ub0a8\uc131\ud615 \ud328\ud134 \ud0c8\ubaa8\uc5d0\uc11c \uc911\uc694\ud55c \uc6d0\uc778\uc73c로 \uc81c\uc2dc\ub418\ub294 \uac83\uc740 \ud130\ubbf8\ub110 \ud0dc\ubaa8 \ubaa8\ub0ad\uc758 \ubbf8\ub2c8\uc5b4\ucc98\ud654\uc774\uba70, \ud130\ubbf8\ub110 \ud0dc\ubaa8 \ubaa8\ub0ad\uc5d0서 testosterone\uc774 5\uc54c\ud30c-reductase\uc5d0 \uc758\ud574 DHT\ub85c \ubcc0\ud658\ub418\uace0 DHT\uc640 AR\uc758 \uacb0\ud569\uc774 \ubaa8\ub0ad \uc131\uc7a5 \uc8fc\uae30, \uc989 \uc131\uc7a5\uae30 \ub2e8\ucd95\uacfc \ubaa8\ub0ad \uc18c\ud615\ud654\uc5d0 \uad00\uc5ec\ud55c\ub2e4\uace0 \ubcf4\uace0\ub418\uc5b4 \uc788\ub2e4. \ub530\ub77c\uc11c \uc2dc\ud310 \uc57d\ubb3c\uc778 5\uc54c\ud30c-reductase \uc5b5\uc81c\uc81c\uc640 \uac19\uc740 \ubc29\uc2dd\uc73c로 SRD5A2\ub97c \uc5b5\uc81c\ud558\ub294 \ud654\ud569\ubb3c\uc744 \ucc3e\ub294 \uac83\uc744 \uc8fc \ud0d0\uc0c9 \ubaa9\ud45c\ub85c \uc124\uc815\ud588\ub2e4.')
para(d,'\ud14c\uc2a4\ud1a0\uc2a4\ud14c\ub860\uacfc DHT\ub294 AR\uc744 \ud1b5\ud574 \uc548\ub4dc\ub85c\uac90 \uc2e0\ud638 \ud328\ud0a4\uc9c0\ub97c \ud65c\uc131\ud654\ud558\uba70, \uc774 \uc2e0\ud638\ub294 \ub0a8\uc131\uacfc \uc5ec\uc131 \ubaa8\ub450\uc758 \ud328\ud134 \ud0c8\ubaa8\uc640 \uad00\ub828\ub41c \uac00\ub2a5\uc131\uc774 \uc788\ub2e4. \ub2e4\ub9cc \uc548\ub4dc\ub85c\uac90 \uc2e0\ud638\uac00 \ubaa8\ub4e0 \ud0c8\ubaa8\uc758 \uc9c1\uc811\uc801\uc778 \uc6d0\uc778\uc740 \uc544\ub2c8\uba70, \uc720\uc804\uc801 \uc18c\uc778, \ubaa8\ub0ad \ubbfc\uac10\ub3c4, \uc5fc\uc99d, \uc0c9\uc18c \ubc0f \ub2e4\uc591\ud55c \uc2e0\ud638\uac00 \ud568\uaed8 \uc791\uc6a9\ud558\ub294 \ub2e4\uc694\uc778\uc131 \uc9c8\ud658\uc73c로 \ud574\uc11d\ub41c\ub2e4. \ub530\ub77c\uc11c SRD5A2\ub97c \uc8fc \ud45c\uc801\uc73c\ub85c, AR\uc744 \uc548\ub4dc\ub85c\uac90 \uc2e0\ud638\ub97c \ubcf4\uc870\uc801\uc73c로 \ubc18\uc601\ud558\ub294 \ubcf4\uc870 \ud45c\uc801\uc73c로 \uc0ac\uc6a9\ud588\ub2e4.')
table(d,['\uc9c8\ud658','\ub2e8\ubc31\uc9c8','\ubcd1\ub9ac \uae30\uc804','\uae30\ub300\ud6a8\uacfc','PDB'],[['\ud0c8\ubaa8','SRD5A2','testosterone\u2192DHT \uc804\ud658','\uc5b5\uc81c','7BW1'],['\ud0c8\ubaa8','AR','DHT/\uc548\ub4dc\ub85c\uac90 \uc2e0\ud638 \uc804\ub2ec','\ud56d\uac08\u00b7\uc2e0\ud638 \uc5b5\uc81c','2AMA, 2AM9, 1Z95']])

heading(d,'2. \ubb3c\uc131 \uae30\ubc18 \uc2a4\ud06c\ub9ac\ub2dd'); para(d,'Lipinski Ro5\ub294 \ubd84\uc790\ub7c9 500 \uc774\ud558, cLogP 5 \uc774\ud558, HBD 5 \uc774\ud558, HBA 10 \uc774\ud558\ub97c \uc758\ubbf8\ud558\uba70 \uc704\ubc18 \ud56d\ubaa9\uc774 1\uac1c \uc774\ud558\uc778 \ud654\ud569\ubb3c\uc744 \uc720\uc9c0\ud588\ub2e4.')
table(d,['\ubb3c\uc131 \ud56d\ubaa9','\uc758\ubbf8','\ucef7\uc624\ud504','percentile','\ud1b5\uacfc \uc218'],[['\ubd84\uc790\ub7c9','\ubd84\uc790 \ud06c\uae30','\u2264500','Ro5','2,502,041'],['cLogP','\uc9c0\uc6a9\uc131','\u22645','Ro5','2,502,041'],['HBD','\uc218\uc18c\uacb0\ud569 \uc8fc\uac1c','\u22645','Ro5','2,502,041'],['HBA','\uc218\uc18c\uacb0\ud569 \ubc1b\uac1c','\u226410','Ro5','2,502,041'],['Rotatable bonds','\uad6c\uc870 \uc720\uc5f0\uc131','\u226410','95%','2,395,708'],['Formal charge','\uc804\ud558 \uc0c1\ud0dc','\u22121~+1','99.9%','2,500,299'],['Heavy atoms','\ube44\uc218\uc18c \uc6d0\uc790 \uc218','10~45','98.9%','2,474,276'],['TPSA','\uadf9\uc131 \ud45c\uba74\uc801','\u2264140 \u00c5\u00b2','95%','2,381,258'],['\ucd5c\uc885 \ud544\ud130 \ud1b5\uacfc','\uc804\uccb4 \uae30\uc900','\ubaa8\ub450 \ud1b5\uacfc','-','2,292,579']])

heading(d,'3. \ub3c5\uc131 \uc608\uce21 \uae30\ubc18 \uc2a4\ud06c\ub9ac\ub2dd'); para(d,'ADMET-AI\uc758 11\uac1c \ub3c5\uc131 \ud56d\ubaa9\uc744 \ud3c9\uac00\ud558\uace0 \ubaa8\ub4e0 \uc608\uce21\uac12\uc774 0.5 \ubbf8\ub9cc\uc778 \ud6c4\ubcf4\ub97c \uc720\uc9c0\ud588\ub2e4. \uc2b9\uc778\uc57d\ubb3c percentile 99 \uae30\uc900\uacfc\ub3c4 \ube44\uad50\ud588\ub2e4.'); table(d,['\ub3c5\uc131 \ud56d\ubaa9','\uc758\ubbf8','\ucef7\uc624\ud504','\uc2b9\uc778\uc57d\ubb3c percentile \uae30\uc900','\ud1b5\uacfc \uc218'],[['AMES','\ub3cc\uc5f0\ubcc0\uc774','<0.5','\u226499','1,769,448'],['Carcinogens_Lagunin','\uc554 \ubc1c\uc0dd \uac00\ub2a5\uc131','<0.5','\u226499','2,241,160'],['ClinTox','\uc784\uc0c1 \ub3c5\uc131','<0.5','\u226499','2,038,419'],['DILI','\uc57d\ubb3c\uc131 \uac04\uc190\uc0c1','<0.5','\u226499','452,633'],['hERG','\uc2ec\uc7a5 \uc804\uae30\uc0dd\ub9ac \uc704\ud5d8','<0.5','\u226499','845,240'],['Skin_Reaction','\ud53c\ubd80 \ubc18\uc751','<0.5','\u226499','1,497,990'],['SR-ARE','\uc0b0\ud654\uc2a4\ud2b8\ub808스','<0.5','\u226499','1,627,456'],['SR-ATAD5','DNA \uc190\uc0c1 \uc2e0\ud638','<0.5','\u226499','2,249,505'],['SR-HSE','\ud575\uc0c1 \uc2b9\uc555 \ubc18\uc751','<0.5','\u226499','2,256,764'],['SR-MMP','\ubbf8토콘드리아 \uc190상','<0.5','\u226499','1,614,771'],['SR-p53','p53 \uc2e0\ud638','<0.5','\u226499','2,194,386'],['\ucd5c\uc885 \ud1b5\uacfc','11\uac1c \ud56d\ubaa9 \ubaa8\ub450 \ud1b5\uacfc','<0.5','\u226499','38,669']]); rich(d,[('\ub3c5\uc131 \uc2a4\ud06c\ub9ac\ub2dd \ud6c4 \ucd5c\uc885 \ud6c4\ubcf4\ub294 ',False),('38,669\uac1c',True),('\ub85c, \uc9c1\uc804 \ub2e8\uacc4 \ub300\ube44 1.69%\ub2e4.',False)]); image(d,'toxicity_distributions_structure_filtered.png',6.1); caption(d,'\uadf8\ub9bc 1. \ub3c5\uc131 \ud544\ud130 \uc804 \ubd84\ud3ec\ub2e4.')

heading(d,'4. \uc57d\ub3d9\ud559 \uc608\uce21 \uae30\ubc18 \uc2a4\ud06c\ub9ac\ub2dd'); para(d,'\uc6a9\ud574\ub3c4\u00b7\ud761\uc218\u00b7\ud22c\uacfc\ub294 \ud558\uc704 5%, CYP\uc640 clearance\ub294 \uc0c1\uc704 5%, \ubc18\uac10\uae30\ub294 p01~p99 \ubc94\uc704 \ubc16\uc744 \uc81c\uac70\ud588\ub2e4.'); table(d,['\uc57d\ub3d9\ud559 \ud56d\ubaa9','\uc758\ubbf8','\ucef7\uc624\ud504','\ub0b4\ubd80 percentile','\ud1b5\uacfc \uc218'],[['Solubility_AqSolDB','\uc6a9\ud574\ub3c4','\u2265-4.389662','p05 \uc774\uc0c1','36,735'],['Bioavailability_Ma','\uacbd\uad6c \uc0dd\uccb4\uc774\uc6a9\ub960','\u22650.382638','p05 \uc774\uc0c1','34,808'],['HIA_Hou','\uc7a5 \ud761\uc218','\u22650.185411','p05 \uc774\uc0c1','34,364'],['PAMPA_NCATS','\uc218\ub3d9 \ud22c\uacfc','\u22650.014983','p05 \uc774\uc0c1','33,894'],['Caco2_Wang','\uc138\ud3ec \ud22c\uacfc','\u2265-6.439328','p05 \uc774\uc0c1','33,186'],['CYP1A2~3A4','\ub300\uc0ac \uc2e0\ud5a5','\uc0c1\uc704 5% \uc81c\uac70','p95 \uc774\ud558','28,155'],['Clearance','\uac04\u00b7microsome \uccad\uc18c','\uc0c1\uc704 5% \uc81c\uac70','p95 \uc774\ud558','27,441'],['Half_Life_Obach','\ubc18\uac10\uae30','p01~p99','p01~p99','27,025']]); rich(d,[('\uc57d\ub3d9\ud559 \uc2a4\ud06c\ub9ac\ub2dd \ud6c4 \ucd5c\uc885 \ud6c4\ubcf4\ub294 ',False),('27,025\uac1c',True),('\ub85c, \uc9c1\uc804 \ub2e8\uacc4 \ub300\ube44 69.9%\ub2e4.',False)]); image(d,'admet_final_candidates_distributions.png',6.1); caption(d,'\uadf8\ub9bc 2. \uc57d\ub3d9\ud559 \ubc0f \ub300\uc0ac \uc608\uce21 \ubd84\ud3ec\ub2e4.')

heading(d,'5. \ud45c\uc801 \ud65c\uc131 \uc608\uce21 \ubc0f \ud6c4\ubcf4 \uc120\uc815'); para(d,'ProfhEX\ub294 SRD5A2 \ud45c\uc801 \uc9c0\uc815\uc774 \ubd88\uac00\ub2a5\ud574 \uc801\uc6a9\ud558\uc9c0 \ubabb\ud588\ub2e4. DeepPurpose MPNN_CNN_BindingDB_IC50\ub85c 27,025\uac1c SMILES\uc640 SRD5A2(P31213), AR(P10275) \uc11c\uc5f4\uc744 \uc785\ub825\ud588\ub2e4. 60/60 percentile \uae30\uc900 9,920\uac1c\ub97c \ud0d0\uc0c9 \ud6c4\ubcf4\ub85c \uc815\uc758\ud558\uace0 7:3 \uac00\uc911\ud569\uc73c\ub85c \uc6b0\uc120\uc21c\uc704\ub97c \uacc4\uc0b0\ud588\ub2e4.')
image(d,'srd5a2_ar_figures_3_4_combined.png',6.5); caption(d,'Figure 3-4. SRD5A2-AR percentile 산점도와 cutoff 전환 분석이다.')
table(d,['선별 구성','기준','결과'],[['우선순위 상위 100','서로 다른 Bemis--Murcko scaffold에서 1개씩','100개'],['구조 다양성 보강 100','Morgan fingerprint greedy와 scaffold 중복 제한','100개'],['최종 후보','동일 scaffold 최대 2개','200개, 192개 scaffold']])
image(d,'srd5a2_ar_representative_15_molecules.png',6.1); caption(d,'그림 5. 대표 화합물의 scaffold와 BRICS 잔기 다양성이다.')

heading(d,'6. GNINA \ub3c4\ud0b9'); image(d,'7BW1_protein_user.png',3.0); caption(d,'\uadf8\ub9bc 5. 7BW1 \ub2e8\ubc31\uc9c8\u00b7\ub9ac\uac04\ub4dc\u00b7\uc774\uc628 \uad6c\uc870\ub2e4.'); para(d,'finasteride \uc2dc\ud5d8\uacfc \ub3d9\uc77c\ud55c box\ub780 7BW1 NDX adduct \uc88c\ud45c\ub85c \ud655\uc815\ud55c \ud0d0\uc0c9 \uc601\uc5ed\uacfc \ud06c\uae30\ub97c \ubaa8\ub4e0 \ud6c4\ubcf4\uc5d0 \uadf8\ub300\ub85c \uc7ac\uc0ac\uc6a9\ud588\ub2e4\ub294 \ub73b\uc774\ub2e4. GNINA v1.3.3, CPU 8\ucf54\uc5b4, exhaustiveness 8, seed 42, num_modes 3\ub97c \uace0\uc815\ud588\ub2e4. NADPH mechanism-based inhibition\uc740 \ubc18\uc751\uc131 \uc911\uac04\uccb4\uac00 \ud6a8\uc18c\ub97c \uc2dc\uac04 \uc758\uc874\uc801\uc774\uac70\ub098 \ube44\uac00\uc5ed\uc801\uc73c\ub85c \uc5b5\uc81c\ud558\ub294 \uac1c\ub150\uc774\ubbc0\ub85c docking score\ub9cc\uc73c\ub85c \ub3d9\uc77c \uae30\uc804\uc744 \uc8fc\uc7a5\ud560 \uc218 \uc5c6\ub2e4. 200\uac1c\ub97c affinity, CNNscore, pose \ubc0f \ud65c\uc131 \uc6b0\uc120\uc21c\uc704\ub85c \ud3c9\uac00\ud574 1\ucc28 40\uac1c\ub97c \uc120\ubcc4\ud588\ub2e4.')
heading(d,'7. REINVENT \uc0dd\uc131 \ubc0f \uc7ac\ub3c4\ud0b9'); para(d,'1\ucc28 40\uac1c\uc5d0\uc11c \uac01 10\uac1c\uc529 \uc0c8 \uad6c\uc870\ub97c \uc0dd\uc131\ud588\ub2e4. 331\uac1c \uace0\uc720 \uad6c\uc870\uc5d0 MW, LogP, HBD, HBA, PAINS, SA, seed Tanimoto, scaffold \uc911\ubcf5 \uae30\uc900\uc744 \uc801\uc6a9\ud574 2\ucc28 45\uac1c\ub97c \ub0a8\uae30\uace0 \uc7ac\ub3c4\ud0b9\ud588\ub2e4.')
para(d,'1차 40개 seed에서 각 10개씩 총 400개를 생성했다. 중복과 유효성을 검사해 331개의 고유 구조를 남기고, 앞선 독성·약동학 기준을 재적용해 2차 45개를 남기고 동일 GNINA 조건으로 재도킹했다.')
heading(d,'8. \ud1b5\ud569 \uc21c\uc704\uc640 \ucd5c\uc885 \ud6c4\ubcf4'); para(d,'1\ucc28 40\uac1c\uc640 2\ucc28 45\uac1c\ub97c \ud1b5\ud569\ud574 \uc0c1\uc704 40\uac1c\ub97c \uc120\uc815\ud588\ub2e4.')
ranking_candidates=[DATA/'final_top40_integrated.csv',DATA/'integrated_original40_new45_ranking.csv']
ranking_file=next((p for p in ranking_candidates if p.exists()),None)
if ranking_file:
    with ranking_file.open(encoding='utf-8') as f: rows=list(csv.DictReader(f))
    fields=list(rows[0]) if rows else []
    preferred=[x for x in ['integrated_rank','candidate_id','source','affinity','CNNscore','integrated_score'] if x in fields]
    headers=preferred or fields[:6]
    table(d,headers,[[r.get(k,'unavailable') for k in headers] for r in rows[:40]])
else:
    para(d,'통합 최종 순위 CSV가 experiment/data에서 확인되지 않았다.')
top10=next((x for x in ['integrated_top10_structures.png','top10_structures.png'] if (FIG/x).exists()),None)
if top10:image(d,top10,6.1); caption(d,'Top structures supplied by the experiment archive.')
heading(d,'9. \uc5f0\uad6c \uc758\uc758\uc640 \ud55c\uacc4'); para(d,'\ubcf8 \uc5f0\uad6c\ub294 \ubb3c\uc131, \ub3c5\uc131, \uc57d\ub3d9\ud559, \ud45c\uc801 \ud65c\uc131, \uad6c\uc870 \ub2e4\uc591\uc131, docking\uacfc \uc0dd\uc131\ubaa8\ub378\uc744 \ud558\ub098\uc758 \uc21c\ucc28\uc801 \uc2a4\ud06c\ub9ac\ub2dd \ud750\ub984\uc73c\ub85c \uc5f0\uacb0\ud574 \ub300\uaddc\ubaa8 ChEMBL \uacf5\uac04\uc744 \ud6a8\uc728\uc801\uc73c\ub85c \ucd95\uc18c\ud588\ub2e4. \ud2b9\ud788 SRD5A2\ub97c \uc8fc \ud45c\uc801\uc73c\ub85c \uc124\uc815\ud558\uace0 AR \ud65c\uc131\uc744 \ubcf4\uc870 \uc815\ubcf4\ub85c \ud65c\uc6a9\ud558\uba70, \uc2e0\ub8b0\uc131\uacfc \uad6c\uc870 \ub2e4\uc591\uc131\uc744 \ud568\uaed8 \uace0\ub824\ud55c \uc810\uc5d0 \uc758\uc758\uac00 \uc788\ub2e4.')
para(d,'\ud55c\ud3b8 DeepPurpose \uc608\uce21\uac12\uacfc GNINA docking score\ub294 \uc2e4\ud5d8 IC50, Ki, \uc2e4\uc81c \uc5b5\uc81c\uc728\uc774 \uc544\ub2c8\uba70, finasteride\uc758 NADPH \uad00\ub828 mechanism-based inhibition\uc744 \uc77c\ubc18 \ub3c4\ud0b9 \uc810\uc218\ub9cc\uc73c\ub85c \uc7ac\ud604\ud560 \uc218 \uc5c6\ub2e4. \ub610\ud55c ProfhEX\ub97c \uc801\uc6a9\ud558\uc9c0 \ubabb\ud588\uace0, \uc608\uce21 \uc6a9\ud574\ub3c4\uc640 \ud569\uc131 \uac00\ub2a5\uc131\uc744 \ub3c5\ub9bd\uc801\uc73c로 \uac80\uc99d\ud558\uc9c0 \ubabb\ud588\uc73c\uba70, \ucd5c\uc885 \ud6c4\ubcf4\ub294 \uc2e4\ud5d8\uc801 \ud6a8\ub825\uc744 \uc99d\uba85\ud558\ub294 \ub2e8\uacc4\uac00 \ud544\uc694\ud558\ub2e4.')
heading(d,'10. \ucd94\ud6c4 \uc5f0\uad6c \ubc29\ud5a5'); para(d,'\ud6c4\uc18d \uc5f0\uad6c\uc5d0\uc11c\ub294 finasteride\ub97c \ud3ec\ud568\ud55c \uc2b9\uc778\uc57d\ubb3c\uacfc \uc0c1\uc704 \ud6c4\ubcf4\uc758 \uad6c\uc870, \uacb0\ud569 \uc790\uc138, \ubc18\uc751\uc131 \uae30\uc804\uc744 \ube44\uad50\ud558\uace0, SRD5A2\uc5d0 \ud2b9\ud654\ub41c \ud65c\uc131 \uc608\uce21 \ubaa8\ub378\uc744 \uac1c\ubc1c\ud574 \uc608\uce21 \uc2e0\ub8b0\uc131\uc744 \ub192\uc5ec\uc57c \ud55c\ub2e4. \ub610\ud55c \ucd94\uac00 \ud6c4\ubcf4\ub294 \ud569\uc131 \uac00\ub2a5\uc131, \uc2e4\uc81c \uc6a9\ud574\ub3c4, \uc138\ud3ec \ubc18\uc751\uacfc \ud6a8\uc18c \uc800\ud574 \uc2e4\ud5d8\uc744 \uc21c\ucc28\uc801\uc73c로 \uc218\ud589\ud574 \uacc4\uc0b0 \uc21c\uc704\ub97c \uc2e4\ud5d8\uc801 \ud6a8\ub825\uc73c로 \uc804\ud658\ud558\ub294 \uac83\uc774 \ud544\uc694\ud558\ub2e4.')
heading(d,'11. \ucc38\uace0\ubb38\ud5cc')
for x in (ROOT/'experiment/references.txt').read_text(encoding='utf-8').splitlines():
    if x.strip(): para(d,x)

for par in d.paragraphs:
    for run in par.runs:
        run.font.name='맑은 고딕'; run._element.rPr.rFonts.set(qn('w:eastAsia'),'맑은 고딕')
for tbl in d.tables:
    for row_i,row in enumerate(tbl.rows):
        for cell_i,cell in enumerate(row.cells):
            cell.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
            for par in cell.paragraphs:
                for run in par.runs:
                    run.font.name='맑은 고딕'; run._element.rPr.rFonts.set(qn('w:eastAsia'),'맑은 고딕'); run.font.size=Pt(8); run.bold=(cell_i==0 or row_i==0)
            if row_i==0:
                shd=OxmlElement('w:shd'); shd.set(qn('w:fill'),'D9EAF7'); cell._tc.get_or_add_tcPr().append(shd)
d.save(OUT)
