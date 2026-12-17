from pathlib import Path
p=Path(__file__).with_name('report_builder.py')
lines=p.read_text(encoding='utf-8').splitlines(); out=[]
for line in lines:
    out.append(line)
    if line.startswith("heading(d,'7."):
        out.append("para(d,'1\ucc28 40\uac1c seed\uc5d0\uc11c \uac01 10\uac1c\uc529 \ucd1d 400\uac1c\ub97c \uc0dd\uc131\ud588\ub2e4. \uc911\ubcf5\uacfc \uc720\ud6a8\uc131\uc744 \uac80\uc0ac\ud574 331\uac1c\uc758 \uace0\uc720 \uad6c\uc870\ub97c \ub0a8\uae30\uace0, \uc55e\uc120 \ub3c5\uc131\u00b7\uc57d\ub3d9\ud559 \uae30\uc900\uc744 \uc7ac\uc801\uc6a9\ud574 2\ucc28 45\uac1c\ub97c \ub0a8\uae30\uace0 \ub3d9\uc77c GNINA \uc870\uac74\uc73c\ub85c \uc7ac\ub3c4\ud0b9\ud588\ub2e4.')")
p.write_text('\n'.join(out)+'\n',encoding='utf-8')
