"""Works out who holds what and how far everything is. Runs on GitHub after every claim, merge and once a day.
 python tools/update.py            with GH_TOKEN and GITHUB_REPOSITORY: reads the claims, answers new ones
 python tools/update.py --offline  only recounts from the files here
"""
import datetime as dt,json,os,re,sys,urllib.request
from pathlib import Path
from proof import holds,NOTE
import repeats
R=Path(__file__).resolve().parent.parent;D=R/'data';DAYS=21;MOST=5;LONG=2000
OWNER='genesisdone and Claude';DOUBLE=False # main() turns the look for repeats on; the tests bring their own plans
def load(n,e):
    p=D/n;return json.loads(p.read_text(encoding='utf8')) if p.is_file() else e
def save(n,x):
    t=json.dumps(x,ensure_ascii=False,indent=1,sort_keys=True)+'\n';p=D/n
    if not p.is_file() or p.read_text(encoding='utf8')!=t:p.write_text(t,encoding='utf8',newline='\n')
def targets(text,plans,ids):
    """Plan names and model numbers named in a claim, and the ones that do not exist."""
    ok,bad=[],[]
    gone=repeats.load('repeats.json')['repeat'] # a repeat is known by name, so that the answer can say what it is
    for k in re.findall(r'\b\d{1,2}-[a-z0-9-]+/[a-z0-9-]+',text):(ok if k in plans or k in gone else bad).append(k)
    for n in re.findall(r'\bSR2-(\d{1,6})\b',text,re.I):
        k=f'SR2-{int(n):05d}';(ok if int(n) in ids else bad).append(k)
    return list(dict.fromkeys(ok)),list(dict.fromkeys(bad))
def progress(plans):
    """Hand-kept states plus every merged folder in remakes/."""
    P=load('progress.json',{})
    for f in sorted(R.glob('remakes/**/status.json')):
        try:s=json.loads(f.read_text(encoding='utf8'));k=str(s['what'])
        except Exception as e:print('skipped',f,e);continue
        if s.get('status') in('finished','fixes') and (k in plans or re.fullmatch(r'SR2-\d{5}',k)):
            P[k]=dict(status=s['status'],note=str(s.get('note',''))[:400],by=str(s.get('by',''))[:60],folder=f.parent.relative_to(R).as_posix(),pictures=[str(x)[:120] for x in s.get('pictures',[]) if re.fullmatch(r'[\w.-]+\.(webp|jpg|png)',str(x))][:70],**({'tris':s['triangles']} if isinstance(s.get('triangles'),list) and len(s['triangles'])==4 and all(type(x) is int for x in s['triangles']) else {}))
    for k,q in P.items():
        if any((R/'remakes'/k).glob('*.py')):q['scripts']=f'remakes/{k}'
        if q['status']=='finished' and holds(R/'remakes'/k):q.update(status='fixes',note=NOTE,unproven=True) # nobody's word is enough, ours neither
    return P
def held(k,plans,P,C,of):
    """Why this cannot be claimed, or None."""
    def one(q):
        if P.get(q,{}).get('status')=='finished':return f'`{q}` is finished'
        if q in C:return f'`{q}` is held by {C[q]["by"]}'+(f' (#{C[q]["issue"]})' if C[q].get('issue') else '')
    if one(k):return one(k)
    if DOUBLE:
        w=repeats.refuse(k,plans,built=P)
        if w:return w
    if k in plans:
        for m in plans[k]['models']:
            q=f'SR2-{m:05d}'
            if one(q):return f'part of it is taken: {one(q)}'
    else:
        for q in of.get(int(k[4:]),()):
            if one(q):return f'it belongs to a plan that is taken: {one(q)}'
def settle(issues,plans,ids,P,today):
    """Oldest claim first. Returns the claims and what to answer to each issue."""
    of={}
    for k,q in plans.items():
        for m in {x for m in q['models'] for x in(m,repeats.main_of(m) if DOUBLE else m)}:of.setdefault(m,[]).append(k)
    C={k:dict(by=OWNER,since='2026-12-21') for k,q in plans.items() if q.get('ours')};A=[]
    for i in sorted(issues,key=lambda i:i['number']):
        ok,bad=targets(i['title']+'\n'+(i['body'] or ''),plans,ids);old=(today-dt.date.fromisoformat(i['updated_at'][:10])).days
        if old>=DAYS:A.append((i,'stale','Nothing happened here for three weeks, so this is free for others again. Reopen this issue if you are still on it.'));continue
        if not ok:A.append((i,'unclear','I found no plan or model number here'+(' that exists: '+', '.join(f'`{b}`' for b in bad[:10]) if bad else '')+'. Edit this issue and write a plan name such as `32-police-station/desk-lamp` or a number such as `SR2-00123`. Both are on the page.'));continue
        if len(ok)>MOST:A.append((i,'unclear',f'That is {len(ok)} at once. Please claim at most {MOST} in one go, so that others find work too. Edit this issue to shorten it.'));continue
        why=[w for w in (held(k,plans,P,C,of) for k in ok) if w]
        if why:A.append((i,'taken','Not possible: '+'; '.join(why[:5])+'. Nothing from this claim was reserved. Please pick something else and open a new claim.'));continue
        for k in ok:C[k]=dict(by=i['user']['login'],issue=i['number'],since=i['created_at'][:10])
        A.append((i,'claimed','Reserved for @'+i['user']['login']+': '+', '.join(f'`{k}`' for k in ok)+f'. Write a comment here at least every three weeks to keep it. When it is ready, open a pull request with `Closes #{i["number"]}` in it. To give it back, close this issue.'))
    return C,A
def count(rows,skip,plans,P,C,copies={}):
    s={};main=lambda m:copies.get(m,m) # what is done for a copy is done for the shape it is a copy of
    rank={'finished':4,'fixes':3,'older':2,'planned':1};st={r[0]:0 for r in rows};cl=set()
    for k,q in plans.items():
        v=rank[P.get(k,{}).get('status') or ('planned' if q['plan']!='none' else 'older')]
        for m in map(main,q['models']):
            if m in st:st[m]=max(st[m],v)
            if k in C:cl.add(m)
    for k,q in P.items():
        if k.startswith('SR2-') and int(k[4:]) in st:st[int(k[4:])]=max(st[int(k[4:])],rank[q['status']])
    cl|={int(k[4:]) for k in C if k.startswith('SR2-')}
    n=[r[0] for r in rows if r[2] not in skip];f=lambda v:sum(st[m]>=v for m in n)
    s=dict(models=len(n),finished=f(4),built=f(3),planned=f(1),claimed=sum(m in cl and st[m]<4 for m in n));s['percent']=round(100*s['finished']/s['models'],3);return s
def form(body):
    """The fields of a filled-in issue form: heading -> text. Text without headings comes back under ''."""
    t=re.split(r'^### +(.+?)\s*$',(body or '').replace('\r\n','\n'),flags=re.M);q={'':t[0].strip()}
    for h,x in zip(t[1::2],t[2::2]):q[h.strip().lower()]='' if x.strip()=='_No response_' else x.strip()
    return q
def notes(issues,plans,ids,owner):
    """Issues called "Note: NAME", newest first, under every plan or model they name. Notes closed as not planned are left out."""
    N,A={},[]
    for i in sorted(issues,key=lambda i:-i['number']):
        q=form(i['body']);ok,bad=targets(i['title']+'\n'+q.get('which model?',''),plans,ids)
        if not ok:
            if i['state']=='open':A.append((i,'unclear','I found no plan or model number here'+(' that exists: '+', '.join(f'`{b}`' for b in bad[:10]) if bad else '')+'. Edit this issue and write a plan name such as `32-police-station/desk-lamp` or a number such as `SR2-00123`.'))
            continue
        if i['state']=='open':A.append((i,'note',None))
        elif i.get('state_reason')!='completed':continue
        text=(q.get('what should be changed?') or q['']).strip()
        if not text:continue
        n=dict(issue=i['number'],by=i['user']['login'],since=i['created_at'][:10],text=text[:LONG]+(' …' if len(text)>LONG else ''),open=i['state']=='open')
        if q.get('seen in'):n['seen']=q['seen in'][:120]
        if i['user']['login']==owner:n['owner']=True
        for k in ok[:MOST]:N.setdefault(k,[]).append(n)
    return N,A
def main():
    M=load('models.json',{});plans=load('plans.json',{});rows=M['models'];ids={r[0] for r in rows};skip={M['kinds'].index(k) for k in M['not_counted']};today=dt.datetime.now(dt.timezone.utc).date();P=progress(plans)
    N=None;B=[]
    if '--offline' in sys.argv:issues=[];api=None
    else:
        repo=os.environ['GITHUB_REPOSITORY'];tok=os.environ['GH_TOKEN']
        def api(path,data=None,method=None):
            q=urllib.request.Request(f'https://api.github.com/repos/{repo}/{path}',None if data is None else json.dumps(data).encode(),{'Authorization':'Bearer '+tok,'Accept':'application/vnd.github+json','User-Agent':'sr2-remodelling'},method=method)
            with urllib.request.urlopen(q,timeout=30) as r:t=r.read();return json.loads(t) if t else None
        issues=[];p=1
        while True:
            L=api(f'issues?state=open&per_page=100&page={p}');issues+=[i for i in L if 'pull_request' not in i and re.match(r'\s*claim',i['title'],re.I)];p+=1
            B+=[i for i in L if 'pull_request' not in i and re.match(r'\s*note\b',i['title'],re.I)]
            if len(L)<100:break
        for p in range(1,11): # notes that are done
            L=api(f'issues?state=closed&labels=note&per_page=100&page={p}');B+=[i for i in L if 'pull_request' not in i]
            if len(L)<100:break
        N,NA=notes(B,plans,ids,repo.split('/')[0])
    global DOUBLE
    DOUBLE=True;C,A=settle(issues,plans,ids,P,today)
    for x in repeats.every(plans):print('REPEAT:',x)
    for i,what,text in A+(NA if N is not None else []):
        has={l['name'] for l in i['labels']}
        if what in has and what!='stale':continue
        n=i['number']
        for l in has&{'claimed','taken','unclear','stale','note'}:api(f'issues/{n}/labels/{l}',method='DELETE')
        api(f'issues/{n}/labels',{'labels':[what]});text and api(f'issues/{n}/comments',{'body':text})
        if what in('taken','stale'):api(f'issues/{n}',{'state':'closed','state_reason':'not_planned'},'PATCH')
        print(n,what)
    if N is not None:save('notes.json',N)
    s=count(rows,skip,plans,P,C,{int(a):v[0] for a,v in M.get('copies',{}).items()});save('claims.json',C);save('state.json',P);save('summary.json',s)
    f=R/'README.md'
    if f.is_file():
        t=f.read_text(encoding='utf8');line=f'**{s["percent"]:.3f} % finished:** {s["finished"]:,} of {s["models"]:,} models. {s["planned"]:,} have a plan, {s["claimed"]:,} are claimed.'
        u=re.sub(r'(<!--count-->).*?(<!--/count-->)',lambda m:m[1]+line+m[2],t,flags=re.S)
        if u!=t:f.write_text(u,encoding='utf8',newline='\n')
    print(s)
if __name__=='__main__':main()
