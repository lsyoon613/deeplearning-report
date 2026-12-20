"""Input and rendering contracts for the virtual-screening report.

The experiment archive supplies content; these constants supply presentation.
No scientific result belongs in this module.
"""
from dataclasses import dataclass
from pathlib import Path
import csv, re

ROOT = Path(__file__).parents[2]
EXPERIMENT = ROOT / 'experiment'
DATA = EXPERIMENT / 'data'
FIGURES = ROOT / 'report' / 'figure'

# Fixed presentation contract, based on the approved example report.
FONT_NAME = 'Malgun Gothic'
BODY_PT = 11
HEADING_PT = 13
TITLE_PT = 16
TABLE_PT = 8
CAPTION_PT = 9
PAGE_MARGIN_IN = 0.55
HEADING_RGB = (31, 78, 121)
TABLE_HEADER_RGB = 'D9EAF7'

REQUIRED_SECTIONS = (
    '질환 및 표적 선정', '물성 기반 스크리닝', '독성 예측 기반 스크리닝',
    '약동학 예측 기반 스크리닝', '표적 활성 예측 및 후보 선정',
    'GNINA 도킹', 'REINVENT 생성 및 재도킹', '통합 순위와 최종 후보',
    '연구 의의와 한계', '추후 연구 방향', '참고문헌',
)

@dataclass
class ExperimentData:
    workflow: list
    csv_files: list
    figures: list
    references: list
    readme: str

def load_experiment():
    readme = (EXPERIMENT / 'README.md').read_text(encoding='utf-8', errors='replace')
    workflow = []
    for raw in readme.splitlines():
        is_step = raw.strip().startswith('->') or bool(re.search(r'\b\d[\d,]*\s+(rows|candidates|outputs|successful)', raw, re.I))
        if not is_step: continue
        line = raw.strip().lstrip('- ').lstrip('>').strip()
        left, sep, right = line.partition(':')
        match = re.search(r'\d[\d,]*(?:/\d[\d,]*)?', right if sep else line)
        workflow.append({'stage': left if sep else line, 'detail': right if sep else '', 'count': match.group(0) if match else None})
    return ExperimentData(
        workflow=workflow,
        csv_files=sorted(DATA.glob('*.csv')),
        figures=sorted(FIGURES.glob('*.png')),
        references=[x for x in (EXPERIMENT/'references.txt').read_text(encoding='utf-8', errors='replace').splitlines() if x.strip()],
        readme=readme,
    )
