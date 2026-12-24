"""Moulded olive transport case for weapons, evidence room of the prison. Millimetres, long side along x, floor at z 0; its lettering reads from the rear (+y).
Outline, ribs, grooves, flutes, end panels and the cuts in the lid sit where the old model has them. Latches and handles follow photos of roto-moulded transit cases with a lift-off lid."""
PIECE=2600
HX,HY,RC,BV=601.,403.,110.,17. # wall of the case, corner radius, depth of grooves = lower bevel
GX=((-402.,-309.),(309.,402.));GY=((-42.,37.),) # grooves: long sides, ends
GT=337. # top of the grooves
FL=[(-140.,56.),(-46.5,56.),(46.5,56.),(140.,56.)];FZ=(30.,335.);PL=[(-195.,122.),(195.,122.)];PZ=(60.,306.) # flutes and end panels
SIDES=dict(f=((0,-1),HY,(1,0),491.,GX,FL,FZ,14.),r=((1,0),HX,(0,1),293.,GY,PL,PZ,16.),b=((0,1),HY,(-1,0),491.,GX,FL,FZ,14.),l=((-1,0),HX,(0,-1),293.,GY,PL,PZ,16.))
def O(d,z):q=ring(2*(HX+d),2*(HY+d),RC+d,NA);return np.column_stack([q,0*q[:,0]+z])
def body():
 with part('shell'):shell()
def shell():
 R=[(0.,452.),(5.,456.),(5.,466.),(-5.,468.),(-5.,472.),(5.,474.),(5.,485.),(0.,489.),(0.,562.),(-6.,571.),(-14.,576.)]
 P=np.array([O(d,z) for d,z in R]);v=np.concatenate([[0],np.hypot(*np.diff(np.array(R),axis=0).T).cumsum()]);m=NA+1
 for q in range(4): # joint and lid wall: a corner and the wall after it, laid out by true length at every level
  c=[(q*m+e)%(4*m) for e in range(m+1)];H=P[:,c];u=np.append(np.linspace(0,1,m)*RC*pi/2,RC*pi/2+(982. if q%2==1 else 586.));sheet(f'joint{q}','case',H,tol=.001,rows=(range(11),(0,1,6,7,8,10),(0,8,10),(0,8,10))[lod],cols=range(m+1),flat=np.stack(np.meshgrid(u,v),-1),grain='u')
 for k,(n_,D,t_,W_,G_,H_,Z_,dp) in SIDES.items():
  nn,tt=np.array([*n_,0.]),np.array([*t_,0.]);sg=t_[0]+t_[1];f=lambda u,z,d=0.:np.asarray(u,float)[...,None]*tt*1.+(D-np.asarray(d,float))[...,None]*nn+np.asarray(z,float)[...,None]*np.array([0,0,1.])
  gr=sorted([tuple(sorted((a*sg,b*sg))) for a,b in G_])
  if 1:
   L=[(-W_,BV)]
   for a,b in gr:L+=[(a,BV),(a,GT),(b,GT),(b,BV)]
   L=np.array(L+[(W_,BV),(W_,452.),(-W_,452.)]);holes=[]
   if lod<2:
    for x,w in H_:q=ring(w,Z_[1]-Z_[0],min(20.,w*.36),3)+np.array([x*sg,(Z_[0]+Z_[1])/2]);holes.append(q)
   J=range(18) if lod<1 else (0,3,4,7,8,11,12,15,17);poly(k+'w','case',f(L[:,0],L[:,1]),L,[(f(q[J[:-1],0],q[J[:-1],1]),q[J[:-1],:]) for q in holes]);isl.get(f'shell/{k}w',{}).pop('holes',None) # the paint shades the closed recesses itself
   for i,q in enumerate(holes):
    c=q[:-1].mean(0);IN=[(0.,0.),(3.5,dp*.62),(9.,dp)] if lod<1 else [(0.,0.),(9.,dp)];P=np.array([f(v[:,0],v[:,1],0*v[:,0]+d) for e,d in IN for v in[inset(q,e) if e else q]])
    sheet(f'{k}t{i}','case',P,tol=.001,rows=range(len(IN)),cols=J,even=True,grain='u',dens=.8);v=inset(q,9.);poly(f'{k}u{i}','case',P[-1][J[:-1],:],v[J[:-1],:])
   for i,(a,b) in enumerate(gr): # groove down to the floor
    q=np.array([(a,0.),(b,0.),(b,GT-12),(a,GT-12)]);poly(f'{k}g{i}','case',f(q[:,0],q[:,1],0*q[:,0]+BV),q)
    poly(f'{k}h{i}','case',f([a,b,b,a],[GT-12,GT-12,GT,GT],[BV,BV,0.,0.]),np.array([(a,0),(b,0),(b,20.),(a,20.)]),dens=.8)
    for j,x in enumerate((a,b)):e=np.array([(BV,0.),(BV,GT-12),(0.,GT),(0.,BV)]+([(5.,5.)] if lod<1 else []))[::1 if j else -1];poly(f'{k}i{i}{j}','case',f(0*e[:,0]+x,e[:,1],e[:,0]),e*A(-1 if j else 1,1),dens=.8)
   # lower bevel between the grooves
   E=[-W_]+[v for g in gr for v in g]+[W_]
   for i in range(0,len(E),2):a,b=E[i],E[i+1];sheet(f'{k}v{i//2}','case',np.array([f([a,b],[z,z],[d,d]) for d,z in((BV,0.),(5.,5.),(0.,BV))]),tol=.001,rows=(0,1,2) if lod<1 else (0,2),cols=(0,1),grain='u',even=True,dens=.8)
 if 1:
  for i,(sx,sy) in enumerate(((1,-1),(1,1),(-1,1),(-1,-1))):
   a=np.linspace(0,pi/2,NA+1)+(i-1)*pi/2;C=lambda d,z:np.column_stack([sx*(HX-RC)+(RC-d)*np.cos(a),sy*(HY-RC)+(RC-d)*np.sin(a),0*a+z]);R=[(BV,0.),(5.,5.),(0.,BV),(0.,452.)]
   sheet(f'c{i}','case',np.array([C(d,z) for d,z in R]),tol=.001,rows=(0,1,2,3) if lod<1 else (0,2,3),cols=range(NA+1),grain='u',flat=np.stack(np.meshgrid((np.linspace(0,1,NA+1) if sx*sy<0 or 1 else 0)*RC*pi/2,(0.,13.,26.,461.)),-1))
 q=O(-BV,0.)[:4*(NA+1)];poly('b','case',q[::-1],q[::-1][:,:2]*A(-1,1),dens=.5)
def lid():
 for s,k in((-1,'f'),(1,'b')):
  yi=105. if s<0 else 100.;d=3.;X=HX-d;Y=HY-d;r=RC-d;a=np.linspace(0,pi/2,NA+1)
  L=[(-X,-yi)]+[(-(X-r)-r*cos(t),-(Y-r)-r*sin(t)) for t in a]
  for x0,x1 in((-402,-309),(-242,242),(309,402)):L+=[(x0,-Y),(x0,-250.),(x1,-250.),(x1,-Y)]
  L+=[((X-r)+r*sin(t),-(Y-r)-r*cos(t)) for t in a]+[(X,-yi)];L=np.array(L+[L[0]],float)
  if s>0:L=(L*A(1,-1))[::-1]
  R=[(0.,560.),(0.,589.),(2.,595.5),(7.,600.)];P=np.array([np.column_stack([v,0*v[:,0]+z]) for i,z in R for v in[inset(L,i) if i else L]])
  with part('pad'+k):sheet('s','case',P,tol=.001,rows=(range(4),(0,1,3),(0,1,3),(0,3))[lod],cols=range(len(L)),even=True,grain='u',dens=.9);q=P[-1][:-1];poly('t','case',q,q[:,:2],dens=1.35)
  with part('cut'+k):
   for i,(x0,x1) in enumerate(((-404,-307),(-244,244),(307,404))):q=np.array([(x0,-389.),(x1,-389.),(x1,-246.),(x0,-246.)])*A(1,-s);q=q[::-s];poly(f'c{i}','case',np.column_stack([q,0*q[:,0]+576.]),q)
 with part('channel'):q=np.array([(-587,-109),(587,-109),(587,104),(-587,104)],float);poly('c','case',np.column_stack([q,0*q[:,0]+576.]),q,dens=1.1)
def ribs():
 for k,(n_,D,t_,W_,G_,H_,Z_,dp) in SIDES.items():
  sg=t_[0]+t_[1]
  for i,u in enumerate((-435.,-275.5,275.5,435.) if k in'fb' else (-73.5,68.5)):
   w=66. if k in'fb' else 63.;f=Fr((*(np.array(t_)*u*sg+np.array(n_)*D),440.),(*t_,0),(0,0,1));o=lambda e:ring(w-2*e,206.-2*e,16.-e,2) if lod<1 else square([(e-w/2,e-103),(w/2-e,e-103),(w/2-e,103-e),(e-w/2,103-e)])
   R=[(0.,-2.),(8.,15.),(13.,19.)]
   with part(f'rib{k}{i}'):P=np.array([f(q[:,0],q[:,1],h) for e,h in R for q in[o(e)]]);sheet('s','case',P,tol=.001,rows=(0,1,2) if lod<1 else (0,2),cols=range(P.shape[1]),even=True,grain='u',dens=.9);q=o(13.)[:-1];q=q if lod<1 else np.array([v for j,v in enumerate(q) if np.linalg.norm(v-q[j-1])>.1]);poly('t','case',f(q[:,0],q[:,1],19.),q)
def latch(i,f):
 "Twist latch across the joint: riveted base with the cam, link, strike on the lid."
 pl=lambda nm,w,h,t,z,d,r=4.:plate(nm,'zinc',ring(w,h,r,2) if lod<1 else square([(-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)]),t,f.at(0,z,d),.7,tol=.6,dens=1.5)
 with part(f'latch{i}',3,share='latch'):
  if lod>2:pl('f',44.,118.,8.4,-8.,-.5);return # one plate stands for the three
  if 1:
   pl('b',52.,56.,3.5,-39.,-.5);pl('s',46.,36.,3.5,37.,-.5)
  pl('l',34.,84.,5.2,0.,2.6,6.)
  if lod<2:turn('c','zinc',[(13.,7.),(13.,10.6),(11.6,12.),(0,12.)] if lod<1 else [(13.,7.),(13.,12.),(0,12.)],f.at(0,-26.,0),20,tol=.7,dens=1.6);plate('w','zinc',ring(9.,34.,3.,2) if lod<1 else square([(-4.5,-17),(4.5,-17),(4.5,17),(-4.5,17)]),4.,f.at(0,-26.,11.6),.7,dens=1.6)
def handle(i,f):
 "Black sprung handle in the end panel."
 with part(f'handle{i}',2,share='handle'):
  if lod<2:plate('p','black',ring(100.,34.,6.,2) if lod<1 else square([(-50,-17),(50,-17),(50,17),(-50,17)]),6.,f.at(0,78.,-.5),1.,tol=.6,dens=1.3)
  C=lambda s:[(s*(24+14*(cos(t) if s<0 else sin(t))),-20-14*(sin(t) if s<0 else cos(t)),11.) for t in np.linspace(0,pi/2,4)]
  w=[f(a,b,h) for a,b,h in((-38,74,3.),(-38,60,11.),*C(-1),*C(1),(38,60,11.),(38,74,3.))];w=[w[k] for k in(range(12),(0,1,2,5,6,9,10,11),(1,2,5,6,9,10),(1,2,5,6,9,10))[lod]]
  s=ring(17.,13.,5.,2) if lod<1 else ring(17.,13.,.001,1);along('g','black',s,[tuple(q) for q in w],unit(f(0,0,1)-f(0,0,0)),tol=.3,caps=False,dens=1.2)
def model():
 global NA
 NA=(9,3,3,1)[lod];body();lid();ribs();j=0
 for k,(n_,D,t_,W_,G_,H_,Z_,dp) in SIDES.items():
  sg=t_[0]+t_[1]
  for u in((-355.5,355.5) if k in'fb' else (-2.5,)):latch(j,Fr((*(np.array(t_)*u*sg+np.array(n_)*D),470.),(*t_,0),(0,0,1)));j+=1
  if k in'rl':
   for u in(-195.,195.):handle(f'{k}{int(u>0)}',Fr((*(np.array(t_)*u+np.array(n_)*(D-dp)),190.),(*t_,0),(0,0,1)))
