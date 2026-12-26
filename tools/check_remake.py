"""Looks over the folders a pull request adds to remakes/.
 python tools/check_remake.py FOLDER... [--by LOGIN]"""
import json,re,struct,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from proof import read,faults,stamp
import repeats
R=Path(__file__).resolve().parent.parent;TOP=dict(sheet=(500,160,50,12),simple=(1500,800,350,120),furniture=(8000,4000,1600,500),device=(12000,5000,2200,700),complex=(35000,15000,6000,2000))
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
    w=repeats.refuse(k,plans,built=json.loads((R/'data/state.json').read_text(encoding='utf8')))
    if w:bad.append(w)
    if d.relative_to(R/'remakes').as_posix()!=k:bad.append(f'the folder must be remakes/{k}')
    if by and C.get(k,{}).get('by','').lower()!=by.lower():bad.append(f'{k} is not claimed by {by}')
    if s.get('status') not in('finished','fixes'):bad.append('"status" must be finished or fixes')
    if s.get('status')=='fixes' and not s.get('note'):bad.append('"note" must say what is still open')
    if s.get('status')=='finished':bad+=[f'parts.json: {x}' for x in faults(read(d),stamp(d))]
    if s.get('class') not in TOP:bad.append('"class" must be one of '+', '.join(TOP))
    pics=[x for x in s.get('pictures',[]) if (d/str(x)).is_file()]
    V={x.split('_',1)[1].rsplit('.',1)[0] for x in pics if x.startswith('latest_')};H={x.rsplit('.',1)[0] for x in pics}
    if len(V)<2:bad.append('pictures from at least two sides are needed, latest_front and latest_back or latest_side: run tools/pictures.py')
    for v in sorted(V):
        no=[n for n in('lod1','lod2','lod3','wire0','wire1','wire2','wire3') if f'{n}_{v}' not in H]
        if no:bad.append(f'the {v} side has no picture for {", ".join(no)}: run tools/pictures.py')
    for x in s.get('pictures',[]):
        if x not in pics:bad.append(f'{x} is listed in "pictures" but is not in the folder')
        elif (d/x).stat().st_size>1.5e6:bad.append(f'{x} is over 1.5 MB, save it as webp at most 1600 pixels wide')
    if len(pics)>70:bad.append('at most 70 pictures')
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
    b=repeats.every();n+=len(b);[print('repeat:',q) for q in b]
    sys.exit(bool(n))
