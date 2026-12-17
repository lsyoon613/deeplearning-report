from pathlib import Path
p=Path(__file__).with_name('report_builder.py'); lines=p.read_text(encoding='utf-8').splitlines(); out=[]; skipping=False
for line in lines:
    if line.startswith('side=d.add_table'):
        out.append("image(d,'srd5a2_ar_figures_3_4_combined.png',6.5); caption(d,'Figure 3-4. SRD5A2-AR percentile 산점도와 cutoff 전환 분석이다.')")
        skipping=True
        continue
    if skipping:
        if "caption(d,'Figure 3-4.')" in line: skipping=False
        continue
    out.append(line)
p.write_text('\n'.join(out)+'\n',encoding='utf-8')
