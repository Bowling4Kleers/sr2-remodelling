"""Cut lines of the panels and the look of the underside, for the painter."""
import sys,json
from pathlib import Path
D=Path(__file__).resolve().parent if '__file__' in globals() else Path.cwd()
exec(compile((D/'build.py').read_bytes(),'build.py','exec'))
DUMP=[];start(0);case();out=dict(shell=[p.tolist() for p in DUMP[0]],right=[p.tolist() for p in DUMP[1]],left=[p.tolist() for p in DUMP[2]]);DUMP=None
out['panel']=label_outline(8).tolist();out['panel_in']=label_outline(8,.35).tolist();out['floor']=q.floor_rim(np.linspace(-pi,pi,180,endpoint=False)).tolist();out['edge']=q.wall_map(np.linspace(-pi,pi,180,endpoint=False),1.).tolist()
(D/'art/outlines.json').write_text(json.dumps(out))
