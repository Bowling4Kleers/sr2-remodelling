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
  p=[(0,-54),(16,-54),(27,-51.4),(39,-46),(49,-38),(55.4,-28.5),(58.2,-19),(58.4,-11),(57.4,-5),(57.4,-3.6),(56.4,-3.),(56.4,-2.2),(57.6,-1.6),(57.6,2.4),(56.4,3.8),(48.6,3.8),(47.4,2.8),(47.4,-1.6)]
  turn('b',WH,p,H,48,tol=1. if lod<2 else 1.2)
 with part(f'dish{t}',3,face=H.z): # bright dish; far levels keep it as a flat picture just inside the ring
  if lod>2:
   q=circle(47.4,0,0,nn(32,16,12,8))[:-1];k=1. if lod<3 else 56/47.4;pol('d','dish',H(q[:,0]*k,q[:,1]*k,3.4),q)
  else:
   D_=[(47.4,-1.6),(43,-8),(36,-17),(27,-25.5),(17,-31.6),(9,-34.4),(6.4,-34.6)] if lod<1 else [(47.4,-1.6),(36,-17),(17,-31.6),(6.4,-34.6)] if lod<2 else [(47.4,3.4),(30,-22),(6.4,-34.6)]
   an=np.linspace(0,2*pi,nn(33,17,13));R_=np.array([[r]*len(an) for r,_ in D_]);X_,Y_=R_*np.cos(an),R_*np.sin(an);sheet('d','dish',H(X_,Y_,np.array([[z]*len(an) for _,z in D_])),tol=.02,least=(len(D_),len(an)),flat=np.stack([X_,Y_],-1),dens=1.)
 if lod<3:
  with part(f'socket{t}',1):turn('s','ceramic',[(6.6,-35),(6.6,-31.4),(5.4,-30.4),(0,-30.4)],H,16,tol=1.)
  with onto('Clear'):
   with part(f'bulb{t}',1,face=None):sheet('g','bulb',np.array([H(r*np.cos(a_),r*np.sin(a_)*(.62 if c<-27 else 1.),c) for r,c in(((3.6,-30.4),(4.4,-26),(4.8,-20),(4.6,-14),(3.,-10.6),(.3,-9.6)) if lod<2 else ((3.6,-30.4),(4.8,-15),(.3,-9.6))) for a_ in [np.linspace(0,2*pi,nn(13,7))]]),tol=.2)
  if 1:
   with part(f'coil{t}',0):along('c','zinc',ring(.7,.7,.349,1),[H(*q) for q in(((-1.8,0,-29),(-1.8,0,-17),(-.8,.6,-15.6),(.8,-.6,-15.6),(1.8,0,-17),(1.8,0,-29)) if lod<1 else ((-1.8,0,-29),(-1.4,0,-16),(1.4,0,-16),(1.8,0,-29)))],H.y,tol=.05,least=(2,4))
   for i in range(2): # snap tabs of the lens ring
    a_=radians(24+180*i+(9 if s>0 else 0));g=Fr(H(57.4*cos(a_),57.4*sin(a_),.6),H.x*-sin(a_)+H.y*cos(a_),H.z)
    with part(f'tab{t}{i}',0):plate('t',WH,rr(9,4.4,1,1),1.6,g.at(0,0,-.5),.4)
 with onto('Clear'):
  with part(f'lens{t}',3,face=H.z):
   r=np.linspace(0,47.2,7);k,up=(1.,0.) if lod<3 else (56/47.2,2.4);turn('l','lens',[(a*k,1.4+up+6.2*(1-(a/47.2)**2)) for a in r[::-1]],H,48,tol=1.,dens=1.2)
 # joint: cone on the corner face, ball, socket on the back of the head, clamping screw
 Kp=H(0,0,-68);u=np.linspace(150,325,3501);q=np.hypot(u-abs(Kp[0]),bow(u)+Kp[1]);u=float(u[q.argmin()]);h=float(q.min());n=unit(Kp-A(s*u,-bow(u),Kp[2])) # the joint stands square on the bow, right behind the head
 N=Fr(Kp-n*h,(0,0,1),np.cross(n,(0,0,1)));b=h-12.
 with part(f'foot{t}',3,orient=False):turn('f',WH,[(19,-1.2),(19,2.6),(17.8,3.8),(13.6,max(6.,b-1.)),(12.4,b+1.),(0,b+1.)],N,24,tol=1.)
 if 1:
  with part(f'ball{t}',3):turn('b',WH,[(nn(12.4,12.4,12.8,15.2)*sin(a_),-nn(12.4,12.4,12.8,15.2)*cos(a_)) for a_ in np.linspace(0,pi,nn(9,5,4))],Fr(Kp,N.x,N.y),20,tol=1.)
 with part(f'neck{t}',3,orient=False):turn('n',WH,[(12.9,-62),(12.9,-69.4),(13.6,-70),(14.8,-70),(15.8,-69),(15.8,-55),(17.6,-52.6)] if lod<1 else [(12.6,-62),(12.6,-70),(15.8,-70),(15.8,-52)],H,24,tol=1.)
 if lod<3:
  screw(f'clamp{t}',Fr(H(0,0,-62)+H.y*15.6,H.z,H.x).at(0,0,0,20),3.2,2.1,'zinc')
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
  T=rows[0][0][::-1][c[:-1]][::-1];B=rows[-1][0][::-1][c[:-1]][::-1];hs=[]
  flat('top',WH,P,T,rows[0][1]);D_=Fr(P(0,0,rows[-1][1]),-P.x,P.y)
  if lod<1:hs=[rr(4.2,30,2.09,2)+[-104+26*i,y] for y in(60,104) for i in range(9)]
  flat('floor',WH,D_,(B*[-1,1])[::-1],0,[h[:-1][::-1] for h in hs])
  for i,h in enumerate(hs):loops(f'vent{i}',WH,[(h,0),(h,-1.2)],D_,tol=.05,corners=False);flat(f'pit{i}',DK,D_,h[:-1],-1.2)
 head(1);head(-1)
 E_=Fr((-330,0,0),(0,-1,0),(0,0,1)) # viewer's left end: a out of the wall, b up
 if (E_.z@np.array([-1.,0,0]))<0:E_=Fr((-330,0,0),(0,1,0),(0,0,1))
 sg=1. if E_.x[1]<0 else -1.
 with part('nameplate',3):plate('n','nameplate',(rr(29,138,2,2) if lod<1 else box(29,138)),(1.2 if lod<2 else .8)+4*(lod>2),E_.at(sg*34,-41,-.1-4*(lod>2)),.3 if lod<1 else 0)
 if lod<3:
  for i,z in enumerate((-105.5,23.5)):rivet(f'plate_rivet{i}',E_.at(sg*34,z,1.),2.2,1.1,'zinc')
 with part('bezel',3,orient=False):
  q=lambda d:(rr(16-2*d,40-2*d,2.2,2) if lod<1 else box(16-2*d,40-2*d));loops('b','black',[(q(0),-.3),(q(0),1.6),(q(.8),2.4),(q(1.8),2.4),(q(1.8),.2)] if lod<1 else [(q(0),-.3),(q(0),2.4)],E_.at(sg*25,59),tol=.1);flat('f','black',E_.at(sg*25,59),q(1.8 if lod<1 else 0)[:-1],.2 if lod<1 else 2.4)
 with part('rocker',3,orient=False): # red test switch, pressed in at its upper end
  w=11.6;g=E_.at(sg*25,64,-4.4*(lod>2));y=np.array([-11.4,-11.4,0,11.4,11.4]);h=np.array([0,6.4,4.2,3.4,0])+np.array([0,1,1,1,0])*4.4*(lod>2);P3=lambda a,k:g(np.full(5,a),y,h)
  sheet('r','red',np.array([g(w/2,y,h),g(-w/2,y,h)]),tol=.02,dens=1.6)
  for q in(-1,1):f=g(np.full(5,q*w/2),y,h);uv=np.stack([y,h],1);pol(f's{q}','red',f if q<0 else f[::-1],uv*[-1,1] if q<0 else uv[::-1],dens=1.6)
 with onto('Lamp'):
  with part('charge_lamp',2):turn('l','glow',[(2.5,0),(2.5,2.6),(1.9,4.),(0,4.6)],E_.at(sg*25,46),12,tol=1.,dens=1.)
 R_=Fr((330,0,0),(0,1,0),(0,0,1))
 if lod<3:
  screw('end_screwL',E_.at(sg*76,0,0,30),4.1,2.7,'zinc');screw('end_screwR',R_.at(-76,0,0,75),4.1,2.7,'zinc')
 with part('card',3,face=(1,0,0)):g=R_.at(-40,-52,.18,1.5);l=rr(56,82,2.,nn(2,1));flat('c_top','card',g,l[:-1],0,dens=1.7)
