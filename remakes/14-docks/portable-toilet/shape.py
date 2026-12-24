"""Blue portable toilet of the prison docks, door shut. Millimetres, door to -y, skids on z 0.
Outline, arched roof, wall panels, louvres, maker's field, door channels, hinges, dial, four yellow signs, bench, seat and paper roll sit where the old model has them; the photos show the same cabin and door for real."""
PIECE=4500
W=788.;ZB=70.;ZE=2665.86 # walls, their foot, eaves
SLAB=774. # bottom of the door channels
FIELD=[(-690,1766),(0,1812),(690,1766),(690,2440),(-690,2440)]
LOW=[(-690,176),(-80,214),(-80,1790),(-690,1750)]
LOUV=[(-378.,2550.),(378.,2550.)] # 556 x 132
mir=lambda P:[(-x,y) for x,y in P][::-1]
def loop_(P):P=np.array(P,float);return np.vstack([P,P[:1]])
def arch(w,zt,R,r,z0,k=1):
 "Door outline: flat sides, soft shoulders, shallow bow. Counterclockwise from the lower left, closed."
 yc=zt-R;y=yc+np.sqrt((R-r)**2-(w-r)**2);t=np.arctan2(y-yc,w-r);a=[(w-r+r*cos(q),y+r*sin(q)) for q in np.linspace(0,t,9)[::(1,4,8,8)[lod]]];b=[(R*cos(q),yc+R*sin(q)) for q in np.linspace(t,pi-t,17)[::(1,2,4,8)[lod]]][1:-1];return np.array([(-w,z0),(w,z0)]+a+b+[(-x,z) for x,z in a[::-1]]+[(-w,z0)])
DOOR=lambda e,z0=86.:arch(467.-e,2713.-e,1000.-e,100.-e,z0)
def F_(k):o,x={'f':((0,-W,0),(1,0,0)),'r':((W,0,0),(0,1,0)),'b':((0,W,0),(-1,0,0)),'l':((-W,0,0),(0,-1,0))}[k];return Fr(o,x,(0,0,1))
def pad(n,kind,f,L,h,b,d0=-1.,dens=1.,hole=None,dp=10.):
 "Raised field with a soft slope round it; hole = outline of a shallow pocket in its face."
 L=np.asarray(L,float);R=[(0.,d0),(b*.82,h-1.6),(b,h)] if lod<1 else [(0.,d0),(b,h)];P=np.array([f(q[:,0],q[:,1],z) for e,z in R for q in[inset(L,e) if e else L]]);
 if len(L)>9:sheet(n+'s',kind,P,tol=.001,rows=range(len(R)),cols=range(len(L)),even=True,grain='u',dens=dens)
 else:
  for i in range(len(L)-1): # each slope by itself, so sharp corners do not lean the paint over
   t=unit(np.append(L[i+1]-L[i],0))[:2];u=np.array([(q[i:i+2]-L[i])@t for e,z in R for q in[inset(L,e) if e else L]]);v=np.array([(0. if lod<1 or j<1 else 1.)*1. for j in range(len(R))]);v=np.array([np.hypot(e,z-d0) for e,z in R]);sheet(f'{n}s{i}',kind,P[:,i:i+2],tol=.001,rows=range(len(R)),cols=(0,1),flat=np.stack([u,np.repeat(v[:,None],2,1)],-1),grain='u',dens=dens)
 q=inset(L,b)[:-1];H=[]
 if hole is not None and lod<2:H=[(f(hole[:-1,0],hole[:-1,1],h),hole[:-1])]
 poly(n+'t',kind,f(q[:,0],q[:,1],h),q,H,dens=dens);nopits(n+'t')
 if H:tray(n+'p',kind,f,hole,h,dp,4.)
def nopits(n):isl.get(cur['share']+'/'+n,{}).pop('holes',None)
def tray(n,kind,f,q,h,dp,b,k2=None):
 v=inset(q,b);sheet(n+'s',kind,np.array([f(q[:,0],q[:,1],h),f(v[:,0],v[:,1],h-dp)]),tol=.001,rows=(0,1),cols=range(len(q)),even=True,grain='u');poly(n+'t',k2 or kind,f(v[:-1,0],v[:-1,1],h-dp),v[:-1])
def pill(w,h,r):return ring(w,h,r,(4,1,1,1)[lod]) if lod<2 else square([(-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)])
def panel(k):
 "One wall: flat sheet with two louvres, maker's field, two pillows and the channel between."
 f=F_(k)
 with part('pan'+k,orient=False,share='pan'):
  q=np.array([(-770.,ZB),(770.,ZB),(770.,ZE),(-770.,ZE)]);H=[]
  if lod<2:
   for x,z in LOUV:
    g=pill(556.,132.,10.)+A(x,z);H.append(g)
  poly('w','blue',f(q[:,0],q[:,1],0),q,[(f(g[:-1,0],g[:-1,1],0),g[:-1]) for g in H]);nopits('w')
  for i,g in enumerate(H):
   tray(f'l{i}','blue',f,g,0,30.,3.,'vent');x,z=LOUV[i]
   for j in range(4):zz=z-46+j*30.;sheet(f'v{i}{j}','blue',np.array([[f(a,zz+b,c) for a in(x-275,x+275)] for b,c in((-3,-28),(-8,-3),(-3,-1),(12,-24))]),tol=.001,rows=range(4) if lod<1 else (0,1,3),cols=(0,1),even=True,grain='u',dens=.8)
  if lod<3:
   pad('f','blue',f,loop_(FIELD),24.,44.);pad('a','blue',f,loop_(LOW),17.,16.);pad('b','blue',f,loop_(mir(LOW)),17.,16.)
def gable(x):return 1148.+np.sqrt(1778.**2-(np.asarray(x,float)/.985)**2)-68.4 # underside of the roof
def posts():
 with part('post',orient=False):
  for i,(sx,sy) in enumerate(((1,-1),(1,1),(-1,1),(-1,-1))):
   a=(np.linspace(0,pi/2,6 if lod<1 else 3 if lod<2 else 2)+(i-1)*pi/2);x,y=sx*770.+18*np.cos(a),sy*770.+18*np.sin(a);sheet(f'c{i}','blue',np.array([np.column_stack([x,y,0*x+ZB]),np.column_stack([x,y,gable(np.abs(x))])]),tol=.001,rows=(0,1),cols=range(len(a)),even=True,grain='v')
  X=np.array([-770.,*np.linspace(-679.6,679.6,(19,10,3,3)[lod])[()]*((1.,1.,.5556,.5556)[lod]),770.]);f=F_('b') # gable over the rear wall
  L=np.vstack([[(-770,ZE),(770,ZE)],np.column_stack([X[::-1],gable(X[::-1])])]);poly('g','blue',f(L[:,0],L[:,1],0),L)
def front():
 f=F_('f');X=np.array([-770.,*np.linspace(-679.6,679.6,(19,10,3,3)[lod])[()]*((1.,1.,.5556,.5556)[lod]),770.])
 with part('frame',orient=False):
  L=np.vstack([[(-770,ZB),(770,ZB)],np.column_stack([X[::-1],gable(X[::-1])])]);D=DOOR(0.);poly('w','blue',f(L[:,0],L[:,1],0),L,[(f(D[:-1,0],D[:-1,1],0),D[:-1])]);nopits('w')
  sheet('j','blue',np.array([f(D[:,0],D[:,1],0),f(D[:,0],D[:,1],-46.)]),tol=.001,rows=(0,1),cols=range(len(D)),even=True,grain='u',dens=.7) # jamb
  if lod<3:
   for n,s in(('a',-1),('b',1)):P=[(-712,250),(-598,250),(-598,2606),(-712,2574)];pad('p'+n,'blue',f,loop_(P if s<0 else mir(P)),11.,9.)
def door():
 f=F_('f');b=SLAB-W
 with part('door',orient=False):
  h=b if lod<3 else 0.;D=DOOR(4.,90.);sheet('e','blue',np.array([f(D[:,0],D[:,1],-44.),f(D[:,0],D[:,1],h)]),tol=.001,rows=(0,1),cols=range(len(D)),even=True,grain='u',dens=.7)
  poly('w','blue',f(D[:-1,0],D[:-1,1],h),D[:-1]);poly('i','inner',f(D[:-1,0],D[:-1,1],-44.)[::-1],(D[:-1]*A(-1,1))[::-1],dens=.45)
  if lod<3:
   O=DOOR(16.,102.);top_=O[2:-1];C=np.vstack([[(-451,102),(451,102),(451,262),(100,840),(100,1736),(451,2288)],top_,[(-451,2288),(-100,1736),(-100,840),(-451,262)]]);C=np.vstack([C,C[:1]])
   g=lambda a,b_,c:f(a,b_,b+c)
   pad('c','blue',g,C,14.,9.,hole=pill(68.,1070.,8.)+A(3.,1285.),dp=9.);S=[(-451,560),(-256,876),(-256,1704),(-451,1960)]
   pad('l','blue',g,loop_(S),14.,9.);pad('r','blue',g,loop_(mir(S)),14.,9.,hole=pill(92.,150.,14.)+A(345.,1425.),dp=12.)
def hinge(i,z):
 f=F_('f').at
 with part(f'hinge{i}',3,share='hinge'):
  o=lambda x:F_('f').at(x,z,-16.)
  for n,x in(('a',-506.),('b',-430.)):plate(n,'steel',pill(66.,130.,4.),20.,o(x),.8,tol=.6,dens=1.6)
  if lod<3:turn('k','steel',[(0,-65.),(9.,-65.),(9.,65.),(0,65.)] if lod else [(0,-66.),(7.5,-66.),(9.,-64.),(9.,64.),(7.5,66.),(0,66.)],Fr((-468.,-W-5.,z),(1,0,0),(0,1,0)),12 if lod<1 else 8 if lod<2 else 5,tol=.5,dens=1.6)
  if lod<1:
   for j,(x,y) in enumerate([(a,b) for a in(-516,-420) for b in(-42,42)]):stud(f's{j}',F_('f').at(x,z+y,3.6),6.5,2.6,10,'steel')
def stud(n,f,r,h,s,kind):turn(n,kind,[(r,-.6),(0,h)],f,s,tol=.4,dens=1.6)
def studs():
 "Round-headed screws along the edges, where the old picture has them."
 if lod>2:return
 for k in'frbl':
  f=F_(k)
  P=[(s*742,z) for s in(-1,1) for z in(2478,2112,1746,1372,1012,624,236)]+[(x,122) for x in((-700,-548,548,700) if k=='f' else (-620,-240,240,620))]
  for j,(x,z) in enumerate(P):
   with part(f'stud{k}{j}',0,share='stud'):stud('s',f.at(x,z,0),13.,6.,(12,5,4)[lod],'stud')
def latch():
 f=F_('f')
 with part('dial'):
  a=np.linspace(0,pi,(17,7,5,5)[lod]);L=np.vstack([[(-66,-58),(66,-58)],np.column_stack([66*np.cos(a),-6+66*np.sin(a)])]);L=np.vstack([L,L[:1]]);plate('b','black',L,9.,f.at(345.,1580.,-1.),1.5,tol=.4,dens=1.6)
 with part('face',orient=False):q=inset(L,6.)[:-1];g=f.at(345.,1580.,8.3);poly('d','dial',g(q[:,0],q[:,1],0),q,dens=2.4)
def signs():
 for i,(k,x,z,t) in enumerate((('f',0.,2279.,.25),('b',22.,2074.,.8),('r',-12.,2078.,1.),('l',4.,2075.,-1.1))):
  f=F_(k);h=0. if k=='f' or lod>2 else 24.;c,s=cos(np.radians(t)),sin(np.radians(t));g=Fr(tuple(f(x,z,h-1.)),tuple(f(c,s,0)-f(0,0,0)),tuple(f(-s,c,0)-f(0,0,0)))
  with part(f'sign{i}',3,orient=False,share='sign'):
   L=ring(534.,362.,6.,3) if lod<1 else square([(-267,-181),(267,-181),(267,181),(-267,181)]);R=[(0.,-3.),(0.,8.),(2.,9.)] if lod<1 else [(0.,-3.),(0.,9.)];sheet('s','signe',np.array([g(q[:,0],q[:,1],z_) for e,z_ in R for q in[inset(L,e) if e else L]]),tol=.001,rows=range(len(R)),cols=range(len(L)),even=True,grain='u');q=inset(L,2.)[:-1] if lod<1 else L[:-1];poly('t','sign',g(q[:,0],q[:,1],9.),q,dens=2.6)
def roof():
 U=lambda x:2926.-1778.+np.sqrt(1778.**2-x*x);n=25;x=np.array([-855,-800,-760,*np.linspace(-690,690,19),760,800,855]);M=(range(2,23),(2,3,5,7,9,11,13,15,17,19,21,22),(2,7,12,17,22),(2,7,12,17,22))[lod];C=range(n) if lod<1 else [0,1,*M,23,24] if lod<2 else [0,*M,24]
 y=[-853.];h=[0.]
 for i in range(8):c=-717+i*205.;y+=[c-52,c-34,c+34,c+52];h+=[0,1,1,0]
 y=np.array(y+[853.]);h=np.array(h+[0.]);Y,X=np.meshgrid(y,x,indexing='ij');Z=U(X)+13.*h[:,None]*(np.abs(X)<720) if lod<2 else U(X);R=range(len(y)) if lod<2 else (0,len(y)-1);al=np.arcsin(x/1778.)*1778.
 with part('roof',orient=False):
  FL=np.stack(np.meshgrid(al,y),-1)
  Q=np.dstack([X,Y,Z]);sheet('t','roof',Q[:,2:23],tol=.001,rows=R,cols=[c-2 for c in M],flat=FL[:,2:23],grain='u') # ribbed middle, smooth eaves
  for q,c in(('p',0),('q',22)):sheet('t'+q,'roof',Q[:,c:c+3],tol=.001,rows=(0,len(y)-1),cols=(0,1,2) if lod<2 else (0,2),flat=FL[:,c:c+3],grain='u')
  lo=lambda x:U(x)-72.
  for n_,s in(('f',-1),('b',1)): # drip lip, front and rear
   xs=x if s<0 else x[::-1];P=np.array([np.column_stack([xs*k,0*xs+s*(853.-e),U(xs)-d]) for k,e,d in((.985,0.,70.),(1.,0.,0.))]);C2=C;sheet('l'+n_,'roof',P,tol=.001,rows=(0,1),cols=C2,even=True,grain='u')
  for n_,s in(('l',-1),('r',1)):ys=(-853.,853.) if s>0 else (853.,-853.);z=float(U(np.array(855.)));sheet('l'+n_,'roof',np.array([[(s*842.2,v,z-70) for v in ys],[(s*855.,v,z) for v in ys]]),tol=.001,rows=(0,1),cols=(0,1),grain='u')
  P=np.array([np.column_stack([x[::-1]*.985,0*x+v,U(x[::-1])-70.]) for v in(-853.,853.)]);sheet('u','ceil',P,tol=.001,rows=(0,1),cols=C,even=True,grain='u',dens=.5)
 with part('vent',3):
  f=Fr((-625.,0,0),(1,0,0),(0,1,0));N=(28,14,8,6)[lod];turn('c','roof',[(97.,2690.),(97.,2818.),(92.,2824.),(77.,2824.)] if lod<1 else [(97.,2690.),(97.,2824.),(77.,2824.)],f,N,tol=.5);turn('p','black',[(77.,2822.),(77.,2858.),(72.,2863.),(0,2863.)] if lod<1 else [(77.,2822.),(77.,2863.),(0,2863.)],f,N,tol=.5)
def inside():
 X,Y0,Y1,Z0=733.,-742.,738.,168.
 with part('room',orient=False):
  for n,a,b in(('l',(-X,Y0),(-X,Y1)),('b',(-X,Y1),(X,Y1)),('r',(X,Y1),(X,Y0))):
   w=np.hypot(b[0]-a[0],b[1]-a[1]);zt=2670.;poly('i'+n,'inner',np.array([(*a,Z0),(*b,Z0),(*b,zt),(*a,zt)]),np.array([(0,Z0),(w,Z0),(w,zt),(0,zt)]),dens=.45)
  if lod<3:
   f=Fr((0,Y0,0),(-1,0,0),(0,0,1));L=np.array([(-X,Z0),(X,Z0),(X,2700),(-X,2700)]);D=DOOR(0.)*A(-1,1);D=D[::-1];q=D.copy();q[:,1]=np.maximum(q[:,1],Z0+.5);poly('if','inner',f(L[:,0],L[:,1],0),L,[(f(q[:-1,0],q[:-1,1],0),q[:-1])],dens=.45);nopits('if')
  q=np.array([(-X,Y0),(X,Y0),(X,-3.),(-X,-3.)]);poly('fl','floor',np.column_stack([q,0*q[:,0]+Z0]),q,dens=.6);q=np.array([(-467.,-744.),(467.,-744.)]);poly('th','floor',np.array([(-467.,-744.,86.),(467.,-744.,86.),(467.,-744.,Z0),(-467.,-744.,Z0)]),np.array([(0,0),(934,0),(934,82),(0,82.)]),dens=.6)
  poly('bf','tank',np.array([(-X,-3.,Z0),(X,-3.,Z0),(X,-3.,788.),(-X,-3.,788.)]),np.array([(0,0),(2*X,0),(2*X,620),(0,620.)]),dens=.6)
  n=(56,14,8,7)[lod];a=np.linspace(0,2*pi,n+1);c=np.column_stack([218*np.cos(a),365+218*np.sin(a)]);q=np.array([(-X,-3.),(X,-3.),(X,Y1),(-X,Y1)]);H=[(np.column_stack([c[:-1],0*a[:-1]+788.]),c[:-1])] if lod<3 else [];poly('bt','tank',np.column_stack([q,0*q[:,0]+788.]),q,H,dens=.6);nopits('bt')
  if lod<3:P=np.array([np.column_stack([(r*np.cos(a)),365+r*np.sin(a),0*a+z]) for r,z in((218,788.),(190,430.))]);sheet('bw','pit',P,tol=.001,rows=(0,1),cols=range(n+1),flat=np.stack(np.meshgrid(a*204,(0.,359.)),-1),dens=.4);poly('bb','pit',P[1][:-1],P[1][:-1,:2],dens=.4)
 with part('seat',2,orient=False):
  if lod<3:
   R=[(319,787.3),(312,822),(268,835),(224,822),(216,787.3)] if lod<1 else [(319,787.3),(300,830),(236,828),(216,787.3)];P=np.array([np.column_stack([r*np.cos(a),365+r*np.sin(a),0*a+z]) for r,z in R]);sheet('s','tank',P,tol=.001,rows=range(len(R)),cols=range(n+1),flat=np.stack(np.meshgrid(a*268,np.append(0,np.hypot(*np.diff(np.array(R,float),axis=0).T)).cumsum()),-1),grain='u',dens=.8)
 with part('paper',2):
  f=Fr((714.,-254.,1070.),(0,1,0),(0,0,1)) if False else Fr((735.,-254.,1070.),(0,-1,0),(0,0,1));plate('b','black',pill(274.,214.,10.),20.,f,1.5,tol=.6)
  if lod<2:
   for i,y in enumerate((-371.,-135.)):plate(f'a{i}','black',pill(150.,40.,10.),13.,Fr((655.,y+(-6.5 if i else 6.5)*-1 if i else y-6.5,1084.),(1,0,0) if i==0 else (1,0,0),(0,0,1)) if False else Fr((655.,y+6.5,1084.),(1,0,0),(0,0,1)),1.5,tol=.6)
  N=(24,10,6,5)[lod];turn('r','paper',[(20.,0.),(74.,0.),(76.,3.),(76.,219.),(74.,222.),(20.,222.)] if lod<1 else [(0,0.),(76.,0.),(76.,222.),(0,222.)],Fr((612.,-364.,1082.),(0,0,1),(1,0,0)),N,tol=.5)
  if lod<1:turn('c','black',[(20.,-3.),(20.,225.),(0,225.)],Fr((612.,-364.,1082.),(0,0,1),(1,0,0)),14,tol=.5)
def base():
 with part('skid',orient=True):
  for i,x in enumerate((-694.,694.)):box_(f's{i}',(x-72,-842,0),(x+72,842,ZB+.7))
 with part('cross'):
  for i,y in enumerate((-686.,686.)):box_(f'c{i}',(-623.5,y-71,20.),(623.5,y+71,ZB+.7))
 with part('tray',orient=False):q=ring(2*W,2*W,18.,(5,2,1,1)[lod])[:-1];poly('u','under',np.column_stack([q,0*q[:,0]+ZB])[::-1],(q*A(-1,1))[::-1],dens=.5)
def box_(n,a,b):
 x0,y0,z0=a;x1,y1,z1=b;w,d,h=x1-x0,y1-y0,z1-z0
 for t,P,u in(('t',[(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)],(w,d)),('u',[(x1,y0,z0),(x0,y0,z0),(x0,y1,z0),(x1,y1,z0)],(w,d)),('f',[(x0,y0,z0),(x1,y0,z0),(x1,y0,z1),(x0,y0,z1)],(w,h)),('b',[(x1,y1,z0),(x0,y1,z0),(x0,y1,z1),(x1,y1,z1)],(w,h)),('r',[(x1,y0,z0),(x1,y1,z0),(x1,y1,z1),(x1,y0,z1)],(d,h)),('l',[(x0,y1,z0),(x0,y0,z0),(x0,y0,z1),(x0,y1,z1)],(d,h))):poly(n+t,'wood',np.array(P,float),np.array([(0,0),(u[0],0),(u[0],u[1]),(0,u[1])],float),dens=.8 if t!='t' else .5)
def model():
 for k in'brl':panel(k)
 posts();front();door()
 for i,z in enumerate((2430.,1380.,328.)):hinge(i,z)
 studs();latch();signs();roof();inside();base()
