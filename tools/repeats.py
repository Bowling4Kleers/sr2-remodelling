"""Nothing is remade twice. Compares every plan with every other one by its size in the game and its game object.
 python tools/repeats.py                     all plans: what looks the same and is not settled in data/repeats.json
 python tools/repeats.py 32-police-station/keyboard   one plan
data/repeats.json holds what was looked at: "repeat" (the same thing, gone from the list), "other_look" (the same shape in other colors: take the shape of the first one, paint it new),
"different" (only looks the same in numbers) and "undecided" (two exist or nobody has looked: may not be started or handed in until it is settled)."""
import json,re,sys
from pathlib import Path
R=Path(__file__).resolve().parent.parent
def load(n):return json.loads((R/'data'/n).read_text(encoding='utf8'))
ROWS={}
COPY={}
def main_of(m):
    "The number that counts for this one: models of the same shape have one main number (data/models.json, copies)."
    if not COPY:COPY.update({int(a):v[0] for a,v in load('models.json').get('copies',{}).items()} or {0:0})
    return COPY.get(m,m)
def size(k):
    if k.startswith('SR2-'):
        if not ROWS:ROWS.update({r[0]:r for r in load('models.json')['models']})
        z=ROWS.get(int(k[4:]),[0]*5)[4];return sorted(float(x) for x in z) if isinstance(z,list) and len(z)==3 else None
    p=R/f'plans/{k}.json'
    try:s=sorted(float(x) for x in json.loads(p.read_text(encoding='utf8'))['original']['size_mm'][:3]);return s if len(s)==3 else None
    except Exception:return None
def alike(a,b):return bool(a and b) and all(abs(x-y)<=max(1.5,.004*max(a)) if i else abs(x-y)<=max(1.5,.02*x) for i,(x,y) in enumerate(zip(a,b)))
def settled(J):
    s={frozenset((k,v[0])):('repeat',v) for k,v in J.get('repeat',{}).items()}|{frozenset((k,v[0])):('other_look',v) for k,v in J.get('other_look',{}).items()}
    for n in('different','undecided'):s|={frozenset(x[:2]):(n,x) for x in J.get(n,[])}
    return s
def twins(k,plans,J,S=None):
    """Plans with the same size as k that nobody has settled yet."""
    z=(S or {}).get(k) or size(k);done=settled(J);out=[]
    for q in plans:
        if q!=k and alike(z,(S or {}).get(q) or size(q)) and frozenset((k,q)) not in done:out.append(q)
    return out
def refuse(k,plans=None,J=None,built=(),S=None):
    """Why k may not be claimed, started or handed in; None when it may. built: folders that exist already may be repaired."""
    plans=load('plans.json') if plans is None else plans;J=load('repeats.json') if J is None else J
    if k in J.get('repeat',{}):a,w=J['repeat'][k];return f'`{k}` exists already as `{a}`: {w}'
    if re.fullmatch(r'SR2-\d{5}',k):
        m=main_of(int(k[4:]))
        if m!=int(k[4:]):return f'`{k}` is the same shape as `SR2-{m:05d}` and does not count by itself: take that one, other colors are only a new paint'
        q=[p for p,v in plans.items() if m in {main_of(x) for x in v.get('models',[])}];return f'`{k}` belongs to the plan `{q[0]}`: use that one' if q else same(k,plans,J,S)
    if k in built:return None
    for a,b,w in J.get('undecided',[]):
        if k in(a,b):return f'`{k}` may be the same as `{b if k==a else a}`: {w}. It has to be settled in data/repeats.json first'
    return same(k,plans,J,S)
def same(k,plans,J,S=None):
    t=twins(k,plans,J,S)
    if t:return f'`{k}` has the same size in the game as `{t[0]}`. Look at both originals and write the answer into data/repeats.json first'
def reuse(k,J=None):
    J=load('repeats.json') if J is None else J;v=J.get('other_look',{}).get(k);return f'{k} has the same shape as {v[0]} ({v[1]}): take its shape.py, only the paint is new' if v else None
def contains(k,plans=None):
    """Objects inside this plan that are remade already under another name: they are placed, not built again."""
    plans=load('plans.json') if plans is None else plans;S=load('state.json');M={r[0]:r for r in load('models.json')['models']};mine={main_of(m) for m in plans.get(k,{}).get('models',[])};out=[]
    for q,v in plans.items():
        if q==k or S.get(q,{}).get('status') not in('finished','fixes','older') or not mine&{main_of(m) for m in v['models']}:continue
        z=size(q);out+=[(q,M[m][1]) for m in mine&{main_of(m) for m in v['models']} if m in M and alike(sorted(float(x) for x in M[m][4]),z)]
    return out
def every(plans=None,J=None):
    plans=load('plans.json') if plans is None else plans;J=load('repeats.json') if J is None else J;S={k:size(k) for k in plans};bad=[]
    for k in J.get('repeat',{}):
        if k in plans:bad.append(f'{k} is a repeat but still in data/plans.json')
        if (R/'remakes'/k).exists():bad.append(f'{k} is a repeat but still has a folder in remakes/')
    for k in plans:bad+=[f'{k} = {q}: same size, not settled' for q in twins(k,plans,J,S) if k<q]
    return bad
def test():
    P={'1-a/x':dict(models=[7]),'2-b/y':dict(models=[8]),'2-b/z':dict(models=[9])};S={'1-a/x':[10.,200.,300.],'2-b/y':[10.,200.4,300.],'2-b/z':[10.,250.,300.]};J={}
    assert refuse('2-b/y',P,J,S=S) and refuse('1-a/x',P,J,S=S) and not refuse('2-b/z',P,J,S=S) # same size is stopped, another size is not
    assert not refuse('2-b/y',P,dict(different=[['1-a/x','2-b/y','one is open']]),S=S) and not refuse('2-b/y',P,dict(other_look={'2-b/y':['1-a/x','red']}),S=S)
    assert 'exists already' in refuse('2-b/y',P,dict(repeat={'2-b/y':['1-a/x','same']}),S=S) and refuse('2-b/y',P,dict(repeat={'2-b/y':['1-a/x','same']}),built=['2-b/y'],S=S)
    assert refuse('SR2-00008',P,J,S=S) and not refuse('SR2-00010',P,J,S={**S,'SR2-00010':[1.,2.,3.]}) and refuse('SR2-00010',P,J,S={**S,'SR2-00010':[10.,250.,300.]}) and 'settled' in refuse('1-a/x',P,dict(undecided=[['1-a/x','2-b/y','?']]),S=S)
    print('self test ok')
if __name__=='__main__':
    a=sys.argv[1:]
    if a==['--test']:test()
    elif a:
        w=refuse(a[0]);print(w or 'free of repeats');print(reuse(a[0]) or '');[print(f'{n} in it is remade already as {q}: place that one') for q,n in contains(a[0])];sys.exit(bool(w))
    else:
        b=every();print('\n'.join(b) or 'ok, nothing is on the list twice');sys.exit(bool(b))
