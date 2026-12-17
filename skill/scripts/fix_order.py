from pathlib import Path
p=Path(__file__).with_name('report_builder.py'); lines=p.read_text(encoding='utf-8').splitlines()
si=next(i for i,x in enumerate(lines) if x.startswith('side=d.add_table'))
ci=next(i for i in range(si,len(lines)) if "caption(d,'Figure 3-4.')" in lines[i])
block=lines[si-2:si]; del lines[si-2:si]; si-=2; ci-=2
lines[ci+1:ci+1]=block
p.write_text('\n'.join(lines)+'\n',encoding='utf-8')
