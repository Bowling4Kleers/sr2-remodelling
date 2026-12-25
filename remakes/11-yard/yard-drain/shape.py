"""Arched yard drain: a steel frame made of one arched body with a raised outer band and a foot beam, square bolts through the band, three square iron bars welded in. Millimetres; the opening is seen along x, the arch runs along y.
Outline, thickness, slight turn and places of the bars are the old model's; the bar at y -246 sits 14 mm further in, or it would cut the face. New: smooth arch, raised band, bolts, weld beads, bars thinned by rust."""
PIECE=2600
Q=A((524.5,113,383.5,113),(494,311,361,252),(342,501,250,389),(122,599,89,463),(-122,599,-89,463),(-342,501,-250,389),(-494,311,-361,252),(-524.5,113,-383.5,113)) # outer y z, inner y z
SS=np.concatenate([[0],np.linalg.norm(np.diff((Q[:,:2]+Q[:,2:])/2,axis=0),axis=1).cumsum()]);LEN=SS[-1]
def spline(x,Y,q):
 "Natural cubic through the stations."
 n=len(x);h=np.diff(x);M=np.eye(n);R=np.zeros_like(Y)
 for i in range(1,n-1):M[i,i-1:i+2]=h[i-1],2*(h[i-1]+h[i]),h[i];R[i]=6*((Y[i+1]-Y[i])/h[i]-(Y[i]-Y[i-1])/h[i-1])
 m=np.linalg.solve(M,R);q=np.asarray(q,float);i=np.clip(np.searchsorted(x,q)-1,0,n-2);a=((x[i+1]-q)/h[i])[...,None];b=1-a;return a*Y[i]+b*Y[i+1]+((a**3-a)*m[i]+(b**3-b)*m[i+1])*(h[i]**2)[...,None]/6
def arc(s,f):
 "Point of the arch: s along it from the right foot, f from the opening (0) to the outside (1)."
 q=spline(SS,Q,s);return q[...,2:]+(q[...,:2]-q[...,2:])*np.asarray(f,float)[...,None]
def wall(x):return Fr((x,0,0),(.0120,1,0),(0,0,1)) # along the arch, up, through the wall
def shut(L):return np.vstack([L,L[:1]])
def out(y,z):return 543.-18.5*z/113
def frame():
 "Steel body with a raised outer band on both faces, a foot beam, and square bolts through the band."
 s=np.linspace(0,LEN,(33,17,11,9)[lod]);o=np.ones(len(s));a=arc(s,.985*o);b=arc(s[::-1],0*o)
 with part('arch'):plate('s','steel',shut(np.vstack([a,A((-522.,96.),(-383.5,96.)),b,A((383.5,96.),(522.,96.))])),120.,wall(-60.),5.,tol=(.5,.5,.5,.5)[lod])
 with part('foot'):plate('s','steel',shut(A((-539.,3.),(539.,3.),(521.,112.5),(-521.,112.5))),117.,wall(-58.5),5.,tol=.5)
 a=arc(s,o);b=arc(s[::-1],.5*o)
 with part('band'):plate('s','steel',shut(np.vstack([a,A((-out(0,48.)+2,48.),(-458.,48.)),b,A((458.,48.),(out(0,48.)-2,48.))])),132.,wall(-66.),4.,tol=.5)
 with part('beam'):plate('s','steel',shut(A((-543.,0.),(543.,0.),(out(0,56.),56.),(-out(0,56.),56.))),129.,wall(-64.5),4.,tol=.5)
 P=[tuple(arc(np.array([LEN*t]),np.array([.75]))[0]) for t in(.07,.21,.355,.5,.645,.79,.93)]+[(y,28.) for y in(-500.,-250.,0.,250.,500.)]
 for m,(y,z) in enumerate(P):
  for e in range(2):
   d=(65.5 if m<7 else 64.);f=Fr(((d if e else -d)+.012*y,y,z),(0,1,0),(0,0,1)) if e else Fr((-d+.012*y,y,z),(0,0,1),(0,1,0))
   with part(f'bolt{e}{m:02d}',3,share='bolt',face=f.z if lod>1 else None):
    q=ring(26.,26.,.001)[:-1] if 0 else A((-13,-13),(13,-13),(13,13),(-13,13));h=70.5-d if lod<2 else 1.5
    if lod>1:poly('n_top','bolt',f(q[:,0],q[:,1],q[:,0]*0+h),q)
    else:plate('n','bolt',shut(q),h,f,0)
BARS=((13.5,-3.,492.),(-9.5,239.,428.),(23.5,-246.,428.))
def bars():
 sec=ring(48.,48.,3.5,1)
 for i,(x,y,z1) in enumerate(BARS):
  z=A(78.,112.,150.,215.,300.,370.,z1);k=(1.10,1.10,1.0,.93,.90+.02*i,.95,1.);w=A(0,0,.6,1.,.4,-.5,0)*(2.5,-2.,1.8)[i]
  with part(f'bar{i}'):along('b','iron',sec,np.stack([x+w,y-.6*w,z],1),(1,0,0),scale=lambda j,s,k=k:s*k[j],tol=(.35,.5,.7,.7)[lod])
  with part(f'weld{i}'):plate('l','weld',(ring(64.-2*i,62.+2*i,12.,3 if lod<1 else 1) if lod<2 else ring(64.-2*i,62.+2*i,.001,1)),8.,Fr((x,y,110.5),(1,0,0),(0,1,0)),3.,tol=.5)
def model():frame();bars()
