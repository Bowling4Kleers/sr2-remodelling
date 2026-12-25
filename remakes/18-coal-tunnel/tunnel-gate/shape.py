"""Rusty flat-bar gate of the coal tunnel, arched head, broken open at the right post. Millimetres, x right, y away, z up, floor 0, middle of the box at x 0 and y 0.
Two posts, floor bar and arch are welded; the right post is cut and its stumps bent out. Seven level bars and one pulled-out lock bar are pierced by six uprights and pinned with rivets at every crossing.
Every bar has the old model's place, slope, size and bend. New: true arch, rounded bar edges, smooth bends, torn stump ends, rivets on both sides."""
PIECE=3100
from math import asin
def arch(x):return 3067.2-3245.4+np.sqrt(3245.4**2-np.asarray(x,float)**2) # its upper edge
def herm(x,X,Y,M):
 "Smooth curve through points with given slopes."
 i=min(max(int(np.searchsorted(X,x))-1,0),len(X)-2);h=X[i+1]-X[i];t=(x-X[i])/h
 return (1+2*t)*(1-t)**2*Y[i]+t*(1-t)**2*h*M[i]+t*t*(3-2*t)*Y[i+1]+t*t*(t-1)*h*M[i+1]
def sec(w,h,r):return ring(w,h,(r,r,0,0)[lod],(2,1,1,1)[lod])
def frame():
 "Two posts, floor bar between them, arch on top, butt welded. The right post is cut: both stumps bend toward the viewer."
 def torn(e):return lambda i,k:np.array(k)*((.80,.88) if lod<2 and i==e else (1,1))
 lo=[(1194.3,64.9,0.),(1194.3,64.9,700.),(1194.3,60.9,762.),(1193.8,39.,815.),(1193.3,-1.,882.),(1193.,-5.6,891.)];up=[(1193.,-20.5,1085.),(1193.3,-16.,1095.),(1193.8,38.,1207.),(1194.3,60.7,1253.),(1194.3,64.9,1316.),(1194.3,64.9,2807.)]
 if lod>1:lo=[lo[0],(1194.3,64.9,750.),lo[-1]];up=[up[0],(1194.3,64.9,1264.),up[-1]]
 with part('postleft'):along('b','iron',sec(62,31.4,3.),[(-1194.3,64.9,z) for z in(0,2807.)],(0,1,0),tol=.001)
 with part('postlow'):along('b','iron',sec(62,31.4,3.),lo,(0,1,0),scale=torn(len(lo)-1),tol=.001)
 with part('posthigh'):along('b','iron',sec(62,31.4,3.),up,(0,1,0),scale=torn(0),tol=.001)
 with part('floorbar'):along('b','iron',sec(60.8,31.,3.),[(x,64.9,15.6) for x in(-1178.7,1178.7)],(0,1,0),caps=False,tol=.001)
 X=np.linspace(-1209.7,1209.7,(23,13,9,7)[lod]);k=np.array(sec(60.8,31.2,3.));C=list(range(len(k)));P=np.array([np.stack([0*k[:,0]+x,64.9+k[:,0],float(arch(x))+(k[:,1]-15.6)/cos(asin(x/3245.4))],1) for x in X]) # cut upright at both ends, flush with the posts
 with part('archbar'):
  sheet('b','iron',P,tol=.001,rows=list(range(len(X))),cols=C,even=True)
  for e,m in((0,'a'),(-1,'b')):poly('b_'+m,'iron',P[e][:-1],k[:-1],dens=.8)
LEVEL=((261.5,350.5),(689.2,689.2),(1409.5,1361.),(1705.5,1705.5),(2023.,1968.),(2352.,2404.),(2721.6,2721.6)) # middle height at the left and right post
XB,YB,ZB=(-1178.9,391.,784.,979.,1144.),(64.4,64.4,34.5,-3.5,-66.),(940.,994.,1008.,984.,938.)
def bent(x):return np.array([x,herm(x,XB,YB,(0,0,-.135,-.27,-.42)),herm(x,XB,ZB,(.034,.034,-.04,-.2,-.3))])
UP=((-948.2,-948.2),(-588.9,-588.9),(-229.6,-229.6),(121.2,130.),(564.,489.),(849.,849.)) # middle at the floor and at the arch
def bulge(z):
 h=309. if z<1011 else 339.;t=abs(z-1011.)/h;return 28.5*cos(pi/2*t)**2 if t<1 else 0.
def level():
 for i,(a,b) in enumerate(LEVEL):
  with part(f'level{i}',share=f'level{(0,1,2,3,1,2,3)[i]}'):along('b','iron',sec(57,59.4,3.),[(x,64.4,a+(b-a)*(x+1178.9)/2357.3) for x in(-1178.9,1178.4)],(0,1,0),caps=False,tol=.001)
 X=[-1178.9]+list(np.linspace(391.,1144.,(14,7,4,4)[lod]))
 with part('lockbar'):along('b','iron',sec(57,59.4,3.),[bent(x) for x in X],(0,1,0),tol=.001)
def upright():
 for i,(a,b) in enumerate(UP):
  t=float(arch(b))-16.-(4. if i==4 else 0.);Z=[31.2,t]
  if i==5:Z=[31.2]+([702.,790.,868.,940.,1011.,1090.,1170.,1255.,1350.] if lod==0 else [702.,860.,1011.,1180.,1350.] if lod==1 else [702.,1011.,1350.])+[t]
  if i<5: # ends cut level, so the foot sits flat on the floor bar
   k=np.array(sec(64,23.4,2.6));C=list(range(len(k)))
   with part(f'upright{i}'):sheet('b','iron',np.array([np.stack([x+k[:,0],54.5+k[:,1],0*k[:,0]+z],1) for x,z in((a,19. if i==4 else 31.1),(b,t))]),tol=.001,rows=[0,1],cols=C,even=True)
   continue
  with part(f'upright{i}'):along('b','iron',sec(64,23.4,2.6),[(a+(b-a)*(z-18.)/(t-18.),54.5-(bulge(z) if i==5 else 0),z) for z in Z],(1,0,0),caps=False,tol=.001)
def pin(name,o,x):
 f=Fr(tuple(o),tuple(x),(0,0,1));q=[(13.,-.5),(12.2,4.),(8.2,8.),(0,9.6)] if lod==0 else [(13.,-.5),(9.6,7.),(0,9.6)]
 with part(name,2,share='pin',face=f.z):
  if lod>1:c=circle(12.,n=4)[:-1];poly('flat','pin',f(c[:,0],c[:,1],.5),c,dens=1.2)
  else:turn('r','pin',q,f,n=12,shape=lambda t,r:1.,dens=1.2)
def pins():
 for i,(a,b) in enumerate(UP):
  xz=lambda z:a+(b-a)*(z-18.)/(float(arch(b))-34.)
  for j,(l,r) in enumerate(LEVEL):
   z=(l+r)/2;x=xz(z);z=l+(r-l)*(x+1186.)/2372.;x=xz(z)
   pin(f'pinf{i}{j}',(x,35.9,z),(1,0,0));pin(f'pinb{i}{j}',(x,92.9,z),(-1,0,0))
  x=xz(1000.);o=bent(x);t=bent(x+1)-bent(x-1);t=unit(np.array([t[0],t[1],0.]));n=np.array([t[1],-t[0],0.])
  pin(f'pinf{i}7',o+n*28.5,t);pin(f'pinb{i}7',o-n*28.5,-t)
def model():frame();level();upright();pins()
