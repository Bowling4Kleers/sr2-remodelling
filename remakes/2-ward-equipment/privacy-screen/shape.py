"""Four-panel folding ward screen. Millimetres, origin on the floor in the middle of the four panels, long way along x, z up.
Tube places, joint gaps and levels are measured from FoldingScreenAA01-DA01; parts follow Winco folding screens and the photographed ward screens."""
exec(compile((K/'steel_file.py').read_text(encoding='utf8'),'steel_file.py','exec'))
PIECE=4000. # longest strip of texture, mm
C_='Cloth';F_='Frame';E='enamel'
@contextmanager
def onto(m):
 global M0
 a,M0=M0,m;yield;M0=a
# foot of both uprights of every panel, as in the game
PAN=[((-1908,-157),(-1001,174)),((-939,158),(-33,-176.5)),((33,-174.5),(940,156.5)),((1002,140),(1908,-194.5))]
R=14.5;Z0,Z1,Z2,Z3=497.,640.,2014.,2142. # tie tube, cloth tubes, upper tube
def panel(i):
 a,b=(np.array((*q,0.),float) for q in PAN[i]);return Fr(a,b-a,(0,0,1)),np.linalg.norm(b-a) # f(along, up, depth)
def hoop(i):
 f,L=panel(i);B=150.;t=np.linspace(0,pi/2,13)
 p=[(0,87),(0,300),(0,524),(0,720),(0,1000),(0,1300),(0,1600),(0,1900),(0,2100)]+[(B-B*cos(a),2189+B*sin(a)) for a in t]+[(L*.36,2339),(L*.64,2339)]
 q=[(L-x,z) for x,z in p[-3::-1]];p=np.array(p+q)
 with part(f'hoop{i}'):along('t',E,ring(2*R,2*R,R-.01,(3,2,2,2)[lod]),f(p[:,0],p[:,1],0),f.z,caps=False,tol=(.9,.9,.9,1.35)[lod],least=(2,5))
 for k,z in enumerate((Z0,Z1,Z2,Z3)):
  bent=lambda s:-3.5*np.sin(pi*s) if (i,k)==(2,0) else 0*s # one tie tube has been stood on
  s=np.linspace(0,1,7);s=s if k==0 else s[[0,-1]];P=f(6+(L-12)*s,z+bent(s),0);e_=f(np.array([16.4,L-16.4]),np.array([z,z]),np.zeros(2));P=np.vstack([P[:1],e_[:1],P[1:-1],e_[1:],P[-1:]]);m_=len(P)
  with part(f'cross{i}{k}'):along('c',E,ring(22,22,10.99,(3,2,2,1)[lod]),P,f.z,caps=False,tol=(.7,.7,1.,1.)[lod],least=((4,2,2,2)[lod],5),scale=lambda j,q:np.array(q)*(1.3 if j in(0,m_-1) else (1,1,.8,.42)[lod] if k in(1,2) else 1.)) # the weld at each end is a small collar
def folds(i,s,h):
 "Depth of the cloth at a place: pulls out of the four corners, slack waves, one long bow."
 g=np.random.default_rng(60+i);W_,H_=916.,1374.;u=s/W_;v=h/H_;o=5.*np.sin(pi*v)*np.sin(pi*u)*(1 if i%2 else -1)
 for k,(cx,cy) in enumerate(((0,0),(1,0),(0,1),(1,1))):
  dx,dy=np.abs(s-cx*W_),np.abs(h-cy*H_);d=np.hypot(dx,dy);a=np.arctan2(dy,dx);am=g.uniform(2.6,5.);o=o+am*np.sin(a*g.uniform(7,11)+g.uniform(0,6))*np.exp(-((d-330)/250)**2)*np.clip(d/200,0,1)
 for _ in range(4):x0,w,am=g.uniform(.12,.88),g.uniform(.035,.07),g.uniform(1.8,4.2)*g.choice([-1,1]);o=o+am*np.exp(-((u-x0-.05*np.sin(v*3+x0*9))/w)**2)*(.35+.65*(v if x0>.5 else 1-v))
 k=np.clip((np.minimum(v,1-v)-.03)/.06,0,1);return o*k*k*(3-2*k) # flat where it is sewn round the tubes
def rim(v):return 26+11*np.sin(pi*v)+1.5*np.sin(v*17) # the sides pull in between the tubes
def clothing(i):
 f,L=panel(i);r=12.7;pin=34.
 a=np.linspace(-pi/2,pi*.36,9);low=[(Z1+(r+1)*sin(t)*(1.65 if t<0 else 1),(r+.2)*cos(t)) for t in a]+[(Z1+22,5.),(Z1+pin,1.3),(Z1+pin+6,.8)]
 body=[(z,.8) for z in np.linspace(Z1+pin+40,Z2-pin-40,31)]
 up=[(Z2-pin-6,.8),(Z2-pin,1.3),(Z2-22,5.)]+[(Z2+(r+1)*sin(t),(r+.2)*cos(t)) for t in np.linspace(-pi*.36,pi/2,9)]
 rows=np.array(low+body+up);u=np.linspace(0,1,37);z=np.repeat(rows[:,:1],37,1);d=np.repeat(rows[:,1:],37,1)
 v=np.clip((z-Z1)/(Z2-Z1),0,1);e=rim(v);x=e+(L-2*e)*u;w=folds(i,(x-e)/(L-2*e)*916,v*1374)
 le=np.concatenate([[0],np.hypot(np.diff(rows[:,0]),np.diff(rows[:,1])).cumsum()]);flat=np.stack([x,np.repeat(le[:,None],37,1)],-1)
 colt=(1.6,2.4,9.,99.)[lod]
 A,B=f(x,z,w+d),f(x,z,w-d);rr=keep_rows(rows,A);cc=thin(A[rr].transpose(1,0,2),TOL[lod]*(6.,9.,10.,10.)[lod]);cc=cc if len(cc)>4 else np.unique(np.rint(np.linspace(0,36,(5,5,3,2)[lod])).astype(int))
 flatr=[n for n,k in enumerate(rr) if np.abs(w[k]).max()<.05] # the sewn rolls run straight from side to side: no columns needed there
 for q,P,n in(('a',A,f.z),('b',B,-f.z)): # the back uses the same woven cloth picture: stains go right through
  with part(f'cloth{i}{q}',share=f'cloth{i}',face=n):skin(P,rr,cc,flat,set(flatr));split()
 for j,k in enumerate((0,36)): # folded side hem closes the edge
  with part(f'side{i}{j}',3,face=f.x*(2*j-1)):sheet('e','cloth',np.stack([f(x,z,w-d)[rr,k],f(x,z,w+d)[rr,k]],1),C_,.01,'v',1.,(len(rr),2),even=True,flat=np.stack([np.repeat([[0.,2.]],len(rr),0)*np.repeat(np.maximum(d[rr,:1],.8),2,1)+13.9-np.repeat(d[rr,:1],2,1),np.repeat(le[rr,None],2,1)],-1))
 MESH[i]=(z[rr][:,cc],u[cc],(f(x,z,w-d)[np.ix_(rr,cc)],f(x,z,w+d)[np.ix_(rr,cc)]),L)
 return f,L
MESH={}
def keep_rows(rows,P):
 "The tubes stay round, the flat cloth between them keeps only the rows its folds need."
 n=len(rows);m=np.arange(n);e=[0,1,2,3,4,5,6,7,8,10] if lod<1 else [0,2,4,6,8,10] if lod<2 else [0,4,8,10];mid=thin(P[11:n-11],(4.5,9.,14.,99.)[lod])+11
 return np.array(sorted(set(e)|{12,n-13}|{n-1-k for k in e}|set(mid.tolist())))
def skin(P,rr,cc,flat,straight):
 "Cloth between the two rolls gets the columns its folds need; the straight rolls run edge to edge and meet it in a fan."
 k=island('skin',np.ptp(flat[...,0]),np.ptp(flat[...,1]),'cloth','u',1.,C_);T=flat-flat.reshape(-1,2).min(0);V=[];U=[];at=[]
 for n,r in enumerate(rr):c=[cc[0],cc[-1]] if n in straight else list(cc);at.append(list(range(len(V),len(V)+len(c))));V+=[P[r,q] for q in c];U+=[T[r,q] for q in c]
 F=[]
 for a,b in zip(at,at[1:]):
  if len(a)==len(b):F+=[(a[j],a[j+1],b[j+1],b[j]) for j in range(len(a)-1)]
  elif len(a)<len(b):m=len(b)//2;F+=[(a[0],b[j+1],b[j]) for j in range(m)]+[(a[0],a[1],b[m])]+[(a[1],b[j+1],b[j]) for j in range(m,len(b)-1)]
  else:m=len(a)//2;F+=[(a[j],a[j+1],b[0]) for j in range(m)]+[(a[m],b[1],b[0])]+[(a[j],a[j+1],b[1]) for j in range(m,len(a)-1)]
 add(np.array(V),F,np.array(U),k)
def split():
 "Front and back of the cloth get the same diagonals, so neither pokes through the other."
 cur['f'][:]=[([q[k] for k in t],[uv[k] for k in t],key) for q,uv,key in cur['f'] for t in (((0,1,2),(0,2,3)) if len(q)==4 else ((0,1,2),))]
def _on(f):
 "Builders use the sheet that is current when they are called."
 def g(*a,**k):k.setdefault('mat',M0);return f(*a,**k)
 return g
along,plate=_on(along),_on(plate)
def ga1(x):return np.exp(-x*x)
def on_cloth(i,f,L,s,z,side,off=.8):
 "Place on the cloth as it is really drawn at this level, s from the upright."
 Z,U,P,L=MESH[i];P=P[side>0];zz=Z[:,0];v=np.clip((z-Z1)/(Z2-Z1),0,1);e=rim(v);u=(s-e)/(L-2*e);k=np.clip(np.searchsorted(zz,z)-1,0,len(zz)-2);j=np.clip(np.searchsorted(U,u)-1,0,len(U)-2);a=((z-zz[k])/(zz[k+1]-zz[k]))[...,None];b=((u-U[j])/(U[j+1]-U[j]))[...,None]
 o,e_,g_,h_=P[k,j],P[k,j+1],P[k+1,j+1],P[k+1,j];return np.where(b>=a,o+b*(e_-o)+a*(g_-e_),o+a*(h_-o)+b*(g_-h_))+side*off*f.z
def tags(i,f,L):
 # heat-sealed laundry mark low on one face; sewn maker's tab under the top hem of the first panel
 with part(f'mark{i}',2,face=-f.z):
  g=np.random.default_rng(i);s0,h0=((790,111),(675,135),(690,159),(710,103))[i];s,z=np.meshgrid(np.linspace(0,70,15),np.linspace(0,16,5));t=radians((-1.2,.8,1.6,-.6)[i]);S=s0+s*cos(t)-z*sin(t);Z=Z1+h0+s*sin(t)+z*cos(t);P=on_cloth(i,f,L,S,Z,-1,0)[:,::-1];c=P.reshape(-1,3).mean(0);q=np.linalg.svd(P.reshape(-1,3)-c,full_matrices=False)[2][2];q=q if q@f.z<0 else -q;P=P-((P-c)@q)[...,None]*q+q*(((P-c)@q).max()+.5*(lod+1)) # pressed flat, just clear of the cloth
  if lod<1:print('AT',i,(P.reshape(-1,3).mean(0)/1000).round(5).tolist(),unit(np.cross(P[0,-1]-P[0,0],P[-1,0]-P[0,0])).round(4).tolist())
  sheet('m','mark',P,C_,.4,'u',2.8,(2,2),even=True)
 if i==0:
  s,z=np.meshgrid(np.linspace(0,34,5),np.linspace(0,14,4));P=on_cloth(0,f,L,64+s,Z2-52+z,1);k=np.clip((s-22)/12,0,1)*np.clip(1-z/14,0,1);P=P+f.z*(5*k*k+.45)[...,None];least=(3,4) if lod<1 else (2,2) # one corner of the tab has come loose
  with part('maker',2,face=f.z):sheet('a','maker',P,C_,.3,'u',4.5,least,even=True);split()
  with part('maker_back',0,face=-f.z):sheet('b','tabback',P-f.z*.35,C_,.3,'u',2.,least,even=True);split()
def ties(i,f,L):
 g=np.random.default_rng(20+i)
 for j in(0,1):
  for k,z in enumerate((1040,1610)):
   z=z+g.uniform(-25,25);x=j*L;sx=1 if j==0 else -1;t=np.linspace(0,2*pi,15);P=f(x+sx*np.cos(t)*(R+1.1),z+2.5*np.sin(t+k),np.sin(t)*(R+1.1));v=(z-Z1)/(Z2-Z1);e=float(rim(v))
   with part(f'tie{i}{j}{k}',1):
    along('r','tape',box(1.6,9),P,[unit(p-f(x,z,0)) for p in P],caps=False,tol=2.2,least=(6,4),dens=1.4) # wound round the upright
    c=f(x+sx*(R+3),z,3.);n0=[f(x+sx*(R+1),z-3,1.),c,f(x+sx*(e+6),z+1,folds(i,np.array(6.),np.array((v*1374)))+0.)]
    along('n','tape',box(9,2.),n0,f.y,tol=1.,least=(2,4),dens=1.4)
    for q,(dx,l) in enumerate(((-3,g.uniform(38,52)),(5,g.uniform(30,46)))):
     s=np.linspace(0,1,3);T=np.array([f(x+sx*(R+3+dx*a+3*np.sin(3*a+q)),z-l*a,4.5+q*2.6+3*np.sin(2.2*a)) for a in s]);along(f'e{q}','tape',box(8,1.2),T,f.x,tol=1.,least=((3,3,2,2)[lod],4),dens=1.4)
   with part(f'knot{i}{j}{k}',1),onto(C_):
    turn('k','tape',[(0,-6),(5.4,-3.6),(6.2,1.6),(0,6)],Fr(f(x+sx*(R+4.2),z,4.6),unit(f.x+.4*f.y),f.z),10,tol=2.4,dens=1.4)
def knuckles():
 "Strap hinges as in the game: two straps of each panel, stacked in turn round one pin, at two heights."
 ends=[(i,j) for i in range(4) for j in(0,1)]
 for i,j in ends:
  f,L=panel(i);me=np.array((*PAN[i][j],0.));k=i-1 if j==0 else i+1;mate=0<=k<4
  o=np.array((*PAN[k][1-j],0.)) if mate else me+(f.x if j else -f.x)*62;d=unit(o-me);h=np.linalg.norm(o-me)/2;up=22*j
  for c,z in enumerate((516,562,2033,2080)):
   z=z+up;b=2.6;ra,rb=R+(1.7,2.,3.4,3.)[lod],7.
   a0=np.arcsin(b/ra);a1=np.arcsin(b/rb);A1=np.linspace(a0,2*pi-a0,14);A2=np.linspace(-pi+a1,pi-a1,9);l=[(ra*cos(a),ra*sin(a)) for a in A1]+[(h+rb*cos(a),rb*sin(a)) for a in A2] # same start at every level
   l=np.array(l);l=np.vstack([l,l[:1]]);fr=Fr(me+[0,0,z],d,np.cross((0,0,1),d))
   with part(f'strap{i}{j}{c}'):plate('s','zinc',l,21.6,fr,0,mat=F_,tol=(.3,1.9,1.6,1.)[lod])
   if 1:
    with onto(F_):screw(f'clamp_screw{i}{j}{c}',Fr(me+d*((ra+h-rb)/2)+np.cross((0,0,1),d)*b+[0,0,z+10.8],(0,0,1),d),4.,2.6)
  if j==1 and mate:
   for c,z in enumerate((511,2028)):
    with part(f'pin{i}{c}',1),onto(F_):turn('p','zinc',[(0,-3.4),(4,-3),(5.6,-1.2),(5.6,.2)],W.at(*(me+d*h)[:2],z+5.4),14,tol=1.);turn('q','zinc',[(5.6,90.5),(5.6,91.6),(5.4,93),(3.6,95.4),(0,96)],W.at(*(me+d*h)[:2],z+5.4-(1.5 if c==0 else .5)),14,tol=1.)
def caster(n,x,y,turned,lock,Q=1.3):
 f=W.at(x,y,0,turned)
 S=lambda l:[(a*Q,b*Q) for a,b in l];X=Fr(f(-17*Q,0,25*Q),-f.x,(0,0,1))
 with onto(F_):
  with part(f'plug{n}',2):turn('p','caster',[(8,80.6),(17.2,81.),(17.2,86.2)],f,24,tol=1.)
  with part(f'ferrule{n}',3):turn('f',E,[(r*(1,1,1.04,1.2)[lod],q-(9 if lod>2 and q<87 else 0)) for r,q in((16.8,85.6),(19.2,86.4),(19.2,106.4),(16.6,108.2),(15.6,121))],f,24,tol=(1.,1.2,.6,.5)[lod],cap=True) # far away it stands a little prouder of the tube, which has fewer sides
  with part(f'stem{n}',1):turn('s','zinc',S([(5,54),(5,60),(9,60),(9,62.6)]),f,16,tol=2.4)
  with part(f'neck{n}',3):turn('k','caster',S([(9.5,40),(10.5,56),(8.6,58.4),(4,58.4)]),f,18,tol=1.6)
  for s in(-1,1):
   g=X if s>0 else Fr(X.o,X.x,-X.y)
   with part(f'wheel{n}{s}',3):turn('w','caster',S([(0,3.4),(25,3.4),(25,18),(21.4,21.6),(0,21.6)]),g,24,tol=(1.,1.,1.,1.25)[lod],dens=1.)
  t=np.radians(np.linspace(8,168,13))
  with part(f'hood{n}',3):
   P=np.array([X(Q*(27.6*cos(a)+(3.4*sin(a)**3)),Q*27.6*sin(a),0) for a in t]);along('h','caster',S([(-1.4,-23),(1.6,-23),(2.2,-21.6),(2.2,21.6),(1.6,23),(-1.4,23),(-1.4,-23)]),P,np.array([unit(q-X.o) for q in P]),tol=.9,least=((4,4,4,3)[lod],5),dens=1.,mat=F_)
  with part(f'web{n}',1):
   L=np.array([(r*cos(a)*Q,r*sin(a)*Q) for r,a in [(27,b) for b in t]]+[(-9*Q,-7*Q),(9*Q,-7*Q)]);L=np.vstack([L,L[:1]]);plate('w','caster',L,6,X.at(0,0,-3),0,tol=1.4,mat=F_)
  if lock:
   with part(f'lock{n}',1):along('l','lever',rr(20,4,1.6,1),[X(30,18,0),X(42,14,0),X(53,13.5,0),X(58,16,0)],X.z,tol=.7,least=(3,4),dens=1.2,mat=F_)
def model():
 with onto(F_):
  for i in range(4):
   hoop(i)
 for i in range(4):
  f,L=clothing(i);tags(i,f,L);ties(i,f,L)
 with onto(F_):knuckles()
 for n,(x,y) in enumerate([q for p in PAN for q in p]):caster(n,x,y,(35,-120,200,75,-20,150,250,110)[n],n in(0,3,6))
