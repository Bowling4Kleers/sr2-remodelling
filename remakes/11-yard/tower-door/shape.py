"""Ceiling hatch of the prison tower: eight planks in a mitred timber frame. Millimetres. In the game it is seen from below only, so the good face looks down: frame front at z 0, planks at z 26, the skirt runs up to z 148 into the ceiling.
Outline, frame profile, molding and the width of every plank are the old model's. New: strap hinges, a pull handle and nails, all inside the recess, and a plain upper side with two battens."""
PIECE=2000
X,Y=767.,721. # half size
CUT=[-692,-542,-378,-213,-45,133,336,498,692] # joints between the planks, read from the old picture
UP=[0.,.9,.2,1.2,.3,.8,0.,.6] # some planks sit a little deeper
SEC=[(0,148,3),(0,19.,3),(2.2,16.4,0),(61.5,.9,1),(63.5,0.,3),(65.,1.4,0),(66.5,9.5,1),(69.5,11.2,0),(73.,11.6,0),(75.,14.,0),(77,27.,3)] # depth inward, height, levels that keep it
def frame():
 f=[q for q in SEC if q[2]>=lod];P=np.array([(d,z) for d,z,_ in f],float);v=np.concatenate([[0],np.linalg.norm(np.diff(P,axis=0),axis=1).cumsum()])
 with part('frame',orient=False):
  for n,(ox,oy),(ux,uy),L in(('f',(0,-1),(1,0),X),('r',(1,0),(0,1),Y),('b',(0,1),(-1,0),X),('l',(-1,0),(0,-1),Y)):
   R=Y if L==X else X;G=[];U=[]
   for (d,z),w in zip(P,v):G.append([(ox*(R-d)+ux*s*(L-d),oy*(R-d)+uy*s*(L-d),z) for s in(-1,1)]);U.append([(s*(L-d)+L,w) for s in(-1,1)])
   sheet(n,'frame',np.array(G)[::-1],tol=.001,rows=range(len(P)),cols=(0,1),flat=np.array(U)[::-1],grain='u',dens=1.)
   I=np.array([[(ox*(R-d)+ux*s*(L-d),oy*(R-d)+uy*s*(L-d),z) for s in(-1,1)] for d,z in((77,71.),(77,148.),(0,148.))]);U=np.array([[(s*(L-d)+L,w) for s in(-1,1)] for d,w in((77,0.),(77,77.),(0,154.))]);sheet(n+'t','back',I[::-1],tol=.001,rows=(0,1,2),cols=(0,1),flat=U[::-1],grain='u',dens=.52)
def planks():
 with part('planks',orient=False):
  for i in range(8):
   a,b=CUT[i]+1.6,CUT[i+1]-1.6;z=26.+UP[i];m=(a+b)/2
   if lod<1:S=[(a,58.),(a,z+4.),(a+3.2,z+.2),(m,z+1.8 if i%2 else z-0.),(b-3.2,z+.2),(b,z+4.),(b,58.)]
   elif lod<2:S=[(a,45.),(a,z+3.),(a+3.,z),(b-3.,z),(b,z+3.),(b,45.)]
   elif lod<3:S=[(a-1.6,z+5.),(a+3.5,z),(b-3.5,z),(b+1.6,z+5.)]
   else:S=[(CUT[i],26.),(CUT[i+1],26.)]
   if lod<1 and i%2==0:S[3]=(m,z+1.6)
   S=np.array(S);v=np.concatenate([[0],np.linalg.norm(np.diff(S,axis=0),axis=1).cumsum()]);G=np.array([[(x,s*644.,h) for x,h in S] for s in(1,-1)]);k0=np.interp(m,S[:,0],v) if lod<3 else v.mean()
   sheet(f'p{i}','plank',G,tol=.001,rows=(0,1),cols=range(len(S)),flat=np.stack(np.meshgrid(v-k0+110,(0.,1294.)),-1),grain='v',dens=1.15)
  q=np.array([(-693.,-646.),(693.,-646.),(693.,646.),(-693.,646.)])
  if lod<2:poly('gap','gap',np.column_stack([q,0*q[:,0]+(57.5 if lod<1 else 44.5)])[::-1],(q*A(-1,1))[::-1],dens=.45)
  q=np.array([(-690.,-644.),(690.,-644.),(690.,644.),(-690.,644.)]);poly('top','back',np.column_stack([q,0*q[:,0]+71.]),q,dens=.52)
 if 1:
  for i,y in enumerate((-330.,330.)):
   with part(f'batten{i}',orient=False,share='batten'):
    x0,x1,y0,y1,z0,z1=-640.,640.,y-60,y+60,70.5,116.
    for n,P,u in(('t',[(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)],(1280,120)),('f',[(x0,y0,z0),(x1,y0,z0),(x1,y0,z1),(x0,y0,z1)],(1280,45.5)),('b',[(x1,y1,z0),(x0,y1,z0),(x0,y1,z1),(x1,y1,z1)],(1280,45.5)),('r',[(x1,y0,z0),(x1,y1,z0),(x1,y1,z1),(x1,y0,z1)],(120,45.5)),('l',[(x0,y1,z0),(x0,y0,z0),(x0,y0,z1),(x0,y1,z1)],(120,45.5))):poly(n,'back',np.array(P,float),np.array([(0,0),(u[0],0),u,(0,u[1])],float),dens=.52)
down=lambda x,y,z:Fr((x,y,z),(1,0,0),(0,-1,0)) # looks down
def iron():
 for i,y in enumerate((-385.,385.)):
  with part(f'strap{i}',share='strap'):
   # forged strap: broad at the knuckle, drawn out to a round leaf
   a=np.linspace(-pi*.72,pi*.72,(17,9,5,3)[lod]);tip=np.column_stack([858+25*np.cos(a),25*np.sin(a)]);L=np.vstack([[(12,30.),(12,-30.)],tip]);L=np.vstack([L,L[:1]]);plate('s','iron',L,8.,down(-690.,y,28.),(1.2 if lod<1 else 0.),dens=1.25)
   if lod<2:turn('k','iron',[(0,-31.),(7.6,-31.),(8.4,-30.),(8.4,30.),(7.6,31.),(0,31.)] if lod<1 else [(0,-31.),(8.4,-31.),(8.4,31.),(0,31.)],Fr((-679.,y,17.5),(1,0,0),(0,0,-1)),(16,8,5)[lod],dens=1.25)
  for j,x in enumerate((-618.,-460.,-296.,-130.)):
   with part(f'bolt{i}{j}',2,share='bolt'):
    P=square([(-9.5,-9.5),(9.5,-9.5),(9.5,9.5),(-9.5,9.5)]);plate('b','iron',P,6.,down(x,y,20.6),(2. if lod<1 else 0.),dens=1.25)
 with part('pull'):
  if lod<3:
   for j,y in enumerate((-82.,82.)):plate(f'f{j}','iron',ring(44.,58.,8.,(3,1,1)[lod]),5.,down(596.,y,28.),(.8 if lod<1 else 0.),dens=1.25)
  n=(9,5,3,3)[lod];t=np.linspace(0,pi/2,n);r=17.;c=[(596.,-82.,25.)]+[(596.,-82.+r-r*cos(q),21.-r*sin(q)+4.) for q in t[1:]]+[(596.,82.-r+r*cos(q),21.-r*sin(q)+4.) for q in t[::-1][:-1]]+[(596.,82.,25.)] if lod<3 else [(596.,-80.,26.),(596.,-66.,8.),(596.,66.,8.),(596.,80.,26.)]
  R=6.2;s=(14,8,5,4)[lod];an=np.linspace(0,2*pi,s+1);along('h','iron',np.column_stack([R*np.cos(an),R*np.sin(an)]),np.array(c),(1,0,0),tol=.001,dens=1.25)
 if lod<3:
  for i in range(8):
   for j,(s,y) in enumerate([(s,y) for y in(-330,330) for s in(-1,1)]):
    x=(CUT[i]+CUT[i+1])/2+s*(CUT[i+1]-CUT[i])*.27+((i*37+j*13)%9-4);yy=y+((i*29+j*17)%23-11)
    with part(f'nail{i}{j}',2,share='nail'):turn('n','iron',[(6.8,-1.6),(4.6,1.6),(0,2.6)] if lod<1 else [(6.8,-1.6),(0,2.6)],down(x,yy,25.9+UP[i]),(9,5,3)[lod],dens=1.25)
def model():frame();planks();iron()
