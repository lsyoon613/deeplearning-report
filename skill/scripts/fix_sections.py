from pathlib import Path
p=Path(__file__).with_name('report_builder.py'); lines=p.read_text(encoding='utf-8').splitlines(); out=[]
for line in lines:
    out.append(line)
    if "7:3" in line:
        out.append("table(d,['\uc120\ubcc4 \uad6c\uc131','\uae30\uc900','\uacb0\uacfc'],[['\uc6b0\uc120\uc21c\uc704 \uc0c1\uc704 100','\uc11c\ub85c \ub2e4\ub978 Bemis--Murcko scaffold\uc5d0\uc11c 1\uac1c\uc529','100\uac1c'],['\uad6c\uc870 \ub2e4\uc591\uc131 \ubcf4\uac15 100','Morgan fingerprint greedy\uc640 \ucd5c\ub300 Tanimoto \ubc0f scaffold \uc911\ubcf5 \uc81c\ud55c','100\uac1c'],['\ucd5c\uc885 \ud6c4\ubcf4','\ub3d9\uc77c scaffold \ucd5c\ub300 2\uac1c','200\uac1c, 192\uac1c scaffold']])")
        out.append("image(d,'srd5a2_ar_representative_15_molecules.png',6.1); caption(d,'\uadf8\ub9bc 5. \ub300\ud45c \ud654\ud569\ubb3c\uc758 scaffold\uc640 BRICS \uc794\uae30 \ub2e4\uc591\uc131\uc774\ub2e4.')")
    if line.startswith("heading(d,'7."):
        out[-1]="heading(d,'7. \\u0052EINVENT \생\uc131 \ubc0f \uc7ac\ub3c4\ud0b9'); para(d,'1\ucc28 40\uac1c seed\uc5d0\uc11c \uac01 10\uac1c\uc529 \ucd1d 400\uac1c\ub97c \uc0dd\uc131\ud588\ub2e4. \uc911\ubcf5\uacfc \uc720\ud6a8\uc131\uc744 \uac80\uc0ac\ud574 331\uac1c\uc758 \uace0\uc720 \uad6c\uc870\ub97c \ub0a8\uae30\uace0, MW\u2264500, LogP\u22645, HBD\u22645, HBA\u226410, PAINS \uc5c6\uc74c, SA\u22646.5, seed Tanimoto<0.95, scaffold \uc911\ubcf5 \uc81c\ud55c\uc744 \uc801\uc6a9\ud588\ub2e4. \uc774\ud6c4 \uc55e\uc120 \ub3c5\uc131\u00b7\uc57d\ub3d9\ud559 \uae30\uc900\uc744 \uc7ac\uc801\uc6a9\ud574 2\ucc28 45\uac1c\ub97c \ub0a8\uae30\uace0 \ub3d9\uc77c receptor, box, GNINA \uc870\uac74\uc73c로 \uc7ac\ub3c4\ud0b9\ud588\ub2e4.')
p.write_text('\n'.join(out)+'\n',encoding='utf-8')
