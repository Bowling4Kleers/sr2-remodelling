"""Broken concrete floor in the coal tunnel: a 4 x 4 m slab, 75 thick, whose torn off corner lies pushed out and tilted on a turned bed of dark gravel inside a low concrete edge. Millimetres, z up, middle as in the old model.
All outlines, break lines, heights, turns and tilts are the old model's. New: rounded cast edges, rough broken faces with real depth, the old corner's two sharp folds as cracks (concrete cannot bend), gravel with real stones, crumbs of concrete and thin mesh wires in the breaks."""
PIECE=20000
T_=75.
MAIN=dict(cast=[(1746,-957),(1746,-2192),(-2251,-2192),(-2251,1800),(-1011,1800)],torn=[(-1011,1800),(-618,1406),(-309,962),(170,618),(402,-238),(958,-170),(1184,-679),(1746,-957)])
OA,OB,OC,OD=(-986,1572),(1632,2437),(2499,-180),(1295,1537) # far corner, outer corner, far corner, tip of the notch
Q1,Q2=(1514,2398),(1680,2292) # where the two cracks reach the cast edges
EA=[OA,(-488,1322),(89,1142),(508,821),(662,833),(849,885),(903,1022),(1044,1098),(1192,1281),OD]
EB=[OD,(1232,1264),(1252,1116),(1264,949),(1185,763),(1256,549),(1480,342)]
EC=[(1480,342),(2065,196),OC]
def fit(P):
 P=np.array(P,float);q=np.linalg.lstsq(np.c_[P[:,:2],np.ones(len(P))],P[:,2],rcond=None)[0];return lambda x,y:q[0]*np.asarray(x,float)+q[1]*np.asarray(y,float)+q[2]
TOPS={'main':lambda x,y:41.+0*np.asarray(x,float),
 'left':fit([(-986,1572,122),(-986,1572,122),(-488,1322,123),(89,1142,122),(508,821,124),(903,1022,119),(1295,1537,100),(1632,2437,32),(1632,2437,32),(1632,2437,32)]),
 'middle':fit([(1295,1537,112),(1256,549,125),(1252,1116,118),(1480,342,34),(1632,2437,32),(1632,2437,32)]),
 'right':fit([(1503,321,27),(2065,196,26),(2499,-180,28),(1632,2437,32)])}
def ragged(P,seed,amp=.13,step=72.):
 "Break line with teeth: every old corner stays, finer ones between. Gives points and the farthest level that keeps each."
 g=np.random.default_rng(seed);o=[];k=[]
 for p,q in zip(P,P[1:]):
  p,q=A(*p),A(*q);l=np.linalg.norm(q-p);n=2**max(0,int(round(np.log2(l/step))));s={0:p,n:q};h=n
  while h>1:
   for i in range(h//2,n,h):e=s[i+h//2]-s[i-h//2];s[i]=(s[i-h//2]+s[i+h//2])/2+A(-e[1],e[0])*float(np.clip(g.normal(0,amp*.6),-amp,amp))*min(1,115/np.linalg.norm(e))
   h//=2
  o+=[s[i] for i in range(n)];k+=[3]+[1 if i%2==0 else 0 for i in range(1,n)]
 return np.array(o+[A(*P[-1])]),np.array(k+[3])
def shifted(P,d):
 "Open line moved sideways by d, ends included."
 e=np.diff(P,axis=0);e/=np.linalg.norm(e,axis=1)[:,None];t=np.vstack([e[:1],e[:-1]+e[1:],e[-1:]]);t/=np.linalg.norm(t,axis=1)[:,None];return P+d*np.stack([-t[:,1],t[:,0]],1)
def ears(P):
 "Triangles of a flat outline, shortest cuts first, so no corner collects a fan."
 P=np.asarray(P,float);b=np.roll(P,-1,0);ix=list(range(len(P)));o=[]
 if (P[:,0]*b[:,1]-b[:,0]*P[:,1]).sum()<0:ix=ix[::-1]
 cr=lambda p,q,r:(q[0]-p[0])*(r[...,1]-p[1])-(q[1]-p[1])*(r[...,0]-p[0]);deg=np.zeros(len(P))
 while len(ix)>3:
  best=None;Q=P[ix]
  for i in range(len(ix)):
   h,j,k=ix[i-1],ix[i],ix[(i+1)%len(ix)];p,q,r=P[h],P[j],P[k];w=cr(p,q,r)
   if w<=1e-6:continue
   v=np.linalg.norm(r-p)*(1+.12*max(deg[h],deg[k]))+(4000 if w<25*np.linalg.norm(r-p)*.1 else 0)
   if best and v>=best[0]:continue
   m=(cr(p,q,Q)>=0)&(cr(q,r,Q)>=0)&(cr(r,p,Q)>=0);m[[i-1,i,(i+1)%len(ix)]]=False
   if not m.any():best=(v,i)
  i=best[1];h,j,k=ix[i-1],ix[i],ix[(i+1)%len(ix)];o.append((h,j,k));deg[[h,k]]+=1;del ix[i]
 return o+[tuple(ix)]
def flatface(name,kind,P,uv,mat=M0,dens=1.):lo=uv.min(0);key=island(name,*(uv.max(0)-lo),kind,'u',dens,mat);add(P,ears(uv),uv-lo,key)
DEEP=np.array([0,-3.,-10.,-40.,-T_]);IN=np.array([10.,2.93,0,0,0]);SPLIT=np.array([0,-6.,-24.,-50.,-T_])
def slab(name,runs,seed):
 "runs: ('cast', points) or ('torn'/'crack', points, keep levels), one closed loop. Top, underside, rounded cast edges, broken faces."
 g=np.random.default_rng(seed);top=TOPS[name];R_=[];area=0
 L=np.concatenate([q[1][:-1] for q in runs]);b=np.roll(L,-1,0);s=1 if (L[:,0]*b[:,1]-b[:,0]*L[:,1]).sum()>0 else -1 # s: which side is out
 out=lambda e:s*np.stack([e[...,1],-e[...,0]],-1)/np.linalg.norm(e,axis=-1)[...,None]
 rows=[[0,1,2,3,4],[0,2,4],[0,4],[0,4]][lod];INS=IN if lod<2 else IN*0
 def corner(i,end):
  "Profile where run i begins (end 0) or ends (1); always a cast edge on one side."
  j=(i+(1 if end else -1))%len(runs);p=runs[i][1][-1 if end else 0];q=runs[i][1];r=runs[j][1];e1=(q[-1]-q[-2]) if end else (q[1]-q[0]);e2=(r[1]-r[0]) if end else (r[-1]-r[-2]);w=(end==0);u1=unit(e1)*(1 if not end else -1);u2=unit(e2)*(1 if end else -1) # both lead away from the corner
  c1,c2=runs[i][0]=='cast',runs[j][0]=='cast'
  if not(c1 or c2):return None
  ec,uo=(e1,u2) if c1 else(e2,u1);n=out(ec)
  if c1 and c2:raise ValueError('cast runs must be one run')
  return p+uo*(INS/abs(uo@n))[:,None]
 B=[]
 for i,q in enumerate(runs):
  P=q[1];n=len(P);C=np.zeros((5,n,3));e=np.diff(P,axis=0);nn=out(np.vstack([e[:1],e[:-1]/np.linalg.norm(e[:-1],axis=1)[:,None]+e[1:]/np.linalg.norm(e[1:],axis=1)[:,None],e[-1:]]))
  if q[0]=='cast':
   N=out(e);C[:,:,:2]=P;D_=DEEP[:,None]+0*C[...,0]
   for k in range(1,n-1):m=N[k-1]+N[k];m/=(m@m)/2;C[:,k,:2]=P[k]-m*INS[:,None]
  else:
   f=.22 if q[0]=='crack' else 1.;l=np.r_[0,np.linalg.norm(e,axis=1).cumsum()];lean=np.interp(l,np.linspace(0,l[-1],max(3,int(l[-1]/260))),g.uniform(-4,17,max(3,int(l[-1]/260))))
   for r in range(5):t=-SPLIT[r]/T_;C[r,:,:2]=P+nn*f*(lean*t+(0 if r==0 else g.normal(0,(0,2.5,7,8,6)[r],n)))[:,None]
   D_=SPLIT[:,None]+np.array([0,1.2,4,5,0])[:,None]*g.uniform(-1,1,(5,n))*(1 if lod<2 else 0)
  for k,x in((0,0),(-1,1)):
   c=corner(i,x)
   if c is not None:C[:,k,:2]=c;D_[:,k]=DEEP
   else:C[:,k,:2]=P[k];D_[:,k]=SPLIT
  C[...,2]=top(C[...,0],C[...,1])+D_;B.append(C)
 with part(name):
  T=[];U_=[]
  for i,(q,C) in enumerate(zip(runs,B)):
   if q[0]=='cast':
    d=np.r_[0,np.linalg.norm(np.diff(np.stack([INS,DEEP],1),axis=0),axis=1).cumsum()] if lod<2 else -DEEP+4.
    if lod>1:d[0]=0
    for k in range(C.shape[1]-1):
     Q=C[:,k:k+2];u=unit(q[1][k+1]-q[1][k]);x=(Q[...,:2]-q[1][k])@u;sheet(f'edge{i}{k}','cast',Q,rows=rows,cols=[0,1],flat=np.stack([x,np.repeat(d[:,None],2,1)],-1),dens=.9)
    T+=list(C[0,:-1]);U_+=list(C[4,:-1])
   else:
    keep=np.flatnonzero(q[2]>=lod);cc=q[3] if len(q)>3 else [0,C.shape[1]-1];l=np.r_[0,np.linalg.norm(np.diff(q[1],axis=0),axis=1).cumsum()]
    X_=np.repeat(l[None],5,0);Y_=np.repeat(-SPLIT[:,None]*1.08,len(l),1)
    if corner(i,0) is not None:Y_[:,0]=-DEEP*1.08
    if corner(i,1) is not None:Y_[:,-1]=-DEEP*1.08
    for e_,u in((0,unit(q[1][1]-q[1][0])),(-1,unit(q[1][-1]-q[1][-2]))):X_[:,e_]=l[e_]+(C[:,e_,:2]-q[1][e_])@u
    for a_,(c0,c1) in enumerate(zip(cc,cc[1:])):
     kk=[k-c0 for k in keep if c0<=k<=c1];Q=C[:,c0:c1+1];sheet(f'{q[0]}{i}{a_}','torn',Q,rows=rows,cols=kk,flat=np.stack([X_[:,c0:c1+1]-l[c0],Y_[:,c0:c1+1]],-1),dens=.98 if q[0]=='torn' else .6)
    T+=[C[0,k] for k in keep[:-1]];U_+=[C[4,k] for k in keep[:-1]]
  t=np.array(T);w=A(1,0) if name=='main' else unit(A(867,-2617));uv=lambda p:np.stack([p[:,:2]@w,p[:,:2]@A(-w[1],w[0])],1);flatface('top','top',t,uv(t),mat='Slab' if name=='main' else 'Bed',dens=1. if name=='main' else .86);t=np.array(U_);flatface('under','under',t,uv(t),dens=.41)
def slabs():
 def cuts(k,m):
  z=np.flatnonzero(k==3);w=[0,*[int(z[np.abs(z-len(k)*j/m).argmin()]) for j in range(1,m)],len(k)-1];return sorted(set(w))
 P,k=ragged(MAIN['torn'],1);slab('main',[('cast',np.array(MAIN['cast'],float)),('torn',P,k,cuts(k,3))],1)
 a1,ka=ragged(EA,2);b1,kb=ragged(EB,3);c1,kc=ragged(EC,4);x1,k1=ragged([OD,Q1],5,.12,150);x2,k2=ragged([(1480,342),Q2],6,.12,150)
 fan=np.linspace(0,1,len(x1))[:,None] # the first crack starts at nothing in the notch
 l1,l2=shifted(x1,3.*1),shifted(x1,-3.);m1,m2=shifted(x2,3.5),shifted(x2,-3.5)
 l1[0]=l2[0]=x1[0];l1[0]=x1[0]+A(-3,1);l2[0]=x1[0]+A(3,-1);a1[-1]=l1[0];b1[0]=l2[0];b1[-1]=m1[0];c1[0]=m2[0]
 on=lambda p,d:A(*OB)+unit(A(*d)-A(*OB))*((p-A(*OB))@unit(A(*d)-A(*OB)))
 l1[-1]=on(l1[-1],OA);l2[-1]=on(l2[-1],OA);m1[-1]=on(m1[-1],OC);m2[-1]=on(m2[-1],OC)
 slab('left',[('cast',np.array([l1[-1],OA],float)),('torn',a1,ka,cuts(ka,2)),('crack',l1,k1)],2)
 slab('middle',[('torn',b1,kb),('crack',m1,k2),('cast',np.array([m1[-1],OB,l2[-1]],float)),('crack',l2[::-1],k1[::-1])],3)
 slab('right',[('torn',c1,kc),('cast',np.array([OC,m2[-1]],float)),('crack',m2[::-1],k2[::-1])],4)
# --- the bed: turned 7.6 degrees
UX=unit(A(3962,530));UY=A(-UX[1],UX[0]);MID=A(-253,-193.5);HALF=1998.5;WALL=50.
def tr(u,v,z):p=MID+np.asarray(u,float)[...,None]*UX+np.asarray(v,float)[...,None]*UY;return np.concatenate([p,np.broadcast_to(np.asarray(z,float),p.shape[:-1])[...,None]],-1)
GP=np.array([(-2499,1519,-125),(-1690,1628,-125),(-1969,-2437,-125),(-1160,-2329,-125),(1993,-1907,-125),(1617,-982,-45),(18,-1140,-41),(744,-407,11),(-282,-879,-8),(242,-14,7),(-583,-619,-46),(-278,286,-46),(1463,2050,-125),(1197,50,43),(595,570,109),(-6,1091,32)],float)
GF=((0,2,1),(2,3,1),(4,5,3),(5,6,3),(5,7,6),(7,8,6),(7,9,8),(9,10,8),(9,11,10),(11,1,3),(11,3,10),(10,3,8),(3,6,8),(4,12,5),(12,13,5),(12,14,13),(14,9,13),(14,11,9),(9,7,13),(7,5,13),(11,15,1),(15,12,1),(15,14,12),(11,14,15))
def inside(P,x,y):
 c=np.zeros(np.shape(x),bool)
 for p,q in zip(P,list(P[1:])+[P[0]]):
  if p[1]!=q[1]:c^=((p[1]>y)!=(q[1]>y))&(x<p[0]+(q[0]-p[0])*(y-p[1])/(q[1]-p[1]))
 return c
_h={}
def ground(x,y):
 "Height of the gravel: the old model's heap, softened, never lower than 38 below the concrete edge."
 if not _h:
  c=np.arange(-2700,2700,30.);X,Y=np.meshgrid(c,c);Z=np.full(X.shape,-125.)
  for f in GF:
   p,q,r=GP[list(f)];d=(q[0]-p[0])*(r[1]-p[1])-(q[1]-p[1])*(r[0]-p[0])
   if abs(d)<1:continue
   s=((X-p[0])*(r[1]-p[1])-(Y-p[1])*(r[0]-p[0]))/d;t=((q[0]-p[0])*(Y-p[1])-(q[1]-p[1])*(X-p[0]))/d;k=(s>=-1e-6)&(t>=-1e-6)&(s+t<=1+1e-6);Z[k]=np.maximum(Z[k],(p[2]+s*(q[2]-p[2])+t*(r[2]-p[2]))[k])
  w=np.exp(-(np.arange(-7,8)*30/75.)**2/2);w/=w.sum();Z=np.maximum(Z,-88.);Z=np.pad(Z,7,'edge')
  Z=np.apply_along_axis(lambda q:np.convolve(q,w,'valid'),0,Z);Z=np.apply_along_axis(lambda q:np.convolve(q,w,'valid'),1,Z)
  Z=np.maximum(Z,-88+154*np.exp(-((X-1400)**2/230**2+(Y-820)**2/330**2))) # rubble that carries the middle shard
  for n,P in(('main',MAIN['cast']+MAIN['torn'][1:-1]),('left',EA+[Q1]),('middle',EB+[Q2,OB,Q1]),('right',EC+[Q2])):k=inside(P,X,Y);Z[k]=np.minimum(Z[k],(TOPS[n](X,Y)-34)[k])
  _h['z']=Z
 a=(np.asarray(x,float)+2700)/30;b=(np.asarray(y,float)+2700)/30;i=np.clip(np.floor(b).astype(int),0,178);j=np.clip(np.floor(a).astype(int),0,178);s=np.clip(a-j,0,1);t=np.clip(b-i,0,1);Z=_h['z'];return (Z[i,j]*(1-s)+Z[i,j+1]*s)*(1-t)+(Z[i+1,j]*(1-s)+Z[i+1,j+1]*s)*t
E_=HALF-WALL+.6
GU=np.r_[np.linspace(-E_,-650,9),np.linspace(-650,E_,21)[1:]];GV=np.r_[np.linspace(-E_,-250,9),np.linspace(-250,E_,17)[1:]]
def lines():return [(list(range(29)),list(range(25))),(list(range(0,29,2)),list(range(0,25,2))),(list(range(0,29,4)),list(range(0,25,4))),([0,8,16,22,28],[0,8,16,24])][lod]
def mesh():
 u,v=np.meshgrid(GU,GV);g=np.random.default_rng(11);f=np.zeros(u.shape);f[1:-1,1:-1]=1;f[8]=0;f[:,8]=0;p=tr(u+f*g.uniform(-16,16,u.shape),v+f*g.uniform(-16,16,u.shape),0*u);p[...,2]=ground(p[...,0],p[...,1])+g.normal(0,4.5,u.shape)*f;return u,v,p
def bedtop(x,y):
 "Height of this level's own gravel surface."
 p=A(x,y)-MID;u,v=p@UX,p@UY;cu,cv_=lines();G_=mesh()[2][np.ix_(cv_,cu)][...,2];gu,gv=GU[cu],GV[cv_];j=int(np.clip(np.searchsorted(gu,u)-1,0,len(gu)-2));i=int(np.clip(np.searchsorted(gv,v)-1,0,len(gv)-2));s=(u-gu[j])/(gu[j+1]-gu[j]);t=(v-gv[i])/(gv[i+1]-gv[i]);return float((G_[i,j]*(1-s)+G_[i,j+1]*s)*(1-t)+(G_[i+1,j]*(1-s)+G_[i+1,j+1]*s)*t)
def bed():
 u,v,p=mesh();cu,cv_=lines()
 with part('gravel',orient=False,face=W.z):
  for n,(r0,r1) in enumerate(((0,8),(8,24))):
   for m,(c0,c1) in enumerate(((0,8),(8,28))):
    f=np.s_[r0:r1+1,c0:c1+1];sheet(f'g{n}{m}','gravel',p[f],flat=np.stack([p[f][...,:2]@UX,p[f][...,:2]@UY],-1),rows=[r-r0 for r in cv_ if r0<=r<=r1],cols=[c-c0 for c in cu if c0<=c<=c1],dens=1. if n*m else .6,mat='Bed')
 h=HALF;pr=[(0,-125),(0,-55),(5,-50),(WALL-5,-50),(WALL,-55),(WALL,-112)] if lod<2 else [(0,-125),(0,-50),(0,-50),(WALL,-50),(WALL,-50),(WALL,-112)]
 q=[(-1,-1),(1,-1),(1,1),(-1,1)];d=[0,70,77,117,124,181]
 with part('edge'):
  for k in range(4):
   s0,s1=q[k],q[(k+1)%4];P=np.array([[tr(np.array(s[0]*(h-i)),np.array(s[1]*(h-i)),z) for s in(s0,s1)] for i,z in pr]);F_=np.zeros((6,2,2))
   F_[...,1]=np.array(d)[:,None];F_[:,0,0]=[i for i,z in pr];F_[:,1,0]=[2*h-i for i,z in pr];sheet(f'w{k}','cast',P,rows=list(range(6)) if lod<2 else [0,2,3,5],cols=[0,1],flat=F_,dens=.9)
  c=np.array([(s[0]*h,s[1]*h) for s in q]);poly('sole','under',tr(c[:,0],c[:,1],-125.),c,dens=.2);c=c*(h-WALL)/h;poly('floor','under',tr(c[:,0],c[:,1],-112.),c,dens=.15)
def rock(name,c,h,turn_,seed,m,kind,mat):
 "Broken stone: a block cut by m flat planes, box c plus and minus h, turned."
 g=np.random.default_rng(seed);k=np.arange(m)+.5;t=np.arccos(1-2*k/m);a_=k*2.39996+g.uniform(-.35,.35,m);N=np.stack([np.sin(t)*np.cos(a_),np.sin(t)*np.sin(a_),np.cos(t)],1);d=g.uniform(.72,1.,m);F_=[]
 for i in range(m):
  u=unit(np.cross(N[i],A(.31,.52,.79)));v=np.cross(N[i],u);p=[N[i]*d[i]+4*(x*u+y*v) for x,y in((-1,-1),(1,-1),(1,1),(-1,1))]
  for j in range(m):
   if j==i:continue
   q=[];e=[N[j]@z-d[j] for z in p]
   for n in range(len(p)):
    b=(n+1)%len(p)
    if e[n]<=0:q.append(p[n])
    if e[n]*e[b]<0:q.append(p[n]+(p[b]-p[n])*e[n]/(e[n]-e[b]))
   p=q
   if len(p)<3:break
  if len(p)>2:F_.append(np.array(p))
 R=np.concatenate(F_);lo,hi=R.min(0),R.max(0);co,si=cos(turn_),sin(turn_)
 for i,p in enumerate(F_):
  q=((p-(lo+hi)/2)/((hi-lo)/2))*A(*h);P=A(*c)+np.stack([q[:,0]*co-q[:,1]*si,q[:,0]*si+q[:,1]*co,q[:,2]],1);n=unit(np.cross(P[1]-P[0],P[2]-P[0]));u=unit(P[1]-P[0]);v=np.cross(n,u);poly(f'{name}{i}',kind,P,np.stack([(P-P[0])@u,(P-P[0])@v],1),dens=1.1,mat=mat)
def free(x,y,r):
 "Open gravel, r away from every slab and the edge."
 p=A(x,y)-MID
 if max(abs(p@UX),abs(p@UY))>HALF-WALL-r:return False
 for P in(MAIN['cast']+MAIN['torn'][1:-1],EA+EB[1:]+EC[1:]+[OB]):
  if inside(P,np.array(x),np.array(y)):return False
  for a_,b in zip(P,P[1:]+P[:1]):
   a_,b=A(*a_),A(*b);t=np.clip(((A(x,y)-a_)@(b-a_))/((b-a_)@(b-a_)),0,1)
   if np.linalg.norm(A(x,y)-a_-t*(b-a_))<r+16:return False
 return True
_p=[]
def places_():
 "One fixed list for all levels, biggest first."
 if _p:return _p
 g=np.random.default_rng(21);o=[];n=0
 for i in range(6000):
  big=len(o)<14;r=g.uniform(48,72) if big else g.uniform(16,34) if len(o)>30 else g.uniform(30,46);x,y=g.uniform(-700,1950),g.uniform(-250,1700)
  if len(o)>78:x,y=g.uniform(-2500,2000),g.uniform(-2450,1600)
  if len(o)>=100:break
  if free(x,y,r) and all(np.hypot(x-q[0],y-q[1])>r+q[2]+12 for q in o):o.append((x,y,r,g.uniform(0,6.28),g.uniform(.62,.9),g.uniform(.42,.7)))
 _p.extend(o);return _p
def stones():
 L=places_();conc=[i for i in range(len(L)) if i in(1,3,4,7,9,12) or 14<=i<30 and i%2];st=[i for i in range(len(L)) if i not in conc]
 for name,I,kind,mat,n in(('stones',st,'stone','Bed',(200,30,9)),('crumbs',conc,'crumb','Slab',(200,12,6))):
  with part(name,2):
   for i in I[:n[min(lod,2)]]:x,y,r,t,b,h=L[i];rock(f's{i}_',(x,y,bedtop(x,y)+r*h*(.35 if lod<2 else .15)),(r,r*b,r*h),t,400+i,8 if r>30 else 7,kind,mat)
def wires():
 "Mesh wires, 5 thick, sticking out of the breaks and bent."
 g=np.random.default_rng(31);J=[('main',MAIN['torn'],0,k) for k in(-838,-534,-78,74,226,530,682,1138,1442)]+[('main',MAIN['torn'],1,k) for k in(-616,-160,144,1056)]+[('left',EA,0,k) for k in(-230,378,682,986)]+[('middle',EB,1,k) for k in(704,1160)]+[('right',EC,0,k) for k in(1746,2050)]
 J=[J[i] for i in range(len(J)) if lod<1 or i%2==0]
 with part('wires',2):
  for n,(s,L,ax,k) in enumerate(J):
   g=np.random.default_rng(4000+int(k)+3000*ax+len(L)*7);hit=[]
   for p,q in zip(L,L[1:]):
    if (p[ax]-k)*(q[ax]-k)<0:t=(k-p[ax])/(q[ax]-p[ax]);hit.append(A(*p)+t*(A(*q)-A(*p)))
   if not hit:continue
   p=hit[0];d=A(1.,0) if ax else A(0,1.);poly_=MAIN['cast']+MAIN['torn'][1:-1] if s=='main' else EA+EB[1:]+EC[1:]+[OB]
   if inside(poly_,*(np.array(v) for v in p+d*30)):d=-d
   l=g.uniform(70,230) if s=='main' else g.uniform(60,150);z=float(TOPS[s](*p))-(24 if s=='main' else 34);w=A(-d[1],d[0]);b1,b2=g.uniform(-.5,.5),g.uniform(-.25,.45);R_=[]
   for t in((-.0,0.,.35,.7,1.) if lod<1 else (0,.0,1.)):
    R_.append([*(p+d*l*t+w*l*b1*t*t),z+l*b2*t*t])
   R_=np.array(R_);R_[0]=[*(p-d*45),z];R_[0,2]=float(TOPS[s](*(p-d*45)))-(24 if s=='main' else 34)
   for q in R_[2:]:q[2]=max(q[2],float(ground(q[0],q[1]))+7)
   along(f'w_{s}{ax}{k}','iron',circle(2.6,n=(5,3,3,3)[lod]),R_,(0,0,1),caps=True,tol=.001,least=(len(R_),(6,4,4,4)[lod]),dens=1.1)
def model():
 slabs();bed();stones();wires()
