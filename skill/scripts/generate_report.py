from pathlib import Path
import runpy

ROOT = Path(__file__).parents[2]
builder = ROOT / 'skill' / 'scripts' / 'report_builder_dynamic.py'
if not builder.exists():
    raise FileNotFoundError(builder)
runpy.run_path(str(builder), run_name='__main__')
print('Generated report through the repository skill entry point.')
