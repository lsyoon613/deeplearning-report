from pathlib import Path
p=Path(__file__).with_name('report_builder.py')
lines=p.read_text(encoding='utf-8').splitlines(); out=[]
for line in lines:
    out.append(line)
    if "60/60 percentile" in line:
        out.append("table(d,['\uc120\ubcc4 \uad6c\uc131','\uae30\uc900','\uacb0\uacfc'],[['\uc6b0\uc120\uc21c\uc704 \uc0c1\uc704 100','\uc11c\ub85c \ub2e4\ub978 Bemis--Murcko scaffold\uc5d0\uc11c 1\uac1c\uc529','100\uac1c'],['\uad6c\uc870 \ub2e4\uc591\uc131 \ubcf4\uac15 100','Morgan fingerprint greedy\uc640 scaffold \uc911\ubcf5 \uc81c\ud55c','100\uac1c'],['\ucd5c\uc885 \ud6c4\ubcf4','\ub3d9\uc77c scaffold \ucd5c\ub300 2\uac1c','200\uac1c, 192\uac1c scaffold']])")
        out.append("image(d,'srd5a2_ar_representative_15_molecules.png',6.1); caption(d,'\uadf8\ub9bc 5. \ub300\ud45c \ud654\ud569\ubb3c\uc758 scaffold\uc640 BRICS \uc794\uae30 \ub2e4\uc591\uc131\uc774\ub2e4.')")
p.write_text('\n'.join(out)+'\n',encoding='utf-8')
