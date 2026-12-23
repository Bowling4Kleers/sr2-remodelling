"""python -X utf8 paint.py [sheet names] [clean] [worn]. Ward base cabinets: white enamel cases, grey steel fronts, brown wire pulls and brown laminate counter."""
from pathlib import Path
exec(compile((Path.cwd().parents[1]/'casework_paint.py').read_text(encoding='utf8'),'casework_paint.py','exec'))
BASE=True;TOPZ=853.;PROP='004173';TAPES={'tape0':'GAUZE','tape4':'TAPE','tape5':'SYRINGES'}
_F=((-1720,-1226),(-1175,-681),(-517,-23),(28,522),(682,1176),(1228,1722))
PULLS=[(a+17,596 if i in(2,3) else 346,1) for i,(a,b) in enumerate(_F)]+[((a+b)/2,751.5,0) for i,(a,b) in enumerate(_F) if i not in(2,3)]
DENTS=((-210,118,26,.9),(-1010,210,17,.6),(1330,160,22,.7),(840,700,13,.5),(330,420,15,.5))
if __name__=='__main__':run(globals())
