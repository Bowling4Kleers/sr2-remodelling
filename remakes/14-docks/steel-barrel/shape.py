"""Closed head steel drum. Millimetres, standing on z 0. Height, width and hoop heights are the old model's (a drum 1.2 times as wide as a real one); rims, plugs and hoops follow ISO 15750-2 and the photos."""
import math
M=72;Q=np.linspace(0,2*pi,M+1)-pi/2 # starts at the front
def lay(name,kind,P,uv,r,c,dens=1.):
 "Grid of points with given flat places; keeps rows r and columns c."
 r,c=list(r),list(c);uv=uv[r[0]:r[-1]+1,c[0]:c[-1]+1];P=P[r[0]:r[-1]+1,c[0]:c[-1]+1];r=[i-r[0] for i in r];c=[i-c[0] for i in c]
 uv=uv-uv.reshape(-1,2).min(0);w=len(c);key=island(name,*uv.reshape(-1,2).max(0),kind,'u',dens,M0);i=np.ix_(r,c)
 add(P[i].reshape(-1,3),[(a*w+b,a*w+b+1,a*w+w+b+1,a*w+w+b) for a in range(len(r)-1) for b in range(w-1)],uv[i].reshape(-1,2),key)
def dent(a,z):
 "Pushed in places: angle in degrees from the front, height, half width in mm, half height, depth."
 d=0*a
 for A0,Z0,w,h,k in((118,430,150,120,9.),(-150,170,130,90,7.),(-60,735,120,80,5.)):
  s=(np.degrees(a)+90-A0+180)%360-180;d=d+k*np.exp(-(np.radians(s)*350/w)**2-((z-Z0)/h)**2)
 return d
HOOP=[(-26,0),(-19,2.2),(-11,8.),(-4,11.6),(4,11.6),(11,8.),(19,2.2),(26,0)]
#      radius, height, levels that keep it
LOW=[(344.5,16,3),(344.8,6.5,0),(346.3,2.3,1),(348.7,0,0),(351.3,0,3),(353.7,2.3,0),(355.3,6.5,1),(354.8,11.5,0),(352,15.5,0),(347.5,18.5,3)]
MID=[(349.8,142,0)]+[(347.5+k,287+d,3 if abs(d) in(4,26) else 1 if abs(d)==11 else 0) for d,k in HOOP]+[(350.2,435,0)]+[(347.5+k,582+d,3 if abs(d) in(4,26) else 1 if abs(d)==11 else 0) for d,k in HOOP]+[(350.,742,0)]
SIDE=LOW+MID+[(r,895-z,l) for r,z,l in LOW[::-1]]
HEAD=[(344.5,16,3),(338,16.5,0),(322,15.5,0),(314,12.5,0),(306,15.5,0),(200,17.5,0)]
HALF=(range(0,37),range(0,37,2),range(0,37,3),(0,4,8,15,22,29,36)) # steps of half the round, per level
COL=lambda h:[i if h==0 else 72-i for i in (HALF[lod] if h==0 else tuple(HALF[lod])[::-1])] # closer together at the front, where the label sits
def side():
 q=np.array([(r,z) for r,z,_ in SIDE],float);R,Z=q[:,:1]*np.ones(M+1),q[:,1:]*np.ones(M+1)
 k=(1,1.004,1.004,1.006)[lod];D=np.where((R>340)&(Z>30)&(Z<865),dent(Q[None]*np.ones_like(R),Z),0) if lod<2 else 0*R;R=(R-D)*k;P=np.stack([R*np.cos(Q),R*np.sin(Q),Z],-1)
 v=np.concatenate([[0],np.linalg.norm(np.diff(q,axis=0),axis=1).cumsum()]);uv=np.stack(np.meshgrid((Q-Q[0])*350,v),-1);r=[i for i,s in enumerate(SIDE) if s[2]>=lod]
 for h in(0,36):lay(f'wall{h}','drum',P,uv,r,COL(h))
def head(name,up):
 q=np.array([(r,z) for r,z,_ in HEAD],float);k=(1,1.004,1.004,1.006)[lod];X,Y=q[:,:1]*k*np.cos(Q),q[:,:1]*k*np.sin(Q);Z=q[:,1:]*np.ones(M+1);P=np.stack([X,Y,895-Z if up else Z],-1)
 r=[i for i,s in enumerate(HEAD) if s[2]>=lod and(i<len(HEAD)-1 if up else s[2]>0 or i==len(HEAD)-1)];c=[*COL(0),*COL(36)[1:]];o=np.stack([X,Y],-1).reshape(-1,2).min(0);lay(name,'drum',P,np.stack([X,Y],-1),r,c)
 c=list(c)[:-1];j=r[-1];B=P[j][c];F=[tuple(range(len(c)))]
 if up and lod<3: # openings under the plugs
  from mathutils.geometry import delaunay_2d_cdt as cdt
  L=[B]+[np.c_[np.array([px,py])+circle(pg-1,n=(24,12,8)[lod])[:-1],np.full((24,12,8)[lod],878.5)] for _,px,py,*_o,pg in PLUGS[:2 if lod<2 else 1]];B=np.concatenate(L);n=np.r_[0,np.cumsum([len(q) for q in L])]
  v,_,F,ov,*_r=cdt([tuple(q[:2]) for q in B],[],[list(range(a,b)) for a,b in zip(n,n[1:])],2,1e-4);assert len(v)==len(B);B=B[[k[0] for k in ov]];F=[tuple(t) for t in F]
  g=lambda t:np.cross(np.r_[B[t[1],:2]-B[t[0],:2],0],np.r_[B[t[2],:2]-B[t[0],:2],0])[2];F=[t if g(t)>0 else t[::-1] for t in F]
 add(B,F,B[:,:2]-o,cur['share']+'/'+name)
PLUGS=(('large',0,-258,31.75,34.05,90,27.1,2.,30.),('small',0,278,19.05,20.8,0,10.1,3.5,18.5))
# name, place (shares of the lid after ISO 15750-2: opposite each other), then life size off the maker's drawings S-250 (2005) and S-200 (1990):
# half across flats, radius that cuts the corners, where a corner points, cup, radius of its rolled lip, rubber ring
def rim(ap,R,a0):
 "Hexagon whose corners are cut by a circle, closed."
 d=pi/6-math.acos(ap/R);t=[radians(a0)+pi/3*i+q*d for i in range(6) for q in(-1,0,1)];return np.array([(R*cos(a),R*sin(a)) for a in t+t[:1]])
def arc(r,z,q,a,b,n=3):t=np.radians(np.linspace(a,b,n+1));return [(r+q*cos(k),z+q*sin(k)) for k in t]
def plug(name,x,y,ap,R,a0,h,lip,g):
 """Pressed steel plug: rim, rolled lip and deep cup are one sheet, on a rubber ring; the large one has a waisted grip bar. The edge of the opening is pressed up out of the head."""
 f=Fr((x,y,878.4),(1,0,0),(0,1,0));L=rim(ap,R,a0);u=(g-1.5)/ap;deep=lod<(3 if name=='large' else 2)
 with part('drum',3):turn(name+'neck','drum',[(g+7,-1.6),(g+5.5,1.6),(g+3,2.6),(g-3,2.6)],f,n=32)
 f=Fr((x,y,879.4),(1,0,0),(0,1,0)) # the rim stands on the ring, 5 mm over the neck on the drawing
 with part(name,3):
  _,c=sheet('edge','steel',np.array([f(L[:,0]*a,L[:,1]*a,z) for a,z in((u,4.4 if lod<2 else .5),(.99,4.5),(1,4.9),(1,5.9),(.985,6.3))]),M0,1.,'u',1.,(3,6),even=True);I=L[c[:-1]]*.985
  H=circle(h+(lip,lip,0,0)[lod],n=(24,12,8)[lod])[:-1] if deep else ()
  poly('top','steel',f(I[:,0],I[:,1],6.3),I,[(f(H[:,0],H[:,1],6.3),H)] if len(H) else (),dens=1.5)
 if deep:
  if lod<2:
   with part(name,1,orient=False):turn('cup','steel',[(h+lip+.9,6.1)]+arc(h+lip,6.2-lip,lip,90,180)+arc(h-2.6,-8.7,2.5,0,-90)+[(0,-11.2)],f,n=24)
  else:
   with part(name,2,orient=False): # far away the cup hangs straight on the edge of the hole
    C=[circle(r,n=8) for r in(h,h-1)];sheet('cup1','steel',np.array([f(c[:,0],c[:,1],z) for c,z in zip(C,(6.3,-11.2))]),rows=[0,1],cols=range(9));poly('cup2','steel',f(C[1][:-1,0],C[1][:-1,1],-11.2),C[1][:-1])
 if lod<2:
  with part(name,1):turn('seal','rubber',[(g-.4,1.2),(g,2.8),(g-.4,4.6)],f,n=32)
 if name=='large' and deep:
  t=np.radians([-19.6,-10,0,10,19.6]);e=np.stack([26.3*np.cos(t),26.3*np.sin(t)],1);q=np.concatenate([[(0,-4.6)],e,[(0,4.6)],-e,[(0,-4.6)]]);O=[(q,0),(q,9.6),(inset(q,.7),11.4),(inset(q,2.5),12.2)]
  with part(name+'bar',2):
   _,c=sheet('bar','steel',np.array([f(o[:,0],o[:,1],z-11.2) for o,z in O]),M0,1.,'u',1.,(4 if lod<1 else 2,4),even=True,cols=None if lod<2 else [0,1,5,6,7,11,12]);o,z=O[-1];poly('bartop','steel',f(o[c[:-1],0],o[c[:-1],1],z-11.2),o[c[:-1]])
def model():
 with part('drum'):side();head('top',True);head('foot',False)
 for q in PLUGS:plug(*q)
