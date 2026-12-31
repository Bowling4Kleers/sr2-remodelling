"""Wide steel pan stair of the prison hall: 19 steps of blue-gray steel with concrete filled treads, two channel beams, closed underside, one thick round hand rail on seven flat posts at the left side. Millimetres, z up, floor 0, middle of the box at x 0 and y 0, climbing along +x.
Size, beams, steps, posts and rail as on the old model (its uneven steps are evened out by up to 18 mm). Steps after stair pan type 3C of Stair Components & Systems: riser leaning 1 in back to its foot, bent cap over its upper edge, starter riser with a 1-1/4 in foot, concrete struck off level in the pan. Channels closed with welded end plates, square posts welded to channel and rail, a flat plate welded below. No bolts: such stairs are welded."""
PIECE=20000
RUN,RISE,X0,Z0=336.7,201.76,-3288.,386.2 # riser face and tread height of the lowest step
N=19;MID,HALF=8.75,1319.25 # inner faces of the beams at MID-HALF and MID+HALF
SL=3874./6461.;XA,XB=-3309.,3152.;UPX,UPZ=cos(np.arctan(SL)),sin(np.arctan(SL))
H_,WIDE=350.,100. # channel UPN 350: 350 high, flanges 100 by 16, web 14
beam=lambda x:SL*(np.asarray(x,float)-XA) # lower edge of the beams
soff=lambda x:59+SL*(np.asarray(x,float)+3322.)
inner=lambda s:MID+s*HALF
def xyz(x,y,z):return np.stack(np.broadcast_arrays(np.asarray(x,float),np.asarray(y,float),np.asarray(z,float)),-1)
ORDER=sorted(range(N),key=lambda i:abs(i-9)) # paint is baked on the ones in the middle
KIND='ecbdabdcadbcabdcbda' # e = starter riser
Y0,Y1=MID-HALF-1,MID+HALF+1;WY=Y1-Y0
LEAN,CAP,LIP=25.4,62.,24. # type 3C: riser leans 1 in back, cap plate 62 wide with a lip 24 down
FOOT=31.75;XF=X0+27.6+FOOT # the starter riser's foot ends where the bottom plate begins
def profile(rise,foot):
 "Section of one riser with its cap, from the bottom up; the front of the nosing at 0,0."
 r,f=12.,np.arctan(LEAN/rise);k=LEAN/rise;a=[pi+f,radians(155),radians(120),pi/2];p=[(r+r*cos(t),-r+r*sin(t)) for t in a];l=(p[0][0]+(LIP+p[0][1])*k,-LIP);g=(l[0]+3,-LIP);b=g[0]+(rise-LIP)*k
 if foot:c=(b+8*(1-sin(f))/cos(f),-rise+8);low=[(b+FOOT,-rise)]+[(c[0]+8*cos(t),c[1]+8*sin(t)) for t in(1.5*pi,1.25*pi+f/2,pi+f)]
 else:low=[(b+6*k,-rise-6)]
 return np.array(low+[g,l]+p+[(CAP,0)]),len(low)
def steps():
 for i in ORDER:
  rise=RISE if i else Z0-float(soff(XF));pr,m=profile(rise,not i) # up to m: foot, m the riser's upper end under the cap, then the cap
  if lod:pr[m]=pr[m+1]
  if lod>2:pr[m+3]=(0,0)
  R=[list(range(m+1)),list(range(m+1)),[0,m],[0,m]][lod] if i else [[0,1,2,3,4],[0,1,3,4],[0,1,4],[0,1,4]][lod];C=[list(range(m,m+7)),list(range(m+1,m+7)),[m+1,m+2,m+4,m+5,m+6],[m+3,m+6]][lod]
  s=np.r_[0,np.hypot(*np.diff(pr,axis=0).T).cumsum()];P=lambda k:np.stack([xyz(X0+RUN*i+pr[k,0],y,Z0+RISE*i+pr[k,1]) for y in(Y0,Y1)],1);Q=R[:-1]+[m+3] if lod>2 else R;F=lambda k:np.stack([np.tile([0,WY],(len(k),1)),np.repeat(s[k][:,None],2,1)],-1)
  for n,k in(('step',R),('cap',C)):
   with part(f'{n}{i:02d}',share=n+KIND[i],face=A(-.5,0,1)):sheet('r',dict(step='riser',cap='cap')[n],P(Q if n=='step' else k),rows=list(range(len(k))),cols=[0,1],flat=F(k),mat='Step')
  with part(f'fill{i:02d}',share='fill'+KIND[i],face=A(0,0,1)):
   u,h,e=CAP-2,-.6,RUN+(29. if i<N-1 else 3.);q=np.array([(u,Y0),(e,Y0),(e,Y1),(u,Y1)]);poly('t','tread',xyz(X0+RUN*i+q[:,0],q[:,1],Z0+RISE*i+h),np.stack([q[:,1]-Y0,q[:,0]],1)*(-1,1),mat='Step')
def slab(name,kind,x0,x1,z0,z1,faces,mat='Frame',dens=1.):
 "Upright plate across the flight; faces: f front, b back, t top, u under."
 y=(Y0,Y1);l=WY
 for n,a,b in(('f',(x0,z0),(x0,z1)),('t',(x0,z1),(x1,z1)),('b',(x1,z1),(x1,z0)),('u',(x1,z0),(x0,z0))):
  if n in faces:d=float(np.hypot(b[0]-a[0],b[1]-a[1]));sheet(n,kind,np.array([[(p[0],v,p[1]) for v in y] for p in(a,b)]),rows=[0,1],cols=[0,1],flat=np.array([[(0,0),(l,0)],[(0,d),(l,d)]],float),mat=mat,dens=dens)
def closing():
 "End plate at the top; the starter riser closes the foot."
 e=X0+RUN*N
 with part('head',face=A(1,0,.1)):slab('head','kick',e,e+6,float(soff(e+6))-6,Z0+RISE*(N-1),'tbu' if lod<2 else 'tb')
SEAM=[XF,X0+RUN*4.75,X0+RUN*9.5,X0+RUN*14.25,X0+RUN*N+2]
def under():
 for j in(1,2,0,3):
  x0,x1=SEAM[j],SEAM[j+1];q=np.array([(x0,Y1),(x1,Y1),(x1,Y0),(x0,Y0)])
  with part(f'pan{j}',share='pan'+'ab'[j%2],face=A(UPZ,0,-UPX)):poly('p','under',xyz(q[:,0],q[:,1],soff(q[:,0])),np.stack([(q[:,0]-x0)/UPX,q[:,1]-Y0],1),mat='Step',dens=.5)
def beams():
 T,t,b,r=16.,14.,2.,16.;W_=WIDE
 q=[(b,0),(H_-b,0),(H_,b),(H_,W_-b),(H_-b,W_),(H_-T,W_)]+[(H_-T-r+r*cos(a),t+r-r*sin(a)) for a in(0,pi/6,pi/3,pi/2)]+[(T+r-r*sin(a),t+r-r*cos(a)) for a in(0,pi/6,pi/3,pi/2)]+[(T,W_),(b,W_),(0,W_-b),(0,b)]
 c=[list(range(18)),[0,1,3,5,6,9,10,13,14,16],[0,1,4,5,7,12,14,15],[0,1,4,7,12,15]][lod];q=np.array(q+q[:1],float)
 if lod:
  for i,v in((0,(0,0)),(1,(H_,0)),(3,(H_,W_)),(4,(H_,W_)),(15,(0,W_)),(16,(0,W_)),(18,(0,0))):q[i]=v
 if lod>1:q[7]=(H_-T,t);q[12]=(T,t)
 c=c+[18];per=np.r_[0,np.hypot(*np.diff(q,axis=0).T).cumsum()];xa,xb=XA,XB;E=np.linspace(xa,xb,4)
 for s in(1,-1):
  G=[xyz(np.full(19,x),inner(s)+s*q[:,1],beam(x)+q[:,0]/UPX) for x in E]
  for k in(1,2):G[k]=G[k]-A(-UPZ,0,UPX)*2. # the long bars hang through by 2 mm
  with part('beam'+"rl"[s>0]):
   for j in range(3):
    P=np.array(G[j:j+2]);al=P[...,0]*UPX+P[...,2]*UPZ;sheet(f'b{j}','beam',P,rows=[0,1],cols=c,flat=np.stack([np.tile(per,(2,1)),al],-1))
  for n,x,d in(('lo',XA,1),('hi',XB,-1)): # ends cut upright: the section shows, a plate is welded in between the flanges
   z=float(beam(x));y=inner(s);k=q[c[:-1]]
   if lod<2:
    with part('beam'+"rl"[s>0]):poly('e'+n,'cut',xyz(np.full(len(k),x),y+s*k[:,1],z+k[:,0]/UPX),k[:,::-1]*(s*-d,1))
   a,b,g,h=(t-1,W_-1,(T-1)/UPX,(H_-T+1)/UPX) if lod<2 else (0,W_,0,H_/UPX);g,h=(g-8*(d<0),h+8*(d>0)) if lod<2 else (g,h);k=np.array([(a,g),(b,g),(b,h),(a,h)]);at=lambda x_,k:xyz(np.full(len(k),x_),y+s*k[:,0],z+k[:,1])
   for m,o,e in(('end',4. if lod<2 else 0.,-d),('back',12.,d)):
    with part(f'{m}{n}{"rl"[s>0]}',face=A(e,0,0) if lod>1 else None):
     poly('o','plate',at(x+d*o,k),k*(s*e,1))
     if m=='back' and lod<2:poly('e','plate',xyz([x+d*4,x+d*12,x+d*12,x+d*4],np.full(4,y+s*b),z+np.array([g,g,h,h])),np.array([(0,g),(8,g),(8,h),(0,h)]),dens=2.)
POSTX=[-3263.,-2261.,-1259.,-257.,745.,1747.,2749.];POSTY=RAILY=-1335.;RR=44.45
railz=lambda x:1215.+(np.asarray(x,float)+3236.)*3861./6472.
def posts():
 for j in(3,2,4,1,5,0,6):
  x=POSTX[j];zb=float(beam(x))+H_/UPX;zt=float(railz(x))-RR*.8;h=zt-zb;k=2.5 if lod<1 else 0.;a=b=15.875
  q=np.array([(-a+k,-b),(a-k,-b),(a,-b+k),(a,b-k),(a-k,b),(-a+k,b),(-a,b-k),(-a,-b+k),(-a+k,-b)] if lod<1 else [(-a,-b),(a,-b),(a,b),(-a,b),(-a,-b)],float);w=np.r_[0,np.hypot(*np.diff(q,axis=0).T).cumsum()]
  with part(f'post{j}',share='post'):sheet('p','post',np.array([xyz(x+q[:,0],POSTY+q[:,1],z) for z in(beam(x+q[:,0])+H_/UPX-.8-2*min(1.,(x-XA)*3/(XB-XA),(XB-x)*3/(XB-XA)),railz(x+q[:,0])-np.sqrt(RR**2-q[:,1]**2)/UPX+5)]),tol=.001,rows=[0,1],cols=range(len(q)),flat=np.stack([np.tile(w,(2,1)),np.repeat([[0.],[h+6]],len(q),1)],-1))
def rail():
 n=(32,16,12,6)[lod];m=(10,9,3,1)[lod];xe=3325.;R=76.2;yo=RAILY-R;xs=xe-R # both ends bend to the wall
 a=np.linspace(0,pi/2,m+1);lo=[(-xs-R*cos(t),yo+R*sin(t)) for t in a];path=[(-xe,-1430.)]+lo;Z=float(railz(-3236)),float(railz(3236))
 L=[A(x,y,Z[0]) for x,y in path];U=[A(-x,y,Z[1]) for x,y in path][::-1]
 cut=[A(x,RAILY,float(Z[0]+(Z[1]-Z[0])*(x+xs)/(2*xs)))-A(0,.6,1.)*3 for x in(-xs/3,xs/3)]
 C=np.array(L+cut+U);D=np.zeros_like(C);D[1:-1]=[unit(unit(C[i+1]-C[i])+unit(C[i]-C[i-1])) for i in range(1,len(C)-1)];D[0]=unit(C[1]-C[0]);D[-1]=unit(C[-1]-C[-2])
 k={32:1,16:1.006,12:1.012,8:1.03,6:1.05}[n];th=np.linspace(0,2*pi,97);c=list(range(0,97,96//n));P=[]
 for o,d in zip(C,D):x=unit(np.cross(d,A(0,0,1)));y=np.cross(x,d);P.append(o+(np.outer(np.sin(th),x)+np.outer(-np.cos(th),y))*RR*k) # seam of the texture below
 P=np.array(P);e=len(L)-1
 with part('rail'):
  for j,(u,v) in enumerate(((0,e),(e,e+1),(e+1,e+2),(e+2,e+3),(e+3,len(C)-1))):sheet(f'p{j}','rail',P[u:v+1],tol=.001,rows=range(v-u+1),cols=c,even=True)
  for w,g,d in(('c0',P[0],D[0]),('c1',P[-1],-D[-1])):
   z=g[c[:-1]]-g.mean(0);x=unit(np.cross(d,A(0,0,1)));poly(w,'rail',g[c[:-1]],np.stack([z@x,z[:,2]],1))
def model():
 steps();closing();under();beams();posts();rail()
