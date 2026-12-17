from pathlib import Path
from PIL import Image
root=Path(__file__).parents[2]; out=root/'report/figure'
a=Image.open(out/'srd5a2_ar_percentile_scatter_60_60.png').convert('RGB')
b=Image.open(out/'srd5a2_ar_percentile_cutoff_transition.png').convert('RGB')
height=600
a=a.resize((round(a.width*height/a.height),height),Image.Resampling.LANCZOS)
b=b.resize((round(b.width*height/b.height),height),Image.Resampling.LANCZOS)
canvas=Image.new('RGB',(a.width+b.width+30,height+20),'white')
canvas.paste(a,(10,10)); canvas.paste(b,(a.width+20,10))
canvas.save(out/'srd5a2_ar_figures_3_4_combined.png',dpi=(220,220))
