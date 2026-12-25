"""Open aluminium rifle case, empty: base on the counter, lid upright behind it. Millimetres, front toward -y, floor at z 0.
Sizes, foam pattern, four latch tongues and flat handle sit where the old model has them. New: round edges, real foam bumps, latches with strikes, hinges, folding stays."""
PIECE=2600
HA,B1=589.4,389.
BASE=Fr((0,194.5,66.),(1,0,0),(0,-1,0));LID=Fr((0,196.,66.),(-1,0,0),(0,0,1)) # along, away from the hinge, depth from the rim to the outer skin
#    inward, depth: inner wall, rim, outer wall, sloped edge, lip, skin
PR=[(13.,34.),(13.,1.2),(11.8,0.),(1.6,0.),(0.,1.6),(0.,36.),(2.17,50.29),(6.54,59.13),(10.81,63.5),(14.56,65.45),(18.,66.),(22.,66.),(22.8,64.8)]
LATCH=(-388.5,-195.5,185.5,378.5)
def loop(e,far=False):
 "Four corners of three points each, counterclockwise in (along, away)."
 r=6. if e<5 else 4.;k=0. if far else r*(1-.70711);a,b0,b1=HA-e,e,B1-e
 return [[(-a,b0+r),(-a+k,b0+k),(-a+r,b0)],[(a-r,b0),(a-k,b0+k),(a,b0+r)],[(a,b1-r),(a-k,b1-k),(a-r,b1)],[(-a+r,b1),(-a+k,b1-k),(-a,b1-r)]]
def half(n,f):
 R=(range(13),(0,1,4,5,7,10,12),(0,1,4,5,7,10,12),(0,1,4,5,10,12))[lod];L=[loop(e) for e,_ in PR];M=[loop(e,lod>0) for e,_ in PR];v=np.append(0,np.hypot(*np.diff(A(*PR),axis=0).T)).cumsum()
 with part(n,3,orient=False):
  for k in range(4):
   P,Q=[np.array([[l[k][1],l[k][2],l[(k+1)%4][0],l[(k+1)%4][1]] for l in q],float) for q in(L,M)];d=P[:,:,0] if k%2==0 else P[:,:,1];u=d*(1 if k<2 else -1)
   sheet(f's{k}','shell',np.array([f(q[:,0],q[:,1],c) for q,(_,c) in zip(Q,PR)]),tol=.001,rows=R,cols=range(4) if lod<1 else (0,3),flat=np.stack([u,np.repeat(v[:,None],4,1)],-1),grain='u')
  q,g=[np.array([p for c in z[-1] for p in(c if lod<1 else c[1:2])]) for z in(L,M)];poly('skin','shell',f(g[:,0],g[:,1],PR[-1][1]),q,dens=.8)
def foam(i,f):
 "27 by 9 bumps, one four-sided hill each; flat from the second level on, the paint keeps the shade."
 nx,ny=27,9;X=np.linspace(-576.4,576.4,nx+1);Y=np.linspace(13.,376.,ny+1);V=[];T=[];c0,c1=23.,10.
 with part(f'foam{i}',3,orient=False,share='foam'):
  if lod<1:
   for y in Y:V+=[(x,y,c0) for x in X]
   m=len(V)
   for a,b in zip(Y,Y[1:]):V+=[((x+z)/2,(a+b)/2,c1) for x,z in zip(X,X[1:])]
   for j in range(ny):
    for k in range(nx):q=[j*(nx+1)+k,j*(nx+1)+k+1,(j+1)*(nx+1)+k+1,(j+1)*(nx+1)+k];T+=[(q[t],m+j*nx+k,q[(t+1)%4]) for t in range(4)]
  else:V=[(X[k],Y[j],15.) for j,k in((0,0),(0,-1),(-1,-1),(-1,0))];T=[(0,3,2,1)]
  V=np.array(V);add(f(V[:,0],V[:,1],V[:,2]),T,V[:,:2]-A(X[0],Y[0]),island('f',1152.8,363.,'foam','u',.85,M0))
def box(w,h,r=2.):return square([(-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)])
def latch(i,x):
 "Spring latch on the lid edge: riveted foot, rolled hinge, tongue tipped toward the base, hook at its end; the strike sits on the base."
 g=Fr(LID(x,B1,21.),(-1,0,0),(0,1,0));t=np.radians(27.);o=LID(x,B1+(4.5 if lod<2 else -.8),20.);up=unit(LID(0,cos(t),-sin(t))-LID(0,0,0));l=Fr(o,(-1,0,0),up)
 with part(f'latch{i}',3,share='latch'):
  if lod<2:plate('b','steel',box(29.,27.),2.2,Fr(LID(x,B1-.4,19.),(-1,0,0),LID(0,0,-1)-LID(0,0,0)),.6,tol=.5,dens=1.3)
  plate('t','steel',box(27.,48.,3.)+A(0,24.),3.4,Fr(l(0,0,-1.7),l.x,l.y),.8,tol=.5,dens=1.3)
  if lod<2:
   turn('r','steel',[(0,-13.),(3.6,-13.),(3.6,13.),(0,13.)],Fr(o,(0,1,0),(0,0,1)),12,tol=.8,dens=1.2)
   plate('h','steel',box(20.,5.,1.),5.,Fr(l(0,44.5,1.2),l.x,l.y),.7,tol=.5,dens=1.2)
 with part(f'strike{i}',2,share='strike'):
  s=Fr(BASE(x,B1-.4,13.),(1,0,0),(0,0,1));plate('p','steel',box(26.,18.),2.,s,.5,tol=.5,dens=1.3)
  if lod<2:plate('l','steel',box(20.,4.,1.),4.6,Fr(s(0,-4.,1.5),s.x,s.y),.7,tol=.5,dens=1.2)
def handle():
 sec=ring(11.,13.,4.,2) if lod<1 else ring(11.,13.,.001,1);b=B1+6.6;C=[(52.,18.),(52.,50.)]+[(41.+11*cos(t),50.+11*sin(t)) for t in np.linspace(0,pi/2,4)[1:]]+[(-33.5-11*sin(t),50.+11*cos(t)) for t in np.linspace(0,pi/2,4)]+[(-44.5,18.)]
 C=[C[k] for k in(range(10),(0,1,4,5,8,9),(0,1,4,5,8,9),(0,1,4,5,8,9))[lod]]
 with part('handle'):along('g','grip',sec,[tuple(LID(x,b,c)) for x,c in C],unit(LID(0,1,0)-LID(0,0,0)),tol=.3,dens=1.2)
 for i,x in enumerate((52.,-44.5)):
  with part(f'foot{i}',2,share='foot'):plate('p','steel',box(22.,20.,3.),2.2,Fr(LID(x,B1-.4,19.),(-1,0,0),LID(0,0,-1)-LID(0,0,0)),.6,tol=.5,dens=1.2)
def hinges():
 for i,x in enumerate((-440.,0.,440.)):
  with part(f'hinge{i}',2,share='hinge'):
   plate('b','steel',box(58.,22.),1.6,Fr((x,194.2,49.),(-1,0,0),(0,0,1)),.5,tol=.5,dens=1.2)
   if lod>1:continue
   plate('l','steel',box(58.,20.),1.6,Fr((x,213.,66.3),(1,0,0),(0,-1,0)),.5,tol=.5,dens=1.2)
   turn('k','steel',[(0,-29.),(4.,-29.),(4.,29.),(0,29.)],Fr((x,199.4,62.),(0,1,0),(0,0,1)),12,tol=.8,dens=1.2)
 with part('seal'):plate('s','steel',box(1172.,7.),1.,Fr((0,195.3,66.),(1,0,0),(0,1,1)),.3,tol=.5,dens=.5) # closes the slit between the halves
def stays():
 p,q=A(121.,60.),A(203.,146.);m=(p+q)/2;d=unit(q-p);n=np.linalg.norm(q-p)
 for i,s in enumerate((-1,1)):
  with part(f'stay{i}',3,share='stay'):
   f=Fr((s*576.5,*m),(0,s*d[0],s*d[1]),(0,-d[1],d[0]));f=Fr(f.o,f.x,f.y) if f.z[0]*s<0 else Fr(f.o,-f.x,f.y);h=n/2+5.;[plate(k,'steel',box(h,8.)+A(e*(n-h)/2,0.),1.8,Fr(f(0,0,c),f.x,f.y),.4,tol=.5,dens=1.2) for k,e,c in(('a',-1,0.),('b',1,1.7))] # two links
   if lod<2:turn('r','steel',[(3.8,3.),(3.8,4.2),(2.6,5.),(0,5.3)],f,12,tol=1.,dens=1.2)
def model():
 half('base',BASE);half('lid',LID);foam(0,BASE);foam(1,LID);handle();hinges();stays()
 for i,x in enumerate(LATCH):latch(i,x)
