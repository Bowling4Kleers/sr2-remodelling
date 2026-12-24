"""Short steel shipping container with double doors at both ends. Millimetres, doors to -y and +y, floor at z 0.
Box, sloped roof edge, sunk side fields, middle rail, two lower strips, fork channels, lock rods, handles, hasps, clips and brackets have the old model's places and sizes. Its painted doors, hinges, seams and rivets are real here; corner castings after photos of containers."""
PIECE=5200
HX,HY,ZT=1538.5,2509.,2815.
FORK=[(-1326.,0.),(-1240.,93.),(-907.,93.),(-766.,0.),(766.,0.),(907.,93.),(1240.,93.),(1326.,0.)]
SEAM=(-1575.,-525.,525.,1575.);RODS=(-241.5,204.5)
box4=lambda x0,x1,z0,z1:np.array([(x0,z0),(x1,z0),(x1,z1),(x0,z1)],float)
cl=lambda q:np.vstack([q,q[:1]])
def E_(s):return lambda q,d:np.stack(np.broadcast_arrays(s*np.asarray(q,float)[...,0],-s*(HY+np.asarray(d,float)),np.asarray(q,float)[...,1]),-1)
def S_(m):return lambda q,d:np.stack(np.broadcast_arrays(m*(HX+np.asarray(d,float)),m*np.asarray(q,float)[...,0],np.asarray(q,float)[...,1]),-1)
def flat_(n,k,F,q,d,holes=(),dens=1.):poly(n,k,F(q,d),q,[(F(h,d),h) for h in holes],dens=dens)
def steps(n,k,F,R,dens=1.):
 "Loops (corners, depth) joined by walls; rows run from the outer loop inward, or up a raised edge."
 sheet(n,k,np.array([F(cl(q),d) for q,d in R]),tol=.001,rows=range(len(R)),cols=range(len(R[0][0])+1),even=True,dens=dens)
def grow(q,d):return inset(cl(q),-d)[:-1]
def ladder(n,k,F,L_,R_,B_,T_,hs,d):
 """Frame round a stack of fields, in mitred strips so its texture leaves no holes. L_ and R_: outer corners of the two posts, bottom first; B_ and T_: points between the posts, left to right. The posts' first and last corner are where the bars begin."""
 a=[(h[0],h[3]) for h in hs];b=[(h[1],h[2]) for h in hs];f=lambda m,q:flat_(n+m,k,F,np.array(q,float),d)
 f('L',[L_[0]]+[p for h in a for p in h]+L_[1:]);f('R',[R_[0]]+R_[1:]+[p for h in b[::-1] for p in h[::-1]])
 f('B',[L_[0]]+B_+[R_[0],b[0][0],a[0][0]]);f('T',[a[-1][1],b[-1][1]]+[R_[-1]]+T_[::-1]+[L_[1]])
 for i in range(len(hs)-1):f(f'M{i}',[a[i][1],b[i][1],b[i+1][0],a[i+1][0]])
def end(s):
 F=E_(s);e=8. if lod<1 else 0.;X=HX-e;c=HX-190.;nz=128.;b=5. if lod<1 else 0.
 op=box4(-1440,1440,215,2660)
 with part(f'end{s}',3,orient=False,share='end'):
  ladder('fr','box',F,[(-c,nz),(-c,ZT-nz),(-X,ZT-nz),(-X,nz)],[(c,nz),(X,nz),(X,ZT-nz),(c,ZT-nz)],[(-c,0)]+FORK+[(c,0)],[(-c,ZT),(c,ZT)],[grow(op,b)],0);steps('op','box',F,([(grow(op,b),0),(op,-b)] if b else [(op,0)])+[(op,-40.)]);flat_('seal','seal',F,op,-40.,dens=.5)
  for i,(x0,x1) in enumerate(((-1428.,-26.),(-10.,1428.))):
   L=box4(x0,x1,226,2649);f0,f1=(x0+104,x1-92) if i<1 else (x0+92,x1-104);H=[box4(f0,f1,z,z+486) for z in(330.,906.,1482.,2058.)]
   steps(f'l{i}e','door',F,[(L,-40.),(grow(L,-4.) if lod<1 else L,-3.)] if lod else [(L,-40.),(L,-8.),(grow(L,-5.),-3.)]);Q=[tuple(p) for p in (grow(L,-5.) if lod<1 else L)];ladder(f'l{i}','door',F,[Q[0],Q[3]],[Q[1],Q[2]],[],[],H,-3.)
   for j,h in enumerate(H):
    g=grow(h,-26.);steps(f'l{i}s{j}','door',F,[(h,-3.),(g,-30.)]);flat_(f'l{i}f{j}','door',F,g,-30.)
def hexa(w,h,t):return np.array([(-w/2,-h/2+t),(-w/2+t,-h/2),(w/2-t,-h/2),(w/2,-h/2+t),(w/2,h/2-t),(w/2-t,h/2),(-w/2+t,h/2),(-w/2,h/2-t)])
def block(n,k,F,q,d0,d1,b,dens=1.):
 "A solid piece on a wall: raised outline with a softened front edge. The back is inside the wall."
 b=b if lod<1 else 0.;t=grow(q,-b) if b else q;steps(n+'e',k,F,[(q,d0)]+([(q,d1-b)] if b else [])+[(t,d1)],dens=dens);flat_(n,k,F,t,d1,dens=dens)
def gear(s):
 F=E_(s)
 for i,x in enumerate(RODS):
  P=lambda a,d,z:(s*(x+a),-s*(HY+d),z)
  with part(f'rod{s}{i}',3,share='rod'):turn('r','gear',[(0,-1345),(23,-1345),(23,1345),(0,1345)],Fr(P(0,28,1481.5),(s,0,0),(0,-s,0)),12)
  for j,z in enumerate((91.,2808.)):
   with part(f'keep{s}{i}{j}',2,share='keep'):
    q=[(-72,0),(56,0),(68,12),(68,70),(54,84),(-72,84)] if lod<2 else [(-72,0),(68,0),(68,84),(-72,84)];along('k','gear',np.array(q+q[:1],float),np.array([P(47.5,0,z),P(-47.5,0,z)]),(0,-s,0),tol=.001,least=(2,len(q)+1))
  with part(f'guide{s}{i}',2,share='guide'):block('g','gear',lambda q,d:F(np.asarray(q)+A(x,1437.),d),hexa(92,56,9) if lod<2 else box4(-46,46,-28,28),-6.,56.,5.)
  with part(f'hasp{s}{i}',2,share='hasp'):
   q=np.array([(-26,-86),(26,-86),(38,-64),(31,36),(18,86),(-18,86),(-31,36),(-38,-64)]) if lod<2 else box4(-32,32,-86,86);G=lambda q,d:F(np.asarray(q)+A(x+122.5,934.),d);block('h','gear',G,q.astype(float),-34.,12.,4.)
   block('c','gear',G,box4(-22,22,-50,14),10.,44.,4.)
  with part(f'handle{s}{i}',2,share='handle'):
   w,t=17.,6.;sec=np.array([(-t,-w),(t,-w),(t,w),(-t,w),(-t,-w)]);pts=[(4,56),(36,56),(62,33),(180,33),(226,52),(271,56)] if lod<1 else [(4,56),(36,56),(62,33),(180,33),(271,56)] if lod<2 else [(4,56),(62,33),(180,33),(271,56)];along('h','gear',sec,np.array([P(a,d,915.5) for a,d in pts]),(0,-s,0),tol=.001,least=(len(pts),5))
 for i,x in enumerate((-1,1)):
  for j,z in enumerate((330.,1000.,1880.,2545.)):
   with part(f'hinge{s}{i}{j}',2,share='hinge'):
    q=np.array([(-92,-27),(20,-44),(72,-44),(72,44),(20,44),(-92,27)],float) if lod<2 else box4(-92,72,-38,38);R=lambda q,d:F(np.asarray(q)*x+A(x*1430.,z),d);block('b','box',R,q,-12.,15.,4.)
    if lod<1:turn('p','box',[(13,-52),(13,52),(0,52)],Fr((s*x*1452.,-s*(HY+13),z),(s,0,0),(0,-s,0)),8)
 with part(f'plate{s}',2,share='plate'):block('c','box',lambda q,d:F(np.asarray(q)+A(-18,1150.),d),box4(-90,90,-115,115),-8.,8.,3.)
def walls(m):
 F=S_(m);e=8. if lod<1 else 0.;Y=HY-e;c=HY-190.;nz=128.;b=5. if lod<1 else 0.;D=-38.
 H=[box4(-2230,2230,182,1358),box4(-2230,2230,1498,2674)];ladder(f'w','box',F,[(-c,nz),(-c,ZT-nz),(-Y,ZT-nz),(-Y,nz)],[(c,nz),(Y,nz),(Y,ZT-nz),(c,ZT-nz)],[(-c,0),(c,0)],[(-c,ZT),(c,ZT)],[grow(h,b) for h in H],0)
 for i,h in enumerate(H):steps(f'ww{i}','box',F,([(grow(h,b),0),(h,-b)] if b else [(h,0)])+[(h,D)]);flat_(f'wp{i}','panel',F,h,D)
 if lod<3:
  for i,u in enumerate(SEAM):
   for j,(z0,z1) in enumerate(((182,1358),(1498,2674))):
    pr=[(-38,0),(-26,10),(26,10),(38,0)] if lod<2 else [(-34,0),(0,10),(34,0)];sheet(f'wh{i}{j}','panel',np.array([[F(A(u+a,z),D+d) for a,d in pr] for z in(z0,z1)]),tol=.001,rows=(0,1),cols=range(len(pr)))
def side(m):
 F=S_(m);D=-38.
 for i,y in enumerate((-813.,1090.)):
  with part(f'strip{m}{i}',3,orient=False):
   u=m*y;pr=[(-34,D),(-34,-17),(-30,-13),(30,-13),(34,-17),(34,D)] if lod<1 else [(-34,D),(-34,-13),(34,-13),(34,D)];sheet('s','box',np.array([[F(A(u+a,z),d) for a,d in pr] for z in(182,1358)]),tol=.001,rows=(0,1),cols=range(len(pr)))
 for i,y in enumerate((-2062.5,-1556.5,1.5,1518.5,2015.5)):
  for j,z in enumerate((58.,2743.)):
   with part(f'clip{m}{i}{j}',2,share='clip'):
    q=[(-8,0),(33,0),(40.5,8),(40.5,72),(30,84),(-8,84)] if lod<2 else [(-8,0),(40.5,0),(40.5,84),(-8,84)];u=m*y;along('k','gear',np.array(q+q[:1],float),np.array([F(A(u+47.5,z),0),F(A(u-47.5,z),0)]),(m,0,0),tol=.001,least=(2,len(q)+1))
    if lod<1:turn('b','gear',[(13,-2),(13,7),(0,9)],Fr(F(A(u,z+40),40.5),(0,m,0),(0,0,1)),6)
def shell():
 e=8.
 if lod<1:
  for i,(x,y) in enumerate(((-1,-1),(1,-1),(1,1),(-1,1))):
   p=[(x*HX,y*(HY-e)),(x*(HX-e),y*HY)];p=p if x*y>0 else p[::-1];sheet(f'v{i}','box',np.array([[(*q,z) for q in p] for z in(128.,ZT-128)]),tol=.001,rows=(0,1),cols=(0,1))
 L=lambda x,y:np.array([(-x,-y),(x,-y),(x,y),(-x,y)],float);U=lambda q,z:np.column_stack([q,0*q[:,0]+z]);b=5. if lod<1 else 0.
 a,t,r=L(HX,HY),L(1448,2401),L(1308.5,2230)
 for i in range(4):
  o=[i,(i+1)%4];P=np.array([U(a[o],ZT),U(t[o],2915.)]);sheet(f'slope{i}','box',P,tol=.001,rows=(0,1),cols=(0,1))
 g_=grow(r,b);[poly(f'rf{i}','box',U(np.array([t[i],t[(i+1)%4],g_[(i+1)%4],g_[i]]),2915.),np.array([t[i],t[(i+1)%4],g_[(i+1)%4],g_[i]])) for i in range(4)];R=([(grow(r,b),2915.),(r,2915.-b)] if b else [(r,2915.)])+[(r,2891.)];sheet('rw','box',np.array([U(cl(q),z) for q,z in R]),tol=.001,rows=range(len(R)),cols=range(5),even=True);poly('roof','roof',U(r,2891.),r)
 if lod<3:
  for i,y in enumerate(SEAM):
   pr=[(-38,0),(-26,10),(26,10),(38,0)] if lod<2 else [(-34,0),(0,10),(34,0)];sheet(f'rh{i}','roof',np.array([[(x,y+a,2891+d) for x in(-1308.5,1308.5)] for a,d in pr]),tol=.001,rows=range(len(pr)),cols=(0,1),grain='u')
 K=[(-HX,0.)]+FORK+[(HX,0.)];q=np.array(K)[::-1];sheet('under','under',np.array([[(x,y,z) for x,z in q] for y in(-HY,HY)]),tol=.001,rows=(0,1),cols=range(len(q)),dens=.6)
def casts():
 for i,(x,y) in enumerate(((-1,-1),(1,-1),(1,1),(-1,1))):
  for j in(0,1):
   a,b=(A(-x,0,0),A(0,-y,0));w=A(0,0,1 if j<1 else -1);u,v=(a,b) if np.cross(a,b)@w>0 else (b,a);O_=A(x*(HX+3),y*(HY+3),2. if j<1 else ZT-1)
   with part(f'cast{i}{j}',3,share='cast'):
    p=lambda q,d:O_+np.asarray(q)[...,:1]*u+np.asarray(d,float).reshape(-1,1)*v+np.asarray(q)[...,1:]*w;p2=lambda q,d:O_+np.asarray(q)[...,:1]*v+np.asarray(d,float).reshape(-1,1)*u+np.asarray(q)[...,1:]*w
    r=14. if lod<1 else 8. if lod<2 else 0.
    for k,g in enumerate((p,p2)):
     Q=box4(r,205,0,141);h=ring(74,96,36.9,(5,2,1,1)[lod])[:-1]*A(1,1)+A(102,70.5);sg=1 if k<1 else -1;T=lambda q:np.asarray(q)*A(sg,1)
     poly(f'f{k}','box',g(Q,0),T(Q),[(g(h,0),T(h))] if lod<2 else []);
     if lod<2:sheet(f'h{k}','dark',np.array([g(cl(h),0),g(cl(h),45.)]),tol=.001,rows=(0,1),cols=range(len(h)+1),even=True,dens=.6);poly(f'b{k}','dark',g(h,45.),T(h),dens=.6)
     sd=np.array([(0,0),(12,0),(12,141),(0,141)],float);poly(f's{k}','box',np.array([g(A(205,z),d)[0] if g(A(205,z),d).ndim>1 else g(A(205,z),d) for d,z in sd]),sd,dens=.7)
     if lod<3:
      for zz,n_ in((0,'t'),(141,'m')):pq=np.array([(0,0),(205,0),(205,12),(0,12)],float);poly(f'{n_}{k}','box',np.array([np.ravel(g(A(a_,zz),d_)) for a_,d_ in pq]),pq,dens=.7)
    if r:
     t=np.linspace(0,pi/2,4 if lod<1 else 2);C=np.column_stack([r-r*np.sin(t),r-r*np.cos(t)]);sheet('c','box',np.array([[O_+a_*u+b_*v+z*w for a_,b_ in C] for z in(0,141)]),tol=.001,rows=(0,1),cols=range(len(C)))
def model():
 with part('box',3,orient=False):shell()
 for m in(1,-1):
  with part(f'wall{m}',3,orient=False,share='wall'):walls(m)
 for m in(1,-1):side(m)
 for s in(1,-1):end(s);gear(s)
 casts()
