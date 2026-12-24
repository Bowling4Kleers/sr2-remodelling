"""Steel cabinet cart on tall legs. Millimetres, floor at z 0, open side toward -x, outlet strip and cord hooks on +x, handles on both y ends. Every place is measured on the old model; folded edges, round tube handles, forks and wheels follow the photos."""
PIECE=700
X0,X1,YH,Z0,Z1=-225.,186.,337.5,463.,860.;CX=(X0+X1)/2;HX=(X1-X0)/2
LEG=[(-177.5,-292.),(-177.5,292.),(137.5,-292.),(137.5,292.)]
def case():
 n=(4,2,1,1)[lod];R=6. if lod<2 else 0.;Q=lambda i:ring(2*HX-2*i,2*YH-2*i,max(R-i,.3) if R else 0,n)+A(CX,0)
 with part('case'):
  # wall without the open side: starts at one front corner, runs round the back
  L=Q(0)[:-1];k=[i for i in range(len(L)) if abs(L[i,0]-X0)<.01];a=[i for i in k if L[i,1]<0][0];b=[i for i in k if L[i,1]>0][0];o=[(b-i)%len(L) for i in range((b-a)%len(L)+1)];o=o if len(o)>3 else [(b+i)%len(L) for i in range((a-b)%len(L)+1)];w=L[o]
  if w[0,1]<0:w=w[::-1]
  s=np.array([[(x,y,z) for x,y in w] for z in(Z1-3,Z0)]);t=np.cross(s[0,1]-s[0,0],s[1,0]-s[0,0]);m=s[0,0]-A(CX,0,s[0,0,2]);s=s if t@m>0 else s[::-1]
  if lod>1:s[...,2]=np.where(s[...,2]>700,Z1,Z0)
  sheet('wall','steel',s,grain='u',tol=.6,least=(2,4),even=True)
  y=YH-R;h=rounded([(-322,500),(322,500),(322,825),(-322,825)],[3,3,3,3],3 if lod<1 else 1)[:-1] if lod<2 else A((322,500),(322,825),(-322,825),(-322,500));zt=Z1-3 if lod<2 else Z1
  f=lambda q,x=X0:np.stack([0*q[:,0]+x,-q[:,0],q[:,1]],1);q=np.array([(-y,Z0),(y,Z0),(y,zt),(-y,zt)]);poly('front','steel',f(q),q,[(f(h),h)]);isl['case/front'].pop('holes',None)
  # opening: folded rim, side walls, back wall
  hc=np.vstack([h,h[:1]]);W2=[f(hc,x) for x in(X0,X0+14,-46.)] if lod<2 else [f(hc,x) for x in(X0,-46.)];_,c=sheet('inside','inner',np.array(W2),tol=.5,least=(2,5),grain='u',even=True,dens=.8);poly('inback','inner',f(h,-46.),h,dens=.8)
  T=[(Q(0),Z1-3),(Q(.9),Z1-.9),(Q(3),Z1),(Q(14.5),Z1),(Q(16.5),Z1-3.5)] if lod<1 else [(Q(0),Z1-3),(Q(3),Z1),(Q(14.5),Z1),(Q(16.5),Z1-3.5)] if lod<2 else []
  if T:sheet('rim','steel',np.array([[(a,b,z) for a,b in l] for l,z in T]),grain='u',tol=.4,least=(4,5),even=True)
  g=Q(16.5 if lod<2 else 0)[:-1];poly('top','steel',np.stack([g[:,0],g[:,1],0*g[:,0]+(Z1-3.5 if lod<2 else Z1)],1),g,grain='v');g=Q(0)[:-1][::-1];poly('floor','steel',np.stack([g[:,0],g[:,1],0*g[:,0]+Z0],1),np.stack([g[:,0],-g[:,1]],1),grain='v',dens=.5)
 with part('shelf'):plate('s','inner',np.array([(-214,-321.6),(-45.6,-321.6),(-45.6,321.6),(-214,321.6),(-214,-321.6)],float),10.,Fr((0,0,609)),1.2,grain='v')
def frame():
 s=ring(30,30,3.5,2) if lod<2 else ring(30,30,0)
 for i,(x,y) in enumerate(LEG):
  with part(f'leg{i}',share='leg'):along('l','steel',s,[(x,y,120.),(x,y,463.4)],(1,0,0),grain='v',tol=.6,least=(2,5),caps=lod<3)
  for j,(a,b) in enumerate(((119.5,152.),(431.,463.5))):
   with part(f'cup{i}{j}',3,share='cup'):along('c','cup',ring(33.4,33.4,4,1) if lod<2 else ring(33.4,33.4,0),[(x,y,a),(x,y,a+1.2),(x,y,b-1.2),(x,y,b)] if lod<1 else [(x,y,a),(x,y,b)],(1,0,0),tol=.5,least=(2,5),caps=True,scale=(lambda i,s:s*(.94 if i in(0,3) else 1.)) if lod<1 else None)
 for i,x in enumerate((-177.5,137.5)):
  with part(f'raily{i}',2,share='raily'):along('r','steel',ring(26,22,0),[(x,-278,451.),(x,278,451.)],(1,0,0),grain='v',caps=False,tol=.5)
 for i,y in enumerate((-292.,292.)):
  with part(f'railx{i}',2,share='railx'):along('r','steel',ring(26,22,0),[(-163,y,451.),(123,y,451.)],(0,1,0),grain='v',caps=False,tol=.5)
def casters():
 for i,(x,y) in enumerate(LEG):
  s=1 if y>0 else -1;f=Fr((x,y+s*20,57.),(0,s,0),(0,0,1)) # a: outward along y, b: up, c: across the wheel
  with part(f'tyre{i}',share='tyre'):turn('t','rubber',[(43,-11.5),(52,-11.5),(56,-8.8),(57,-5),(57,5),(56,8.8),(52,11.5),(43,11.5)] if lod<2 else [(43,-11.5),(57,-9),(57,9),(43,11.5)] if lod<3 else [(43,-11.5),(57.5,-6),(57.5,6),(43,11.5)],f,n=32,tol=1.5)
  for k,m in enumerate((1,-1)): # two pressed halves, their hidden middle is left out
   with part(f'hub{i}{k}',share='hub',face=f.z*m*1.):turn('h','hub',([(43.6,10.8),(40,7.5),(14.5,7.5),(13,13.2),(0,13.2)] if lod<2 else [(43.6,10),(14,13.6),(0,13.6)]),Fr(f.o,f.x,f.y*m),n=32,tol=1.7)
  L=rounded([(-37,61.5),(-3,61.5),(11,2),(4,-13),(-8,-12)],[3,3,10,8,8],(2,2,1,1)[lod]) if lod<3 else np.array([(-37,61.5),(-3,61.5),(11,-2),(-2,-13),(-37,61.5)],float)
  for j,c in enumerate((-16.2,13.7)):
   with part(f'fork{i}{j}',share='fork'):plate('f','zinc',L,2.5,f.at(0,0,c),.5,tol=.8)
   k=1 if j else -1
   with part(f'nut{i}{j}',2,share='nut'):turn('n','zinc',[(7.2,-.6),(7.2,3.4),(5.8,5.),(0,5.)] if lod<2 else [(7,-.6),(6.4,5),(0,5)],Fr(f(0,0,k*16.2),f.x,f.y*k),n=12,tol=(.6,1,1.6,3)[lod],least=(3,2))
  with part(f'race{i}',2,share='race'):plate('r','zinc',ring(33,38,5,2) if lod<2 else ring(33,38,0),4.2,Fr((x,y,115.5)),.8,tol=.8)
def fittings():
 for i,s in enumerate((1,-1)):
  y0=336.5;a=np.linspace(0,pi/2,(6,4,2)[lod]) if lod<3 else A(pi/4);p=[(-102.5,y0)]+[(-102.5+14*(1-cos(t)),372+14*sin(t)) for t in a]+[(84.5-14*(1-cos(t)),372+14*sin(t)) for t in a[::-1]]+[(84.5,y0)];p=[(x if s>0 else -18-x,s*y,761.5) for x,y in p]
  with part(f'handle{i}',share='handle'):along('h','polish',circle(6.3,n=10 if lod<3 else 3),p,(0,0,1),grain='v',caps=False,tol=.5,least=(4,4 if lod>2 else 5))
 for i,y in enumerate((30.,-227.)):
  p=[(187.2,y-20),(187.2,y+2),(188.3,y+5.2),(191.,y+6.5),(217.5,y+6.5),(222.2,y+8.4),(224.,y+13),(224.,y+43)] if lod<2 else [(187.2,y-20),(187.2,y+6.5),(224,y+6.5),(224.,y+43)]
  with part(f'hook{i}',share='hook'):along('k','polish',ring(26,3,.7,1) if lod<1 else ring(26,3,0),[(a,b,761.) for a,b in p],(0,0,1),grain='v',tol=.4,least=(4,5))
  for j,z in enumerate((753.,769.)):
   with part(f'hs{i}{j}',2,share='hs'):turn('s','zinc',[(4.2,-.3),(3.4,2.),(0,2.5)],Fr((188.7,y-10,z),(0,1,0),(0,0,1)),n=12,tol=(.5,1,2,3)[lod],least=(3,2))
 f=Fr((X1-.5,61.,523.),(0,1,0),(0,0,1))
 with part('strip'):plate('b','strip',ring(209,36,3,3) if lod<2 else ring(209,36,0),22.5,f,1.4 if lod<1 else .8)
 for i,a in enumerate((-48.,-9.5,30.5,69.)):
  t=np.linspace(0,2*pi,17);L=np.stack([13.6*np.cos(t),np.clip(15.5*np.sin(t),-11.6,11.6)],1);c,b_=13.6,11.6
  with part(f'outlet{i}',3,share='outlet'):poly('o_top','ivory',f.at(a,0,23.4)(*L[::4][:-1].T),L[::4][:-1]) if lod>2 else plate('o','ivory',L if lod<1 else L[::2] if lod<2 else L[::4],1.6,f.at(a,0,22.),.5,tol=.7)
 R=[((X1,q*317.,483.),(0,1,0),(0,0,1)) for q in(-1,1)]+[((x,q*YH,483.),(0,0,1),(q,0,0)) for q in(-1,1) for x in(-205.,166.)]
 for i,(o,u,v) in enumerate(R):
  with part(f'rivet{i}',2,share='rivet'):turn('r','steel',[(7.,-.3),(6.4,1.2),(4.,2.4),(0,2.9)] if lod<2 else [(7,-.3),(4,2.4),(0,2.9)],Fr(o,u,v),n=12,tol=(.5,1,2,3)[lod],least=(3,2))
def model():case();frame();casters();fittings()
