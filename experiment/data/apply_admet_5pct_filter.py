import csv
from pathlib import Path


ROOT = Path(r"C:\Users\DS\deeplearning\Final_Project")
ADMET = ROOT / "chembl_37_admet_ai_predictions.csv"
STRUCTURE_IDS = ROOT / "final_structure_filter_ids.txt"
SUMMARY = ROOT / "admet_final_candidates_distribution_summary.csv"
OUT_IDS = ROOT / "admet_5pct_filtered_ids.txt"
OUT_TABLE = ROOT / "admet_5pct_filter_cutoffs_and_counts.csv"
OUT_REPORT = ROOT / "admet_5pct_filter_report.md"

TOXICITY = [
    "AMES", "Carcinogens_Lagunin", "ClinTox", "DILI", "hERG",
    "Skin_Reaction", "SR-ARE", "SR-ATAD5", "SR-HSE", "SR-MMP", "SR-p53",
]

# Directional 5% filters on the 38,669 toxicity-passing candidates.
LOWER_5 = ["Solubility_AqSolDB", "Bioavailability_Ma", "HIA_Hou", "PAMPA_NCATS", "Caco2_Wang"]
UPPER_5 = [
    "CYP1A2_Veith", "CYP2C19_Veith", "CYP2C9_Veith", "CYP2D6_Veith", "CYP3A4_Veith",
    "Clearance_Hepatocyte_AZ", "Clearance_Microsome_AZ",
]
RANGE_1_99 = ["Half_Life_Obach"]
FILTER_FEATURES = LOWER_5 + UPPER_5 + RANGE_1_99

structure_ids = set(STRUCTURE_IDS.read_text(encoding="utf-8").splitlines())
with SUMMARY.open(encoding="utf-8", newline="") as handle:
    summary = {row["feature"]: row for row in csv.DictReader(handle)}

cutoffs = {}
for name in LOWER_5:
    cutoffs[name] = ("lower", float(summary[name]["p05"]))
for name in UPPER_5:
    cutoffs[name] = ("upper", float(summary[name]["p95"]))
for name in RANGE_1_99:
    cutoffs[name] = ("range", (float(summary[name]["p01"]), float(summary[name]["p99"])))

rows = []
with ADMET.open(encoding="utf-8-sig", newline="") as handle:
    for row in csv.DictReader(handle):
        if row["chembl_id"] not in structure_ids:
            continue
        if not all(float(row[name]) < 0.5 for name in TOXICITY):
            continue
        rows.append(row)

stage_counts = [("독성 필터 통과", len(rows))]
remaining = rows
for name in FILTER_FEATURES:
    direction, threshold = cutoffs[name]
    if direction == "lower":
        remaining = [row for row in remaining if float(row[name]) >= threshold]
    elif direction == "upper":
        remaining = [row for row in remaining if float(row[name]) <= threshold]
    else:
        low, high = threshold
        remaining = [row for row in remaining if low <= float(row[name]) <= high]
    stage_counts.append((name, len(remaining)))

with OUT_IDS.open("w", encoding="utf-8") as handle:
    for row in remaining:
        handle.write(row["chembl_id"] + "\n")

with OUT_TABLE.open("w", encoding="utf-8", newline="") as handle:
    writer = csv.writer(handle)
    writer.writerow(["feature", "filter_rule", "cutoff_low", "cutoff_high", "stage_remaining"])
    counts_by_feature = dict(stage_counts)
    for name in FILTER_FEATURES:
        direction, threshold = cutoffs[name]
        if direction == "lower":
            low, high, rule = threshold, "", "유지: value >= p05"
        elif direction == "upper":
            low, high, rule = "", threshold, "유지: value <= p95"
        else:
            low, high, rule = threshold[0], threshold[1], "유지: p01 <= value <= p99"
        writer.writerow([name, rule, low, high, counts_by_feature[name]])

with OUT_REPORT.open("w", encoding="utf-8") as handle:
    handle.write("# ADMET 5% soft filter 결과\n\n")
    handle.write("기준 집합: 구조·물성·구조 alert 및 11개 독성 필터를 통과한 38,669개. 모든 cutoff는 이 기준 집합의 empirical percentile에서 계산했다.\n\n")
    handle.write("| 단계 | 적용 규칙 | cutoff | 단계 후 잔여 수 |\n|---|---|---:|---:|\n")
    for name, count in stage_counts:
        if name == "독성 필터 통과":
            handle.write(f"| {name} | 11개 독성 probability 모두 < 0.5 | - | {count:,} |\n")
            continue
        direction, threshold = cutoffs[name]
        if direction == "lower":
            rule = f"value >= p05 ({threshold:.6f})"
            cutoff = f"p05 = {threshold:.6f}"
        elif direction == "upper":
            rule = f"value <= p95 ({threshold:.6f})"
            cutoff = f"p95 = {threshold:.6f}"
        else:
            rule = f"p01 <= value <= p99 ({threshold[0]:.6f} ~ {threshold[1]:.6f})"
            cutoff = f"p01 = {threshold[0]:.6f}; p99 = {threshold[1]:.6f}"
        handle.write(f"| {name} | {rule} | {cutoff} | {count:,} |\n")
    handle.write(f"\n최종 후보 수: **{len(remaining):,}개**\n")
    handle.write("\n주의: 본 결과는 ADMET-AI 예측값의 후보군 내부 percentile 기반 soft filter이며, 실험적 안전성 또는 약효 cutoff가 아니다.\n")

print(f"toxicity_pass={len(rows)}")
print(f"final_admet_filtered={len(remaining)}")
print(f"ids={OUT_IDS}")
print(f"report={OUT_REPORT}")
