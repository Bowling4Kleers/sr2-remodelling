"""Old boat winch drum between two plate frames. Millimetres, drum along y, standing on z 0. Both ends are the same piece, turned half round.
Outline, plate size and thickness, foot angles, wedges, drum size and the 18 turns of thick wire rope are the old model's; the panel, bearing block and holes were only painted there. New: the shaft end in the bearing, rivets, rope as one real spiral."""
PIECE=2600
TRAP=[(-669.,1.),(669.,1.),(426.,1200.),(-426.,1200.)] # x, z
AXIS,PAD=605.,612.
PITCH,TURNS=72.5,19 # the first and last turn run into the plates, as rope climbs against a flange
def loop(d,r,n):
 q=inset(np.array(TRAP+TRAP[:1]),d)[:-1] if d else np.array(TRAP);return rounded(q,[r]*4,n) if lod<2 else square(q)
def frame(s):
 f=lambda x,y,z:np.stack(np.broadcast_arrays(s*np.asarray(x,float),s*np.asarray(y,float),np.asarray(z,float)),-1)
 n=(5,2,1,1)[lod];O,I,W_=loop(0,26,n),loop(108,34,n),loop(126,22,n);E=inset(O,5.) if lod<1 else O;g=lambda L,y:f(L[:,0],y,L[:,1])
 with part(f'plate{s}',share='plate'):
  R=[(E,785.),(O,780.),(O,658.),(E,653.)] if lod<1 else [(O,785.),(O,653.)];sheet('rim','rim',np.array([g(L,y) for L,y in R])[::-1],tol=.001,rows=range(len(R)),cols=range(len(O)),even=True,dens=1.)
  for k,(y,yw) in dict(o=(785.,769.),i=(653.,669.)).items():
   poly(k+'fr','web',g(E,y)[:-1],E[:-1],[(g(I,y)[:-1],I[:-1])],dens=.9)
   sheet(k+'st','web',np.array([g(I,y),g(W_,yw)]),tol=.001,rows=(0,1),cols=range(len(I)),even=True,dens=.9)
   t=np.linspace(0,2*pi,24,endpoint=False);H=np.column_stack([63*np.cos(t),PAD+63*np.sin(t)]);poly(k+'web','web',g(W_,yw)[:-1],W_[:-1],[(g(H,yw),H)] if k=='o' and lod<2 else [],dens=.9)
 F_=Fr((0,s*768.,PAD),(-s,0,0),(0,0,1));t=np.linspace(0,2*pi,(33,17,9,9)[lod]);hole=np.column_stack([58*np.cos(t),58*np.sin(t)])
 with part(f'pad{s}',share='pad'):plate('p','pad',ring(401,348,12,(3,2,1,1)[lod]) if lod<2 else square([(-200.5,-174),(200.5,-174),(200.5,174),(-200.5,174)]),27.,F_,7. if lod<1 else 0.,holes=[hole],dens=1.)
 if lod<3:
  with part(f'shaft{s}',2,share='shaft'):turn('s','grease',[(60.5,-99.),(60.5,4.),(50,4.),(47,1.),(9,1.),(6,-3.),(0,-3.)] if lod<1 else [(64.,-99.),(64.,3.),(0,3.)],F_)
 dome=[(15.,-1.),(12.4,6.4),(0,9.6)] if lod<2 else [(15.,-1.),(0,9.6)];ns=(16,8,5)[min(lod,2)]
 for i,(a,b) in enumerate(((-166,-140),(166,-140),(166,140),(-166,140))):
  with part(f'bolt{s}{i}',2,share='bolt'):turn('b','rivet',dome,F_.at(a,b,27.),ns)
 with part(f'angle{s}',share='angle'):
  L=[(785,0),(921,0),(924,3),(924,27),(921,30),(826,30),(818.2,33.2),(815,41),(815,140),(812,143),(785,143)] if lod<1 else [(785,0),(924,0),(924,30),(815,30),(815,143),(785,143)];L=np.array(L+L[:1],float)
  along('a','angle',np.column_stack([L[:,0],L[:,1]]),np.array([(-326.*s,0,0),(360.*s,0,0)]),(0,s,0),tol=.001,least=(2,len(L)),dens=1.)
 nv=A(0,.7300,.6834);e=5. if lod<1 else 0.;up=A(0,-.6834,.7300);M=A(0,857.5,75.5);h=62.25
 for i,(x0,x1) in enumerate(((-305.,-92.),(121.,334.))):
  with part(f'wedge{s}{i}',share='wedge'):
   c=lambda x,t,d:f(*(A(x,0,0)+M+up*t-nv*d));Q=[(x0+e,-h),(x1-e,-h),(x1-e,h),(x0+e,h)];xm=(x0+x1)/2;H=ring(66,44,21.9,(6,2)[min(lod,1)])[:-1] if lod<2 else None
   poly('s','wedge',np.array([c(x,t,0) for x,t in Q]),np.array(Q),[(np.array([c(xm+a,b,0) for a,b in H]),H+A(xm,0))] if lod<2 else [],dens=1.)
   if lod<2:
    H2=np.vstack([H,H[:1]]);sheet('h','grease',np.array([[c(xm+a,b,d) for a,b in H2] for d in(0.,15.)])[::-1],tol=.001,rows=(0,1),cols=range(len(H2)),even=True,dens=1.);poly('f','grease',np.array([c(xm+a,b,15.) for a,b in H]),H,dens=1.)
   if e:
    for k,(xa,xb) in enumerate(((x0+e,x0),(x1-e,x1))):sheet(f'e{k}','wedge',np.array([[c(xa,t,0),c(xb,t,e)] for t in(-h,h)]),tol=.001,rows=(0,1),cols=(0,1),dens=1.)
   lo,hi=(M-up*h-nv*e)[1:],(M+up*h-nv*e)[1:]
   for k,x in enumerate((x0,x1)):q=[lo,hi,A(hi[0],lo[1])];poly(f't{k}','wedge',np.array([f(x,*v) for v in q]),np.array(q),dens=1.)
   # back and bottom, buried in the angle: they only close the piece
 for i,(x,y,z,d) in enumerate(((-48,815,98,0),(14.5,815,98,0),(77,815,98,0),(-36,884,30,1),(65,884,30,1))):
  with part(f'rivet{s}{i}',2,share='bolt'):turn('b','rivet',dome,Fr((s*x,s*y,z),(1,0,0),(0,1,0)) if d else Fr((s*x,s*y,z),(-s,0,0),(0,0,1)),ns)
def rope():
 "One spiral, every turn its own strip of texture. The core under it carries the same picture and is the whole drum at the two far levels."
 U_={-.5:0.,-.235:37.3,0:54.3,.235:71.4,.5:108.7};y0=-PITCH*TURNS/2
 with part('rope'):
  m=(64,32,24,14)[lod];R=(338.,338.,368.,370.)[lod];t=np.linspace(0,1,m+1);sheet('core','core',np.array([[(R*cos(2*pi*a),y,AXIS+R*sin(2*pi*a)) for y in(-669.,669.)] for a in t]),tol=.001,rows=range(m+1),cols=(0,1),flat=np.array([[(y,2340*a) for y in(0.,1338.)] for a in t]),dens=.5)
  if lod<2:
   m=(64,32)[lod];w=[(-.5,343.),(-.235,375.5),(.235,375.5),(.5,343.)] if lod<1 else [(-.5,348.),(0,378.),(.5,348.)];t=np.linspace(0,1,m+1)
   for i in range(TURNS):
    G=np.array([[(r*cos(2*pi*a),y0+(i+a+c)*PITCH,AXIS+r*sin(2*pi*a)) for c,r in w] for a in t]);sheet(f't{i:02d}','rope',G,tol=.001,rows=range(m+1),cols=range(len(w)),flat=np.array([[(U_[c],2340*a) for c,_ in w] for a in t]),dens=1.1)
def model():
 for s in(1,-1):frame(s)
 rope()
