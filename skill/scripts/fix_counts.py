from pathlib import Path
p=Path(__file__).with_name('report_builder.py');s=p.read_text(encoding='utf-8');s=s.replace("'1,982,682'","'1,769,448'");p.write_text(s,encoding='utf-8')
