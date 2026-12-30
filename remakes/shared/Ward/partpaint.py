"""Every part its own finish. In paint.py, after the shared finishes and before run(globals()):
 exec(compile((Path.cwd().parents[1]/'partpaint.py').read_text(encoding='utf8'),'partpaint','exec'))
 @own('lift cylinder',only='cylinder')
 def _(p,w,o): c,r,m,h,s=o; ...; return c,r,m,h,s      # o = what the shared finish gives
Parts are those of drawings.json. A part whose name or pieces do not exist stops the run. Measured by checks/paint_check.py of the tool against the part's photo."""
import fnmatch as _fn
_PA=[q for q in json.loads((D/'drawings.json').read_text(encoding='utf8'))['parts'] if q.get('pieces')];_OWNED=set()
def _part(n):return next((q['part'] for q in _PA if any(_fn.fnmatchcase(n,w) for w in q['pieces'])),None)
def own(part,only=None):
 W=[only] if isinstance(only,str) else only
 def put(f):
  hit=0
  for t in I.values():
   if _part(t['part'])!=part or (W and not any(_fn.fnmatchcase(t['part'],w) for w in W)):continue
   k=t.setdefault('kind0',t['kind']);n=f'own{len(_OWNED)}_{k}';prev=t['kind'];n=n if prev==k else f'{n}_{prev}'
   if n not in globals():globals()[n]=(lambda prev:lambda p,w:(lambda o:(*f(p,w,tuple(o[:5])),*o[5:]))(globals()[prev](p,w)))(prev)
   t['kind']=n;hit+=1
  if not hit:raise SystemExit(f'own: the part "{part}" has no piece {only or ""}')
  _OWNED.add((part,str(only),len(_OWNED)));return f
 return put
def tuned(o,mul=1.,ref=.5,rough=None,k=.6,calm=None):
 "The shared finish with this part's own tone (mul), middle roughness (rough; ref = that of the shared one) and quieter marks (calm 0..1 = how much of the unevenness stays)."
 c,r,m,h,s=o;r=np.asarray(r,'f')
 if calm is not None:q=np.median(c.reshape(-1,3),0);c=q+(c-q)*calm
 c=c*np.array(mul,'f')
 if rough is not None:r=np.clip(rough+(r-ref)*k,.10,.95)
 return c,r,m,h,s
def drawn(p,way='u',long=14.,seed=0):
 "Fine lines of a brushed sheet or a drawn, ground rod: hair-thin across, long mm along way (u or v of the piece). About -1..1, no clouds in it."
 g=p.u if way=='u' else p.v;ax=1 if abs(float(g[0,-1]-g[0,0]))>abs(float(g[-1,0]-g[0,0])) else 0
 o=np.zeros(p.shape,'f')
 for i,(q,k) in enumerate(((long,.65),(long*.25,.35))):a=np.random.default_rng(p.seed+seed+77+i).standard_normal(p.shape,dtype='f');q=max(1.,q*p.s);b=cv.GaussianBlur(a,(0,0),sigmaX=q if ax else .35,sigmaY=.35 if ax else q);o+=k*b/(b.std()+1e-6)
 return np.clip(o/2.,-1.5,1.5)
