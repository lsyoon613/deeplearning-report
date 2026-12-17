# Deep-learning virtual-screening report package

이 저장소는 ChEMBL-37 기반 SRD5A2/AR virtual screening 프로젝트의 재현 자료와 한국어 보고서 작성 스킬을 담는다.

- `experiment/`: 계산 결과, 요약, 입력 구조, 실행 스크립트
- `report/figure/`: 보고서에 재사용할 기존 그림과 구조 이미지
- `skill/`: `experiment/`를 읽어 보고서를 작성하는 지침
- `report/`: 예시 DOCX와 그림

예시 보고서는 `report/example_virtual_screening_report.docx`이다. 전체 ChEMBL-37 및 ADMET-AI 원자료는 대용량이므로 저장소에는 요약, 결과, 스크립트, 재현에 필요한 구조 파일만 포함한다.

DOCX 생성은 저장소 루트에서 다음 단일 진입점을 실행한다.

```text
python skill/scripts/generate_report.py
```

실행 결과는 `report/example_virtual_screening_report.docx`로 저장한다. 스킬 사용 시 채팅 설명만 출력하지 말고 반드시 이 DOCX 파일을 생성한다.
