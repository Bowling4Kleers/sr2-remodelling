"""Prison yard sit-up bench: slant board with foot holder on a two-post stand. Millimetres, low end toward -y, ground at z 0. All positions are the old model's."""
PIECE=2100;CX=-2.;C,S_=.9064,.4225 # slope of the board
PZ=25.;STRIPS=[200.,560.,920.];RY,RZ=835.5,817.
SL=Fr((0,-820.,47.5),(1,0,0),(0,C,S_)) # along the board: across, up the slope, away from the board
def sec(w,h,r=5.):
 q=[(-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)];return square(q) if lod>1 else np.asarray(rounded(q,[r]*4,3 if lod<1 else 1),float)
def bead(w,h,fr,r=5.,corner=5.):
 "Weld bead in the corner round a tube w by h that meets the face fr."
 L=np.asarray(rounded([(-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)],[corner]*4,3 if lod<1 else 1),float);O=inset(L,-r);rows=[fr(O[:,0],O[:,1],-.6)]+([fr((O[:,0]+L[:,0])/2,(O[:,1]+L[:,1])/2,r*.62)] if lod<1 else [])+[fr(L[:,0],L[:,1],r)];sheet('w','weld',np.array(rows),grain='u',tol=.6,even=True,dens=1.1)
def crown(hollows,y0,y1):
 "Foam dome, worn hollows, and shallow folds across the pad where the tired skin has stretched."
 ym,yl=(y0+y1)/2,(y1-y0)/2
 def f(x,y,g):
  u,v=(x-CX)/260,(y-ym)/yl;z=15.*(1-u*u)*(1-.6*v*v)-sum(d*np.exp(-((x-a)/rx)**2-((y-b)/ry)**2) for a,b,rx,ry,d in hollows)
  return z if lod>1 else z+1.4*np.clip(g/130,0,1)**1.5*np.sin(y/48+.9*np.sin(x/95)+.8*np.sin(y/140))
 return f
def pad(nm,y0,y1,hollows):
 q=[(CX-260,y0),(CX+260,y0),(CX+260,y1),(CX-260,y1)];lay=lambda I,z:SL(I[:,0],I[:,1],z)
 if 0:
  with part(nm+'_top'):plate('p','vinyl',square(q),64.,SL.at(0,0,PZ),under='board')
  return
 L=np.asarray(rounded(q,[24.]*4,(6,2)[lod]),float) if lod<2 else square(q);R=[(22.,PZ+1.5),(20.,PZ),(5.,PZ),(0.,PZ+5),(0.,PZ+35)] if lod<2 else [(3.,PZ),(0.,PZ+35)];I=[inset(L,a) if a else L for a,_ in R]
 with part(nm+'_band'):_,c=sheet('band','band',np.array([lay(i,z) for i,(_,z) in zip(I,R)]),M0,1.2,'u',1.,(len(R),4),split=corners(L),even=False);w=I[0][c[:-1]];poly('board','board',lay(w,R[0][1]),w,dens=.6)
 cushion(nm+'_top',L,SL,PZ+35,15.,30.,crown(hollows,y0,y1),(16,14,12,12)[lod],(int(globals().get('TUNE',{}).get('A',50)),42,18,18)[lod],(1.25,.8,2.,1.2)[lod],1.15,'vinyl',M0,back=False)
 if lod<3:
  n=L-inset(L,1)
  with part(nm+'_welt',1):along('p','welt',ring(6.,6.,2.99,(2,1,1,1)[lod]),lay(L,PZ+35.4),[A(*v[:1],0,0)*1.+(SL(0,v[1],0)-SL(0,0,0)) for v in n],caps=False,tol=.8,least=(8,5),dens=1.)
def rope(a,b,r):
 "Straight weld bead from a to b, half sunk in the corner."
 along('w','weld',ring(10.,10.,4.99,2 if lod<1 else 1),[a,b],r,tol=.6,dens=1.1)
def model():
 T=lambda nm,k,w,h,a,b,r,**q:along('t','tube',sec(w,h),[a,b],r,tol=.8,dens=q.pop('dens',1.),**q)
 far=lod>1
 with part('highfoot'):T(0,0,68,66,(-415,838.,33.),(415,838.,33.),(0,-1,0),caps=far)
 with part('lowfoot'):T(0,0,65,72,(-271,-839.5,36.),(271,-839.5,36.),(0,-1,0),caps=far)
 for s,k in((-1,'l'),(1,'r')):
  with part('post'+k):T(0,0,67,68,(s*141.5,838.,64.),(s*141.5,838.,852.),(1,0,0))
  if lod<3:
   for i,(x,y,z,w,h) in enumerate(((415,838.,33.,68,66),(271,-839.5,36.,65,72))):
    with part(f'cap{i}{k}',1,share=f'cap{i}'):plate('c','plastic',rounded([(-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)],[5.]*4,2 if lod<1 else 1),4.,Fr((s*(x-1),y,z),(0,s,0),(0,0,1)),b=1.4)
   for g in(-1,1):
    with part(f'weldpost{k}{g}',1):rope((s*141.5+g*34,810.,66.5),(s*141.5+g*34,866.,66.5),(0,0,1))
 with part('spine'):T(0,0,65,50,SL(0,-6,0),SL(0,1852.,0),(1,0,0))
 with part('stem'):T(0,0,54,46,SL(0,1329.,23.),SL(0,1329.,205.),(1,0,0),caps=False)
 with part('holder'):T(0,0,39,46,SL(-284,1329.,225.),SL(278,1329.,225.),SL(0,-1,0)-SL(0,0,0),caps=far)
 if lod<3:
  with part('weldstem',1):bead(54,46,SL.at(0,1329.,25.),5.)
  with part('weldtop',0):bead(54,46,Fr(SL(0,1329.,202.),(1,0,0),SL(0,-1,0)-SL(0,0,0)),4.)
  with part('weldlow',1):rope((-31.,-827.,72.5),(31.,-827.,72.5),(0,1,0))
  with part('weldunder',1):rope((-31.,-806.5,25.5),(31.,-806.5,25.5),(0,0,1))
 n=SL(0,0,1)-SL(0,0,0)
 for s in(-1,1):
  f=Fr(SL(-3+s*64.,1329.,225.),n,np.cross((s,0,0),n)) # third direction points outward
  with part(f'sleeve{s}',share='sleeve'):turn('s','foam',[(23.5,4.),(36.,0.),(42.,3.),(45.,10.),(45.,205.),(42.,212.),(36.,215.),(22.,216.)] if lod<1 else [(23.5,2.),(38.,0.),(45.,8.),(45.,207.),(38.,215.),(22.,216.)] if lod<2 else [(0.,0.),(45.,0.),(45.,216.),(0.,216.)],f,32,tol=1. if lod<2 else 1.3)
  if 1:
   with part(f'endwasher{s}',3,share='endwasher'):turn('w','bolt',[(29.,214.),(30.,215.),(30.,218.),(28.8,219.),(0,219.)] if lod<1 else [(30.,214.),(30.,219.),(0,219.)],f,24,tol=.8)
   bolt(f'endbolt{s}',f.at(0,0,219.,17),af=17.,h=6.4,washer=False,kind='bolt',upto=1)
 R=Fr((-190.,RY,RZ),(0,1,0),(0,0,1))
 with part('rod'):turn('r','rod',[(0,0),(15.,0),(17.,2.),(17.,374.),(15.,376.),(0,376.)] if lod<1 else [(0,0),(17.,0),(17.,376.),(0,376.)],R,24 if lod<2 else 8,tol=.8 if lod<2 else 1.5)
 if lod<3:
  with part('stop',1):turn('w','rod',[(16.8,365.2),(24.,365.2),(24.,369.),(16.8,369.)],R,24,tol=.9)
 if lod<3:
  with part('cotter',0):along('p','rod',ring(5.,5.,2.49,2),[(-182.,RY,RZ+27),(-182.,RY,RZ-24),(-187.,RY+9,RZ-36)],(0,1,0),tol=.8,dens=1.4)
  with part('eye',0):along('p','rod',ring(5.,5.,2.49,2),[(-182.,RY+9*sin(a),RZ+34-9*cos(a)) for a in np.linspace(0,2*pi,11)],(1,0,0),caps=False,tol=.6,dens=1.4)
 pad('pad',54.,1077.,[(0,640,150,190,3.5),(10,240,160,150,4.5)])
 if lod<3:
  for i,y in enumerate(STRIPS):
   with part(f'strip{i}',1,share='strip'):plate('s','tube',rounded([(-110,-20),(110,-20),(110,20),(-110,20)],[4.]*4,2 if lod<1 else 1),6.,SL.at(CX,y,20.6),b=.7)
   for s in(-1,1):bolt(f'padbolt{i}{s}',Fr(SL(CX+s*80,y,20.6),(1,0,0),SL(0,-1,0)-SL(0,0,0)),af=13.,h=5.5,washer=lod<1,kind='bolt',upto=1)
