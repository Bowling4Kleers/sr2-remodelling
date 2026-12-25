"""Steel coal cart of the prison's coal tunnel: a riveted tub with thick double walls, a heap of dark crushed stone with three loose stones, four small fixed castors. Millimetres, x right, y along the track, z up, wheels on 0.
Outline, slopes, off-center sole, heap heights, stones and castors are the old model's. New: rim and ledge bands, corner angles and seam straps with rivets, all inside the old outline; round wheels, axles, bracket feet; real crushed stone."""
PIECE=10000
F0,F1=515.,1234. # foot and top of the leaning plates, which lie 8 behind both bands
def wall(z):
 "Plate face at height z: x, far y, near y."
 f=(z-F0)/(F1-F0);return 842.+215.*f,1049.+179.*f,-936.-292.*f
def loop(hx,y0,y1,z,r=6.):
 "Four sides, each from the middle of one rounded corner to the middle of the next."
 a=r*.29289;o=[]
 for (sx,sy),(tx,ty) in(((1,-1),(1,1)),((1,1),(-1,1)),((-1,1),(-1,-1)),((-1,-1),(1,-1))):
  q=[]
  for i,(ux,uy) in enumerate(((sx,sy),(tx,ty))):
   X,Y=ux*hx,(y1 if uy>0 else y0);m=(X-ux*a,Y-uy*a,z);e=(X,Y-uy*r,z) if sx==tx else(X-ux*r,Y,z);q+=[m,e] if i==0 else[e,m]
  o.append(np.array(q,float))
 return o
def tub():
 L=[(670,-680,793,147),(842,-936,1049,365),(850,-944,1057,365),(850,-944,1057,515),(842,-936,1049,515),(1057,-1228,1228,1234),(1065,-1236,1236,1234),(1065,-1236,1236,1374),(1061,-1232,1232,1378.3),(999,-1170,1170,1378.3),(995,-1166,1166,1374),(741.5,-874.,955.,600)]
 R_=[loop(*q) for q in L]
 Z=(('pan',0,1,.6),('lipa',1,2,.5),('ledge',2,3,1.),('lipb',3,4,.7),('side',4,5,1.),('lipc',5,6,.5),('rim',6,7,1.),('edge',7,8,1.),('top',8,9,1.),('edgein',9,10,1.),('inside',10,11,.95))
 with part('tub',orient=False):
  for nm,a,b,d in Z:
   for k in range(4):
    P=np.array([R_[a][k],R_[b][k]]);t=1-k%2;n=k%2;h=float(np.hypot(P[1,1,2]-P[0,1,2],P[1,1,n]-P[0,1,n]));F=np.zeros((2,4,2));F[...,0]=P[...,t]*(1 if k in(0,3) else -1);F[1,:,1]=h
    sheet(f'{nm}{k}','plate',P,tol=.001,rows=[0,1],cols=[0,1,2,3] if lod<2 else [0,3],flat=F,dens=d)
 c=np.concatenate([q[:-1] for q in R_[0]]) if lod<2 else np.array([q[0] for q in R_[0]])
 with part('sole',face=A(0,0,-1)):poly('p','plate',c,c[:,:2],dens=.45)
O=6. # thickness of angles and straps
def angle(i,sx,sy):
 q=[(0,-62),(O-1.5,-62),(O,-60.5),(O,0),(O*.707,O*.707),(0,O),(-60.5,O),(-62,O-1.5),(-62,0)] if lod<2 else [(0,-62),(O,-62),(O,O),(-62,O),(-62,0)]
 if lod==1:q=[(0,-62),(O,-62),(O,0),(0,O),(-62,O),(-62,0)]
 if sx*sy<0:q=q[::-1]
 rows=[]
 for z in(F0,F1):
  X,Y1,Y0=wall(z);rows.append([(sx*X+sx*a,(Y1 if sy>0 else Y0)+sy*b,z) for a,b in q])
 with part(f'angle{i}',orient=False):sheet('a','plate',np.array(rows),tol=.001,rows=[0,1],cols=list(range(len(q))),even=True)
SIDES=((1,0),(0,1),(-1,0),(0,-1))
def face(k,z,c,o):
 "Point on side k at height z: c along the side, o in front of the plate."
 X,Y1,Y0=wall(z);N=SIDES[k];return A(N[0]*(X+o),c,z) if k%2==0 else A(c,(Y1 if k==1 else Y0)+N[1]*o,z)
def mid(k,z):return 56.5*(1-(z-F0)/(F1-F0)) if k%2==0 else 0.
def strap(k):
 q=[(-46,0),(-46,O-1.5),(-44.5,O),(44.5,O),(46,O-1.5),(46,0)] if lod<1 else [(-46,0),(-46,O),(46,O),(46,0)]
 s=1 if k in(0,3) else -1
 with part(f'strap{k}',orient=False):sheet('s','plate',np.array([[face(k,z,mid(k,z)+s*c,o) for c,o in q] for z in(F0,F1)]),tol=.001,rows=[0,1],cols=list(range(len(q))),even=True)
def stud(name,o,N,up):
 "Button head rivet."
 T=np.cross(A(0,0,1),N);f=Fr(tuple(o),tuple(T),tuple(unit(A(*up))));q=[(12.5,-.5),(8.8,6.6),(0,9.)]
 with part(name,2,share='stud',face=f.z):
  if lod>1:c=circle(11.5,n=4)[:-1];poly('flat','stud',f(c[:,0],c[:,1],.5),c,dens=1.5)
  else:turn('r','stud',q,f,n=12 if lod<1 else 8,shape=lambda t,r:1.,dens=1.5)
def studs():
 for k in range(4):
  N=A(*SIDES[k],0);d=face(k,F1,0,0)-face(k,F0,0,0);up=(N[0]*abs(d[0]),N[1]*abs(d[1]),F1-F0)
  for j,z in enumerate(np.linspace(580,1170,5)):
   X,Y1,Y0=wall(z);a,b=(Y0,Y1) if k%2==0 else(-X,X)
   for m,c in enumerate((a+36,b-36,mid(k,z)-28,mid(k,z)+28)):stud(f'seam{k}{j}{m}',face(k,z,c,O),N,up)
  for j,c in enumerate(np.linspace(-1150,1150,8) if k%2==0 else np.linspace(-980,980,7)):stud(f'rimstud{k}{j}',(A(N[0]*1065,c,1306) if k%2==0 else A(c,N[1]*1236,1306)),N,(0,0,1))
  for j,c in enumerate(np.linspace(-870,983,5) if k%2==0 else np.linspace(-780,780,5)):stud(f'ledgestud{k}{j}',(A(N[0]*850,c,440) if k%2==0 else A(c,1057. if k==1 else -944.,440)),N,(0,0,1))
HEAP=[[-786,-975,622],[-786,-730,622],[-786,-485,622],[-786,-240,622],[-786,6,622],[-786,251,622],[-786,496,622],[-786,741,622],[-786,987,622],[-662,-250,680],[-621,730,701],[-590,240,642],[-551,-740,665],[-424,-11,947],[-396,-501,740],[-394,-975,622],[-393,480,772],[-394,986,622],[-269,-223,974],[-229,758,630],[-197,267,879],[-158,-714,838],[-31,-24,1079],[-1,-975,622],[-3,-515,890],[0,466,912],[-1,986,622],[123,-308,1045],[164,674,764],[195,183,1024],[235,-798,777],[361,60,1048],[392,-975,622],[390,-431,1037],[393,551,830],[392,986,622],[516,-198,861],[556,782,666],[588,292,768],[628,-688,648],[784,-975,622],[784,-730,622],[784,-485,622],[784,-240,622],[784,6,622],[784,251,622],[784,496,622],[784,741,622],[784,986,622]]
def heap(x,y,_c={}):
 "Smooth surface through the old model's heap points."
 P=np.array(HEAP,float);U=lambda r:r*r*np.log(r+1e-9)
 if 'w' not in _c:
  p=P[:,:2]/500.;n=len(p);K=U(np.linalg.norm(p[:,None]-p[None],axis=2))+.02*np.eye(n);Q=np.c_[np.ones(n),p];M=np.block([[K,Q],[Q.T,np.zeros((3,3))]]);_c['w']=np.linalg.solve(M,np.r_[P[:,2],0,0,0])
 w=_c['w'];x,y=np.asarray(x,float)/500.,np.asarray(y,float)/500.;r=np.sqrt((x[...,None]-P[:,0]/500.)**2+(y[...,None]-P[:,1]/500.)**2);return (U(r)*w[:-3]).sum(-1)+w[-3]+w[-2]*x+w[-1]*y
def grid():
 nx,ny=20,24;x,y=np.meshgrid(np.linspace(-786,784,nx+1),np.linspace(-975,987,ny+1));g=np.random.default_rng(5);inn=np.zeros(x.shape,bool);inn[2:-2,2:-2]=True
 z=np.maximum(heap(x,y),612.)+np.where(inn,g.normal(0,6.,x.shape),0);jx=np.where(inn,g.uniform(-14,14,x.shape),0);jy=np.where(inn,g.uniform(-14,14,x.shape),0);return x+jx,y+jy,z
def ground(x,y):
 "Height of this level's own load surface."
 s=(1,2,2,4)[lod];X,Y,Z=(q[::s,::s] for q in grid());d=np.hypot(X-x,Y-y).ravel();k=np.argsort(d)[:4];w=1/(d[k]+1);return float((Z.ravel()[k]*w).sum()/w.sum())
def load():
 x,y,z=grid();ny,nx=x.shape[0]-1,x.shape[1]-1;s=(1,2,2,4)[lod]
 with part('load',orient=False):sheet('h','coal',np.stack([x,y,z],2),tol=.001,rows=list(range(0,ny+1,s)),cols=list(range(0,nx+1,s)),flat=np.stack([x,y],2),mat='Load')
def rock(name,c,h,seed,m,upto=3):
 "Broken stone: a block cut by m flat planes, every face its own flat piece, box c plus and minus h."
 g=np.random.default_rng(seed);k=np.arange(m)+.5;t=np.arccos(1-2*k/m);a=k*2.39996+g.uniform(-.35,.35,m);N=np.stack([np.sin(t)*np.cos(a),np.sin(t)*np.sin(a),np.cos(t)],1);d=g.uniform(.72,1.,m);F=[]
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
  if len(p)>2:F.append(np.array(p))
 R=np.concatenate(F);lo,hi=R.min(0),R.max(0)
 with part(name,upto):
  for i,p in enumerate(F):
   P=A(*c)+((p-(lo+hi)/2)/((hi-lo)/2))*A(*h);n=unit(np.cross(P[1]-P[0],P[2]-P[0]));u=unit(P[1]-P[0]);v=np.cross(n,u);poly(f'f{i}','rock',P,np.stack([(P-P[0])@u,(P-P[0])@v],1),dens=1.3,mat='Load')
def rocks():
 rock('stonea',(-124.6,-145.4,1027.6),(80.8,86.2,54.2),3,15);rock('stoneb',(-292.2,279.,832.4),(42.5,45.2,33.3),8,12);rock('stonec',(-661.5,-384.8,684.),(44.9,47.3,31.),14,12)
 for i,(x,y,r) in enumerate(((210,-420,38),(330,250,34),(-420,-250,30),(60,560,36),(-90,130,28),(480,-150,32))):rock(f'chip{i}',(x,y,ground(x,y)+r*(.15 if lod<2 else -.15)),(r,r*.86,r*.68),20+i,9,2)
def castor(i,sx,yc):
 x0=sx*414.;W=Fr((x0,yc,48.9),(0,1,0),(0,0,1)) # along the axle: +x
 with part(f'foot{i}',share='foot'):plate('p','iron',rounded([(-61.7,-49.4),(61.7,-49.4),(61.7,49.4),(-61.7,49.4)],(6,6,6,6),(3,2,1,1)[lod]),9.,Fr((x0,yc,138.4)),1.2)
 c=[(-44.,89.9),(-30.,55.),(-30.,-22.9),(30.,-22.9),(30.,55.),(44.,89.9)]
 for s in(-1,1):
  f=Fr((x0+s*22.6,yc,48.9),(0,s,0),(0,0,1))
  with part(f'cheek{i}{"ab"[s>0]}',share='cheek'):plate('c','iron',rounded(c,(1,14,22,22,14,1),(4,2,1,1)[lod]),20.5,f,1.4)
 with part(f'wheel{i}',share='wheel'):turn('w','iron',[(0,-22.4),(20,-22.4),(45.5,-19),(48.9,-15.5),(48.9,15.5),(45.5,19),(20,22.4),(0,22.4)],W,n=24,shape=lambda t,r:1.)
 with part(f'axle{i}',share='axle'):turn('a','iron',[(0,-46.5),(14,-46.5),(17,-43.6),(17,43.6),(14,46.5),(0,46.5)],W,n=16,shape=lambda t,r:1.)
def model():
 tub()
 for i,(sx,sy) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):angle(i,sx,sy)
 for k in range(4):strap(k)
 studs();load();rocks()
 for i,(sx,y) in enumerate(((-1,-441.3),(-1,552.3),(1,-441.3),(1,552.3))):castor(i,sx,y)
