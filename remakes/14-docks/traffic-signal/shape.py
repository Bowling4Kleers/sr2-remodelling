"""Yellow bend sign on a perforated steel channel post. Millimetres, face to -y, ground at z 0.
Plate outline, post size and chevron are the old model's. New: a thin plate instead of a 13 mm board, an open channel post of 4 mm steel, two bolts with washers and nuts, and one lower corner bent forward a little."""
PIECE=2000
HX,Z0,Z1=387.,988.,1913.
YB=-18.;TH=3.5 # back of the plate lies on the flanges of the post
def outline():
 r=42.;n=(5,3,2,1)[lod];P=[]
 for cx,cz,a in((HX,Z0,-90),(HX,Z1,0),(-HX,Z1,90),(-HX,Z0,180)):
  sx,sz=(1 if cx>0 else -1),(1 if cz>1500 else -1);P+=[(cx-sx*r+r*cos(np.radians(a+90*j/n)),cz-sz*r+r*sin(np.radians(a+90*j/n))) for j in range(n+1)]
 return np.array(P,float)
FOLD=(0.,70.)
s_=lambda P:(P[:,0]-HX)-(P[:,1]-Z0)+190. # more than 0: the bent corner, lower right
def bend(P):s=s_(P);return -(.03*np.clip(s,0,70)+.085*np.clip(s-70,0,None))
def cut(P,at):
 "Adds the points where the outline crosses a fold."
 s=s_(P)-at;Q=[]
 for i in range(len(P)):
  j=(i+1)%len(P);Q.append(P[i])
  if s[i]*s[j]<-1e-9:Q.append(P[i]+(P[j]-P[i])*s[i]/(s[i]-s[j]))
 return np.array(Q)
def plate():
 L=outline()
 for f in FOLD:L=cut(L,f)
 b=.7 if lod<1 else 0.;c=np.vstack([L,L[:1]]);I=inset(c,1.)-c;I[-1]=I[0];u=np.append(0,np.hypot(*np.diff(c,axis=0).T)).cumsum()
 at=lambda P,y:np.column_stack([P[:,0],bend(P)+y,P[:,1]]);f,k=YB-TH,YB;s=s_(L)
 rows=[(b,k),(0,k-b),(0,f+b),(b,f)] if b else [(0,k),(0,f)]
 with part('plate',orient=False):
  R=np.array([at(c+I*g,y) for g,y in rows]);F_=np.array([np.column_stack([u,0*u-y]) for _,y in rows]);v=[int(np.hypot(*(L-q).T).argmin()) for q in(A(HX,Z0+42),A(-HX,Z1-42))]
  R2=np.concatenate([R,R[:,1:]],1);F2=np.concatenate([F_,F_[:,1:]+[u[-1],0]],1) # two strips, cut where the straight sides begin
  for k_,(a,z) in enumerate(((v[0],v[1]),(v[1],v[0]+len(L)))):sheet(f'rim{k_}','rim',R2[:,a:z+1],tol=.001,rows=range(len(rows)),cols=range(z-a+1),flat=F2[:,a:z+1])
  M=L+I[:-1]*b
  for i,(a,z) in enumerate(((-1e9,0.),(0.,70.),(70.,1e9))):
   q=(s>=a-1e-6)&(s<=z+1e-6);m=M[q];o=np.array(m)
   poly(f'face{i}','face',at(o,f),o);poly(f'back{i}','back',at(o,k),o*A(-1,1),dens=.75)
XC=3.5;T_=4.
def section():
 "The channel seen from above: two flanges against the plate, slanting sides and the flat web with the holes."
 C=np.array([(-47.5,-16),(-24.5,-16),(-19.5,26),(19.5,26),(24.5,-16),(47.5,-16)],float)
 if lod<1: # the bends are round
  Q=[C[0]]
  for i in range(1,5):
   a,b,c=C[i-1],C[i],C[i+1];g,h=(a-b)/np.hypot(*(a-b)),(c-b)/np.hypot(*(c-b));Q+=[b+g*5,b+(g+h)*1.3,b+h*5]
  C=np.array(Q+[C[5]])
 d=np.diff(C,axis=0);n=np.column_stack([-d[:,1],d[:,0]])/np.hypot(*d.T)[:,None];m=np.vstack([n[:1],(n[1:]+n[:-1])/(1+(n[1:]*n[:-1]).sum(1))[:,None],n[-1:]])
 return C+[XC,0],m*T_/2
def post():
 C,m=section();F,B_=C-m,C+m;s=np.append(0,np.hypot(*np.diff(C,axis=0).T)).cumsum();s=s-s[-1]/2;N_=len(C);Z=(0.,1774.)
 with part('post',orient=False):
  g=lambda P:np.array([[(x,y,z) for x,y in P] for z in Z]);fl=lambda q:np.array([[(a,z) for a in q] for z in Z])
  sheet('in','post',g(F),tol=.001,rows=(0,1),cols=range(N_),flat=fl(s));sheet('out','post',g(B_[::-1]),tol=.001,rows=(0,1),cols=range(N_),flat=fl(-s[::-1]))
  for i,k in enumerate((0,N_-1)):q=np.array([B_[k],F[k]] if k<1 else [F[k],B_[k]]);sheet(f'edge{i}','post',g(q),tol=.001,rows=(0,1),cols=(0,1),flat=fl((0,T_)))
  q=np.vstack([F,B_[::-1]]);poly('top','post',np.column_stack([q,0*q[:,0]+1774.]),q);poly('foot','post',np.column_stack([q,0*q[:,0]]),q*A(-1,1))
HEX=lambda t,r:cos(pi/6)/np.cos(t%(pi/3)-pi/6) # six flat sides, corners at the full radius
def bolts():
 for i,z in enumerate((1120.,1690.)):
  f=Fr(A(XC,YB-TH,z),A(1,0,0),A(0,0,1));k=Fr(A(XC,28.,z),A(0,0,1),A(1,0,0));n=(12,8,5,3)[lod]
  with part(f'washer{i}f',share='wfront'):turn('w','washer',[(11.,-.5),(11.,1.6),(0.,1.6)],f,n,dens=2.5)
  h=(6,12,24,24)[lod]
  if lod<3:
   with part(f'bolt{i}_hex',2,share='bolt'):
    turn('h','bolt',[(7.33,1.2),(7.33,5.4),(6.35,6.4),(0.,6.9)] if lod<1 else [(7.33,1.2),(7.33,6.),(0,6.)],f,h,shape=HEX,dens=1.4)
    if lod<1:turn('t','bolt',[(4.,6.),(4.,13.),(3.2,14.),(0.,14.3)],k,6,dens=1.4);turn('s','bolt',[(4.,-45.),(4.,1.)],k,6)
   with part(f'washer{i}b',2,share='wback'):turn('w','washer',[(11.,-.5),(11.,1.6),(0.,1.6)],k,n,dens=2.5)
   with part(f'nut{i}_hex',2,share='nut'):turn('n','nut',[(7.33,1.2),(7.33,8.05),(0.,8.05)],k,h,shape=HEX,dens=1.4)
def model():
 plate();post();bolts()
