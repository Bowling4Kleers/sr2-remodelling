"""Shows what is free. Run `git pull` first.
 python tools/pick.py                 twenty free plans
 python tools/pick.py lamp            free plans and models with that word
 python tools/pick.py 32-police-station   free plans of one group"""
import json,sys,repeats
from pathlib import Path
D=Path(__file__).resolve().parent.parent/'data';L=lambda n:json.loads((D/n).read_text(encoding='utf8'));P,C,S,M=L('plans.json'),L('claims.json'),L('state.json'),L('models.json');w=' '.join(sys.argv[1:]).lower()
taken={m for k,q in P.items() if k in C or S.get(k,{}).get('status')=='finished' for m in q['models']}|{int(k[4:]) for k in [*C,*S] if k.startswith('SR2-')}
free=[(k,q) for k,q in P.items() if k not in C and S.get(k,{}).get('status')!='finished' and not any(f'SR2-{m:05d}' in C for m in q['models']) and w in (k+' '+q['name']).lower()]
print(len(free),'free plans'+(f' with "{w}"' if w else ''))
no=[]
for k,q in free[:20 if not w else 60]:
    x=repeats.refuse(k,P,built=S)
    if x:no.append(x);continue
    print(f'  {k:62} {q["name"][:60]}',f'  ({repeats.reuse(k)})' if repeats.reuse(k) else '')
for x in no:print('  not free:',x)
if w:
    has={m for q in P.values() for m in q['models']};R=[r for r in M['models'] if w in r[1].lower() and r[0] not in taken and r[0] not in has and M['kinds'][r[2]] not in M['not_counted']];print(len(R),'free models without a plan')
    for r in R[:20]:
        x=repeats.refuse(f'SR2-{r[0]:05d}',P)
        if x:print('  not free:',x);continue
        print(f'  SR2-{r[0]:05d} {r[1]:40} {M["kinds"][r[2]]:10} {" x ".join(map(str,r[4]))} mm')
if free:print('\nTo claim:  gh issue create --repo genesisdone/sr2-remodelling --title "Claim: '+free[0][0]+'" --body "Working on this."')
