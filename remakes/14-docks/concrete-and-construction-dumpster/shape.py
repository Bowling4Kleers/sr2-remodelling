"""Large open steel box for building waste. Millimetres, patched end to -y, pocket end to +y, floor at z 0.
Outline, lip, sunk fields, flat bars, patch plate, pocket with its slanted roof and the fork channels are the old model's. The upright ribs were only painted there; new are they as pressed steel, the soft edges and the crust of dried cement on the floor."""
PIECE=5200
HX,HY,ZT=1539.,2513.,1626.
FORK=[(-1326.,0.),(-1240.,93.),(-907.,93.),(-762.,0.),(762.,0.),(907.,93.),(1240.,93.),(1326.,0.)]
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
def ribs(n,F,x0,x1,z0,z1,pitch,D=-38.):
 "Field of sheet steel with pressed upright ribs on a fixed pitch."
 X=[(x0,D),(x1,D)]
 if lod<2:
  for k in range(-40,41):
   c=k*pitch;pr=[(-44,D),(-30,D+23),(30,D+23),(44,D)] if lod<1 else [(-46,D),(0,D+25),(46,D)]
   if x0<c-46 and c+46<x1:X+=[(c+a,d) for a,d in pr]
 X=sorted(X);sheet(n,'panel',np.array([[F(A(x,z),d) for x,d in X] for z in(z0,z1)]),tol=.001,rows=(0,1),cols=range(len(X)),flat=np.array([[(x,z) for x,_ in X] for z in(z0,z1)]))
def bar(n,F,x0,x1,z,D=-38.):
 pr=[(0,D),(2,-6.),(6,-2.),(39,-2.),(43,-6.),(45,D)] if lod<1 else [(0,D),(3,-2.),(42,-2.),(45,D)] if lod<2 else [(0,D),(22,0.),(45,D)]
 sheet(n,'bar',np.array([[F(A(x,z+a),d) for x in(x0,x1)] for a,d in pr]),tol=.001,rows=range(len(pr)),cols=(0,1),grain='u')
def edge(n,F,h,b):steps(n,'box',F,([(grow(h,b),0),(h,-b)] if b else [(h,0)])+[(h,-38.)])
def side(m):
 F=S_(m);Y=HY-(8. if lod<1 else 0.);b=5. if lod<1 else 0.;h=box4(-2331,2331,182,1487)
 ladder('fr','box',F,[(-Y,0),(-Y,ZT)],[(Y,0),(Y,ZT)],[],[],[grow(h,b)],0);edge('e',F,h,b);ribs('p',F,-2331,2331,182,1487,4662/22)
 for i,z in enumerate((494.,1131.)):bar(f'b{i}',F,-2331,2331,z)
def patched():
 F=E_(1);X=HX-(8. if lod<1 else 0.);b=5. if lod<1 else 0.;h=box4(-1357,1357,206,1487)
 with part('endA',3,orient=False):
  ladder('fr','box',F,[(-X,0),(-X,ZT)],[(X,0),(X,ZT)],FORK,[],[grow(h,b)],0);edge('e',F,h,b);ribs('p',F,-1357,1357,206,1487,2714/13)
  for i,z in enumerate((494.,1131.)):bar(f'b{i}',F,-1357,1357,z)
 with part('patch',3,orient=False):
  t=28.;q=box4(-492,492,516,1154) if lod>1 else np.array([(-492+t,516),(492-t,516),(492,516+t),(492,1154-t),(492-t,1154),(-492+t,1154),(-492,1154-t),(-492,516+t)],float)
  g=grow(q,-4.) if lod<1 else q;steps('e','patch',F,[(q,-38.)]+([(q,7.)] if lod<1 else [])+[(g,11.)]);flat_('f','patch',F,g,11.)
OA,OB=-558.,503. # the pocket's mouth, seen from its end
def pocketed():
 F=E_(-1);X=HX-(8. if lod<1 else 0.);b=5. if lod<1 else 0.;h=np.array([(-1357,206),(-762,206),(-762,624),(762,624),(762,206),(1357,206),(1357,1487),(-1357,1487)],float);g=grow(h,b) if b else h;f=lambda n,q:flat_(n,'box',F,np.array(q,float),0)
 with part('endB',3,orient=False):
  f('L',[(-X,0),g[0],g[7],(-X,ZT)]);f('R',[(X,0),(X,ZT),g[6],g[5]]);f('T',[g[7],g[6],(X,ZT),(-X,ZT)]);f('B1',[(-X,0)]+FORK[:4]+[(OA,0),(OA,494),g[2],g[1],g[0]]);f('B2',[(OB,0)]+FORK[4:]+[(X,0),g[5],g[4],g[3],(OB,494)]);f('B3',[(OA,494),(OB,494),g[3],g[2]])
  edge('e',F,h,b);P_=2714/13
  for n,x0,x1,z in(('p0',-1357,-762,206),('p1',-762,762,624),('p2',762,1357,206)):ribs(n,F,x0,x1,z,1487,P_)
  bar('b0',F,-1357,-762,494.);bar('b1',F,762,1357,494.);bar('b2',F,-1357,1357,1131.)
  Q=[(2513,0),(2513,494),(882,494),(421,0)];xa,xb=-OB,-OA
  for k,x in enumerate((xa,xb)):q=np.array(Q,float);poly(f'w{k}','pocket',np.column_stack([0*q[:,0]+x,q]),q*A(1 if k<1 else -1,1),dens=.6)
  R=np.array([[(x,y,z) for x in(xa,xb)] for y,z in((421,0),(882,494),(2513,494))]);sheet('roof','pocket',R[:,::-1],tol=.001,rows=range(3),cols=(0,1),dens=.6)
def crust(x,y):
 "Height of the dried cement: thick along the walls and in the corners, thin in the middle."
 w=np.clip(1-np.minimum(1357-np.abs(x),2331-np.abs(y))/620.,0,1);c=np.clip(1-np.hypot(1357-np.abs(x),2331-np.abs(y))/900.,0,1)
 return 186+58*w**1.6+95*c*c*(1+.6*np.sin(x/900+y/1300))+13*np.sin(x/310+1.3)*np.cos(y/370+.4)+13+60*np.exp(-((x+560)/420)**2-((y+900)/520)**2)
def inside():
 L=lambda x,y:np.array([(-x,-y),(x,-y),(x,y),(-x,y)],float);a=L(1357,2331);e=8. if lod<1 else 0.
 pr=[(-14.,1626.),(35.,1626.),(35.,1660.),(28.,1669.),(-182+e,1669.),(-182.,1669.-e)] if lod<1 else [(0.,1626.),(35.,1626.),(35.,1669.),(-182.,1669.)]
 with part('lip',3,orient=False):
  for i in range(4):
   o=[i,(i+1)%4];l=2*((HX,HY)[i%2]);sheet(f'l{i}','lip',np.array([[(*q,z) for q in L(HX+d,HY+d)[o]] for d,z in pr]),tol=.001,rows=range(len(pr)),cols=(0,1),grain='u')
  for i in range(4):
   p,q=a[i],a[(i+1)%4];w=np.hypot(*(q-p));z1=1669.-e;P=np.array([(*q,150),(*p,150),(*p,z1),(*q,z1)]);U_=np.array([(0,150),(w,150),(w,z1),(0,z1)])
   if i==2:U_=np.array([(0,150),(767,150),(767,594),(1947,594),(1947,150),(w,150),(w,z1),(0,z1)]);P=np.array([(-1357+u,2331,z) for u,z in U_]) # open where the pocket comes in
   poly(f'i{i}','inner',P,U_,dens=.75)
  for n,x0,x1,y0,y1,k in(('floor',-1357,1357,-2331,380,((13,13),(6,6),(3,3),(2,2))),('fl',-1357,-590,380,2331,((5,11),(3,4),(2,2),(2,2))),('fr',590,1357,380,2331,((5,11),(3,4),(2,2),(2,2)))): # none under the hump: the pocket is hollow there
   nx,ny=k[lod];X,Y=np.meshgrid(np.linspace(x0,x1,nx),np.linspace(y0,y1,ny));sheet(n,'crust',np.dstack([X,Y,crust(X,Y)]),tol=.001,rows=range(ny),cols=range(nx),flat=np.dstack([X,Y]),dens=.75)
 with part('hump',3,orient=False):
  t=596.;q=np.array([(2331,150),(2331,600),(883,600),(272,150)],float)
  for k,x in enumerate((t,-t)):poly(f's{k}','inner',np.column_stack([0*q[:,0]+x,q]),q*A(1 if k<1 else -1,1),dens=.75)
  sheet('t','inner',np.array([[(x_,y_,z_) for x_ in(-t,t)] for y_,z_ in((272,150),(883,600),(2331,600))]),tol=.001,rows=range(3),cols=(0,1),dens=.75)
def under():
 K=[(-HX,0.)]+FORK[:4];R=FORK[4:]+[(HX,0.)];xa,xb=-OB,-OA
 with part('under',3,orient=False):
  for n,k in(('u0',K+[(xa,0.)]),('u1',[(xb,0.)]+R)):q=np.array(k)[::-1];sheet(n,'under',np.array([[(x,y,z) for x,z in q] for y in(-HY,HY)]),tol=.001,rows=(0,1),cols=range(len(q)),dens=.5)
  q=np.array([(xa,-HY),(xb,-HY),(xb,421.),(xa,421.)]);poly('u2','under',np.column_stack([q,0*q[:,0]]),q*A(-1,1),dens=.5)
  if lod<1:
   for i,(x,y) in enumerate(((-1,-1),(1,-1),(1,1),(-1,1))):
    p=[(x*HX,y*(HY-8)),(x*(HX-8),y*HY)];p=p if x*y>0 else p[::-1];sheet(f'v{i}','box',np.array([[(*q,z) for q in p] for z in(0.,ZT)]),tol=.001,rows=(0,1),cols=(0,1))
def model():
 for m in(1,-1):
  with part(f'wall{m}',3,orient=False,share='wall'):side(m)
 patched();pocketed();inside();under()
