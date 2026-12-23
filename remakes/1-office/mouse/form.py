"""Shape of the mouse in millimetres. X across, +Y is the cable end, Z up, 0 is the pad.
Footprint and height follow the original SR2 mouse (object 1236: 100.7 x 64.5 x 35.7 mm at world size). Details follow the Logitech M-S69.
The case is described on a flat 'map' (q): direction from the middle and distance walked over the surface. The same map is the texture layout."""
import numpy as np
from math import pi
K=1.46                      # map radius against plan radius: walking over the dome is longer than its plan
ZP=8.;ZF=.8;NTOP=3.0;NTUB=2.3 # parting line height, underside height, roundness
half=[(0,50.4),(9,50.2),(18,49.1),(24.5,47.2),(28.6,43.8),(30.6,38),(31.7,29),(32.25,18),(32.2,7),(31.6,-4),(30.2,-15),(27.6,-26),(23.4,-36),(17,-44),(9.2,-49),(0,-50.4)]
def _outline():
 p=np.array(half+[(-x,y) for x,y in half[-2:0:-1]],float);n=len(p);t=np.arange(n*40)/40;i=t.astype(int);u=(t-i)[:,None]
 a,b,c,d=[p[(i+k)%n] for k in(-1,0,1,2)];q=.5*(2*b+(c-a)*u+(2*a-5*b+4*c-d)*u*u+(3*b-a-3*c+d)*u**3)
 f=np.arctan2(q[:,1],q[:,0]);r=np.hypot(*q.T);o=np.argsort(f);A=np.linspace(-pi,pi,2881);R=np.interp(A,f[o],r[o],period=2*pi)
 w=np.exp(-.5*(np.arange(-60,61)/16)**2);w/=w.sum();R=np.convolve(np.r_[R[-61:-1],R[:-1],R[:60]],w,'valid');return A,np.r_[R,R[0]]
AR,RR=_outline()
def R(f):
 """Plan radius of the parting line, cubic between samples so shading stays even."""
 t=(np.mod(np.asarray(f)+pi,2*pi))/(2*pi)*2880;i=np.floor(t).astype(int);u=t-i;a,b,c,d=[RR[(i+k)%2880] for k in(-1,0,1,2)]
 return .5*(2*b+(c-a)*u+(2*a-5*b+4*c-d)*u*u+(3*b-a-3*c+d)*u**3)
def _table(n,lo,h,r):
 """Even walking distance along a superellipse quarter: returns a, d, zeta."""
 t=np.linspace(0,pi/2,20001);d=np.sin(t)**(2/n);z=np.cos(t)**(2/n);s=np.r_[0,np.cumsum(np.hypot(np.diff(d)*r,np.diff(z)*h))];a=np.linspace(0,1,4001);T=np.interp(a*s[-1],s,t);return a,np.sin(T)**(2/n),np.cos(T)**(2/n)
TA,TD,TZ=_table(NTOP,0,26,38)
def spline(xs,ys):
 xs,ys=np.array(xs,float),np.array(ys,float);n=len(xs);h=np.diff(xs);A=np.eye(n);b=np.zeros(n)
 for i in range(1,n-1):A[i,i-1:i+2]=h[i-1],2*(h[i-1]+h[i]),h[i];b[i]=6*((ys[i+1]-ys[i])/h[i]-(ys[i]-ys[i-1])/h[i-1])
 m=np.linalg.solve(A,b)
 def f(x):
  x=np.clip(x,xs[0],xs[-1]);i=np.clip(np.searchsorted(xs,x)-1,0,n-2);t=x-xs[i];return ys[i]+t*((ys[i+1]-ys[i])/h[i]-h[i]*(2*m[i]+m[i+1])/6)+t*t*m[i]/2+t**3*(m[i+1]-m[i])/(6*h[i])
 return f
crown=spline([-52,-40,-26,-10,6,20,34,46,52],[19.5,24.8,30.4,34.4,35.7,35.2,32.9,29.4,27.0])
WY,WR,WW=31.,12.5,7.2        # wheel centre, radius, width
SLOT=(9.2,26.4)              # opening round the wheel, long enough for it to turn without touching the buttons
WZ=36.0-WR
SEAM=.28;CENT=.24            # half gaps
def seam(x):return 10.+7.*(np.abs(x)/30)**1.7
DY,DL=30.2,15.6
def dish(x,y):
 """Sunken almond round the wheel, with a crisp rim."""
 v=(y-DY)/DL;t=np.minimum(v*v,1);w=8.9*(1-t)**.85+1e-6;return -1.2*(1-t)**.6*np.maximum(0,1-(x/w)**2)*(np.abs(v)<1)
def F(q,sunk=True):
 """Map point to the top case surface."""
 q=np.asarray(q,float);f=np.arctan2(q[...,1],q[...,0]);r=R(f);a=np.clip(np.hypot(q[...,0],q[...,1])/(K*r),0,1);d=np.interp(a,TA,TD);z=np.interp(a,TA,TZ)
 x=np.cos(f)*r*d;y=np.sin(f)*r*d;h=ZP+(crown(y)-ZP)*z
 return np.stack([x,y,h+(dish(x,y) if sunk else 0)],-1)
def normal(q,fn=F,e=.12):
 q=np.asarray(q,float);m=np.hypot(q[...,0],q[...,1])/(K*R(np.arctan2(q[...,1],q[...,0])));q=q*np.minimum(1,(1-.004)/np.maximum(m,1e-9))[...,None]
 a=fn(q+[e,0])-fn(q-[e,0]);b=fn(q+[0,e])-fn(q-[0,e]);n=np.cross(a,b);return n/np.maximum(np.linalg.norm(n,axis=-1,keepdims=True),1e-12)
def rim(f,k=1.):f=np.asarray(f,float);r=K*R(f)*k;return np.stack([np.cos(f)*r,np.sin(f)*r],-1)
def solve(q,want,comp=(0,1),n=30):
 """Move map points until the chosen coordinates of the surface are right."""
 q=np.array(q,float);want=np.asarray(want,float);c=list(comp)
 for _ in range(n):
  e=.05;J=np.stack([(F(q+[e,0],0)-F(q-[e,0],0))[...,c],(F(q+[0,e],0)-F(q-[0,e],0))[...,c]],-1)/(2*e);r=want-F(q,0)[...,c];d=np.linalg.solve(J+1e-9*np.eye(2),r[...,None])[...,0];l=np.linalg.norm(d,axis=-1,keepdims=True);q=q+d*np.minimum(1,2/np.maximum(l,1e-9))
 return q
# --- lower tray. Its own map: the flat underside as it is, walls folded outward round it
def inset(f):
 s=np.sin(f);c=np.cos(f);return 4.2+1.0*np.maximum(s,0)**4+8.2*np.maximum(-s,0)**3
UB,UD,UZ=_table(NTUB,0,ZP-ZF,6)   # d grows 0..1 while z falls 1..0
def wall(f,b):
 """b 0 at the underside edge, 1 at the parting line."""
 f,b=np.broadcast_arrays(np.asarray(f,float),np.asarray(b,float));d=np.interp(b,UB,UD);z=np.interp(b,UB,UZ);r=R(f)-inset(f)*(1-d);return np.stack([np.cos(f)*r,np.sin(f)*r,ZF+(ZP-.28-ZF)*(1-z)],-1)
def wall_map(f,b):
 f=np.asarray(f,float);r=R(f)-inset(f)+np.asarray(b)*(np.hypot(inset(f),ZP-ZF)*1.12);return np.stack([np.cos(f)*r,np.sin(f)*r],-1)
def floor_rim(f):f=np.asarray(f,float);r=R(f)-inset(f);return np.stack([np.cos(f)*r,np.sin(f)*r],-1)
# underside layout, plan millimetres
RING=(0,-4.,18.);BALL=(0,-4.,11.,7.5)          # retaining ring centre and radius; ball centre, radius, opening radius
FEET=[(-17.2,39.7,3.6),(17.2,39.7,3.6),(-14.5,-25.6,3.9),(14.5,-25.6,3.9)];SCREW=(0,-28.,3.3)
LABEL=(0,20.2,44,29.4,3.4)                      # sunken legend panel x y w h r
SIZE={'Shell':(2048,2048,108.,(0.,-23.)),'Keys':(2048,1536,100.,(0.,42.)),'Tray':(2048,2048,114.,(0,0))} # px w, px h, width mm, centre
def uv(name,q):
 w,h,mm,c=SIZE[name];q=np.asarray(q,float);return np.stack([(q[...,0]-c[0])/mm+.5,(q[...,1]-c[1])/(mm*h/w)+.5],-1)
if __name__=='__main__':
 f=np.linspace(-pi,pi,721);q=np.stack(np.meshgrid(np.linspace(-1,1,201),np.linspace(-1,1,201)),-1).reshape(-1,2);g=np.concatenate([rim(f,k) for k in np.linspace(.01,1,120)]);p=F(g);print('size',np.ptp(p,axis=0),'top',p[:,2].max());print('map',g.min(0),g.max(0));s=g[(p[:,1]>9)];print('front map',s.min(0),s.max(0));t=wall_map(f,1.);print('tray map',t.min(0),t.max(0))
 for y in(45,31,10,-20,-45):print(y,F(solve([[0,y*1.3]],[[0,y]]),0)[0].round(2))
