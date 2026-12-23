"""Looks over the folders a pull request adds to remakes/.
 python tools/check_remake.py FOLDER... [--by LOGIN]"""
import json,re,struct,sys
from pathlib import Path
R=Path(__file__).resolve().parent.parent;TOP=dict(sheet=(500,160,50,12),simple=(2500,800,250,80),furniture=(15000,5000,1400,400),device=(30000,10000,2600,800),complex=(60000,24000,7500,2200))
def triangles(p):
    with open(p,'rb') as f:
        h=f.read(20);assert h[:4]==b'glTF','not a GLB file';j=json.loads(f.read(struct.unpack('<I',h[12:16])[0]))
    return sum(j['accessors'][q['indices']]['count']//3 for m in j['meshes'] for q in m['primitives'])
def look(d,by=None):
    bad=[];f=d/'status.json'
    try:s=json.loads(f.read_text(encoding='utf8'))
    except Exception as e:return [f'status.json: {e}']
    k=str(s.get('what'));plans=json.loads((R/'data/plans.json').read_text(encoding='utf8'));C=json.loads((R/'data/claims.json').read_text(encoding='utf8'))
    if k not in plans and not re.fullmatch(r'SR2-\d{5}',k):bad.append('"what" must be a plan name or a number like SR2-00123')
    if d.relative_to(R/'remakes').as_posix()!=k:bad.append(f'the folder must be remakes/{k}')
    if by and C.get(k,{}).get('by','').lower()!=by.lower():bad.append(f'{k} is not claimed by {by}')
    if s.get('status') not in('finished','fixes'):bad.append('"status" must be finished or fixes')
    if s.get('status')=='fixes' and not s.get('note'):bad.append('"note" must say what is still open')
    if s.get('class') not in TOP:bad.append('"class" must be one of '+', '.join(TOP))
    pics=[x for x in s.get('pictures',[]) if (d/str(x)).is_file()]
    if len(pics)<3:bad.append('at least three pictures are needed: front, back and original beside new')
    t=s.get('triangles');t=t if isinstance(t,list) and len(t)==4 and all(isinstance(x,int) and x>0 for x in t) else None
    if not t:bad.append('"triangles" must be four numbers, LOD0 to LOD3')
    for i,x in enumerate(sorted(d.glob('*_LOD[0-3].glb'))):
        try:
            if t and triangles(x)!=t[int(x.stem[-1])]:bad.append(f'{x.name} does not have the number of triangles in status.json')
        except Exception as e:bad.append(f'cannot read {x.name}: {e}')
    if not (str(s.get('files','')).startswith('https://') or all((d/n).is_file() for n in('shape.py','paint.py','model.json'))):bad.append('shape.py, paint.py and model.json are needed, or a link to the finished files in "files"')
    if t and s.get('class') in TOP:
        for l,(a,b) in enumerate(zip(t,TOP[s['class']])):
            if a>b and not s.get('budget_why'):bad.append(f'LOD{l} has {a:,} triangles, the limit for {s["class"]} is {b:,}')
        if t!=sorted(t,reverse=True):bad.append('every farther level needs fewer triangles')
    for x in d.rglob('*'):
        if x.is_file() and x.stat().st_size>25e6:bad.append(f'{x.name} is over 25 MB, put it elsewhere and link it in "files"')
        if x.suffix in('.json','.py','.md') and re.search(r'[A-Za-z]:[\\/]+Users|/home/\w|/Users/\w',x.read_text(encoding='utf8',errors='replace')):bad.append(f'{x.name} contains a folder path of your computer')
    return bad
if __name__=='__main__':
    a=sys.argv[1:];by=a[a.index('--by')+1] if '--by' in a else None;L=[x for x in a if x not in('--by',by)];n=0
    for x in L:
        b=look(Path(x).resolve(),by);n+=len(b);print(x,'OK' if not b else '');[print('  -',q) for q in b]
    sys.exit(bool(n))
