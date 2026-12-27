"""Two slim two-film X-ray viewers side by side on the ward wall (SR2 PiInt_decal15, four films). Millimetres: x to the viewer's right, wall at y 0, front toward -y, z 0 at the lower edge of the boxes.
Film width, order, gap and place follow the game mesh; everything else follows the Maxant Techline: manual TP1000 of 2005 with its parts list, and photographs. Only the rating plate is from a Wolf Trimline of 1997."""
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

def bar(name,kind,S,x0,x1,dens=1.,caps=True):
 "Straight folded strip along the box; section as (height, distance from the wall)."
 S=np.array(S+S[:1],float);along(name,kind,S,np.array([(x0,0,0),(x1,0,0)]),(0,0,1),tol=(.02,1.2,.9,.6)[lod],least=(2,5),dens=dens,caps=caps)
area=lambda L:.5*float(np.sum(L[:,0]*np.roll(L[:,1],-1)-np.roll(L[:,0],-1)*L[:,1]))
T_=447.6;LP=70.6 # top of the grip, plane of the folded lip it hangs on
GRIP=[(-.4,.2),(0,1.4),(0,8.2),(-1.2,15.8),(-4.5,17.3),(-8.4,18.7),(-13.2,18.7),(-20.4,13.2),(-21,12.5),(-21,9.7),(-20.6,9.3),(-18.6,9.3),(-18.4,12.),(-13.,16.7),(-7.,16.5),(-6.3,15.8),(-6.3,1.4),(-5.9,.2)] # height below its top, distance from the lip
CELL=[(-1.7,8.6),(-2.7,15.2),(-4.4,15.9),(-4.7,8.6)] # the open cell along its top
def box_(i):
 cx=CX[i];f=Fr((cx,0,BH/2),(1,0,0),(0,0,1));h=BW/2;top=BH-1.4
 # tray: back, bottom, two sides; the sides step forward below the folded lip and carry the opal sheets
 with part(f'housing{i}',orient=False):
  b=Fr((cx,0,0),(-1,0,0),(0,0,1));flat('rear','back',b,[(-h,0),(h,0),(h,top),(-h,top)],0,dens=2.)
  SD=[(0,0),(LP,0),(LP,430.),(LP-1.6,431.),(LP-1.6,top),(0,top)] if lod<2 else [(0,0),(LP,0),(LP,top),(0,top)]
  for s in(-1,1):
   k_=Fr((cx+s*h,0,0),(0,s,0),(0,0,1));flat(f'side{s}',EN,k_,[(-s*a_,c_) for a_,c_ in SD][::1 if s<0 else -1],0)
   if lod<2:flat(f'rim{s}',EN,FR(cx+s*h,0,LP),[(0,61),(-s*12,61),(-s*12,430),(0,430)][::1 if s<0 else -1],0)
  flat('low',EN,Fr((cx,0,0),(1,0,0),(0,-1,0)),box(BW,LP,0,LP/2)[:-1],0)
  if lod<2:flat('step',EN,FR(cx,0,LP-1.6),[(-h,430.),(h,430.),(h,top),(-h,top)],0)
 with part(f'topcover{i}'): # folded over the top; its lip in front carries the grip
  S=[(431.,LP-1.4),(430.8,LP-.9),(430.8,LP-.2),(431.,LP),(BH-1.6,LP),(BH-.4,LP-.5),(BH,LP-1.7),(BH,.3),(BH-1.2,.3),(BH-1.2,LP-1.4)];bar('t',EN,S if lod<2 else [(430.8,LP),(BH,LP),(BH,.3),(BH-1.4,.3)],cx-h-.7,cx+h+.7)
 with onto('Light'):
  for j,s in enumerate((-1,1)):
   w=h-1.
   with part(f'opal{i}{j}',3,orient=False): # 3.3 mm sheet, its edges are seen beside the box and in the joint
    g=FR(cx+s*(w/2+1),(64.5+444)/2,LP);H_=444-64.5;L_=box(w,H_)
    if lod<3:loops('sheet','opal',[(L_,.05),(L_,3.2),(inset(L_,.3),3.5)],g,tol=.02,corners=True,least=(3,5),dens=.66);flat('face','opal',g,inset(L_,.3)[:-1],3.5,dens=.66)
    else:flat('face','opal',g,L_[:-1],3.5,dens=.66)
 with part(f'joint{i}',3,face=f.z):flat('j','dark',FR(cx,248,LP+.4),box(6,364)[:-1],0,dens=1.2)
 for j,s in enumerate((-1,1)):
  a,b=(cx-h,cx-.6) if s<0 else (cx+.6,cx+h)
  with part(f'rail{i}{j}',3):bar('r',EN,[(.6,70),(.6,80.6),(2.,82),(59.6,82),(61,80.8),(61,70)],a,b)
  # item 1270A, bottom holder of the sheet: a trough, its front leaf a little hollow
  with part(f'ledge{i}{j}',3):bar('l','ledge',[(61.2,70.9),(61.2,81.),(61.8,81.7),(65.,81.7),(67.,81.),(75.,81.),(77.,81.7),(79.8,81.7),(80.4,81.),(80.4,79.6),(79.8,79.),(65.,78.8),(63.6,77.6),(63.6,74.3),(63.6,70.9)] if lod<2 else [(61.2,74.2),(61.2,81.7),(80.4,81.7),(80.4,79.),(64.,79.),(64.,74.2)],a,b)
  # item 1292, roller gravity grip, one per panel: hollow extrusion hooked over the lip, a loose roller in its slanted pocket
  a_,b_=a+.6*(j<1),b-.6*(j>0)
  with part(f'grip{i}{j}',3,orient=False):
   G=[(T_+u,LP+v) for u,v in GRIP] if lod<2 else [(T_,LP+.2),(T_-1.2,LP+15.8),(T_-8.4,LP+18.7),(T_-13.2,LP+18.7),(T_-21,LP+12.5),(T_-21,LP+9.3),(T_-18.4,LP+9.3),(T_-13,LP+16),(T_-6.3,LP+15.8),(T_-6.3,LP+.2)]
   bar('g','gripbar',G,a_,b_,caps=lod>1)
   if lod<2:
    for e_,(x_,sx) in enumerate(((a_,-1),(b_,1))):
     k_=Fr((x_,0,0),(0,1,0) if sx>0 else (0,-1,0),(0,0,1));fl=lambda L_:np.array([(-v*sx,u) for u,v in L_]);G_,C=fl(G),fl([(T_+u,LP+v) for u,v in CELL]);G_=G_ if area(G_)>0 else G_[::-1];C=C if area(C)>0 else C[::-1]
     flat(f'e{e_}','gripbar',k_,G_,0,[C[::-1]] if lod<1 else [])
     if lod<1:CC=np.vstack([C,C[:1]]);loops(f'c{e_}','gripbar',[(CC,0),(CC,-5.)],k_,tol=.02,corners=True,least=(2,5));flat(f'd{e_}','dark',k_,C,-5.)
  if lod<3:
   with part(f'roller{i}{j}',2):along('r','roller',circle(4.4,0,0,nn(14,8,6)),np.array([(a+4,-(LP+10.3),T_-13.6),(b-4,-(LP+10.3),T_-13.6)]),(0,0,1),tol=(.05,.8,1.)[lod],least=(2,5),dens=.7)
  for k_,u in enumerate((-160,160)): # slotted hexagon screws of the wireway cover, from below
   d_=Fr((cx+s*h/2+u,-62.,0),(1,0,0),(0,-1,0)).at(turn=25*k_+40*j+10*i);bolt(f'cover_screw{i}{j}{k_}',d_,af=6.35,h=2.8,washer=False,kind=ZN)
   if lod<1:
    with part(f'slot{i}{j}{k_}',0):plate('s','dark',box(5.4,1.),.16,d_.at(0,0,2.72),0)
  # rocker switch in the middle of its rail half
  g=FR(cx+s*h/2,31,82.)
  with part(f'switch{i}{j}',2,orient=False):
   o,i2,q=(rr(32.,15.1,.8,1),rr(28.,11.9,.3,1),rr(21.7,10.5,.6,1)) if lod<1 else (box(32.,15.1),box(28.,11.9),box(21.7,10.5));T=(.02,1.,1.,1.)[lod];c=loops('o','bezel',[(o,-.3),(o,1.1),(i2,2.3)],g,tol=T,corners=False,dens=1.25,least=(3,5));e=loops('w','dark',[(q,2.3),(q,-4)],g,tol=T,corners=False,least=(2,5)) if lod<2 else None;flat('f','bezel',g,i2[c[:-1]],2.3,[q[e[:-1]][::-1]] if lod<2 else [],1.25)
  with part(f'rocker{i}{j}',2): # pressed in at the left: on
   S=np.array([(-10.4,-4),(-10.4,1.6),(-9.9,2.),(-5.3,2.),(0,2.6),(5.3,3.8),(9.9,5.4),(10.4,5.),(10.4,-4),(-10.4,-4)]);along('r','rocker',S,[g(0,4.8,0),g(0,-4.8,0)],g.x,tol=(.12,.5,.6)[min(lod,2)],least=(2,5),dens=1.25)
 # outer side: spot weld dimples, two knockouts, the rating plate
 s=-1 if i<1 else 1;e=Fr((cx+s*h,-38,0),(0,-1,0),(0,0,1)) if s<0 else Fr((cx+s*h,-38,0),(0,1,0),(0,0,1))
 for j,(u,v) in enumerate(((-22,86),(22,86),(-22,428),(22,428))):
  with part(f'weld{i}{j}',2,orient=False):turn('r',EN,[(1.7,-.1),(1.5,.35),(0,.5)],e.at(u,v,0),12,tol=1.)
 with part(f'plate{i}',3,face=e.z):flat('p','rating',e.at(11*s,150,.35),rr(40,22,.6,1)[:-1] if lod<2 else box(40,22)[:-1],0,dens=1.25)
 for j,(u,v) in enumerate(((16.,37.),(-8.,19.))): # 7/8 inch knockouts for the conduit, left closed; u runs toward the wall on the right side, away from it on the left
  with part(f'knockout{i}{j}',1,orient=False):turn('n',EN,[(11.1,-.1),(10.9,.3),(10.4,.3),(10.2,.05),(0,.05)],e.at(u*s,v,0),24,tol=nn(.4,1.))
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
