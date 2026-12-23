"""Two slim two-film X-ray viewers side by side on the ward wall (SR2 PiInt_decal15, four films). Millimetres: x to the viewer's right, wall at y 0, front toward -y, z 0 at the lower edge of the boxes.
Film width, order, gap and place follow the game mesh; boxes, split lower rail and ledge follow the photographed Maxant Techline, grip rail, rockers, rating plate and cord nut the Wolf Trimline of 1997."""
exec(compile((K/'steel_file.py').read_text(encoding='utf8'),'steel_file.py','exec'))
from contextlib import contextmanager
@contextmanager
def onto(m):
 global M0
 a,M0=M0,m;yield;M0=a
def _on(f):
 "Builders use the sheet that is current when they are called."
 import inspect
 i=list(inspect.signature(f).parameters).index('mat')
 def g(*a,**k):
  if len(a)<=i:k.setdefault('mat',M0)
  return f(*a,**k)
 return g
along,sheet,plate=_on(along),_on(sheet),_on(plate)
nn=lambda *v:v[min(lod,len(v)-1)]
EN='enamel';BK='black';ST='steel';ZN='nickel'
BW,BH,GAP=901.,448.,22.;OP=74.;CX=((BW+GAP)/-2,(BW+GAP)/2) # box size, gap, depth of the opal sheets, middles of the boxes
FR=lambda x,z,out:Fr((x,-out,z),(1,0,0),(0,0,1))
# film: middle x, turn in degrees, curl of lower left and lower right corner
FILM=((CX[0]-223,.45,2.,4.5),(CX[0]+222,-.55,5.5,1.5),(CX[1]-222,.3,1.5,3.),(CX[1]+224,-.75,3.,7.))
FW,FH,FZ=432.,350.,82.+175.
def pol(name,kind,P,q,holes=(),dens=1.):poly(name,kind,P,q,holes,mat=M0,dens=dens)
def flat(name,kind,fr,L,z=0,holes=(),dens=1.):q=np.asarray(L,float);pol(name,kind,fr(q[:,0],q[:,1],z),q,[(fr(np.asarray(h)[:,0],np.asarray(h)[:,1],z),np.asarray(h)) for h in holes],dens)

def bar(name,kind,S,x0,x1,dens=1.):
 "Straight folded strip along the box; section as (height, distance from the wall)."
 S=np.array(S+S[:1],float);along(name,kind,S,np.array([(x0,0,0),(x1,0,0)]),(0,0,1),tol=(.02,1.2,.9,.6)[lod],least=(2,5),dens=dens)
def box_(i):
 cx=CX[i];f=Fr((cx,0,BH/2),(1,0,0),(0,0,1));L=rr(BW,BH,1.6,1);h=BW/2
 with part(f'housing{i}',orient=False):
  R=[(L,0),(L,75.),(inset(L,.9),76.),(inset(L,8),76.),(inset(L,8),OP)]
  loops('shell',EN,R,f,tol=(.02,1.,1.,.5)[lod],dens=1.,corners=True,least=(3,5));b=Fr((cx,0,BH/2),(-1,0,0),(0,0,1));flat('rear','back',b,box(BW,BH)[:-1],0,dens=2.)
 with onto('Light'):
  for j,s in enumerate((-1,1)):
   w=441.5
   with part(f'opal{i}{j}',1 if 0 else 3,face=f.z):flat('sheet','opal',FR(cx+s*(w/2+1),248,OP+.1),box(w,364)[:-1],0,dens=.66)
 with part(f'joint{i}',3,face=f.z):flat('j','dark',FR(cx,248,OP-1.5+1.2*(lod>1)),box(6,364)[:-1],0,dens=1.2)
 with part(f'grip{i}',3):
  S=[(447.2,73.5),(447.2,79.2),(446.4,80),(428.6,80),(418.4,84.8),(417.8,83.7),(427.8,79),(427.8,73.5)]
  bar('g',ST,S,cx-h+2,cx+h-2)
 for j,s in enumerate((-1,1)):
  a,b=(cx-h,cx-.6) if s<0 else (cx+.6,cx+h)
  with part(f'rail{i}{j}',3):
   S=[(.6,70),(.6,80.6),(2.,82),(59.6,82),(61,80.8),(61,70)]
   bar('r',EN,S,a,b)
  with part(f'ledge{i}{j}',3):bar('l','ledge',[(60.4,73.6),(60.8,80.6),(61.8,81.),(73.4,76.),(73.4,73.6)],a,b)
  # rocker switch in the middle of its rail half
  g=FR(cx+s*h/2,31,82.)
  with part(f'switch{i}{j}',2):
   o,q=rr(24.6,18.4,1.6,2),rr(20.4,14.2,.8,2);T=(.3,1.,1.,1.)[lod];c=loops('o',BK,[(o,-.3),(o,1.3),(inset(o,.5),1.8)],g,tol=T,corners=False,dens=1.25,least=(2,5));e=loops('w',BK,[(q,1.8),(q,-4)],g,tol=T,corners=False,least=(2,5));flat('f',BK,g,inset(o,.5)[c[:-1]],1.8,[q[e[:-1]][::-1]],1.25)
  with part(f'rocker{i}{j}',2): # pressed in at the right: on
   S=np.array([(-9.9,-4),(-9.9,3.9),(-9.2,4.3),(0,2.2),(9.3,1.1),(9.9,.6),(9.9,-4),(-9.9,-4)]);along('r','rocker',S,[g(0,6.7,0),g(0,-6.7,0)],g.x,tol=(.3,.8,.6)[min(lod,2)],least=(2,5),dens=1.25)
 for j in range(3):screw(f'grip_screw{i}{j}',FR(cx+(j-1)*405,438.,80.).at(turn=31*j+50*i),3.,2.,ZN)
 # outer side: four screws, plate, cord nut
 s=-1 if i<1 else 1;e=Fr((cx+s*h,-38,0),(0,-1,0),(0,0,1)) if s<0 else Fr((cx+s*h,-38,0),(0,1,0),(0,0,1))
 if True:
  for j,(u,v) in enumerate(((-22,16),(24,16),(-22,434),(24,434))):screw(f'side_screw{i}{j}',e.at(u,v,0,40*j+20*i),4.,2.6,ZN)
 with part(f'plate{i}',3,face=e.z):flat('p','rating',e.at(0,150,.35),rr(68,42,.8,1)[:-1] if lod<2 else box(68,42)[:-1],0,dens=1.25)
 k=e.at(-12 if s<0 else 12,62,0)
 with part(f'nut{i}',3):turn('n',BK,[(13.4,-.2),(13.4,5.2),(12.6,6.2),(9.4,6.4),(8.6,7.),(8.2,13.),(7.4,14.2),(4.3,14.4),(4.3,8)],k,20,tol=(1.6,1.4,2.6,1.)[lod],dens=1.25)
def films():
 for i,(cx,t,cl_,cr) in enumerate(FILM):
  t=np.radians(t);o=75.1
  def at(x,z,o):x,z,o=np.broadcast_arrays(*(np.asarray(q,float) for q in(x,z,o)));return np.stack([cx+x*np.cos(t)-z*np.sin(t),-o,FZ+x*np.sin(t)+z*np.cos(t)],-1)
  # flat sheet; its lower corners stand off the opal in a smooth roll about a slanted line
  c=[(-1,cl_*.7,95.),(1,cr*.7,110.)];a,b=FW/2,FH/2;q=[(-a,b)]+[(-a,-b+c[0][2]*.8),(-a+c[0][2],-b),(a-c[1][2],-b),(a,-b+c[1][2]*.8)]+[(a,b)];q=np.array(q)
  with onto('Light'),part(f'film{i}',face=(0,-1,0)):
   P=at(q[:,0],q[:,1],o);poly('f_top',f'film{i}',P,q,(),mat='Light',dens=1.45)
   for s,cu,r in c:
    k=7;w=np.linspace(1,.03,k)[:,None]*r;e=np.array([[1.,0.],[0.,1.]]);x=np.concatenate([s*a-s*w,np.full_like(w,s*a)],1);z=np.concatenate([np.full_like(w,-b),-b+.8*w],1);h=o+cu*(1-w/r)**2.2*np.ones((1,2))
    if s>0:x,z,h=x[::-1],z[::-1],h[::-1]
    sheet(f'c{s}',f'film{i}',at(x,z,h),mat='Light',tol=(.6,.8,.5,.4)[lod],least=(3 if lod<2 else 2,2),flat=np.stack([x,z],-1),dens=1.45)
def model():
 for i in(0,1):box_(i)
 films()
