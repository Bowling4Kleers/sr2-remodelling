"""Puts a plan into a prop folder of realistic-model-remaster.
 python tools/start.py 32-police-station/desk-lamp ../realistic-model-remaster/props/desk-lamp"""
import json,shutil,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import repeats
R=Path(__file__).resolve().parent.parent
if len(sys.argv)!=3:sys.exit(__doc__)
k,f=sys.argv[1],Path(sys.argv[2]);p=R/f'plans/{k}.json'
if not p.is_file():sys.exit(f'No plan {k}. Names are listed by: python tools/pick.py')
if not (f/'model.json').is_file():sys.exit(f'Start the folder first: python remaster.py new {f.name}')
w=repeats.refuse(k,built=repeats.load('state.json'))
if w:sys.exit('Not started: '+w)
d=json.loads(p.read_text(encoding='utf8'));d['remake']=k;S=d.get('photo_sources') or {};(f/'photos').mkdir(exist_ok=True);(f/'original').mkdir(exist_ok=True)
i=R/f'pics/original/{k}.webp'
if i.is_file():shutil.copy(i,f/'original/original.webp');d.setdefault('original',{})['pictures']=['original/original.webp']
(f/'plan.json').write_text(json.dumps(d,indent=1,ensure_ascii=False)+'\n',encoding='utf8')
L=[]
for n,x in S.items():
    s=x.get('shows') or [];u=str(x.get('source') or '')
    L.append(dict(id=n,file=f'photos/{n}.jpg',object=x.get('object') or '',shows=s if isinstance(s,list) else [s],view=x.get('view') or 'detail',url=u))
q=f/'photos.json'
if not q.exists():q.write_text(json.dumps(L,indent=1,ensure_ascii=False)+'\n',encoding='utf8')
if repeats.reuse(k):print(repeats.reuse(k))
for q,n in repeats.contains(k):print(f'{n} in this plan is remade already as {q}: place that one, do not build it again')
print(f'Plan is in {f}. {len(L)} photos to open, look at and save under the names in photos.json:')
for x in L:print(' ',x['file'],x['url'])
