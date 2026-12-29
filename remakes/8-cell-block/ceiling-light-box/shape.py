"""Louvered ceiling light of the cell block: long white shell of moulded plastic with round corners and a deep opening, ten cross blades, four fluorescent tubes under a channel. Millimetres, long side along x, opening down at z 0, ceiling at z 179. Every size and place is measured on the old model."""
PIECE=2300
CN=(4,2,1,1)
up=lambda q,z:np.stack([q[:,0],q[:,1],0*q[:,0]+z],1)
CUTS=lambda n:tuple(k*(n+1)+e for k in range(4) for e in(0,n) if k*(n+1)+e)
def box(name,kind,R,w,h,r,cx=0.,cy=0.,n=None,dens=1.):
 "Upright box from (inset, height) rows. Returns the rows and the places kept along them."
 n=CN[lod] if n is None else n;P=[]
 for i,z in R:q=ring(w-2*i,h-2*i,max(r-i,.6),n);P.append(up(q+A(cx,cy),z))
 P=np.array(P);return P,sheet(name,kind,P,tol=.01,rows=range(len(P)),grain='u',split=CUTS(n),dens=dens)[1][:-1]
def body():
 with part('housing'):
  R=[(8*(1-sin(t)),8*(1-cos(t))) for t in radians(22.5)*np.arange(5)]+[(1.5,142),(2.6,145),(5.5,146)] if lod<1 else [(8,0),(2.3,2.3),(0,8),(1.5,143),(5,146)] if lod<2 else [(8,0),(0,8),(1.5,146)]
  P,c=box('out','white',R,2176,502,20);a=P[0][c]
  S=[(-2.4,0),(-.7,.6),(0,2.2),(0,12)] if lod<1 else [(-2.4,0),(0,2.2),(0,12)] if lod<2 else [(-2.4,0),(0,12)]
  n=CN[lod];Q=[up(ring(2010-2*i,406-2*i,max(12-i,.6),n),z) for i,z in S]+[up(ring(1960,250,10,n),136)];Q=np.array(Q)[:,::-1]
  k=len(S)-1
  if k:cl=sheet('lip','white',Q[:k+1],tol=.01,rows=range(k+1),grain='u',split=CUTS(n))[1][:-1]
  cs=sheet('slope','inner',Q[k:],tol=.01,rows=(0,1),grain='u',split=CUTS(n))[1][:-1];cl=cl if k else cs
  b=Q[0][cl][::-1];poly('face','white',a[::-1],a[::-1,:2]*A(-1,1),[(b,b[:,:2]*A(-1,1))]);t=Q[-1][cs][::-1];poly('plate','inner',t[::-1],t[::-1,:2]*A(-1,1))
  q=P[-1][c];T,d=box('neck','white',[(0,146),(0,179)],2070,382,12,dens=.5);T=T[-1][d];poly('shoulder','white',q,q[:,:2],dens=.35);poly('lid','white',T,T[:,:2],dens=.35)
 with part('channel'):
  s=np.array([(-42,136.2),(-42,109),(-40,105),(-35,100),(35,100),(40,105),(42,109),(42,136.2)] if lod<1 else [(-42,136.2),(-42,107),(-35,100),(35,100),(42,107),(42,136.2)] if lod<2 else [(-42,136),(-42,100),(42,100),(42,136)],float)
  E=np.array([np.stack([0*s[:,0]+x,s[:,0]-2,s[:,1]],1) for x in(-985.,985.)]);sheet('c','inner',E,tol=.01,rows=(0,1),least=(2,len(s)))
  for x,m,nm in((-985.,-1,'a'),(985.,1,'b')):o=np.stack([0*s[:,0]+x,s[:,0]-2,s[:,1]],1)[::m];poly('e'+nm,'inner',o,o[:,1:]*A(m,1))
 with part('cover',2):
  R=[(0,137),(0,124),(1.6,121),(5,120)] if lod<1 else [(0,137),(0,123),(3,120)] if lod<2 else [(0,137),(0,120)]
  n=(3,1,1,1)[lod];P=np.array([up(ring(295-2*i,181-2*i,max(6-i,.6),n)[::-1]+A(356.5,-35),z) for i,z in R]);c=sheet('s','inner',P,tol=.01,rows=range(len(P)),grain='u',split=CUTS(n))[1][:-1];q=P[-1][c];poly('f','inner',q,q[:,:2]*A(-1,1))
def blades():
 g=lambda z:203-(z-12)/124*78 if z>12 else 203.
 S=np.array([(-10.5,31),(-9.4,29.4),(-3.4,4.2),(-2.2,3),(2.2,3),(3.4,4.2),(9.4,29.4),(10.5,31)] if lod<1 else [(-10.5,31),(-3,3),(3,3),(10.5,31)] if lod<2 else [(-10,31),(0,3),(10,31)],float)
 for i in range(10):
  x=-818+181.8*i+11
  with part(f'blade{i}',share='blade'):
   P=np.array([np.stack([x+S[:,0],[m*(g(z)+.6) for z in S[:,1]],S[:,1]],1) for m in(-1,1)])[::-1];sheet('b','blade',P,tol=.01,rows=(0,1),least=(2,len(S)));q=P[:,[0,-1]].transpose(1,0,2) # closed above, where only the lamp sees it
   sheet('t','blade',q[::-1],tol=.01,rows=(0,1),least=(2,2),dens=.4)
def lathe(name,kind,prof,fr,n,shut=False):
 "Turned part whose sides are given per level. shut closes its first end at the far levels."
 if lod and shut:prof=[(0,prof[0][1])]+list(prof)
 turn(name,kind,prof,fr,n=n,tol=.001,shape=lambda t,r:1.)
def lamps():
 YL=(-23.5,19.5);n=(18,24,28,40)[lod]
 for i,y in enumerate(YL):
  for j,s in enumerate((-1,1)):
   f=Fr((s*24,y,58),(0,s,0),(0,0,1))
   with part(f'tube{i}{j}',share='tube'):lathe('t','tube',[(16.6,0),(18.6,1.6),(19,4),(19,17.4),(19,919.6),(19,933),(18.6,935.4),(16.6,937)] if lod<1 else [(16.6,0),(18.8,1.6),(19,18),(19,919),(18.8,935.4),(16.6,937)] if lod<2 else [(16.6,0),(19,0),(19,937)],f,n=n)
  for j,(x,l) in enumerate(((-975.,28.),(0.,50.),(975.,28.))):
   k=(4,2,1,1)[lod];r=12.;L=rounded([(-15,102),(-15,35),(15,35),(15,102)],[.4,r,r,.4],k) if lod<2 else np.array([(-15,102),(-15,41),(-9,35),(9,35),(15,41),(15,102),(-15,102)],float) if lod<3 else np.array([(-15,102),(-15,35),(15,35),(15,102),(-15,102)],float)
   with part(f'holder{i}{j}',share='holdm' if j==1 else 'hold'):plate('h','holder',L,l,Fr((x-l/2,y,0),(0,1,0),(0,0,1)),1.2)
def screws():
 for i,sx in enumerate((-1,1)):
  for j,sy in enumerate((-1,1)):
   with part(f'screw{i}{j}',1,share='screw'):lathe('s','screw',[(5.2,-.3),(4.6,1.3),(2.6,2.2),(0,2.5)] if lod<1 else [(5.2,-.3),(3,2.1),(0,2.4)],Fr((sx*1046,sy*150,0),(1,0,0),(0,-1,0)),n=(14,16,20,40)[lod])
 for i,x in enumerate((222.,491.)):
  with part(f'cscrew{i}',1,share='screw'):lathe('s','screw',[(5.2,-.3),(4.6,1.3),(2.6,2.2),(0,2.5)] if lod<1 else [(5.2,-.3),(3,2.1),(0,2.4)],Fr((x,-100,120),(1,0,0),(0,-1,0)),n=(14,16,20,40)[lod])
def model():body();blades();lamps();screws()
