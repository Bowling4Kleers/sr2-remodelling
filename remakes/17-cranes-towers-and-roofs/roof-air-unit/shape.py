"""Large L-shaped air conditioning unit on a roof curb: two sheet metal cabinets, a long rain hood with two louvers on the right side, a slanted intake box in front, a sunken condenser field and a flat lid on the roof, a gored elbow duct in the inner corner.
Millimetres, roof at z 0. Every box, its place and height are the old model's. New: single panels with screws, a base rail with lifting slots, real louver blades, a wire mesh under the hood, guard bars over the fins, a round duct with seams, hinges, latches, a switch box with its pipe."""
UP=A(0,0,1);BODY=A((-2974,-3459),(1719,-3459),(1719,4158),(-1153,4158),(-1153,1087),(-2974,1087));CURB=A((-2730,-3285),(1447,-3285),(1447,3943),(-930,3943),(-930,892),(-2730,892))
EXTRA={0:[(-1153,-3459)],1:[(1719,-3216),(1719,845)]};FULL=np.array([p for j in range(6) for p in [tuple(BODY[j])]+EXTRA.get(j,[])],float)
Z0,Z1,ZC,Z2=928.,1058.,2655.,2719. # foot of the rail, its top, foot of the roof cap, roof
FX0,FX1,FY0,FY1,FZ=-910.,1476.,-3216.,845.,2604. # sunken field
def grow(L,d):q=inset(np.vstack([L,L[:1]]),-d);return q # closed loop, d outward
def loop(name,kind,L,rows,dens=1.,tol=1.):
 "Band round an outline: rows are (outward, height)."
 P=np.array([np.column_stack([grow(L,d),np.full(len(L)+1,z)]) for d,z in rows]);return sheet(name,kind,P,grain='u',tol=tol,even=True,dens=dens,least=(2,len(L)+1),cols=range(len(L)+1))
def face(name,kind,P,n,holes=(),dens=1.):
 "Flat face seen from n, laid out level."
 n=unit(A(*n));u=unit(np.cross(UP,n)) if abs(n[2])<.98 else A(1,0,0)*np.sign(n[2]);v=np.cross(n,u);t=lambda q:np.stack([np.asarray(q,float)@u,np.asarray(q,float)@v],1);poly(name,kind,P,t(P),[(h,t(h)) for h in holes],dens=dens)
def side(n,p):
 "Frame of a wall: a along it, b up, c outward; zero is the wall's own place on the axis it runs along."
 n=A(*n);x=np.cross(UP,n);return Fr(tuple(n*p),tuple(x),tuple(UP))
LEFT,FRONT,RIGHT,BACK,INY,INX=[side(n,p) for n,p in(((-1,0,0),2974),((0,-1,0),3459),((1,0,0),1719),((0,1,0),4158),((0,1,0),1087),((-1,0,0),1153))]
rect=lambda a0,a1,b0,b1:A((a0,b0),(a1,b0),(a1,b1),(a0,b1),(a0,b0))
def on(f,q,c=0.):q=np.asarray(q,float);return f(q[:,0],q[:,1],q[:,0]*0+c)
def thin_(name,f,share=None):return part(name,share=share,face=f.z if lod>2 else None)
def box(name,kind,f,q,c0,c1,b=0.,dens=1.,back=False,deep=False,**k):
 "Plate with a slightly broken edge, open behind (it sits on something)."
 q=np.asarray(q,float);b=b if lod<2 else 0.;rows=[(0,c0),(0,c1-b)]+([(-b,c1)] if b else []);P=np.array([on(f,inset(q,-d) if d else q,c) for d,c in rows]);
 if lod<3 or deep:sheet(name+'_e',kind,P,grain='u',even=True,dens=dens,least=(len(rows),len(q)),cols=range(len(q)),rows=range(len(rows)))
 t=inset(q,b) if b else q;poly(name+'_t',kind,on(f,t[:-1],c1),t[:-1],dens=dens,**k)
 if back:poly(name+'_b','hid',on(f,q[:-1],c0),q[:-1]*A(-1,1))
def head(name,f,a,b,c,r=9.,h=7.,share='scr'):
 "Square screw head."
 g=f.at(a,b,c);stamp_(name,g,r,'screw')
 with part(name,2,share=share,face=g.z if lod>0 else None):
  q=circle(r*1.15,n=4) # square heads
  if lod>0:poly('t','screw',on(g,q[:-1],(0,5.,2.,2.)[lod]),q[:-1])
  else:
   sheet('s','screw',np.array([on(g,q,-1.),on(g,q,h)]),grain='u',even=True,least=(2,4),cols=range(len(q)));poly('t','screw',on(g,q[:-1],h),q[:-1])
#---- curb and cabinets
def curb():
 with part('curb'):
  loop('m','memb',CURB,[(24,0),(9,240)],.6);loop('k','zinc',CURB,[(9,240),(15,242),(15,264),(0,266)] if lod<2 else [(9,240),(12,264),(0,266)]);loop('w','curb',CURB,[(0,266),(0,928.3)],.6)
  q=grow(CURB,24)[:-1];poly('b','curb',np.column_stack([q,q[:,0]*0]),q*A(-1,1),dens=.35);q=CURB;poly('t','hid',np.column_stack([q,q[:,0]*0+928.3]),q)
def slots(j,l):
 "Openings of the base rail along one side l long: lifting slots and round holes near the corners."
 o=[]
 if j in(3,4):return o
 for t in ((.24,.76) if l>2500 else (.5,)):o.append(A(*[(l*t+(75 if cos(a)>0 else -75)+35*cos(a),65+35*sin(a)) for a in np.linspace(-pi/2+.001,1.5*pi-.001,25)]) if lod<1 else A((l*t-100,30),(l*t+100,30),(l*t+100,100),(l*t-100,100)))
 for t in(110,225,l-225,l-110) if lod<1 else ():o.append(circle(30,t,65,(20,6)[lod])[:-1][::-1][::-1])
 return o
def case():
 with part('case'):
  q=grow(BODY,10);poly('b','under',np.column_stack([q[:-1],q[:-1,0]*0+Z0]),q[:-1]*A(-1,1))
  for j in range(6):
   a,b=q[j],q[j+1];l=np.linalg.norm(b-a);d=(b-a)/l;f=Fr((*a,Z0),(*d,0),UP);H=slots(j,l) if lod<2 else []
   T_=A((0,0),(l,0),(l,Z1-Z0),*[(np.dot(A(*e)-a,d),Z1-Z0) for e in EXTRA.get(j,[])[::-1]],(0,Z1-Z0));poly(f'r{j}','rail',on(f,T_),T_,[(on(f,h),h) for h in H])
   for k,h in enumerate(H):
    c=np.vstack([h,h[:1]]);sheet(f'p{j}{k}','rail',np.array([on(f,c),on(f,c,-42.)]),grain='u',even=True,dens=.6,least=(2,len(c)),cols=range(len(c)));poly(f'd{j}{k}','dark',on(f,h,-42.),h)
  loop('w','post',FULL,[(10,Z1),(0,Z1),(0,ZC),(14,ZC)],.35);loop('c','roof',FULL,[(14,ZC),(14,Z2-5),(9,Z2)] if lod<1 else [(14,ZC),(9,Z2)])
  Y=lambda y:-1153-9*(y+3468)/4564;a,b=FY0,FY1;c,d=(-1153,-3468),(-1162,1096);e,g=(Y(a),a),(Y(b),b);h=rect(FX0,FX1,FY0,FY1)
  for k,q in enumerate(([(-2983,-3468),c,e,g,d,(-2983,1096)],[g,(FX0,b),(FX1,b),(1728,b),(1728,4167),(-1162,4167),d],[e,(FX0,a),(FX0,b),g],[(FX1,a),(1728,a),(1728,b),(FX1,b)],[c,(1728,-3468),(1728,a),(FX1,a),(FX0,a),e])):q=A(*q);poly(f't{k}','roof',np.column_stack([q,q[:,0]*0+Z2]),q)
  sheet('f','post',np.array([np.column_stack([h,h[:,0]*0+z]) for z in(Z2,FZ)]),grain='u',even=True,least=(2,5));poly('n','fins',np.column_stack([h[:-1],h[:-1,0]*0+FZ]),h[:-1])
PANELS=[('l',LEFT,1,(-3459,-2323,-1186,-49,1087),4),('f',FRONT,1,(-2974,-1800,-1153,280,1719),4),('b',BACK,-1,(-1153,-268,655,1719),3),('y',INY,-1,(-2974,-1760,-1153),2),('x',INX,1,(1087,1810,2700,3430,4158),4)]
def panels():
 for k,f,s,cut,n in PANELS:
  flip=-1 if k in'lx' else 1;s=flip if k in'lxf' else -1
  for i,(p,q) in enumerate(zip(cut,cut[1:])):
   a0,a1=sorted((p*s,q*s));m0=52 if (i==0) else 4;m1=52 if i==len(cut)-2 else 4
   if s<0:m0,m1=m1,m0
   a0+=m0;a1-=m1;Q=rect(a0,a1,Z1+8,ZC-8)
   with thin_(f'pan_{k}{i}',f):box('p','sheet',f,Q,-3.,9.,2.5)
   if k=='f' and i==1:continue
   for j,(u,v) in enumerate([(a0+26,Z1+34),(a1-26,Z1+34),(a1-26,ZC-34),(a0+26,ZC-34),(a0+26,(Z1+ZC)/2),(a1-26,(Z1+ZC)/2)]):head(f'sp_{k}{i}{j}',f,u,v,8.5)
def seams():
 for i,(p,q,w) in enumerate((((-1153,-3466),(-1153,1080),(1,0)),((-1146,878),(1712,878),(0,1)),((-2966,-1186),(-1186,-1186),(0,1)),((-1146,3400),(1712,3400),(0,1)))):
  a,b=A(*p),A(*q);l=np.linalg.norm(b-a);d=(b-a)/l;f=Fr((*a,Z2),(*d,0),(-d[1],d[0],0))
  with thin_(f'seam{i}',f):box('s','roof',f,rect(0,l,-30,30),-3.,14.,3.)
def field():
 q=rect(FX0,FX1,FY0,FY1)
 with part('rim',face=UP):
  P=np.array([np.column_stack([inset(q,d),q[:,0]*0+z]) for d,z in([(-62,Z2-2),(-62,Z2+7),(4,Z2+7),(4,Z2-70)])]);sheet('r','post',P,grain='u',even=True,least=(4,5),rows=range(4),dens=.8)
 n=13
 for i in range(n):
  y=FY0+(FY1-FY0)*(i+.5)/n;f=Fr(((FX0+FX1)/2,y,0),(1,0,0),(0,1,0));h=(FX1-FX0)/2+.3
  with part(f'bar{i}',share='bar',face=UP if lod>1 else None):
   if lod<2:box('b','bar',f,rect(-h,h,-17,17),2676.,2684.)
   else:poly('b_t','bar',on(f,rect(-h,h,-17,17)[:-1],2684.),rect(-h,h,-17,17)[:-1])
 n=16
 for i in range(n):
  x=FX0+(FX1-FX0)*(i+.5)/n;f=Fr((x,(FY0+FY1)/2,0),(0,1,0),(-1,0,0));h=(FY1-FY0)/2+.3
  with part(f'wire{i}',share='wire',face=UP if lod>1 else None):
   if lod<2:box('w','bar',f,rect(-h,h,-5,5),2669.,2677.)
   else:poly('w_t','bar',on(f,rect(-h,h,-5,5)[:-1],2676.),rect(-h,h,-5,5)[:-1])
def lid():
 f=Fr((205.5,2006,0),(1,0,0),(0,1,0));q=rect(-903.5,903.5,-1095,1095)
 with part('gasket'):sheet('g','dark',np.array([on(f,inset(q,22),z) for z in(Z2-3,Z2+14)]),grain='u',even=True,least=(2,5))
 with part('lid'):box('l','roof',f,q,Z2+12,2811.,8.,back=lod<3,deep=True)
 for i,y in enumerate((-780,0,780)):
  g=Fr((205.5+903.5,2006+y,2768),(0,1,0),UP)
  with thin_(f'hinge{i}',g,'hinge'):
   if lod<2:turn('p','zinc',[(0,-46),(11,-46),(11,46),(0,46)],Fr(tuple(g(0,0,10)),(1,0,0),UP),12,tol=.6)
   box('h','zinc',g,rect(-44,44,-47,14),-1.,5.)
 for i,y in enumerate((-600,600)):
  g=Fr((205.5-903.5,2006+y,2768),(0,-1,0),UP)
  with part(f'grip{i}',share='grip',face=g.z if lod>2 else None):
   if lod>2:q=rect(-82,82,-7,7)[:-1];poly('g_t','zinc',on(g,q,1.),q)
   else:along('g','zinc',circle(7.,n=(12,4,3,3)[lod]),np.array([g(-75,0,-2),g(-75,0,34),g(75,0,34),g(75,0,-2)]),UP,caps=False,least=(4,5),tol=.5)
#---- openings with blades
def louver(k,f,w,h,n):
 "f sits in the middle of the opening on the host's skin. Frame, throat, dark end, blades and a middle bar."
 q=rect(-w/2,w/2,-h/2,h/2)
 with part(f'louver{k}',face=f.z):
  R=[(-48,-2),(-48,8),(-45,11),(2,11),(5,8),(5,-78)];P=np.array([on(f,inset(q,d),c) for d,c in R]);sheet('g','trim',P,grain='u',even=True,least=(2,5),rows=[range(6),[0,2,3,5],[0,2,3,5],[2,5]][lod]);t=inset(q,5)[:-1];poly('d','dark',on(f,t,-78.),t)
 p=(h-10)/n
 for i in range(n):
  o=-h/2+5+p*(i+.5);S_=[(-.50*p,-6.),(-.42*p,-2.),(.62*p,-58.),(.56*p,-62.),(-.50*p,-6.)] if lod<2 else [(-.46*p,-3.),(.62*p,-58.),(.52*p,-62.),(-.46*p,-3.)]
  with part(f'blade{k}{i}',share=f'blade{k}',face=f.z if lod>2 else None):
   if lod>2:q=[(x,m) for x,m in((-w/2+4,0),(w/2-4,0),(w/2-4,1),(-w/2+4,1))];poly('b_t','trim',np.array([f(x,o+S_[1-m][0],S_[1-m][1]) for x,m in q]),A(*[(x,m*p) for x,m in q]))
   else:along('b','trim',S_,np.array([f(-w/2+4,o,0),f(w/2-4,o,0)]),f.y,caps=False,least=(2,len(S_)),tol=.01)
 with thin_(f'mid{k}',f):box('m','trim',f,rect(-14,14,-h/2+3,h/2-3),-20.,6.)
def ridge(name,f,l,pts,w=25.):
 "Cover strip over a joint: pts in the plane (along f.x, f.y), standing 6 mm proud."
 if lod>2:
  for k,(a,b) in enumerate(zip(pts,pts[1:])):
   n=unit(np.cross(A(*l),b-a));n=n if n@A(1,0,1)>0 else -n;h=np.linalg.norm(b-a)
   with part(f'{name}_{k}' if k else name,face=n):P=np.array([a-A(*l)*w,a+A(*l)*w,b+A(*l)*w,b-A(*l)*w])+n*5;poly('r_t','sheet',P,A((0,0),(2*w,0),(2*w,h),(0,h)))
  return
 with part(name):along('r','sheet',[(-w,-2),(w,-2),(w,6),(-w,6),(-w,-2)],pts,l,least=(len(pts),5),tol=.01)
def hood():
 y0,y1=-3159.,3835.;X=lambda p,y:A(p[0],y,p[1]);C=[(1705,1029),(2352,1029),(2352,1712),(2998,1712),(2998,1678),(3018,1678),(2560,2627),(1705,2627)]
 L=[((3018-458*t),1678+949*t) for t in(349/1054,705/1054)];n=unit(A(949,0,458));V_=unit(A(-458,0,949))
 with part('hood'):
  for i,(k,d) in enumerate((('sheet',.5),('sheet',.8),('mesh',1.),('trim',1.),('trim',1.),('sheet',1.),('sheet',1.),('hid',1.))):
   a,b=C[i],C[(i+1)%8];o=(b[1]-a[1],0,-(b[0]-a[0]));H=[np.array([X(L[0],p),X(L[0],q),X(L[1],q),X(L[1],p)]) for p,q in((-2053,-1178),(1295,2469))] if i==5 else [];face(f's{i}',k,np.array([X(a,y0),X(a,y1),X(b,y1),X(b,y0)]),o,H,d)
  for m,y in(('a',y0),('b',y1)):face('c'+m,'sheet',np.array([X(c,y) for c in C]),(0,-1 if m=='a' else 1,0))
 for k,(p,q) in enumerate(((-2053,-1178),(1295,2469))):c=A(3018,(p+q)/2,1678)+V_*527;louver(k,Fr(tuple(c),(0,1,0),tuple(V_)),q-p,356,4)
 for k,y in enumerate((-2330,-71,2760)):ridge(f'ridge{k}',None,(0,1,0),np.array([A(1719,y,2627),A(2560,y,2627),A(3010,y,1694.6)]))
 for k,y in enumerate((-1410,-71,2760)):ridge(f'strip{k}',None,(0,1,0),np.array([A(2352,y,1034),A(2352,y,1700)]))
 f=Fr((0,0,2627),(1,0,0),(0,1,0))
 for i in range(9):head(f'sh_{i}',f,1775,-3040+i*840,0.)
 g=Fr((2352,0,0),(0,1,0),UP)
 for i in range(9):head(f'sg_{i}',g,-3090+i*851,1062,0.)
 g=Fr((3018,0,1678),(0,1,0),tuple(V_))
 for i in range(9):head(f'sl_{i}',g,-3090+i*851,50,0.);head(f'sm_{i}',g,-3090+i*851,1010,0.)
def endbox():
 x0,x1=-2310.,-662.;C=[(-3445,1163),(-4265,1163),(-3705,2464),(-3445,2464)];X=lambda p,x:A(x,p[0],p[1]);n=unit(A(0,-1301,560));V_=unit(A(0,560,1301));P0=lambda s:(-4265+V_[1]*s,1163+V_[2]*s)
 with part('intake'):
  for i,(k,d) in enumerate((('sheet',.5),('sheet',1.),('sheet',1.),('hid',1.))):
   a,b=C[i],C[(i+1)%4];o=(0,-(b[1]-a[1]),(b[0]-a[0]));H=[np.array([X(P0(511),-1803),X(P0(511),-1169),X(P0(903),-1169),X(P0(903),-1803)])] if i==1 else [];face(f's{i}',k,np.array([X(a,x0),X(a,x1),X(b,x1),X(b,x0)]),o,H,d)
  for m,x in(('a',x0),('b',x1)):face('c'+m,'sheet',np.array([X(c,x) for c in C]),(-1 if m=='a' else 1,0,0))
 g=Fr((0,-4265,1163),(1,0,0),tuple(V_));louver(2,g.at(-1486,707,0),634,392,4)
 for i,(a,b) in enumerate([(a,b) for b in(45,1370) for a in(-2265,-1880,-1486,-1090,-707)]):head(f'se_{i}',g,a,b,0.)
 for i,x in enumerate((-2310,-662)): # flange to the cabinet
  s=-1 if i<1 else 1
  with thin_(f'flange{i}',FRONT,'flange'):box('f','sheet',FRONT,rect(*sorted((x,x+s*42)),1163,2464),5.,13.)
#---- small things on the walls
def door(k,f,a,b):
 "Cream access door: shallow box, leaf on top, two latches and two hinges. a, b: its lower left corner."
 g=f.at(a,b)
 with part(f'dbox{k}',share='dbox'):box('b','door',g,rect(0,491,0,831),5.,34.,2.,deep=True)
 with thin_(f'leaf{k}',g,'leaf'):q=rounded([(9,9),(482,9),(482,822),(9,822)],[12]*4,3) if lod<1 else np.vstack([square([(9,9),(482,9),(482,822),(9,822)])]);box('l','door',g,q,33.,44.,2.)
 for i,z in enumerate((190,640)):
  with part(f'latch{k}{i}',share='latch',face=g.z if lod>1 else None):
   if lod>1:q=circle(17,n=4)[:-1];poly('l_t','zinc',on(g.at(440,z),q,47.),q)
   else:turn('l','zinc',[(17,43),(17,48),(14,50),(0,50)],g.at(440,z),16,tol=.6)
  with thin_(f'slot{k}{i}',g,'slot'):box('s','zinc',g.at(440,z),rect(-3.5,3.5,-13,13),49.,56.)
  with part(f'pin{k}{i}',share='pin',face=g.z if lod>1 else None):
   if lod>1:q=rect(-6,8,-40,40)[:-1];poly('p_t','zinc',on(g.at(3,z),q,46.),q)
   else:turn('p','zinc',[(0,-40),(8,-40),(8,40),(0,40)],Fr(tuple(g(3,z,40)),tuple(g.x),tuple(-g.z)),12,tol=.6)
def small():
 door(0,LEFT,-757,1123);door(1,BACK,421,1123)
 with part('cover0'):box('c','sheet',BACK,rect(-604,118,1386,2204),5.,107.,5.,deep=True)
 for i,(a,b) in enumerate([(a,b) for a in(-574,88) for b in(1416,1795,2174)]):head(f'sc_{i}',BACK,a,b,106.5)
 with thin_('cover1',LEFT):box('c','sheet',LEFT,rect(3147,3255,1386,2204),5.,17.,2.)
 for i,b in enumerate((1416,2174)):head(f'sd_{i}',LEFT,3201,b,16.5)
 # switch box with its pipe down to the roof
 g=BACK.at(270,1500)
 with part('switch'):box('s','zinc',g,rect(-80,80,-110,110),5.,96.,4.,deep=True)
 with part('lever'):box('l','trim',Fr(tuple(g(80,20,50)),tuple(-g.z),UP),rect(-12,12,-14,70),-2.,16.,2.)
 with part('pipe'):n=(20,8,4,3)[lod];along('p','zinc',circle(17.,n=n),np.array([g(-30,-108,52),g(-30,-1500,52)]),g.x,least=(2,n+1),tol=.3)
 for i,b in enumerate((-300,)):
  with thin_('clip',g):box('c','zinc',g.at(-30,b),rect(-46,46,-14,14),7.,73.)
#---- elbow
def elbow():
 "Round duct from one inner wall to the other: four mitred bends, a raised seam at each, a clamp and a wall plate at both ends."
 r=330.;R_=905.;C=A(-1323,1352,1868);d=pi/8;K=[C+A(-R_,1087-1352-.3,0)]+[C+R_/cos(d/2)*A(-cos(t),sin(t),0) for t in(np.arange(4)+.5)*d]+[C+A(1153*-1+1323+.3,R_,0)];K=np.array(K);n=60;sec=circle(r,n=n)
 sc=[*range(0,61,(1,2,5,15)[lod])]
 def e(i,q,o=0.):
  a=unit(K[i]-K[i-1]) if i else unit(K[1]-K[0]);b=unit(K[i+1]-K[i]) if i<5 else a;t=unit(a+b);w=unit(np.cross(UP,t));return np.stack([K[i]+t*o+UP*q*cos(x)+w*q*sin(x)/(a@t) for x in np.linspace(0,2*pi,n+1)])
 with part('elbow'):sheet('e','zinc',np.array([e(i,r) for i in range(6)]),even=True,dens=1.1,least=(6,7),rows=range(6),cols=sc)
 for i in range(1,5):
  with part(f'gore{i}',share='gore'):sheet('g','zinc',np.array([e(i,r-3,-9.),e(i,r+8),e(i,r-3,9.)]),grain='u',even=True,least=(2,7),rows=range(3 if lod<3 else 2),cols=sc)
 for i,(p,z) in enumerate(((K[0]+A(0,.3,0),A(0,1,0)),(K[-1]-A(.3,0,0),A(-1,0,0)))):
  f=Fr(tuple(p),tuple(np.cross(UP,z)),UP)
  with thin_(f'wall{i}',f,'wallp'):box('w','zinc',f,rect(-400,400,-400,400),8.,20.,2.)
  with part(f'band{i}',share='band',face=None):sheet('b','trim',np.array([np.stack([f((r+q)*cos(x),(r+q)*sin(x),c) for x in np.linspace(0,2*pi,n+1)]) for q,c in((9,19),(9,119),(-3,120))]),grain='u',even=True,least=(2,7),rows=range(3) if lod<3 else [0,2],cols=sc)
  for j,(a,b) in enumerate([(a,b) for a in(-368,368) for b in(-368,368)]):head(f'sw_{i}{j}',f,a,b,19.5)
def model():
 curb();case();panels();seams();field();lid();hood();endbox();small();elbow()
