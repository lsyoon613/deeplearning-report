from pathlib import Path
import csv
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

ROOT = Path(__file__).parents[1]
FIG = ROOT/'report'/'figure'; DATA = ROOT/'experiment'/'data'
OUT = ROOT/'report'/'example_virtual_screening_report.docx'
BLUE = RGBColor(31, 78, 121)

def shade(cell, fill='D9EAF7'):
    tcPr = cell._tc.get_or_add_tcPr(); shd = OxmlElement('w:shd'); shd.set(qn('w:fill'), fill); tcPr.append(shd)
def set_cell(cell, text, bold=False):
    cell.text = str(text); cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    for p in cell.paragraphs:
        for r in p.runs: r.font.name='맑은 고딕'; r.font.size=Pt(9); r.bold=bold
def table(doc, headers, rows):
    t=doc.add_table(rows=1, cols=len(headers)); t.alignment=WD_TABLE_ALIGNMENT.CENTER; t.style='Table Grid'
    for i,h in enumerate(headers): set_cell(t.rows[0].cells[i], h, True); shade(t.rows[0].cells[i])
    for row in rows:
        cells=t.add_row().cells
        for i,v in enumerate(row): set_cell(cells[i], v, i==0)
    return t
def heading(doc, text, level=1):
    p=doc.add_paragraph(); r=p.add_run(text); r.bold=True; r.font.name='맑은 고딕'; r.font.color.rgb=BLUE; r.font.size=Pt(13 if level==1 else 11); return p
def para(doc, text):
    p=doc.add_paragraph(text); p.paragraph_format.space_after=Pt(5)
    for r in p.runs: r.font.name='맑은 고딕'; r.font.size=Pt(11)
    return p
def fig(doc, name, caption):
    doc.add_picture(str(FIG/name), width=Inches(6.3)); p=doc.paragraphs[-1]; p.alignment=WD_ALIGN_PARAGRAPH.CENTER
    q=doc.add_paragraph(caption); q.alignment=WD_ALIGN_PARAGRAPH.CENTER
    for r in q.runs: r.italic=True; r.font.size=Pt(9); r.font.color.rgb=BLUE
def flow_layout(doc, rows):
    outer=doc.add_table(rows=1, cols=2); outer.alignment=WD_TABLE_ALIGNMENT.CENTER
    outer.columns[0].width=Inches(1.8); outer.columns[1].width=Inches(5.0)
    outer.cell(0,0).paragraphs[0].add_run().add_picture(str(FIG/'workflow_vertical.png'), width=Inches(1.45))
    inner=outer.cell(0,1).add_table(rows=1, cols=2); inner.style='Table Grid'
    for i,h in enumerate(['단계','잔여 규모']): set_cell(inner.rows[0].cells[i],h,True); shade(inner.rows[0].cells[i])
    for a,b in rows:
        c=inner.add_row().cells; set_cell(c[0],a,True); set_cell(c[1],b)

doc=Document(); sec=doc.sections[0]; sec.top_margin=Inches(.65); sec.bottom_margin=Inches(.65); sec.left_margin=Inches(.7); sec.right_margin=Inches(.7)
styles=doc.styles['Normal']; styles.font.name='맑은 고딕'; styles.font.size=Pt(11)
p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; r=p.add_run('딥러닝 기반 virtual screening을 이용한 SRD5A2 후보물질 발굴'); r.bold=True; r.font.size=Pt(17); r.font.color.rgb=BLUE
heading(doc,'전체 workflow',1)
flow_layout(doc,[('ChEMBL-37','2,897,819'),('RDKit/Ro5·물성','2,292,579 (79.1%)'),('독성','38,669 (1.7%)'),('ADME/PK','27,025 (69.9%)'),('활성 예측','9,920 (36.7%)'),('구조 다양성·1차 도킹','200 → 40 (20.0%)'),('REINVENT 생성·스크리닝','45 (11.3%)'),('재도킹·통합·최종 선정','40 (47.1% of 85)')])
heading(doc,'1. 질환 및 표적 선정',1)
para(doc,'남성형 탈모와 여성형 패턴 탈모는 안드로겐 신호와 관련되므로 안드로겐 대사 및 수용체를 함께 고려했다. SRD5A2는 testosterone을 DHT로 전환하는 효소로서 탈모 병리와의 연결이 직관적이고 human SRD5A2 구조 7BW1을 사용할 수 있어 주 표적으로 선정했다. AR은 DHT와 결합하는 핵수용체이므로 보조 표적으로 포함했다. SRD5A2는 막 단백질이며 finasteride의 NADPH 의존성 mechanism-based inhibition이 관여하므로 일반적인 docking score만으로 기전을 재현할 수 없다는 한계가 있다.')
table(doc,['질환','단백질','병리 기전','기대효과','PDB'],[['탈모','SRD5A2','testosterone→DHT 전환','억제','7BW1'],['탈모','AR','DHT/안드로겐 신호 전달','길항·신호 억제','2AMA, 2AM9, 1Z95']])
heading(doc,'2. 물성 기반 스크리닝',1)
para(doc,'RDKit으로 SMILES 유효성, 분자량, cLogP, HBD, HBA, rotatable bonds, formal charge, heavy atoms, TPSA를 계산했다. ADMET-AI에서는 Solubility_AqSolDB, Bioavailability_Ma, HIA_Hou, PAMPA_NCATS, Caco2_Wang, CYP1A2/2C19/2C9/2D6/3A4, Clearance_Hepatocyte_AZ, Clearance_Microsome_AZ, Half_Life_Obach와 11개 독성 endpoint를 사용했다.')
heading(doc,'2. 물성 기반 스크리닝',1)
para(doc,'Lipinski Ro5 위반을 1개 이하로 제한하고 rotatable bonds≤10, formal charge −1~+1, heavy atoms 10–45, TPSA≤140을 추가 적용했다. 추가 네 기준을 모두 통과한 규모는 2,292,579개였다. 승인약물과 비교할 때 이 단계의 cutoff는 후보군 분포의 약 95 percentile에 해당하는 내부 기준이다.')
table(doc,['물성 항목','의미','컷오프','percentile','통과 화합물 수'],[['분자량','분자 크기','≤500','Ro5','2,502,041'],['cLogP','지용성','≤5','Ro5','2,502,041'],['HBD','수소결합 주개','≤5','Ro5','2,502,041'],['HBA','수소결합 받개','≤10','Ro5','2,502,041'],['Rotatable bonds','구조 유연성','≤10','약 95%','2,395,708'],['Formal charge','전하 상태','−1~+1','약 99.9%','2,500,299'],['Heavy atoms','비수소 원자 수','10~45','약 98.9%','2,474,276'],['TPSA','극성 표면적','≤140 Å²','약 95%','2,381,258'],['최종 물성 필터 통과','전체 기준','모두 통과','-','2,292,579']])
para(doc,'Ro5 통과 집합에서 rotatable bonds 중앙값은 5, TPSA 중앙값은 75.71이며, 적용한 10개 및 140 Å² 기준은 각각 대략 95 percentile에 해당했다. 승인약물 percentile은 후보군의 비정상치를 확인하는 보조 기준으로 해석했다.')
heading(doc,'3. 독성 예측 기반 스크리닝',1)
para(doc,'구조 경고와 함께 ADMET-AI의 AMES, carcinogenicity, ClinTox, DILI, hERG, skin reaction, SR-ARE, SR-ATAD5, SR-HSE, SR-MMP, SR-p53를 평가했다. 11개 예측값이 모두 0.5 미만인 후보는 38,669개였다. 승인약물 percentile≤99 기준 통과 집합은 2,128,382개였고, 두 기준의 교집합은 38,669개로 내부 확률 기준이 더 엄격했다.')
fig(doc,'toxicity_distributions_structure_filtered.png','그림 1. 독성 필터 전 후보 집합의 예측 분포다.')
para(doc,'독성 11개 항목의 cutoff는 모두 예측값 0.5 미만이다. 구조 필터 후 기준 집합은 2,284,570개로 요약되며, 항목별 cutoff 이상 비율은 AMES 22.55%, Carcinogens_Lagunin 1.90%, ClinTox 10.77%, DILI 80.19%, hERG 63.00%, Skin_Reaction 34.43%, SR-ARE 28.76%, SR-ATAD5 1.53%, SR-HSE 1.22%, SR-MMP 29.32%, SR-p53 3.95%다. 승인약물 percentile≤99 통과는 2,128,382개(93.16%)였고, 두 기준의 교집합은 38,669개였다.')
fig(doc,'admet_final_candidates_distributions.png','그림 2. ADMET-AI 약동학 및 대사 예측 분포다.')
heading(doc,'4. ADMET-AI 약동학 필터',1)
para(doc,'38,669개에 대해 용해도·흡수·투과 항목은 하위 5%(p05 미만), CYP와 clearance는 상위 5%(p95 초과), 반감기는 p01 미만 또는 p99 초과를 제거했다. 구체적인 cutoff는 Solubility_AqSolDB −4.389662, Bioavailability_Ma 0.382638, HIA_Hou 0.185411, PAMPA_NCATS 0.014983, Caco2_Wang −6.439328, CYP1A2 0.316362, CYP2C19 0.474264, CYP2C9 0.195501, CYP2D6 0.289488, CYP3A4 0.383758, hepatocyte clearance 93.455828, microsome clearance 71.844228이다. 반감기 범위는 −24.560486~52.947645이며 결과는 27,025개다. 후보군 내부 percentile 기준을 승인약물 기준과 비교했을 때 내부 기준 통과 물질 중 승인약물 기준만 탈락한 물질은 0개였다.')
heading(doc,'5. 표적 활성 예측 및 후보 선정',1)
para(doc,'ProfhEX에서 SRD5A2를 직접 지정하는 로컬·웹 사용이 가능하지 않아 적용하지 못했다. 대신 DeepPurpose의 MPNN_CNN_BindingDB_IC50 모델에 27,025개 SMILES와 human SRD5A2(P31213), AR(P10275) 서열을 입력했다. 두 표적 각각 27,025개 예측을 얻었으며, 출력은 실험 IC50가 아니라 BindingDB 학습 기반 예측값이다. 두 표적 percentile이 모두 60 이상인 9,920개를 탐색 후보로 정의하고 0.7×SRD5A2 percentile+0.3×AR percentile로 우선순위를 계산했다.')
fig(doc,'srd5a2_ar_percentile_scatter_60_60.png','그림 3. SRD5A2와 AR 예측 percentile의 관계다. 점선은 60/60 탐색 기준이다.')
fig(doc,'srd5a2_ar_percentile_cutoff_transition.png','그림 4. percentile cutoff 변화에 따른 후보 전환이다.')
para(doc,'서로 다른 Bemis–Murcko scaffold에서 우선순위가 높은 100개를 먼저 선택하고 Morgan fingerprint 기반 다양성 greedy 선택으로 100개를 추가했다. 동일 scaffold 최대 2개를 적용한 결과 200개와 약 192개의 고유 scaffold를 확보했다.')
fig(doc,'srd5a2_ar_representative_15_molecules.png','그림 5. scaffold·BRICS 잔기 관점의 대표 구조다.')
heading(doc,'6. GNINA 도킹',1)
doc.add_picture(str(FIG/'7BW1_protein_user.png'), width=Inches(4.8)); doc.paragraphs[-1].alignment=WD_ALIGN_PARAGRAPH.CENTER
para(doc,'receptor는 NDX adduct, OLC lipid, sulfate 등을 제거한 human SRD5A2 단백질 구조를 사용했다. box를 finasteride마다 새로 계산했다는 뜻이 아니라, 7BW1에 결합한 NDX adduct의 좌표를 box ligand로 사용해 finasteride 시험에서 확정한 동일한 탐색 영역과 크기를 200개 및 45개에 그대로 재사용했다는 뜻이다. GNINA v1.3.3 Docker, CPU 8코어, exhaustiveness 8, seed 42, num_modes 3, CNN rescoring을 고정했다.')
para(doc,'Finasteride는 SRD5A2에서 NADPH와 연관된 반응성 mechanism-based inhibition을 보이는 물질이다. 이는 효소가 기질 또는 보조인자와 반응하는 과정에서 생성된 반응성 중간체가 효소를 비가역적 또는 시간 의존적으로 억제하는 개념이므로, 단순한 비공유결합 pose와 affinity score만으로 동일한 기전을 주장할 수 없다. 200개를 도킹한 뒤 affinity, CNNscore, pose의 안정성 및 표적활성 우선순위를 함께 고려해 1차 40개를 선별했다.')
heading(doc,'7. REINVENT 생성 및 재도킹',1)
para(doc,'1차 40개 seed에서 각 10개씩 신규 구조를 생성하도록 기존 REINVENT4 환경을 사용했다. 생성 고유 구조는 331개였고 MW≤500, LogP≤5, HBD≤5, HBA≤10, PAINS 없음, SA≤6.5, seed Tanimoto<0.95, scaffold 중복 제한을 적용했다. 동일 ADMET 기준을 다시 적용해 2차 45개를 남겼으며, 45개 모두 같은 receptor·box·GNINA 조건으로 재도킹했다.')
heading(doc,'8. 통합 순위와 최종 후보',1)
para(doc,'1차 40개와 2차 45개를 합쳐 affinity 35%, CNNscore 15%, SRD5A2 activity 30%, AR activity 20%의 percentile 기반 통합 순위를 계산했다. 아래 표는 통합 상위 40개이며, 통합 점수는 표에서 제외해 affinity와 CNNscore 및 표적 예측값을 중심으로 제시했다.')
with (DATA/'final_top40_integrated.csv').open(encoding='utf-8') as f: rows=list(csv.DictReader(f))[:40]
table(doc,['순위','ID','출처','affinity','CNNscore'],[[r['integrated_rank'],r['candidate_id'],'1차' if r['source']=='original_40' else '2차',r['affinity'],r['CNNscore']] for r in rows])
fig(doc,'integrated_top10_structures.png','그림 6. 통합 순위 상위 10개 구조다. 각 패널에 순위와 SMILES를 표시했다.')
heading(doc,'9. 연구 의의와 한계',1)
para(doc,'본 연구는 물성, 구조 경고, 독성, 약동학, 표적 활성 예측, 구조 다양성, docking, 생성모델을 연결해 대규모 ChEMBL 공간을 단계적으로 축소했다는 의의가 있다. 특히 SRD5A2와 AR을 함께 고려하고, 단일 scaffold 반복을 제한해 후속 실험에서 구조적 선택지를 확보했다.')
para(doc,'한계로는 DeepPurpose 예측이 실험 potency를 보장하지 않고, GNINA score가 실제 IC50·Ki나 mechanism-based inhibition을 증명하지 않는다는 점이 있다. ProfhEX는 적용하지 못했고, 용해도는 예측값에 의존했으며 합성 가능성의 독립적인 검토가 충분하지 않았다. 후속 연구에서는 finasteride 및 승인 약물과의 구조·결합 자세·반응성 기전 비교, SRD5A2 특화 활성 모델 개발, 합성 가능성 평가와 실험 검증이 필요하다.')
heading(doc,'10. 참고문헌',1)
refs=(ROOT/'experiment'/'references.txt').read_text(encoding='utf-8').splitlines()
for x in refs:
    if x.strip(): para(doc,x)
doc.save(OUT); print(OUT)
