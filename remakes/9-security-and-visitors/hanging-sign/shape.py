"""Hanging room sign of the prison: tray of folded sheet steel with an open back, inner lips and a stiffener, hung on two threaded-end rods from bell-shaped ceiling cups. Millimetres, front toward -y, lowest edge z 0, ceiling z 1170. Outline, bolts and rods sit where the old model has them."""
PIECE=1600
LX,LZ=1442.,442.;Y0,Y1=-17.,34.;CZ=221.
def lathe(name,kind,prof,fr,n,**k):turn(name,kind,prof,fr,n=n,tol=.001,shape=lambda t,r:1.,**k)
def rect(i,r):
 q=ring(LX-2*i,LZ-2*i,max(r,.6),(3,2,1,1)[lod]) if lod<2 else ring(LX-2*i,LZ-2*i,0);return q
def bands(name,kind,S,**k):
 "Bands round the tray: (inset, corner radius, depth)."
 P=[]
 for i,r,y in S:q=rect(i,r);P.append(np.column_stack([q[:,0],np.full(len(q),float(y)),q[:,1]+CZ]))
 sheet(name,kind,np.array(P),tol=.01,rows=range(len(P)),grain='u',even=True,**k);return P
def tray():
 with part('tray'):
  E=[(5,2,Y0),(1.5,4.5,Y0+1.5),(0,6,Y0+5)] if lod<1 else [(4,2,Y0),(0,6,Y0+4)]
  B=[(0,6,Y1-2.4),(2.4,4,Y1)] if lod<1 else [(0,6,Y1-2),(2,4,Y1)]
  P=bands('edge','green',E+B[:1],dens=1.);q=rect(E[0][0],E[0][1])[:-1];poly('face','face',P[0][:-1],q*A(1,1),dens=1.45)
  if 1:
   L=B+[(21,.6,Y1),(21,.6,Y1-1.6)];bands('lip','steel',L,dens=.9);P=bands('inside','steel',[(21,.6,Y1-1.6),(1.6,4.4,Y1-1.6),(1.6,4.4,Y0+1.6)],dens=.7);q=rect(1.6,4.4)[:-1];poly('rear','steel',P[-1][:-1],q*A(-1,1),dens=.7)
 with part('stiffener'):
  plate('s','steel',ring(42,436,0),3,Fr((0,Y0+2.4,CZ),(-1,0,0),(0,0,1)),.6,dens=.8)
def hexa(r,n=6):t=np.linspace(0,2*pi,n+1);return np.stack([r*np.cos(t),r*np.sin(t)],1)
def hung():
 for i,(x,xb,zb) in enumerate(((-696.,-690.,405.),(696.,690.,408.))):
  y=8.;s=(-1)**i;b=(1.6,-1.1)[i] # rods never hang quite straight
  Z=(392.,640.,900.,1130.) if lod<1 else (392.,1130.)
  with part(f'rod{i}',share='rod'):
   n=(10,6,4,4)[lod];t=np.linspace(0,2*pi,n+1);sec=np.stack([9*np.cos(t),9*np.sin(t)],1);along('r','steel',sec,[(x+(b*sin((z-442)/690*pi)*2 if z>442 else 0),y,z) for z in Z],(1,0,0),tol=.01,least=(2,4),dens=1.1)
  if 1:
   with part(f'nut{i}',3,share='nut'):
    plate('n','steel',hexa(16.),12,Fr((x,y,442.6 if lod<2 else 441.),(1,0,0),(0,1,0)),1.2,dens=1.3)
    if lod<2:plate('u','steel',hexa(16.),12,Fr((x,y,440.8),(1,0,0),(0,-1,0)),1.2,dens=1.3)
  with part(f'cup{i}'):lathe('c','cup',[(9.6,1112),(15,1112),(18.6,1117),(22.4,1136),(29.6,1161),(31,1165),(31,1170),(0,1170)] if lod<1 else [(9,1112),(17,1113),(23,1136),(31,1164),(31,1170),(0,1170)] if lod<2 else [(9,1112),(18,1114),(31,1166),(0,1170)] if lod<3 else [(9,1112),(30,1168),(0,1170)],Fr((x,y,0)),(18,18,24,40)[lod],dens=1.2)
  f=Fr((xb,Y0,zb),(1,0,0),(0,0,1))
  with part(f'washer{i}',2,share='washer'):lathe('w','bolt',[(16,-.6),(16,2.5),(9,2.5)] if lod<1 else [(16,-.6),(16,2.5),(0,2.5)] if lod<2 else [(16,-.6),(9,9)],f,(14,12,24,40)[lod],dens=1.4)
  with part(f'bolt{i}',2,share='bolt'):
   L=hexa(11.);plate('h','bolt',L,7.4,f.at(0,0,2.),1.3,dens=1.6)
  if lod<3:
   g=Fr((xb,Y0+1.6,zb),(-1,0,0),(0,0,1))
   with part(f'rearnut{i}',2,share='rearnut'):
    if 1:plate('h','bolt',hexa(11.),7.4,g.at(0,0,-.4),1.3,dens=1.6);lathe('e','bolt',[(5,6),(5,15),(4.2,15.8),(0,15.8)] if lod<1 else [(5,6),(5,15.8),(0,15.8)],g,(8,8,20,40)[lod],dens=1.4)
def model():tray();hung()
