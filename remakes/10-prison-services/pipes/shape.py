"""Thick wall pipe: upright run with a bend at the top, sleeves and two bolted flanges at the old collars' places, three wall clamps. Millimetres, z up, the wall toward +y.
Pipe size, bend, collars and clamps stand where the old model has them. New: round shapes, flange pairs with bolts, clamp feet screwed to the wall, an open pipe end."""
X,Y,R=-104.,-6.,134. # axis, radius
SLEEVES=((30,93),(1632,1694),(2449,2511),(2621,2683),(4242,4304),(6132,6194));FLANGES=(3516,4045);CLAMPS=(838.,3011.,5235.);CUTS=(0.,2480.,4273.,6163.)
UP=lambda z=0.:Fr((X,Y,z),(1,0,0),(0,1,0))
def pipe():
 for k,(a,b) in enumerate(zip(CUTS,CUTS[1:])):
  with part(f'run{k}'):turn('p','pipe',([(0,a)] if k<1 else [])+[(R,a),(R,b)],UP(),48,tol=1.2)
 B=236.;Z=6539.-B;t=np.linspace(0,pi/2,13);P=[(X,Y,6150)]+[(X+B*(1-cos(q)),Y,Z+B*sin(q)) for q in t]+[(150,Y,6539),(264,Y,6539)]
 with part('bend'):
  along('b','pipe',circle(R,n=48)[::1],np.array(P,float),(0,1,0),caps=False,least=(4,(48,24,12,8)[lod]),tol=(1.,1.,1.,1.)[lod])
  turn('mouth','inside',[(R,0),(R-9,0),(R-9,-34),(0,-34)],Fr((264,Y,6539),(0,1,0),(0,0,1)),48,tol=.9)
def ringed(name,share,prof,f):
 with part(name,share=share):turn('c','collar',prof,f,48,tol=1.2)
def sleeve(name,h,f):
 "Wall and two end rings. Farthest away one flat cap closes each end: the pipe covers its middle."
 S=174.
 with part(name,share='sleeve'):
  turn('w','collar',[(S-6,0),(S,6),(S,h-6),(S-6,h)],f,48,tol=1.2,cap=lod>2)
  if lod<3:turn('lo','collar',[(R-1,0),(S-6,0)],f,48,tol=1.2);turn('hi','collar',[(S-6,h),(R-1,h)],f,48,tol=1.2)
def collars():
 S=174.
 for k,(a,b) in enumerate(SLEEVES):sleeve(f'sleeve{k}',b-a,UP(a))
 sleeve('sleeve6',62.,Fr((30,Y,6539),(0,1,0),(0,0,1)))
 for k,z in enumerate(FLANGES): # two flanges with the gasket between them, one outline so the farthest level can close the groove
  ringed(f'flange{k}','flange',[(R-1,0),(S-2,0),(S,2),(S,34),(S-2,36),(161,36),(161,48),(S-2,48),(S,50),(S,82),(S-2,84),(R-1,84)],UP(z))
  for i in range(8):
   q=(i+.5)*pi/4
   for j in(0,1):nut(f'bolt{k}{i}{j}',Fr((X+155*cos(q),Y+155*sin(q),z+84-.5 if j else z+.5),(cos(q),sin(q),0),(-sin(q),cos(q),0) if j else (sin(q),-cos(q),0)),11.5,13)
def nut(name,f,r,h):
 t=np.linspace(0,2*pi,7 if lod<2 else 5)
 with part(name,2,share='bolt'):plate('b','bolt',np.stack([r*np.cos(t),r*np.sin(t)],1),h,f,(1.2,.0,.0,.0)[lod])
def clamps():
 r=R+2.4;t=np.linspace(0,-pi,25)
 for k,z in enumerate(CLAMPS):
  c=lambda g,q0,q1:[(X+g*(r+9-9*sin(q)),182.6-9+9*cos(q),z) for q in np.linspace(q0,q1,5)]
  P=[(X+r+44,182.6,z)]+c(1,0,pi/2)+[(X+r*cos(q),Y+r*sin(q),z) for q in t]+c(-1,pi/2,0)+[(X-r-44,182.6,z)]
  with part(f'clamp{k}',share='clamp'):along('c','clamp',ring(30,5,0,1),np.array(P,float),(0,0,1),least=((8,5) if lod<3 else (4,5)),tol=(1.,1.,1.,1.6)[lod],dens=1.2)
  for s in(-1,1):nut(f'foot{k}{s}',Fr((X+s*(r+25),180.6,z),(1,0,0),(0,0,1)),8.5,8)
def model():
 pipe();collars();clamps()
