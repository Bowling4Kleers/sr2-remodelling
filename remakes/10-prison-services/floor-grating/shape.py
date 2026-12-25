"""Upright oval wall grille, 1294 x 1636 x 100 mm: a painted steel ring with four upright and three level round bars, 78 mm thick. Millimetres, x right, y away, z up, ring standing on 0.
Places and sizes from the old model (it stands upright in the level, in front of a wall fan). New: true oval with soft edges, bars cut to the curve of the ring, weld beads at every crossing and at every end."""
PIECE=1750
ZC=818.;RO=(647.,818.);RI=(578.,749.5);HALF=50.;EDGE=4.5;CY=6.5;R=39.
UP=(-470.,-172.,127.,425.);LEVEL=(-375.,13.,424.)
def oval(n):return np.linspace(0,2*pi,n+1)
def frame():
 n=(96,64,48,24)[lod];t=oval(n);k=(4,1,0,0)[lod];e=EDGE
 k=k>0;c=[]
 # section in (share from inner 0 to outer 1 as millimetres, y); four corners, closed
 W_=RO[0]-RI[0]
 for (u,v,du,dv,g0) in((0,-HALF,1,1,pi),(W_,-HALF,-1,1,1.5*pi),(W_,HALF,-1,-1,0),(0,HALF,1,-1,.5*pi)):
  if k:c+=[(u+du*e+e*cos(g),v+dv*e+e*sin(g)) for g in np.linspace(g0,g0+pi/2,(3,2)[lod] if lod<2 else 1)]
  else:c+=[(u,v)]
 c=np.array(c+c[:1]);P=[]
 for h in t:
  I=np.array([RI[0]*cos(h),RI[1]*sin(h)]);O=np.array([RO[0]*cos(h),RO[1]*sin(h)]);f=c[:,:1]/W_;xz=I*(1-f)+O*f;P.append(np.c_[xz[:,0],c[:,1],xz[:,1]+ZC])
 P=np.array(P);m=len(c)//4
 with part('ring'):
  # one strip per side; the soft corner belongs to the strip before it
  H_=np.linspace(0,2*pi,1441);l=np.r_[0,np.hypot(np.diff(612*np.cos(H_)),np.diff(784*np.sin(H_))).cumsum()];l=np.interp(t,H_,l);v=n//4 # lengths along the middle of the ring: the same at every level
  for i,s in enumerate(('front','outer','rear','inner')):
   C=c[i*m:(i+1)*m+1];d=np.r_[0,np.linalg.norm(np.diff(C,axis=0),axis=1).cumsum()];d=d*D_[i]/d[-1]
   for q in range(4):
    K=slice(q*v,(q+1)*v+1);sheet(f'{s}{"abcd"[q]}','ring',P[K,i*m:(i+1)*m+1],flat=np.stack(np.broadcast_arrays(d[None],(l[K]-l[q*v])[:,None]),-1),rows=list(range(v+1)),cols=list(range(m+1)))
D_=(7+60.,7+91.,7+60.,7+91.)
def lay(X):
 "Texture places of a bead by its real lengths."
 m=X[1];u=np.r_[0,np.linalg.norm(np.diff(m,axis=0),axis=1).cumsum()];p=np.linalg.norm(X[1]-X[0],axis=1);q=np.linalg.norm(X[2]-X[1],axis=1);return np.array([np.c_[u,-p],np.c_[u,0*u],np.c_[u,q]])
def bar(name,axis,c,seed):
 "Round bar along z (axis z, c is its x) or along x (axis x, c is its height); both ends follow the inner face of the ring."
 n=(24,14,10,5)[lod];rad=R-(1.6 if lod>0 and axis=='x' else 0);g=np.linspace(0,2*pi,n+1);a_=rad*np.cos(g);b_=rad*np.sin(g);A_,B_=(RI if axis=='z' else RI[::-1])
 end=lambda o:B_*np.sqrt(np.clip(1-((c+o)/A_)**2,0,1))
 L=end(a_)+(.6,1.,1.,1.)[lod];N=1;rows=[]
 for k in range(N+1):
  s=k/N;u=-L+2*L*s;r=1.;o=c+a_*r;d=CY+b_*r
  rows.append(np.stack([o,d,u+ZC],1) if axis=='z' else np.stack([u,d,o+ZC],1))
 with part(name):
  T=np.array([[(R*q,e) for q,e in zip(g,-L+2*L*k/N+800)] for k in range(N+1)]);z_=1 if axis=='x' else -1;sheet('b','bar',np.array(rows)[::z_],flat=T[::z_],rows=list(range(N+1)),cols=list(range(n+1)))
  if lod<1:
   w=8.;h=np.linspace(0,2*pi,25);put=lambda o,u,q:np.stack([c+o,CY+q,u+ZC],1) if axis=='z' else np.stack([u,CY+q,c+o+ZC],1)
   for s in(-1,1):
    j=lambda r:(r*np.cos(h),np.clip(r*np.sin(h),-60,HALF-EDGE-CY));o1,q1=j(R-.8);o2,q2=j(R+w*.45);o3,q3=j(R+w)
    X=[put(o1,s*(end(o1)-w-1),q1),put(o2,s*(end(o2)-w*.42),q2),put(o3,s*(end(o3)+.8),q3)];X=np.array(X);z_=s if axis=='x' else -s;sheet(f'w{(s+1)//2}','weld',X[::z_],flat=lay(X)[::z_],tol=.001,rows=[0,1,2],cols=list(range(25)))
   if axis=='x':
    for i,x in enumerate(UP):cross(i,x,c)
def cross(i,x,z):
 "Beads in the four corners of a crossing: along the two lines where equal round bars meet."
 t=np.linspace(-pi/2,pi/2,15);c=np.cos(t);w=1.5+10*np.clip(c,0,1)**.8;q=R-.8
 for m,(sx,sz) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
  y=q*np.sin(t);u=q*c;f=lambda dx,dz,e:np.stack([x+sx*(u+dx),CY+y*(1+e/R),z+ZC+sz*(u+dz)],1)
  X=np.array([f(0*w,w,0),f(w*.42,w*.42,1.),f(w,0*w,0)]);sheet(f'j{i}{m}','weld',X[::-sx*sz],flat=lay(X)[::-sx*sz],tol=.001,rows=[0,1,2],cols=list(range(15)))
def model():
 frame()
 for i,x in enumerate(UP):bar(f'up{i}','z',x,i)
 for k,z in enumerate(LEVEL):bar(f'level{k}','x',z,k+5)
