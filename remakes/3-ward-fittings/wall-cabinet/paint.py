"""python -X utf8 paint.py [sheet names] [clean] [worn]. Ward wall cabinets: white enamel cases, grey steel doors, brown wire pulls."""
from pathlib import Path
exec(compile((Path.cwd().parents[1]/'casework_paint.py').read_text(encoding='utf8'),'casework_paint.py','exec'))
BASE=False;TOPZ=900.;PROP='004172';TAPES={'tape1':'DRESSINGS','tape3':'LINEN','tape5':'SPLINTS'}
_F=((-1728,-1234),(-1183,-689),(-522,-28),(23,517),(689,1183),(1234,1728))
PULLS=[(a+16.5,242.5,1) for a,b in _F]
DENTS=((-1460,120,18,.6),(270,90,22,.7),(1010,560,14,.5))
if __name__=='__main__':run(globals())
