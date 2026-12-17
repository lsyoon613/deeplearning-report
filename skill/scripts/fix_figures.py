from pathlib import Path
p=Path(__file__).with_name('report_builder.py'); lines=p.read_text(encoding='utf-8').splitlines()
replacement="""side=d.add_table(rows=1,cols=2); side.alignment=WD_TABLE_ALIGNMENT.CENTER
for sc in side.rows[0].cells:
    sc.width=Inches(3.35); tcpr=sc._tc.get_or_add_tcPr(); shd=OxmlElement('w:shd'); shd.set(qn('w:fill'),'FFFFFF'); tcpr.append(shd); borders=OxmlElement('w:tcBorders')
    for edge in ('top','left','bottom','right','insideH','insideV'):
        e=OxmlElement('w:'+edge); e.set(qn('w:val'),'nil'); borders.append(e)
    tcpr.append(borders)
side.cell(0,0).paragraphs[0].add_run().add_picture(str(FIG/'srd5a2_ar_percentile_scatter_60_60.png'),height=Inches(2.8)); side.cell(0,1).paragraphs[0].add_run().add_picture(str(FIG/'srd5a2_ar_percentile_cutoff_transition.png'),height=Inches(2.8)); caption(d,'Figure 3-4.')""".splitlines()
out=[]
for line in lines:
    out.extend(replacement if line.startswith('side=d.add_table') else [line])
p.write_text('\n'.join(out)+'\n',encoding='utf-8')
