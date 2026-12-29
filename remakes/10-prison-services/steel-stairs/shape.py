"""Wide steel pan stair of the prison hall: 19 steps of blue-gray steel with concrete filled treads, two channel beams, closed underside, one thick round hand rail on seven flat posts at the left side. Millimetres, z up, floor 0, middle of the box at x 0 and y 0, climbing along +x.
Size, beams, steps, posts and rail as on the old model (its uneven steps are evened out by up to 18 mm). The plan's checker plate treads and open underside are wrong: the old treads are concrete and a flat plate closes the stair below. New: rounded ribbed nosings with the concrete 3 mm lower, real channels with end plates, bolts of the hidden step angles, foot plates with gussets, post shoes, straps under the seams of the bottom plate, round rail with bent ends."""
PIECE=20000
RUN,RISE,X0,Z0=336.7,201.76,-3288.,386.2 # riser face and tread height of the lowest step
N=19;MID,HALF=8.75,1290.25 # inner faces of the beams at MID-HALF and MID+HALF
SL=3874./6461.;XA,XB=-3309.,3152.;UPX,UPZ=cos(np.arctan(SL)),sin(np.arctan(SL))
H_,WIDE=408.*UPX,129.
beam=lambda x:SL*(np.asarray(x,float)-XA) # lower edge of the beams
soff=lambda x:59+SL*(np.asarray(x,float)+3322.)
inner=lambda s:MID+s*HALF
def xyz(x,y,z):return np.stack(np.broadcast_arrays(np.asarray(x,float),np.asarray(y,float),np.asarray(z,float)),-1)
ORDER=sorted(range(N),key=lambda i:abs(i-9)) # paint is baked on the ones in the middle
KIND='acbdabdcadbcabdcbda'
Y0,Y1=MID-HALF-1,MID+HALF+1;WY=Y1-Y0
def steps():
 r=9.;a=[radians(t) for t in(0,30,60,90)];pr=np.array([(0,-RISE-6),(0,-r)]+[(r-r*cos(t),-r+r*sin(t)) for t in a[1:]]+[(55,0),(56.5,-1.5),(56.5,-6)]);k=[list(range(8)),[0,1,2,4,5,7],[0,4,5],[0,4,5]][lod]
 if lod>1:pr[4]=(0,0)
 s=np.r_[0,np.hypot(*np.diff(pr,axis=0).T).cumsum()]
 for i in ORDER:
  x,z=X0+RUN*i,Z0+RISE*i;f=f'step{i:02d}'
  with part(f,share='step'+KIND[i],face=A(-.5,0,1)):
   P=np.stack([xyz(x+pr[:,0],y,z+pr[:,1]) for y in(Y0,Y1)],1);sheet('r','riser',P,rows=k,cols=[0,1],flat=np.stack([np.tile([0,WY],(8,1)),np.repeat(s[:,None],2,1)],-1),mat='Step')
   u,h=53.,-3.;q=np.array([(u,Y0),(RUN+3,Y0),(RUN+3,Y1),(u,Y1)]);poly('t','tread',xyz(x+q[:,0],q[:,1],z+h),np.stack([q[:,1]-Y0,q[:,0]],1)*(-1,1),mat='Step')
def slab(name,kind,x0,x1,z0,z1,faces,mat='Frame',dens=1.):
 "Upright plate across the flight; faces: f front, b back, t top, u under."
 y=(Y0,Y1);l=WY
 for n,a,b in(('f',(x0,z0),(x0,z1)),('t',(x0,z1),(x1,z1)),('b',(x1,z1),(x1,z0)),('u',(x1,z0),(x0,z0))):
  if n in faces:d=float(np.hypot(b[0]-a[0],b[1]-a[1]));sheet(n,kind,np.array([[(p[0],v,p[1]) for v in y] for p in(a,b)]),rows=[0,1],cols=[0,1],flat=np.array([[(0,0),(l,0)],[(0,d),(l,d)]],float),mat=mat,dens=dens)
def closing():
 "Kick plate of the lowest step and end plate at the top."
 with part('kick',face=A(-1,0,.1) if lod>1 else None):slab('kick','kick',X0-6,X0+1,70.,Z0-RISE+8,'ftbu' if lod<2 else 'f')
 e=X0+RUN*N
 with part('head',face=A(1,0,.1)):slab('head','kick',e,e+6,float(soff(e+6))-6,Z0+RISE*(N-1),'tbu' if lod<2 else 'tb')
SEAM=[X0-1,X0+RUN*4.75,X0+RUN*9.5,X0+RUN*14.25,X0+RUN*N+2]
def under():
 for j in(1,2,0,3):
  x0,x1=SEAM[j],SEAM[j+1];q=np.array([(x0,Y1),(x1,Y1),(x1,Y0),(x0,Y0)]);d=.0 if j%2 else 1.
  with part(f'pan{j}',share='pan'+'ab'[j%2],face=A(UPZ,0,-UPX)):poly('p','under',xyz(q[:,0],q[:,1],soff(q[:,0])+d),np.stack([(q[:,0]-x0)/UPX,q[:,1]-Y0],1),mat='Step',dens=.5)
 for j in(2,1,3):
  x=SEAM[j];t=[(-32,1),(-32,-8),(32,-8),(32,1)]
  with part(f'strap{j}',2,share='strap',face=A(UPZ,0,-UPX)):
   P=np.array([[(x+a*UPX+b*-UPZ,y,float(soff(x))+a*UPZ+b*UPX) for y in(Y1,Y0)] for a,b in t]);sheet('s','strap',P,rows=range(4) if lod<2 else [1,2],cols=[0,1],flat=np.array([[(0,v),(WY,v)] for v in(0,9,73,82)],float))
def hexbolt(name,share,fr,w,h):
 "Hexagon head; one flat face from the second level on."
 stamp_(name,fr,w*.62,'dark');t=np.arange(7)*pi/3+pi/6;q=np.stack([np.cos(t),np.sin(t)],1)*w/2/cos(pi/6)
 with part(name,2,share=share,orient=lod<1,face=fr.z):
  if lod<1:
   c=q*.86;R=np.array([fr(q[:,0],q[:,1],-.4),fr(q[:,0],q[:,1],h-1.6),fr(c[:,0],c[:,1],h)]);sheet('s','bolt',R,tol=.001,rows=[0,1,2],cols=range(7),even=True,dens=1.2);poly('t','bolt',fr(c[:6,0],c[:6,1],h),c[:6],dens=1.2)
  else:n=[range(6),[0,1,3,4]][lod>1];poly('t','bolt',fr(q[n,0],q[n,1],.8),q[n]*.86,dens=1.2)
def beams():
 T,t,b,r=14.,10.,2.,9.;W_=WIDE
 q=[(b,0),(H_-b,0),(H_,b),(H_,W_-b),(H_-b,W_),(H_-T,W_)]+[(H_-T-r+r*cos(a),t+r-r*sin(a)) for a in(0,pi/6,pi/3,pi/2)]+[(T+r-r*sin(a),t+r-r*cos(a)) for a in(0,pi/6,pi/3,pi/2)]+[(T,W_),(b,W_),(0,W_-b),(0,b)]
 c=[list(range(18)),[0,1,3,5,6,9,10,13,14,16],[0,1,4,5,7,12,14,15],[0,1,4,7,12,15]][lod];q=np.array(q+q[:1],float)
 if lod:
  for i,v in((0,(0,0)),(1,(H_,0)),(3,(H_,W_)),(4,(H_,W_)),(15,(0,W_)),(16,(0,W_)),(18,(0,0))):q[i]=v
 if lod>1:q[7]=(H_-T,t);q[12]=(T,t)
 c=c+[18];per=np.r_[0,np.hypot(*np.diff(q,axis=0).T).cumsum()];xa,xb=XA+6,XB-6;E=np.linspace(xa,xb,4)
 for s in(1,-1):
  G=[xyz(np.full(19,x),inner(s)+s*q[:,1],beam(x)+q[:,0]/UPX) for x in E]
  for k in(1,2):G[k]=G[k]-A(-UPZ,0,UPX)*2. # the long bars hang through by 2 mm
  with part('beam'+"rl"[s>0]):
   for j in range(3):
    P=np.array(G[j:j+2]);al=P[...,0]*UPX+P[...,2]*UPZ;sheet(f'b{j}','beam',P,rows=[0,1],cols=c,flat=np.stack([np.tile(per,(2,1)),al],-1))
  for n,x,d in(('lo',XA,1),('hi',XB,-1)): # end plates, upright
   if 1:
    z=float(beam(x));y=inner(s);a,b=(0.,414.) if d>0 else (-6.,408.);k=np.array([(-1.,a),(WIDE+1.,a),(WIDE+1.,b),(-1.,b)]);at=lambda x_,k:xyz(np.full(len(k),x_),y+s*k[:,0],z+k[:,1])
    with part(f'back{n}{"rl"[s>0]}',face=A(d,0,0)):poly('i','plate',at(x+d*10,k),k*(s*d,1))
    with part(f'end{n}{"rl"[s>0]}',face=A(-d,0,0)):
     poly('o','plate',at(x,k),k*(s*-d,1))
     if lod>1:continue
     k5=np.vstack([k,k[:1]]);w=np.r_[0,np.hypot(*np.diff(k5,axis=0).T).cumsum()];sheet('e','plate',np.array([at(x+d*v,k5) for v in(0,10)]),tol=.001,rows=[0,1],cols=range(5),flat=np.stack([np.tile(w,(2,1)),np.repeat([[0.],[10.]],5,1)],-1))
 for i in ORDER:
  for s in(1,-1):
   for j,u in enumerate((95.,235.)):hexbolt(f'wbolt{i:02d}{"rl"[s>0]}{j}',f'wbolt{j}',Fr((X0+RUN*i+u,inner(s)+s*10.,Z0+RISE*i-48.),(-s,0,0),(0,0,1)),27.,13.)
def box(P0,P1,names,kind,fr):
 "Plain box in a frame; names: which faces, by outward axis."
 (a,b,c),(d,e,f)=P0,P1
 S=dict(X=[(d,b,c),(d,e,c),(d,e,f),(d,b,f)],x=[(a,e,c),(a,b,c),(a,b,f),(a,e,f)],Y=[(d,e,c),(a,e,c),(a,e,f),(d,e,f)],y=[(a,b,c),(d,b,c),(d,b,f),(a,b,f)],Z=[(a,b,f),(d,b,f),(d,e,f),(a,e,f)],z=[(a,e,c),(d,e,c),(d,b,c),(a,b,c)])
 for n in names:
  k=np.array(S[n],float);u,v=k[1]-k[0],k[3]-k[0];l,h=np.linalg.norm(u),np.linalg.norm(v);poly(dict(X='px',x='mx',Y='py',y='my',Z='pz',z='mz')[n],kind,fr(k[:,0],k[:,1],k[:,2]),np.array([(0,0),(l,0),(l,h),(0,h)]))
def feet():
 for s in(1,-1):
  n="rl"[s>0];y=inner(s);a,b=sorted((y+s*2,y+s*(WIDE-2)));x0,x1=XA+4,XA+196
  with part('foot'+n,2):box((x0,a,0),(x1,b,12),'xXyYZz','foot',W)
  c=y+s*64.
  with part('gusset'+n,1):
   g=np.array([(XA+20,12.),(x1-6,12.),(x1-6,float(beam(x1-6))+3)]);
   for m,d in(('a',-5),('b',5)):poly(m,'foot',xyz(g[:,0],c+d,g[:,1]),g*(1 if d<0 else -1,1))
   sheet('e','foot',np.array([[(x1-6,c+d,z) for d in(-5,5)] for z in g[1:,1]]),rows=[0,1],cols=[0,1],flat=np.array([[(0,z),(10,z)] for z in g[1:,1]]))
  for j,d in enumerate((-36.,36.)):hexbolt(f'anchor{n}{j}','anchor',Fr((x1-42,c+d,12.),(1,0,0),(0,1,0)),30.,15.)
POSTX=[-3263.,-2261.,-1259.,-257.,745.,1747.,2749.];POSTY=-1303.;RAILY=-1296.;RR=40.
railz=lambda x:1215.+(np.asarray(x,float)+3236.)*3861./6472.
def posts():
 for j in(3,2,4,1,5,0,6):
  x=POSTX[j];zb=float(beam(x))+408.;zt=float(railz(x))-RR*.8;h=zt-zb;k=2.5 if lod<1 else 0.;a,b=15.5,12.
  q=np.array([(-a+k,-b),(a-k,-b),(a,-b+k),(a,b-k),(a-k,b),(-a+k,b),(-a,b-k),(-a,-b+k),(-a+k,-b)] if lod<1 else [(-a,-b),(a,-b),(a,b),(-a,b),(-a,-b)],float);w=np.r_[0,np.hypot(*np.diff(q,axis=0).T).cumsum()]
  with part(f'post{j}',share='post'):sheet('p','post',np.array([xyz(x+q[:,0],POSTY+q[:,1],z) for z in(beam(x+q[:,0])+405,railz(x+q[:,0])-np.sqrt(RR**2-(q[:,1]-7)**2)/UPX+5)]),tol=.001,rows=[0,1],cols=range(len(q)),flat=np.stack([np.tile(w,(2,1)),np.repeat([[0.],[h+6]],len(q),1)],-1))
  F_=Fr((x,POSTY-3.,zb),(UPX,0,UPZ),(0,1,0))
  with part(f'shoe{j}',2,share='shoe',orient=lod<2,face=F_.z):box((-46,-25,-.5),(46,25,8),'xXyYZ' if lod<2 else 'Z','shoe',F_)
  for n,u in enumerate((-32.,32.)):hexbolt(f'pbolt{j}{n}','pbolt',F_.at(u,0,8.),19.,9.)
def rail():
 n=(32,12,8,6)[lod];m=(10,5,2,2)[lod];xe=3325.;R=70.;yo=RAILY-R;xs=xe-R # both ends bend to the wall
 a=np.linspace(0,pi/2,m+1);lo=[(-xs-R*cos(t),yo+R*sin(t)) for t in a];path=[(-xe,-1430.)]+lo;Z=float(railz(-3236)),float(railz(3236))
 L=[A(x,y,Z[0]) for x,y in path];U=[A(-x,y,Z[1]) for x,y in path][::-1]
 cut=[A(x,RAILY,float(Z[0]+(Z[1]-Z[0])*(x+xs)/(2*xs)))-A(0,.6,1.)*3 for x in(-xs/3,xs/3)]
 C=np.array(L+cut+U);D=np.zeros_like(C);D[1:-1]=[unit(unit(C[i+1]-C[i])+unit(C[i]-C[i-1])) for i in range(1,len(C)-1)];D[0]=unit(C[1]-C[0]);D[-1]=unit(C[-1]-C[-2])
 k={32:1,12:1.012,8:1.03,6:1.05}[n];th=np.linspace(0,2*pi,97);c=list(range(0,97,96//n));P=[]
 for o,d in zip(C,D):x=unit(np.cross(d,A(0,0,1)));y=np.cross(x,d);P.append(o+(np.outer(np.sin(th),x)+np.outer(-np.cos(th),y))*RR*k) # seam of the texture below
 P=np.array(P);e=len(L)-1
 with part('rail'):
  for j,(u,v) in enumerate(((0,e),(e,e+1),(e+1,e+2),(e+2,e+3),(e+3,len(C)-1))):sheet(f'p{j}','rail',P[u:v+1],tol=.001,rows=range(v-u+1),cols=c,even=True)
  for w,g,d in(('c0',P[0],D[0]),('c1',P[-1],-D[-1])):
   z=g[c[:-1]]-g.mean(0);x=unit(np.cross(d,A(0,0,1)));poly(w,'rail',g[c[:-1]],np.stack([z@x,z[:,2]],1))
def model():
 steps();closing();under();beams();feet();posts();rail()
