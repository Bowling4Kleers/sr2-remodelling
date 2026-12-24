"""Dock railing: flat timber cap on two square posts, a heavy three strand rope hanging between them in iron cups. Millimetres, origin on the deck under the middle, x along the rail.
Outline, posts, cap, iron bands, cup size and the sag of the rope are the old model's. New: real strands with the old picture's lay, cups the rope really goes into, bolts and nails."""
PIECE=2600
PX,HX,HY=2017.5,77.,82.5 # post middle and half size, 3.5 smaller than the iron band round it
TOP,CAP=1093.,1148.
LAY=20 # turns of the rope from end to end
def bow(x):
 "Middle of the hanging rope, measured on the old mesh; a slight swing to one side."
 x=np.asarray(x,float);return np.stack([x,2+9.*np.sin(pi*x/1900),606+250*((x-4)/1886)**2],-1)
def posts():
 for i,s in enumerate((-1,1)):
  with part(f'post{i}'):
   L=ring(2*HX,2*HY,5.,(2,1,1,1)[lod]) if lod<2 else square([(-HX,-HY),(HX,-HY),(HX,HY),(-HX,HY)]);G=np.array([[(s*PX+x,y,z) for x,y in L] for z in(0.,TOP)]);sheet('p','post',G,tol=.001,rows=(0,1),cols=range(len(L)),even=True,dens=1.1);poly('u','end',G[0,:-1],L[:-1],dens=.5)
def cap():
 with part('cap'):
  a,b=115.5,(CAP-TOP)/2;L=ring(2*a,2*b,6.,2 if lod<1 else 1) if lod<2 else square([(-a,-b),(a,-b),(a,b),(-a,b)]);I=inset(L,3.) if lod<1 else L;S=[(-2098.,I),(-2095.,L),(0.,L),(2095.,L),(2098.,I)] if lod<1 else [(-2098.,L),(0.,L),(2098.,L)]
  G=np.array([[(x,y,z+TOP+b) for y,z in Q] for x,Q in S]);m=len(S)//2
  for n,r in(('l',slice(0,m+1)),('r',slice(m,None))):sheet(n,'cap',G[r],tol=.001,rows=range(len(G[r])),cols=range(len(L)),even=True,dens=1.1)
  for n,k in(('e0',0),('e1',-1)):poly(n,'end',G[k,:-1],I[:-1],dens=1.1)
def rope():
 X=np.linspace(-1912,1912,1201);C=bow(X);S=np.concatenate([[0],np.linalg.norm(np.diff(C,axis=0),axis=1).cumsum()]);full=S[-1]
 m=(9,6,6,4)[lod];per=(18,6)[lod] if lod<2 else 0;n=LAY*per if per else (20,12)[lod-2]
 s=np.linspace(0,full,n+1);x=np.interp(s,S,X);P=bow(x);t=np.gradient(bow(x),x,axis=0);t/=np.linalg.norm(t,axis=1,keepdims=True);e1=A(0,1,0)-t*t[:,1:2];e1/=np.linalg.norm(e1,axis=1,keepdims=True);e2=np.cross(t,e1)
 G=np.zeros((n+1,m+1,3));
 for i in range(n+1):
  o=(i%2)/2 if lod<1 else 0.;f=2*pi*(np.arange(m+1)+o)/m;k=np.arange(m+1)+((i%2-i)//2 if lod<1 else -i);r=np.where(k%3==0,22.5,31.) if lod<1 else np.where(k%2==0,24.5,31.) if lod<2 else np.full(m+1,(30.,31.)[lod-2]);G[i]=P[i]+(r*np.cos(f))[:,None]*e1[i]+(r*np.sin(f))[:,None]*e2[i]
 with part('rope'):
  c=n//4;w=m+1
  for q in range(4): # four lengths. Near level: every second row sits half a step over, so edges run along the strands in steps of 20 degrees; next level: strands on the quads' diagonals
   key=island(f'r{q}',206.,full/4,'rope','v',1.3,M0);uv=np.array([((j+((i%2)/2 if lod<1 else 0.))/m*195.,i/c*full/4) for i in range(c+1) for j in range(w)]);F_=[]
   for i in range(c):
    for j in range(m):a,b,d,e=i*w+j,i*w+j+1,i*w+w+j+1,i*w+w+j;F_+=[(a,b,d),(a,d,e)] if lod else [(a,b,e),(b,d,e)] if i%2==0 else [(a,b,d),(a,d,e)]
   add(G[q*c:q*c+c+1].reshape(-1,3),F_,uv,key)
def iron():
 for i,s in enumerate((-1,1)):
  with part(f'band{i}',share='band'):
   k=2 if lod<1 else 1;O,N=(ring(161,172,8.5,k),ring(154,165,5.,k)) if lod<2 else [square([(-u,-v),(u,-v),(u,v),(-u,v)]) for u,v in((80.5,86.),(HX,HY))]
   R=[(N,810.),(O,810.),(O,901.),(N,901.)];sheet('b','iron',np.array([[(s*PX-s*x,-s*y,z) for x,y in L] for L,z in R]),tol=.001,rows=range(4),cols=range(len(O)),even=True,dens=1.1)
  with part(f'cup{i}',share='cup'):
   fr=Fr((s*1937.,0,857.),(0,1,0),(0,0,-s));pr=[(45.4,0),(45.4,7),(42.6,9.5),(44.6,50),(46,58),(38.5,58),(38.5,24),(0,24)] if lod<2 else [(44.,0),(46.,58),(38.5,58),(38.5,24),(0,24)]
   turn('c','iron',pr,fr,24,dens=1.1)
  for j,(u,v) in enumerate(((-48.,-1),(48.,-1),(-48.,1),(48.,1))):
   with part(f'bolt{i}{j}',2,share='bolt'):turn('b','iron',[(12.,-1.),(9.6,4.8),(0,7.4)] if lod<1 else [(12.,-1.),(9.,5.4),(0,7.4)] if lod<2 else [(12.,-1.),(9.,5.4),(0,7.4)],Fr((s*PX+u,v*86.,855.5),(1,0,0),(0,0,-v)),(12,8,5)[min(lod,2)],dens=1.1)
  for j,(u,v) in enumerate(((-42.,-52.),(38.,-47.),(-37.,50.),(43.,55.))):
   with part(f'nail{i}{j}',2,share='nail'):turn('n','iron',[(7.4,-1.4),(0,2.4)],W.at(s*PX+u,v,CAP),(10,6,4)[min(lod,2)],dens=1.1)
def model():posts();cap();rope();iron()
