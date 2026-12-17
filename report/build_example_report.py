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
    p=doc.add_paragraph(); r=p.add_run(text); r.bold=True; r.font.name='맑은 고딕'; r.font.color.rgb=BLUE; r.font.size=Pt(15 if level==1 else 12); return p
def para(doc, text):
    p=doc.add_paragraph(text); p.paragraph_format.space_after=Pt(5)
    for r in p.runs: r.font.name='맑은 고딕'; r.font.size=Pt(11)
    return p
def fig(doc, name, caption):
    doc.add_picture(str(FIG/name), width=Inches(6.3)); p=doc.paragraphs[-1]; p.alignment=WD_ALIGN_PARAGRAPH.CENTER
    q=doc.add_paragraph(caption); q.alignment=WD_ALIGN_PARAGRAPH.CENTER
    for r in q.runs: r.italic=True; r.font.size=Pt(9); r.font.color.rgb=BLUE

doc=Document(); sec=doc.sections[0]; sec.top_margin=Inches(.65); sec.bottom_margin=Inches(.65); sec.left_margin=Inches(.7); sec.right_margin=Inches(.7)
styles=doc.styles['Normal']; styles.font.name='맑은 고딕'; styles.font.size=Pt(11)
p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; r=p.add_run('딥러닝 기반 virtual screening을 이용한\nSRD5A2 후보물질 발굴'); r.bold=True; r.font.size=Pt(20); r.font.color.rgb=BLUE
para(doc,'본 보고서는 ChEMBL-37 화합물에 RDKit, ADMET-AI, DeepPurpose, GNINA, REINVENT를 순차 적용하여 human SRD5A2 후보물질을 우선순위화한 계산 연구를 정리한다. 모든 점수는 후보 비교를 위한 계산 지표이며 실험적 IC50, Ki 또는 억제기전의 증거가 아니다.')
heading(doc,'전체 workflow',1)
para(doc,'ChEMBL-37 2,897,819개 → RDKit 유효 2,897,804개 → Ro5≤1 2,502,041개 → 물성 필터 2,292,579개 → 독성 11항목 <0.5인 38,669개 → ADME/PK 27,025개 → SRD5A2·AR percentile ≥60인 9,920개 → 구조 다양성 200개 → GNINA 원래 후보 40개 → REINVENT 유래 45개 → 통합 최종 상위 40개로 축소했다.')
table(doc,['단계','기준','잔여 규모'],[['원자료','ChEMBL-37','2,897,819'],['물성','Ro5≤1 및 추가 4개 기준','2,292,579'],['독성','ADMET-AI 11개 예측값 <0.5','38,669'],['약동학','흡수·CYP·clearance·반감기 percentile','27,025'],['활성','SRD5A2·AR percentile ≥60','9,920'],['구조 다양성','scaffold 및 Morgan 기반','200'],['도킹·생성','원래 40 + 신규 45','85']])
heading(doc,'1. 질환 및 표적 선정',1)
para(doc,'남성형 탈모와 여성형 패턴 탈모는 안드로겐 신호와 관련되므로 안드로겐 대사 및 수용체를 함께 고려했다. SRD5A2는 testosterone을 DHT로 전환하는 효소로서 탈모 병리와의 연결이 직관적이고 human SRD5A2 구조 7BW1을 사용할 수 있어 주 표적으로 선정했다. AR은 DHT와 결합하는 핵수용체이므로 보조 표적으로 포함했다. SRD5A2는 막 단백질이며 finasteride의 NADPH 의존성 mechanism-based inhibition이 관여하므로 일반적인 docking score만으로 기전을 재현할 수 없다는 한계가 있다.')
table(doc,['질환','단백질','병리 기전','기대효과','PDB'],[['탈모','SRD5A2','testosterone→DHT 전환','억제','7BW1'],['탈모','AR','DHT/안드로겐 신호 전달','길항·신호 억제','2AMA, 2AM9, 1Z95']])
heading(doc,'2–3. 데이터와 물성 스크리닝',1)
para(doc,'RDKit으로 SMILES 유효성, 분자량, cLogP, HBD, HBA, rotatable bonds, formal charge, heavy atoms, TPSA를 계산했다. ADMET-AI는 용해도, 흡수, 투과, CYP, clearance, 반감기 및 독성 관련 예측값을 제공했다. Lipinski Ro5 위반을 1개 이하로 제한하고 rotatable bonds≤10, formal charge −1~+1, heavy atoms 10–45, TPSA≤140을 추가 적용했다. 추가 네 기준을 모두 통과한 규모는 2,292,579개였다.')
table(doc,['Ro5 위반','화합물 수'],[['0개','1,957,521'],['1개','544,520'],['2개','301,791'],['3개','88,199'],['4개','5,773'],['invalid SMILES','15']])
para(doc,'Ro5 통과 집합에서 rotatable bonds 중앙값은 5, TPSA 중앙값은 75.71이며, 적용한 10개 및 140 Å² 기준은 각각 대략 95 percentile에 해당했다. 승인약물 percentile은 후보군의 비정상치를 확인하는 보조 기준으로 해석했다.')
heading(doc,'4–5. 독성 및 약동학 필터',1)
para(doc,'구조 경고와 함께 ADMET-AI의 AMES, carcinogenicity, ClinTox, DILI, hERG, skin reaction, SR-ARE, SR-ATAD5, SR-HSE, SR-MMP, SR-p53를 평가했다. 11개 예측값이 모두 0.5 미만인 후보는 38,669개였다. 승인약물 percentile≤99 기준 통과 집합은 2,128,382개였고, 두 기준의 교집합은 38,669개로 내부 확률 기준이 더 엄격했다.')
fig(doc,'toxicity_distributions_structure_filtered.png','그림 1. 독성 필터 전 후보 집합의 예측 분포다.')
para(doc,'이후 Solubility_AqSolDB, Bioavailability_Ma, HIA_Hou, PAMPA_NCATS, Caco2_Wang은 하위 5%를 제거하고, CYP와 clearance는 상위 5%를 제거했다. 반감기는 p01~p99 범위를 적용해 38,669개에서 27,025개로 줄였다. 후보군 내부 percentile 기준을 승인약물 기준과 비교했을 때 내부 기준 통과 물질은 승인약물 기준도 통과했다.')
fig(doc,'admet_final_candidates_distributions.png','그림 2. ADMET-AI 약동학 및 대사 예측 분포다.')
heading(doc,'6–7. 활성 예측과 200개 후보 선정',1)
para(doc,'ProfhEX에서 SRD5A2를 직접 지정하는 로컬·웹 사용이 가능하지 않아 적용하지 못했다. 대신 DeepPurpose의 MPNN_CNN_BindingDB_IC50 모델에 27,025개 SMILES와 human SRD5A2(P31213), AR(P10275) 서열을 입력했다. 두 표적 각각 27,025개 예측을 얻었으며, 출력은 실험 IC50가 아니라 BindingDB 학습 기반 예측값이다. 두 표적 percentile이 모두 60 이상인 9,920개를 탐색 후보로 정의하고 0.7×SRD5A2 percentile+0.3×AR percentile로 우선순위를 계산했다.')
fig(doc,'srd5a2_ar_percentile_scatter.png','그림 3. SRD5A2와 AR 예측 percentile의 관계다.')
fig(doc,'srd5a2_ar_percentile_cutoff_transition.png','그림 4. percentile cutoff 변화에 따른 후보 전환이다.')
para(doc,'서로 다른 Bemis–Murcko scaffold에서 우선순위가 높은 100개를 먼저 선택하고 Morgan fingerprint 기반 다양성 greedy 선택으로 100개를 추가했다. 동일 scaffold 최대 2개를 적용한 결과 200개와 약 192개의 고유 scaffold를 확보했다.')
fig(doc,'srd5a2_ar_representative_15_molecules.png','그림 5. scaffold·BRICS 잔기 관점의 대표 구조다.')
heading(doc,'8. GNINA 도킹',1)
para(doc,'receptor는 NDX adduct와 lipid 등을 제거한 structures/7BW1_protein.pdb를 사용했고 box는 structures/7BW1_NDX_boxligand.pdb로 finasteride 시험과 동일하게 정의했다. GNINA v1.3.3 Docker, CPU 8코어, exhaustiveness 8, seed 42, num_modes 3, CNN rescoring을 고정했다. finasteride는 reference로 유지했지만 NADPH 관련 mechanism-based inhibition을 일반 docking score와 동일하게 해석하지 않았다. 200개를 도킹하고 affinity와 CNNscore를 함께 보존해 원래 40개를 선별했다.')
heading(doc,'9. REINVENT 및 추가 도킹',1)
para(doc,'원래 40개 seed에서 각 10개씩 신규 구조를 생성하도록 기존 REINVENT4 환경을 사용했다. 생성 고유 구조는 331개였고 MW≤500, LogP≤5, HBD≤5, HBA≤10, PAINS 없음, SA≤6.5, seed Tanimoto<0.95, scaffold 중복 제한을 적용했다. 동일 ADMET 기준을 다시 적용해 45개를 남겼으며, 45개 모두 같은 receptor·box·GNINA 조건으로 도킹했다.')
heading(doc,'10. 통합 순위와 최종 후보',1)
para(doc,'원래 40개와 신규 45개를 합쳐 affinity 35%, CNNscore 15%, SRD5A2 activity 30%, AR activity 20%의 percentile 기반 통합 점수로 순위를 계산했다. 최종 상위 40개는 experiment/data/final_top40_integrated.csv에 보존했고, 원래 화합물과 REINVENT 구조를 같은 표에서 비교했다. 구조와 SMILES는 공급 파일에 존재하는 값만 사용했다.')
with (DATA/'final_top40_integrated.csv').open(encoding='utf-8') as f:
    rows=list(csv.DictReader(f))[:10]
table(doc,['순위','ID','출처','affinity','CNNscore','통합점수'],[[r['integrated_rank'],r['candidate_id'],r['source'],r['affinity'],r['CNNscore'],r['integrated_score']] for r in rows])
fig(doc,'integrated_top10_structures.png','그림 6. 통합 순위 상위 10개 구조다. 각 패널에 순위와 SMILES를 표시했다.')
heading(doc,'11. 연구 의의와 한계',1)
para(doc,'본 연구는 물성, 구조 경고, 독성, 약동학, 표적 활성 예측, 구조 다양성, docking, 생성모델을 연결해 대규모 ChEMBL 공간을 단계적으로 축소했다는 의의가 있다. 특히 SRD5A2와 AR을 함께 고려하고, 단일 scaffold 반복을 제한해 후속 실험에서 구조적 선택지를 확보했다.')
para(doc,'한계로는 DeepPurpose 예측이 실험 potency를 보장하지 않고, GNINA score가 실제 IC50·Ki나 mechanism-based inhibition을 증명하지 않는다는 점이 있다. ProfhEX는 적용하지 못했고, 용해도는 예측값에 의존했으며 합성 가능성의 독립적인 검토가 충분하지 않았다. 후속 연구에서는 finasteride 및 승인 약물과의 구조·결합 자세·반응성 기전 비교, SRD5A2 특화 활성 모델 개발, 합성 가능성 평가와 실험 검증이 필요하다.')
heading(doc,'12. 참고문헌',1)
refs=(ROOT/'experiment'/'references.txt').read_text(encoding='utf-8').splitlines()
for x in refs:
    if x.strip(): para(doc,x)
doc.save(OUT); print(OUT)
