# ADMET 5% soft filter 결과

기준 집합: 구조·물성·구조 alert 및 11개 독성 필터를 통과한 38,669개. 모든 cutoff는 이 기준 집합의 empirical percentile에서 계산했다.

| 단계 | 적용 규칙 | cutoff | 단계 후 잔여 수 |
|---|---|---:|---:|
| 독성 필터 통과 | 11개 독성 probability 모두 < 0.5 | - | 38,669 |
| Solubility_AqSolDB | value >= p05 (-4.389662) | p05 = -4.389662 | 36,735 |
| Bioavailability_Ma | value >= p05 (0.382638) | p05 = 0.382638 | 34,808 |
| HIA_Hou | value >= p05 (0.185411) | p05 = 0.185411 | 34,364 |
| PAMPA_NCATS | value >= p05 (0.014983) | p05 = 0.014983 | 33,894 |
| Caco2_Wang | value >= p05 (-6.439328) | p05 = -6.439328 | 33,186 |
| CYP1A2_Veith | value <= p95 (0.316362) | p95 = 0.316362 | 31,420 |
| CYP2C19_Veith | value <= p95 (0.474264) | p95 = 0.474264 | 30,459 |
| CYP2C9_Veith | value <= p95 (0.195501) | p95 = 0.195501 | 30,119 |
| CYP2D6_Veith | value <= p95 (0.289488) | p95 = 0.289488 | 28,967 |
| CYP3A4_Veith | value <= p95 (0.383758) | p95 = 0.383758 | 28,155 |
| Clearance_Hepatocyte_AZ | value <= p95 (93.455828) | p95 = 93.455828 | 27,585 |
| Clearance_Microsome_AZ | value <= p95 (71.844228) | p95 = 71.844228 | 27,441 |
| Half_Life_Obach | p01 <= value <= p99 (-24.560486 ~ 52.947645) | p01 = -24.560486; p99 = 52.947645 | 27,025 |

최종 후보 수: **27,025개**

주의: 본 결과는 ADMET-AI 예측값의 후보군 내부 percentile 기반 soft filter이며, 실험적 안전성 또는 약효 cutoff가 아니다.
