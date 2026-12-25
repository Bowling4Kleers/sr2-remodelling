"""Long steel stair flight (named scaffolding): 25 open treads of raised-pattern plate in a folded steel rim, two channel sides, one round pipe rail on nine posts at each side. Millimetres, z up, floor 0, middle of the box at x 0 and y 0, climbing along +x.
Every tread, its 5 degree lean, the sides, posts and rails have the old model's place and size. New: hollow folded treads, real channels with bolted angle clips below the front of every tread, round pipes on bolted foot plates, a splice in the middle of each side, foot angles with an anchor."""
PIECE=20000
RUN,RISE=404.92,234.55 # from tread to tread
X0,Z0=-4954.,89.5 # front lower edge of the lowest tread
LEAN=35./404.92 # the old treads rise a little to the back
TL,TH,TW=404.6,37.5,736.6 # tread length, height, half width
SL=5865./10123. # rise of the sides
UPX,UPZ=cos(np.arctan(SL)),sin(np.arctan(SL))
WEB=736. # inner face of the sides
POSTX=[-4884.,-3675.5,-2468.,-1260.,-52.,1186.,2424.,3662.,4809.]
RAILY=(-721.7,708.3);POSTY=(-716.,714.) # as on the old model, not quite even
RR,PR,PL=28.,19.,1318.
railz=lambda x:1285.5+(x+5169)*5990/10338.
PLATE=6.
def tr(i):
 "Place in tread i: x from its front edge, y across, z from its lower face; upright faces stay upright."
 return lambda x,y,z:np.stack(np.broadcast_arrays(X0+RUN*i+np.asarray(x,float),np.asarray(y,float),Z0+RISE*i+LEAN*np.asarray(x,float)+np.asarray(z,float)),-1)
KIND=['a','b','c','d'];POSTED=['p','q','r']
def variant(i):
 if i%3==0:return POSTED[(i//3)%3]
 n=i-i//3-1;return KIND[(n*3+(n//4))%4]
ORDER=sorted(range(25),key=lambda i:abs(i-12)) # the paint is baked on the ones in the middle of the flight
def treads():
 r=7.;a=[radians(t) for t in(0,22.5,45,67.5,90)]
 pr=np.array([(0,0)]+[(r-r*cos(t),TH-r+r*sin(t)) for t in a]+[(TL-r+r*sin(t),TH-r+r*cos(t)) for t in a]+[(TL,0)]);k=[list(range(12)),[0,1,5,6,10,11],[0,3,8,11],[0,3,8,11]][lod];s=np.r_[0,np.hypot(*np.diff(pr,axis=0).T).cumsum()]
 for i in ORDER:
  f=tr(i)
  with part(f'tread{i:02d}',share='tread'+variant(i)):
   P=np.stack([f(pr[:,0],y,pr[:,1]) for y in(-TW,TW)],1);sheet('top','tread',P,rows=k,cols=[0,1],flat=np.stack([np.tile([0,2*TW],(12,1)),np.repeat(s[:,None],2,1)],-1),mat='Tread')
   for n,y,d in(('e0',-TW,1),('e1',TW,-1)):q=pr[k];poly(n,'rim',f(q[:,0],y,q[:,1]),q*(d,1),mat='Tread',dens=.8)
   o=np.array([(0,-TW),(TL,-TW),(TL,TW),(0,TW)])
   if lod>1:poly('under','under',f(o[:,0],o[:,1],0),o,mat='Tread',dens=.5);continue
   g=np.array([(5,-TW+5),(TL-5,-TW+5),(TL-5,TW-5),(5,TW-5)]);poly('lip','rim',f(o[:,0],o[:,1],0),o,[(f(g[:,0],g[:,1],0),g)],mat='Tread',dens=.5);poly('under','under',f(g[:,0],g[:,1],TH-5),g,mat='Tread',dens=.5)
   for j in range(4):
    p,q=g[j],g[(j+1)%4];l=np.linalg.norm(q-p);w=np.array([p,q]);sheet(f'in{j}','rim',np.array([f(w[:,0],w[:,1],z) for z in(0,TH-5)]),rows=[0,1],cols=[0,1],flat=np.array([[(0,0),(l,0)],[(0,TH-5),(l,TH-5)]],float),mat='Tread',dens=.45)
def square_bolt(name,share,fr,w,h):
 "Square head with worn corners; one flat face from the second level on."
 stamp_(name,fr,w*.62,'dark');a=w/2;q=np.array([(-a,-a),(a,-a),(a,a),(-a,a),(-a,-a)])
 with part(name,2,share=share,orient=lod<1,face=fr.z):
  if lod<1:
   c=q*(1-2.4/a);R=np.array([fr(q[:,0],q[:,1],-.4),fr(q[:,0],q[:,1],h-1.8),fr(c[:,0],c[:,1],h)]);sheet('s','bolt',R,tol=.001,rows=[0,1,2],cols=range(5),even=True,dens=1.2);poly('t','bolt',fr(c[:4,0],c[:4,1],h),c[:4],dens=1.2)
  else:poly('t','bolt',fr(q[:4,0],q[:4,1],.6),q[:4],dens=1.2)
def out(s,x,z):return Fr((x,s*(WEB+6.),z),(-s*UPX,0,-s*UPZ),(0,0,1)) # on the outer face of a side's web, looking outward
def angle(P,y0,legs,t,x0,x1,f,s,names,foot=False):
 "Angle iron from x0 to x1: one leg on the side's web, the other flat below the tread (or on the floor). Faces nobody can see are left out."
 a,b=legs;sg=1 if foot else -1;L=[(0,b),(t,b),(t,t),(a,t),(a,0),(0,0)] # across from the web, along the web
 q=np.array(L,float);pt=lambda x,k:f(np.full(len(k),x),s*(WEB-k[:,0]),sg*k[:,1])
 if lod>1:q=np.array([(0,b),(a,0),(0,0)],float)
 m=len(q)-2;w=np.r_[0,np.hypot(*np.diff(q,axis=0).T).cumsum()]
 for j in range(m):sheet(f'l{j}' if lod<2 else 'l1','clip',np.array([pt(x,q[j:j+2]) for x in(x0,x1)]),rows=[0,1],cols=[0,1],flat=np.array([[(w[j],x),(w[j+1],x)] for x in(x0,x1)]))
 if foot: # the foot angle shows on all sides
  for n,k in(('back',[(0,0),(0,b)]),('sole',[(0,0),(a,0)])):k=np.array(k,float);l=float(np.ptp(k));sheet(n,'clip',np.array([pt(x,k) for x in(x0,x1)]),rows=[0,1],cols=[0,1],flat=np.array([[(0,x),(l,x)] for x in(x0,x1)]))
 for n,x,d in(('a',x0,1),('b',x1,-1)):poly(n,'clip',pt(x,q),q*(d,1))
def clips():
 for i in ORDER:
  f=tr(i)
  for s in(1,-1):
   if i:
    with part(f'clip{i:02d}{"rl"[s>0]}',2,share='clip'):angle(None,0,(40.,36.),5.,14.,106.,f,s,None)
   for j,x in enumerate((36.,85.)):square_bolt(f'tbolt{i:02d}{"rl"[s>0]}{j}',f'tbolt{j}',out(s,X0+RUN*i+x,Z0+RISE*i+LEAN*x-(19.5 if j else 20.)),18.,8.)
 fl=lambda x,y,z:np.stack(np.broadcast_arrays(np.asarray(x,float),np.asarray(y,float),np.asarray(z,float)),-1)
 for s in(1,-1):
  with part('foot'+"rl"[s>0],2):angle(None,0,(66.,86.),8.,-4950.,-4826.,fl,s,None,True)
  square_bolt('anchor'+"rl"[s>0],'anchor',Fr((-4888.,s*(WEB-40),8.)),26.,14.)
H_=152.5*UPX
def side():
 T,t,b,r=8.,6.,1.6,6. # flange and web thickness, soft edge, root
 q=[(b,0),(H_-b,0),(H_,b),(H_,26-b),(H_-b,26),(H_-T,26)]+[(H_-T-r+r*cos(a),t+r-r*sin(a)) for a in(0,pi/6,pi/3,pi/2)]+[(T+r-r*sin(a),t+r-r*cos(a)) for a in(0,pi/6,pi/3,pi/2)]+[(T,26),(b,26),(0,26-b),(0,b)]
 c=[list(range(18)),[0,1,4,5,6,9,10,13,14,15],[0,1,4,5,7,12,14,15],[0,1,4,15]][lod];q=np.array(q+q[:1],float);c=c+[18];per=np.r_[0,np.hypot(*np.diff(q,axis=0).T).cumsum()];E=[-4954.,-4954+10123/3.,-4954+20246/3.,5169.]
 for s in(1,-1):
  G=[np.stack([np.full(19,x),s*(WEB+q[:,1]),(x-X0)*SL+q[:,0]/UPX],1) for x in E] # upright cuts, as the old ends
  for k in(1,2):G[k]=G[k]-A(-UPZ,0,UPX)*2. # the long bars hang through by 2 mm
  with part('side'+"rl"[s>0]):
   for j in range(3):
    P=np.array(G[j:j+2]);al=P[...,0]*UPX+P[...,2]*UPZ;sheet(f'b{j}','side',P,rows=[0,1],cols=c,flat=np.stack([np.tile(per,(2,1)),al],-1))
   for n,k,d in(('e0',0,1),('e1',3,-1)):g=G[k][c[:-1]];poly(n,'side',g,np.stack([d*g[:,1],g[:,2]],1))
  fr=Fr((165.,s*(WEB+6.),(165.-X0)*SL+H_/2/UPX),(s*-UPX,0,s*-UPZ),(0,0,1))
  with part('splice'+"rl"[s>0],2):
   L=np.array([(-95,-46),(95,-46),(95,46),(-95,46),(-95,-46)],float);h=8.;I_=inset(L,1.6) if lod<1 else L;R=[(L,-.4)]+([(L,h-1.6)] if lod<1 else [])+[(I_,h)];sheet('w','clip',np.array([fr(k[:,0],k[:,1],z) for k,z in R]),tol=.001,rows=range(len(R)),cols=range(5),even=True);poly('t','clip',fr(I_[:4,0],I_[:4,1],h),I_[:4])
  for j,(x,y) in enumerate(((-66,-22),(-24,22),(24,-22),(66,22))):square_bolt(f'sbolt{"rl"[s>0]}{j}','sbolt',fr.at(x,y,8.),20.,9.)
def tube(name,kind,a,b,R,n,ends,pinch=False,cap=False,sag=0.):
 "Round pipe cut into lengths; ends: how the length is divided."
 a,b=A(*a),A(*b);t=unit(b-a);x=unit(A(0,1,0)-t*t[1]);y=np.cross(t,x);k={24:1,12:1.012,8:1.03,6:1.06,3:1.22}[n];th=np.linspace(0,2*pi,25)+(pi/6 if n==3 else 0);C=np.outer(np.cos(th),x)+np.outer(np.sin(th),y);c=list(range(0,25,24//n))
 for j,(u,v) in enumerate(zip(ends,ends[1:])):
  P=np.array([a+(b-a)*w+C*R*k-(A(0,.6,1.)*sag if 0<w<1 else 0) for w in(u,v)])
  if pinch:
   for r,e in((0,j==0),(1,j==len(ends)-2)):
    if e:P[r][c[1]]=P[r][c[2]]
  sheet(f'p{j}',kind,P,tol=.001,rows=[0,1],cols=c,even=True)
 if cap and not pinch:
  for m,w in(('c0',0),('c1',1)):z=(C*R*k)[c[:-1]];poly(m,kind,a+(b-a)*w+z,np.stack([z@x*(1 if w else -1),z@y],1))
def rails():
 for m,y in enumerate(RAILY):
  with part(f'rail{m}'):tube('r','rail',(-5166.,y,railz(-5166.)),(5166.,y,railz(5166.)),RR,(24,12,6,3)[lod],(0,1/3,2/3,1),lod>2,True,4.)
def posts():
 for j in(4,3,5,2,6,1,7,0,8):
  x=POSTX[j];i=int((x-X0)//RUN);f=tr(i);xl=x-X0-RUN*i;z=float(f(xl,0,TH)[2])
  for m,y in enumerate(POSTY):
   g='abc'[0 if xl<70.5 else 1 if xl<90 else 2]
   with part(f'post{j}{m}',share=f'post{g}{m}'):tube('p','post',(x,y,z-1.),(x,y,z-1.+PL),PR,(24,8,6,3)[lod],(0,1))
   s=1 if m else -1;c=s*716.3;q=np.array([(-46,-18.6),(46,-18.6),(46,18.6),(-46,18.6),(-46,-18.6)]);at=lambda k,h:f(xl+k[:,0],c+k[:,1],TH+h)
   with part(f'base{j}{m}',2,share='base',orient=lod<2,face=W.z):
    if lod<2:
     I_=inset(q,1.5) if lod<1 else q;R=[(q,-.4)]+([(q,PLATE-1.5)] if lod<1 else [])+[(I_,PLATE)];sheet('w','base',np.array([at(k,h) for k,h in R]),tol=.001,rows=range(len(R)),cols=range(5),even=True)
    else:I_=q
    poly('t','base',at(I_[:4],PLATE if lod<2 else 1.),I_[:4])
   if lod<3:
    F_=Fr(tuple(f(xl,c,TH+(PLATE if lod<2 else 1.))),(1,0,LEAN),(0,1,0))
    for n,u in enumerate((-34.,34.)):square_bolt(f'pbolt{j}{m}{n}','pbolt',F_.at(u,0,0),15.,7.)
def model():
 treads();clips();side();rails();posts()
