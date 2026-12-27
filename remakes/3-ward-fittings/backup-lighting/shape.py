"""Ward emergency light (SR2 2ndLightEmergency). Millimetres, wall at y 0, front toward -y, z 0 in the middle of the case.
Case size, head places, black plate and red switch on the viewer's left end stand as in the game. Its front of four flat faces was a saving of the old model: the real covers are one smooth pressed bow with rounded edges, and so is this one. Round heads on swivels, clear lens over a bright dish with a wedge bulb, steel cover with folded
lower lip and end screws, red test switch with charge lamp follow the photographed H.E. Williams EMER units of 2005. The game's heads were sunk 30 mm into the case; here they stand clear of it on their joints."""
exec(compile((K/'steel_file.py').read_text(encoding='utf8'),'steel_file.py','exec'))
from contextlib import contextmanager
M0='Body'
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
_turn=turn
WH='white';DK='dark'
nn=lambda *v:v[min(lod,len(v)-1)]
def pol(name,kind,P,q,holes=(),dens=1.):poly(name,kind,P,q,holes,mat=M0,dens=dens)
def flat(name,kind,fr,L,z=0,holes=(),dens=1.):q=np.asarray(L,float);pol(name,kind,fr(q[:,0],q[:,1],z),q,[(fr(np.asarray(h)[:,0],np.asarray(h)[:,1],z),np.asarray(h)) for h in holes],dens)
HZ=165.;GAP=5.
def outline():
 "Cover seen from above: x and distance from the wall."
 x=np.linspace(330,-330,25);f=np.stack([x,bow(x)],1);p=[*rounded([(-330,GAP),(330,GAP),f[0],f[1],f[-2],f[-1]],[6.4,6.4,6.4,.01,.01,6.4],3)]
 k=[i for i,q in enumerate(p) if np.hypot(*(q-f[1]))<.1 or np.hypot(*(q-f[-2]))<.1];return np.array(p[:k[0]]+[*f[1:-1]]+p[k[-1]+1:])
def bow(x):return 100+112*(1-(np.abs(x)/330)**2.6)
ND=unit(A(.57,-.82,0)) # corner face, viewer's right
def head(s):
 t='R' if s>0 else 'L';n=A(s*ND[0],ND[1],0);tip=.03 if s>0 else -.05;d=unit(A(s*.49,-.5-tip,-.71+tip))
 F_=A(s*295,-(62+106),-65)+n*33+A(-s*.82,-.57,0)*15;X=unit(np.cross((0,0,1),d));H=Fr(F_,X,np.cross(d,X))
 with part(f'head{t}',orient=False):
  p=[(0,-54),(16,-54),(27,-51.4),(39,-46),(49,-38),(55.4,-28.5),(58.2,-19),(58.4,-11),(57.4,-5),(57.4,-3.6),(57.6,-1.6),(57.6,2.6),(56.9,3.4),(56.2,3.),(56.,-1.6),(51.9,-1.6),(51.7,3.4),(50.7,3.8),(47.4,1.4),(47.4,-1.6)] # lip, sunk channel, retainer ring that slopes in to the lens
  if lod>2:p=p[:-1] # the ring ends at the glass, no slit behind it
  turn('b',WH,p,H,48,tol=nn(1.,1.,1.2,.7))
 with part(f'dish{t}',3,face=H.z): # bright dish; far levels keep it as a flat picture just inside the ring
  if lod>2:
   q=circle(48.6,0,0,12)[:-1];pol('d','dish',H(q[:,0],q[:,1],.7),q*42/48.6) # not the rim shade that the ring hides up close
  else:
   D_=[(47.4,-1.6),(43,-8),(36,-17),(27,-25.5),(17,-31.6),(10.6,-34.),(8.8,-34.4)] if lod<1 else [(47.4,-1.6),(36,-17),(17,-31.6),(8.8,-34.4)] if lod<2 else [(47.4,1.4),(30,-22),(8.8,-34.4)]
   an=np.linspace(0,2*pi,nn(33,17,17));R_=np.array([[r]*len(an) for r,_ in D_]);X_,Y_=R_*np.cos(an),R_*np.sin(an);sheet('d','dish',H(X_,Y_,np.array([[z]*len(an) for _,z in D_])),tol=.02,least=(len(D_),len(an)),flat=np.stack([X_,Y_],-1),dens=1.)
 if lod<3:
  with part(f'socket{t}',1):turn('s','ceramic',[(8.6,-36),(8.6,-32.4),(8.,-31.8),(0,-31.8)],H,16,tol=1.)
  with onto('Clear'):
   with part(f'bulb{t}',1,face=None): # lamp 939: T5 glass 16 mm wide, drawn in above the wedge base, 38 mm long with it
    BP=[(5.,-32.),(5.2,-26.8),(6.4,-23.6),(7.7,-21),(8.,-18),(8.,-10.6),(7.2,-7),(5.2,-4.4),(2.6,-3.2),(0,-3.)] if lod<1 else [(5.,-32.),(5.2,-26.8),(8.,-19),(8.,-10.6),(5.6,-4.7),(0,-3.)]
    an=np.linspace(0,2*pi,nn(17,13,9));sheet('g','bulb',np.array([H(r*np.cos(an),r*np.sin(an),c) for r,c in BP]),tol=.2,even=True)
  if 1:
   with part(f'coil{t}',0): # lead wires spread from the base, meet in the glass bead and carry the filament
    Q=[(-4.6,-31.9),(-4.6,-27),(-1.3,-22),(-1.3,-18.4),(-3.3,-15.6),(-1.5,-12.4),(0,-11.8),(1.5,-12.4),(3.3,-15.6),(1.3,-18.4),(1.3,-22),(4.6,-27),(4.6,-31.9)] if lod<1 else [(-4.6,-31.9),(-1.3,-20),(-3.3,-15.6),(0,-11.8),(3.3,-15.6),(1.3,-20),(4.6,-31.9)]
    along('c','zinc',ring(.7,.7,.349,1),[H(x,0,z) for x,z in Q],H.y,tol=.05,least=(2,4))
    if lod<1:plate('bead','ceramic',box(4.2,2.),1.5,Fr(H(0,.75,-20.2),H.x,H.z),0)
 with onto('Clear'):
  with part(f'lens{t}',3,face=H.z):
   r=np.linspace(0,47.2,7);k,up=(1.,0.) if lod<3 else (.965,-.5);turn('l','lens',[(a*k,1.4+up+6.2*(1-(a/47.2)**2)) for a in r[::-1]],H,48,tol=1.,dens=1.2)
 # joint after the Dual-Lite SRH head: square block with a fork, a lug of the head between its cheeks, one cross screw through both
 Kp=H(0,0,-69);u=np.linspace(150,325,3501);q=np.hypot(u-abs(Kp[0]),bow(u)+Kp[1]);u=float(u[q.argmin()]);h=float(q.min());n=unit(Kp-A(s*u,-bow(u),Kp[2])) # the block stands square on the bow, right behind the head
 ax=unit(np.cross(n,H.z))*(1 if s>0 else -1);side=np.cross(n,ax);b=h+5. # hinge pin, width of the block, depth down into the cover
 def ear(r,w,l,m):a_=np.linspace(0,pi,m+1);q=np.array([(w,-l)]+[(r*np.cos(t),r*np.sin(t)) for t in a_]+[(-w,-l)]);return np.vstack([q,q[:1]]) # rounded over the pin
 with part(f'foot{t}',3):
  if lod<3:
   for k in(-1,1):plate(f'c{k}',WH,ear(10.4,11.4,b,nn(8,4,2)),5.,Fr(Kp+ax*(k*9.4-2.5),np.cross(n,ax),n),.7)
   plate('m',WH,box(21.4,b-12.5,0,-(b+12.5)/2),14.4,Fr(Kp-ax*7.2,np.cross(n,ax),n),0)
  else:plate('m',WH,ear(10.4,11.4,b,2),23.8,Fr(Kp-ax*11.9,np.cross(n,ax),n),0)
 with part(f'neck{t}',3):plate('l',WH,ear(9.4,10.,19.,nn(8,4,2,2)),nn(12.6,12.6,14.4,10.),Fr(Kp-ax*nn(6.3,6.3,7.2,5.),-np.cross(H.z,ax),-H.z),.6)
 if lod<3:screw(f'clamp{t}',Fr(Kp+ax*11.9,n,np.cross(ax,n)).at(0,0,0,20),4.1,2.4,'zinc')
def model():
 P=Fr((0,0,0),(-1,0,0),(0,-1,0)) # a -x, b out of the wall, c up
 L=outline()
 with part('backplate',1):plate('p','back',box(652,322),GAP+.6,Fr((0,0,0),(1,0,0),(0,0,1)),0)
 with part('cover',orient=False):
  e=6.;a=np.linspace(0,pi/2,5) if lod<1 else np.linspace(0,pi/2,3) if lod<2 else [pi/2];I=lambda k:inset(L,k) if abs(k)>1e-3 else L
  rows=[(I(e-e*sin(q)),HZ-e+e*cos(q)) for q in a]
  if lod<1:rows+=[(L,-HZ+15.2),(I(-.9),-HZ+14.2)] # folded lower lip
  dn=[(I(e-e*sin(q)-(.9 if lod<1 else 0)),-HZ+e-e*cos(q)) for q in a[::-1]];rows+=dn
  if lod>1:rows=[(L,HZ),(L,-HZ)]
  k=list(range(len(rows)));m=int(np.argmin(np.hypot(*(L[::-1]-(0,211)).T)))
  c=sheet('wall',WH,np.array([P(l[::-1,0],l[::-1,1],z) for l,z in rows]),M0,.3,'u',1.,(2,7),rows=k,split=[m],even=True)[1]
  T=rows[0][0][::-1][c[:-1]][::-1];B=rows[-1][0][::-1][c[:-1]][::-1]
  flat('top',WH,P,T,rows[0][1]);D_=Fr(P(0,0,rows[-1][1]),-P.x,P.y)
  flat('floor',WH,D_,(B*[-1,1])[::-1],0)
 head(1);head(-1)
 E_=Fr((-330,0,0),(0,-1,0),(0,0,1)) # viewer's left end: a out of the wall, b up
 if (E_.z@np.array([-1.,0,0]))<0:E_=Fr((-330,0,0),(0,1,0),(0,0,1))
 sg=1. if E_.x[1]<0 else -1.
 with part('nameplate',3):plate('n','nameplate',(rr(29,138,2,2) if lod<1 else box(29,138)),(1.2 if lod<2 else .8)+4*(lod>2),E_.at(sg*34,-41,-.1-4*(lod>2)),.3 if lod<1 else 0)
 if lod<3:
  for i,z in enumerate((-105.5,23.5)):rivet(f'plate_rivet{i}',E_.at(sg*34,z,1.),2.2,1.1,'zinc')
 # black printed foil that carries the switch and the lamp, right above the nameplate
 far=4*(lod>2)
 with part('panel',3):plate('n','panel',rr(29,46,2,2),(.5 if lod<2 else .4)+far,E_.at(sg*34,57,-.1-far),0)
 g0=E_.at(sg*34,66.5,.4);G=Fr(g0(0,0,0),g0.y,-g0.x) # rocker switch Cherry SR, standing upright: long side up
 with part('bezel',3,orient=False):
  o,i2,q=(rr(21,15,.8,1),rr(20.2,14.2,.5,1),rr(15.4,10.4,.5,1)) if lod<1 else (box(21,15),box(20.2,14.2),box(15.4,10.4));z0=-.3 if lod<3 else -4.4
  c=loops('o','black',[(o,z0),(o,1.5),(i2,2.)] if lod<2 else [(o,z0),(o,2.)],G,tol=(.02,1.,1.,1.)[lod],corners=False,least=(2,5));e=loops('w','black',[(q,2.),(q,.05)],G,tol=(.02,1.,1.,1.)[lod],corners=False,least=(2,5)) if lod<2 else None
  if lod<2:flat('b','black',G,q[:-1],.06) # floor of the housing, dark at the bottom of the gap round the rocker
  f=i2 if lod<2 else o;flat('f','black',G,f[c[:-1]],2.,[q[e[:-1]][::-1]] if lod<2 else [])
 with part('rocker',3): # momentary, springs back with its lower end out; pressed there for the test
  S=np.array([(-7.3,.05),(-7.3,2.6),(-6.7,3.5),(-4.6,5.2),(-4.1,5.3),(-3.4,5.),(0,3.6),(3.6,2.7),(6.8,2.2),(7.3,1.9),(7.3,.05),(-7.3,.05)]);along('r','red',S,[G(0,4.8,0),G(0,-4.8,0)],G.x,tol=(.12,.5,.6)[min(lod,2)],least=(2,5),dens=1.6)
 L0=E_.at(sg*34,44.6,.4) # 5 mm lamp in the snap-in clip HLMP-0103
 if lod<3:
  with part('clip',2):turn('c','black',[(4.04,-.2),(4.04,.5),(3.9,.63),(2.6,.63),(2.54,.4)],L0,16,tol=1.)
 with onto('Lamp'):
  with part('charge_lamp',2):turn('l','glow',[(2.5,.3),(2.5,2.4),(2.17,3.65),(1.25,4.57),(0,4.9)],L0,16,tol=1.,dens=1.)
 R_=Fr((330,0,0),(0,1,0),(0,0,1))
 if lod<3:
  screw('end_screwL',E_.at(sg*76,0,0,30),4.1,2.7,'zinc');screw('end_screwR',R_.at(-76,0,0,75),4.1,2.7,'zinc')
