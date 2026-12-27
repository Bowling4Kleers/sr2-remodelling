"""Four-panel folding ward screen. Millimetres, origin on the floor in the middle of the four panels, long way along x, z up.
Tube places, joint gaps and levels are measured from FoldingScreenAA01-DA01; parts follow the parts lists of Winco 3130/3140 and R&B Wire PSS-3C and the Bristol Maid MS/C4 four-section screen."""
exec(compile((K/'steel_file.py').read_text(encoding='utf8'),'steel_file.py','exec'))
exec(compile((Path.cwd().parents[1]/'twin.py').read_text(encoding='utf8'),'twin.py','exec'))
PIECE=4000. # longest strip of texture, mm
C_='Cloth';F_='Frame';E='enamel'
@contextmanager
def onto(m):
 global M0
 a,M0=M0,m;yield;M0=a
# foot of both uprights of every panel, as in the game
PAN=[((-1908,-157),(-1001,174)),((-939,158),(-33,-176.5)),((33,-174.5),(940,156.5)),((1002,140),(1908,-194.5))]
R=14.5;Z0,Z1,Z2,Z3=497.,624.,2022.,2142. # lower tie tube, two rods in the cloth, upper tie tube
RO=6.35 # half-inch rod
def panel(i):
 a,b=(np.array((*q,0.),float) for q in PAN[i]);return Fr(a,b-a,(0,0,1)),np.linalg.norm(b-a) # f(along, up, depth)
def hoop(i):
 f,L=panel(i);B=150.;t=np.linspace(0,pi/2,13)
 p=[(0,87),(0,300),(0,524),(0,720),(0,1000),(0,1300),(0,1600),(0,1900),(0,2100)]+[(B-B*cos(a),2189+B*sin(a)) for a in t]+[(L*.36,2339),(L*.64,2339)]
 q=[(L-x,z) for x,z in p[-3::-1]];p=np.array(p+q)
 with part(f'hoop{i}'):along('t',E,ring(2*R,2*R,R-.01,(3,2,2,2)[lod]),f(p[:,0],p[:,1],0),f.z,caps=False,tol=(.9,.9,.9,1.35)[lod],least=(2,5))
 for k,z in ((0,Z0),(3,Z3)):
  bent=lambda s:-3.5*np.sin(pi*s) if (i,k)==(2,0) else 0*s # one tie tube has been stood on
  s=np.linspace(0,1,7);s=s if k==0 else s[[0,-1]];P=f(4.6+(L-9.2)*s,z+bent(s),0);e_=f(np.array([17.4,L-17.4]),np.array([z,z]),np.zeros(2));P=np.vstack([P[:1],e_[:1],P[1:-1],e_[1:],P[-1:]]);m_=len(P)
  with part(f'cross{i}{k}'):along('c',E,ring(22,22,10.99,(3,2,2,1)[lod]),P,f.z,caps=False,tol=(.7,.7,1.,1.)[lod],least=((4,2,2,2)[lod],5),scale=lambda j,q:np.array(q)*(1.17 if j in(0,m_-1) else 1.)) # the weld at each end is a small collar
 for k,z in enumerate((Z1,Z2)): # rod in the pocket of the cloth, held by a plastic end clip in a hole of the post
  with part(f'rod{i}{k}',3),onto(F_):turn('r','alu',[(RO,-L/2+22),(RO,L/2-22)],Fr(f(L/2,z,0),f.y,f.z),16,tol=1.,least=5)
  for j in(0,1): # end clip: disc in the rod, disc with a pin in the hole of the post, a soft strap folded down between them
   d_=f.x*(-1 if j else 1);o=f(L-R if j else R,z,0);g=Fr(o,f.z,np.cross(d_,f.z))
   with part(f'clip{i}{k}{j}',2),onto(F_):
    turn('c','clip',[(2.8,-1.),(2.8,.9),(6.4,.9),(6.4,2.),(0,2.)],g,12,tol=1.);turn('i','clip',[(0,6.2),(9.2,6.2),(9.2,7.4),(5.6,7.8),(5.6,10)],g,14,tol=1.)
    a=np.linspace(0,pi,(9,5,4,3)[lod]);P=[o+d_*(4.1-(2.6+1.3*sin(q))*cos(q))-f.y*(5.+14.5*sin(q)**.8) for q in a];along('s','clip',box(5.4,1.1),P,f.z,caps=False,tol=1.,least=((9,5,3,2)[lod],4))
def folds(i,s,h):
 "Depth of the cloth at a place: pulls out of the four corners, slack waves, one long bow."
 g=np.random.default_rng(60+i);W_,H_=916.,1374.;u=s/W_;v=h/H_;o=5.*np.sin(pi*v)*np.sin(pi*u)*(1 if i%2 else -1)
 for k,(cx,cy) in enumerate(((0,0),(1,0),(0,1),(1,1))):
  dx,dy=np.abs(s-cx*W_),np.abs(h-cy*H_);d=np.hypot(dx,dy);a=np.arctan2(dy,dx);am=g.uniform(2.6,5.);o=o+am*np.sin(a*g.uniform(7,11)+g.uniform(0,6))*np.exp(-((d-330)/250)**2)*np.clip(d/200,0,1)
 for _ in range(4):x0,w,am=g.uniform(.12,.88),g.uniform(.035,.07),g.uniform(1.8,4.2)*g.choice([-1,1]);o=o+am*np.exp(-((u-x0-.05*np.sin(v*3+x0*9))/w)**2)*(.35+.65*(v if x0>.5 else 1-v))
 k=np.clip((np.minimum(v,1-v)-.03)/.06,0,1);return o*k*k*(3-2*k) # flat where it is sewn round the tubes
def rim(v):return 26+11*np.sin(pi*v)+1.5*np.sin(v*17) # the sides pull in between the tubes
def clothing(i):
 f,L=panel(i);r=RO+.9;pin=34.
 a=np.linspace(-pi/2,pi*.36,9);low=[(Z1+(r+1)*sin(t)*(1.65 if t<0 else 1),(r+.2)*cos(t)) for t in a]+[(Z1+14,3.4),(Z1+pin,1.3),(Z1+pin+6,.8)]
 body=[(z,.8) for z in np.linspace(Z1+pin+40,Z2-pin-40,31)]
 up=[(Z2-pin-6,.8),(Z2-pin,1.3),(Z2-14,3.4)]+[(Z2+(r+1)*sin(t),(r+.2)*cos(t)) for t in np.linspace(-pi*.36,pi/2,9)]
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
def tags(f,L):
 "Printed cloth label sewn to the side hem of the first panel, next to the upper hinge; its free end hangs a little off the cloth."
 s,z=np.meshgrid(np.linspace(0,78,6),np.linspace(0,34,5));P=on_cloth(0,f,L,40+s,Z2-104+z-.05*s,1,0);k=np.clip((s-8)/70,0,1);c=P.reshape(-1,3).mean(0);d=(P-c)@f.z;P=P-f.z*d[...,None]+f.z*(d.max()+.7+lod*.4+6*k*k)[...,None];least=(2,4) if lod<1 else (2,3)
 with part('label',2,face=f.z):sheet('a','label',P,C_,.25,'u',2.4,least,even=True);split()
 with part('label_back',0,face=-f.z):sheet('b','labelback',P-f.z*.35,C_,.25,'u',1.,least,even=True);split()
 if lod<1:print('AT label',(P.reshape(-1,3).mean(0)/1000).round(5).tolist(),unit(np.cross(P[0,-1]-P[0,0],P[-1,0]-P[0,0])).round(4).tolist())
def hinges():
 "Moulded hinge clips: each hugs one post and reaches with two eyes to the pin, the eyes of the neighbour stand between them (heights from the game)."
 for i,j in [(i,j) for i in range(4) for j in(0,1)]:
  me=np.array((*PAN[i][j],0.));k=i-1 if j==0 else i+1;mate=0<=k<4;f,L=panel(i)
  o=np.array((*PAN[k][1-j],0.)) if mate else me+(f.x if j else -f.x)*64;d=unit(o-me);h=np.linalg.norm(o-me)/2;ra,rb=R+(2.6,2.8,3.4,3.4)[lod],8.
  q=np.arccos((ra-rb)/h);A1=np.linspace(q,2*pi-q,17);A2=np.linspace(-q,q,8);l=np.array([(ra*cos(a),ra*sin(a)) for a in A1]+[(h+rb*cos(a),rb*sin(a)) for a in A2]);l=np.vstack([l,l[:1]]);y=np.cross((0,0,1),d)
  for c,z in enumerate((515.,2033.)):
   z=z+(0 if j else 23.);fr=Fr(me+[0,0,z],d,y)
   with part(f'hinge{i}{j}{c}'),onto(F_):
    for m in(0,1):w=1.4*(m!=j);plate(f'e{m}','clamp',l,22.6+w,fr.at(0,0,46*m-w*j),(.6,.6,0,0)[lod],tol=(.3,1.2,1.6,1.6)[lod])
    turn('b','clamp',[(ra-.35,21),(ra-.35,47.6)],fr,17,tol=(.3,1.2,1.6,1.6)[lod],least=6)
  if j==1 and mate:
   for c,z in enumerate((515.,2033.)):
    with part(f'pin{i}{c}',1),onto(F_):g=W.at(*(me+d*h)[:2],z);turn('p','zinc',[(0,-3.6),(2.4,-3.2),(3.2,-2.2),(3.2,.4)],g,12,tol=1.);turn('q','zinc',[(3.2,91.),(3.2,93.4),(2.4,94.4),(0,94.8)],g,12,tol=1.)
def foot(n,x,y,turned):
 f=W.at(x,y,0,turned);twin(n,f)
 with part(f'sleeve{n}',3):turn('f',E,[(5.4,83.2),(20.6,83.2),(22.3,85.),(22.3,106.),(19.2,110.),(19.2,131.8),(18.2,133.),((14.2,14.2,13.6,13.)[lod],133.)],f,28,tol=(.6,1.2,.8,1.)[lod],cap=True) # stepped plastic sleeve that takes the castor pin
def model():
 with onto(F_):
  for i in range(4):hoop(i)
 for i in range(4):
  f,L=clothing(i)
  if i==0:tags(f,L)
 hinges()
 with onto(F_):
  for n,(x,y) in enumerate([q for p in PAN for q in p]):foot(n,x,y,(35,-120,200,75,-20,150,250,110)[n])
