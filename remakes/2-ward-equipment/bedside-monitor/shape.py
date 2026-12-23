"""Ward electrosurgical unit on its cart (SR2 Hos_Ops_MonitorA01). Millimetres, origin on the floor under the middle, front toward +x (game mesh frame, z + 480).
Case, panel fields, sockets, frames, trays, base and wheels stand where the unmirrored game mesh and its panel picture have them; seams, sockets, back plate and casters follow the photographed Valleylab Force 2, SSE2L and their cart."""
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
WH='white';GN='green';BK='black';CH='chrome';ST='steel';UN='under';ZN='zinc'
X0,XN,XT=-368.,212.,71.;ZB,ZT,ZC,ZM=727.,960.,882.,816. # rear, front, end of the top; bottom, top, seam between cap and body, bend of the front
SL=np.hypot(XN-XT,ZT-ZM);HS=SL/2;dS=A(XT-XN,0,ZT-ZM)/SL
FS=Fr(((XN+XT)/2,0,(ZT+ZM)/2),(0,1,0),dS) # sloped front, first direction to the right as seen from the front
FF=Fr((XN-4,0,767.),(0,1,0),(0,0,1)) # upright strip under it
PF=FS.at(0,-5,-4) # face the panel lies on
B0=Fr((X0,0,804.),(0,-1,0),(0,0,1))
nn=lambda *v:v[min(lod,len(v)-1)]
def pol(name,kind,P,q,holes=(),dens=1.):poly(name,kind,P,q,holes,mat=M0,dens=dens)
def flat(name,kind,fr,L,z=0,holes=(),dens=1.):q=np.asarray(L,float);pol(name,kind,fr(q[:,0],q[:,1],z),q,[(fr(np.asarray(h)[:,0],np.asarray(h)[:,1],z),np.asarray(h)) for h in holes],dens)
ROUND=((4.,0.),(1.2,1.2),(0.,4.))
def skin(name,kind,hy,prof,dens=1.):
 "Folded sheet from one side to the other: prof(d) is its line with the folded edges moved in by d; the long edges are rolled."
 e=ROUND;R=[(d,-(hy-k)) for d,k in e]+[(d,hy-k) for d,k in e[::-1]]
 S=np.array([[(x,y,z) for x,z in prof(d)] for d,y in R]);sheet(name,kind,S,tol=.05,grain='u',dens=dens,least=(2,2),even=True,rows=None if lod<1 else (0,2,3,5))
def bent(P,r=5.):
 "Rounds the inner corners of an open line, one step far away."
 P=[np.array(p,float) for p in P];o=[P[0]]
 if lod>2:return P
 for a,b,c in zip(P[:-2],P[1:-1],P[2:]):
  u,v=unit(np.append(a-b,0))[:2],unit(np.append(c-b,0))[:2];o+=[b+u*r*(1-t)**2+v*r*t**2 for t in(0,.5,1)]
 return o+[P[-1]]
def case():
 L0=lod<1;b=4.
 with part('cap',orient=False):
  skin('top',WH,256.,lambda d:bent([(X0+d,ZC),(X0+d,ZT-d),(XT+d*(XN-XT)/(ZT-ZM),ZT-d),(XN,ZM)])[:-1])
  if 1:skin('nose',WH,256.,lambda d:[(XN,ZB+d),(170,ZB+d)],.8)
  P=lambda s:np.array([(54,ZC),(160,799),(170,ZB+b),(XN,ZB+b),(XN,ZM)]+[tuple(q) for q in bent([(XN,ZM),(XT+b*(XN-XT)/(ZT-ZM),ZT-b),(X0+b,ZT-b),(X0+b,ZC)])[1:]],float)
  for s in(-1,1):
   f=Fr((0,s*256,0),(1,0,0),(0,0,1)) if s<0 else Fr((0,s*256,0),(-1,0,0),(0,0,1));q=P(s);q=q if s<0 else q[::-1]*[-1,1];flat(f'side{s}',WH,f,q)
   if 1:
    l=[(X0,ZC),(54,ZC),(160,799),(170,ZB)];y=(246.,256.);S=np.array([[(x,s*k,z) for x,z in l] for k in y]);sheet(f'ledge{s}',WH,S[::-1] if s>0 else S,tol=.01,grain='u',dens=.7,even=True)
  if 1:
   T=6.5;yi=249.5;c=[(256,HS-5.6),(254.8,HS-1.7),(252,HS)] if L0 else [(256,HS-5.6),(252,HS)][:2 if lod<3 else 1]
   U=[(-256,-HS),(-yi,-HS),(-yi,HS-T),(yi,HS-T),(yi,-HS),(256,-HS)]+c+[(-x,v) for x,v in c[::-1]];flat('lip',WH,FS,U)
   for s in(-1,1):
    q=np.array([(249.5,ZB-767),(252,ZB-767)]+([(254.8,ZB+1.2-767)] if L0 else [])+[(256,ZB+4-767),(256,ZM-767),(249.5,ZM-767)]);q=q if s>0 else (q*[-1,1])[::-1];flat(f'lipf{s}',WH,FF.at(0,0,4),q)
   zi=lambda y,v,c:FS(y,v,c);kb=ZM-1.6 # inner line where the two recessed faces meet
   o=[FF(-yi,ZB-767,4),FS(-yi,-HS,0),FS(-yi,HS-T,0),FS(yi,HS-T,0),FS(yi,-HS,0),FF(yi,ZB-767,4)];i=[FF(-yi,ZB-767,0),FF(-yi,kb-767,0),FS(-yi,HS-T,-4),FS(yi,HS-T,-4),FF(yi,kb-767,0),FF(yi,ZB-767,0)]
   sheet('step',WH,np.array([o,i])[::-1],tol=.001,grain='u',dens=1.,even=True)
   q=np.array([(-yi,ZB-767),(yi,ZB-767),(yi,ZB+1.4-767),(-yi,ZB+1.4-767)]);flat('sillf',WH,FF.at(0,0,4),q,dens=1.6);q=np.array([(208.,-yi),(212.,-yi),(212.,yi),(208.,yi)]);flat('sill',WH,Fr((0,0,ZB+1.4)),q,dens=1.6)
   vb=(FF(0,kb-767,0)-FS.o)@FS.y;q=np.array([(-yi,vb),(yi,vb),(yi,HS-T),(-yi,HS-T)]);w=box(463,162,0,-5)[:-1][::-1];flat('bed',WH,FS,q,-4,[w])
   q=np.array([(-yi,ZB-767),(yi,ZB-767),(yi,kb-767),(-yi,kb-767)]);H=[]
   if L0:H=[(rr(62,24,11.9,6)[:-1]+[y,-2])[::-1] for y in(-46,105)]+[(circle(10.6,y,k,24)[:-1])[::-1] for y,k in((32,-2),(-118.6,-2))]+[(box(21,32,-183,0)[:-1])[::-1]]
   flat('front',WH,FF,q,0,H)
 if 1:
  with part('body',orient=False):
   skin('shell',WH,246.,lambda d:bent([(170,ZB+d*(lod<3)),(X0+d,ZB+d*(lod<3)),(X0+d,ZC)]))
   for s in(-1,1):
    f=Fr((0,s*246,0),(1,0,0),(0,0,1)) if s<0 else Fr((0,s*246,0),(-1,0,0),(0,0,1));q=np.array([(X0+b,ZB+b*(lod<3)),(170,ZB+b*(lod<3)),(160,799),(54,ZC),(X0+b,ZC)],float);q=q if s<0 else q[::-1]*[-1,1];flat(f'side{s}',WH,f,q)
 if lod<3:
  j=0
  for s in(-1,1):
   for cx in(-285,-150):
    for i in range(8): # pressed louvres, open downward, sunk into the wall all round
     z=753+14*i;q=np.array([(-.4,0),(4.6,.6),(3.7,4.4),(-.4,8.6)]);S=np.array([[(cx+u,s*(246+(y if k else -.4)),z+v) for y,v in q] for u,k in((-30,0),(-27.5,1),(27.5,1),(30,0))]);S=S if s<0 else S[::-1]
     with part(f'louvre{j}',2,share='louvre0' if j else None,orient=False):sheet('l','louvre',S[:,::-1],tol=(.05,2.2,.8,1.)[lod],grain='u',least=(4,3),dens=1.2)
     j+=1
  k=0
  for s in(-1,1):
   for x in(-330,20):screw(f'case_screw{k}',Fr((x,s*256,899),(s*-1.,0,0),(0,0,1)).at(turn=37*k%90),4,2.4,ZN);k+=1
  for y in(-215,215):
   for z in(873.5,908):screw(f'case_screw{k}',Fr((X0,y,z),(0,-1,0),(0,0,1)).at(turn=29*k%90),4,2.4,ZN);k+=1
 for i,(x,y) in enumerate(((-296,-207.5),(-296,206.5),(125,-207.5),(125,206.5))):
  with part(f'case_foot{i}',3):turn('f','rubber',[(0,701),(12.6,701),(13.4,712),(12,727.3)],W.at(x,y),18,tol=(1.4,1.85,1.4,1.)[lod])
def ringed(name,kind,L,z,w,h,fr,dens=1.6):
 "Small frame round a window: outer wall, flat rim, inner wall."
 i=inset(L,w) if 0 else L;loops(name,kind,[(L,z),(L,z+h),(inset(L,.35),z+h+.35),(inset(L,w),z+h+.35),(inset(L,w),z)],fr,tol=(.02,.9,.8,.6)[lod],corners=False,dens=dens,least=(2,5),keep=None if lod<2 else (0,2,3,4))
def panel():
 T=lambda y,t:(y,83-t) # panel places as measured: to the right from the middle, down from its upper edge
 with part('panel'):
  slab('p',GN,467,166,2.5,.8,4,PF,front=4,holes=[((rr(65.4,113.4,1.5,2)+[-36.5,-9.5])[::-1],3.4,None)] if lod<1 else (),dens=2.)
 f=PF.at(0,0,4)
 for j in range(10 if lod<3 else 0):
  x,y=((-228,78),(-114,78),(-6,78),(114,78),(228,78),(-228,-78),(-114,-78),(-6,-78),(114,-78),(228,-78))[j]
  screw(f'panel_screw{j}',f.at(x,y,-.6,(j*41+9)%90),2.8,1.3,'blackscrew')
 # black double module at the left
 m=f.at(-165,10.5,0);q=lambda u,v:(u-61,43.5-v)
 with part('black_module',3):plate('b',BK,rr(122,87,3,3),2.5,m,.5,dens=2.4)
 if 1:
  for i,(x,y) in enumerate(((-57.6,40),(57.6,40),(57.6,-40),(-57.6,-40)) if lod<3 else ()):screw(f'module_screw{i}',m.at(x,y,2.3,23*i),2.2,1.2,ZN)
  for h in(0,1):
   o=m.at(0,0,2.5);u0=61*h
   dial(f'big_knob{h}','knobgrey',o.at(*q(u0+18.5,28.6)),12.,14.,20+110*h)
   for i,(u,v) in enumerate(((36.6,18),(49.4,18))):cap_(f'white_knob{h}{i}','ivory',o.at(*q(u0+u,v)),5.2,8.)
   for i,(u,v) in enumerate(((36.6,43),(49.4,37))):lampd(f'green_lamp{h}{i}','lampgreen' if (h,i) in((0,1),(1,0)) else 'lampgreen_off',o.at(*q(u0+u,v)),2.6)
   with part(f'jack{h}',0):turn('j',CH,[(4.6,-.2),(4.6,1.4),(3.7,2.),(2.6,2.),(2.6,.3),(0,.3)],o.at(*q(u0+49.4,51.5)),14,tol=(.5,1.2,.8,.8)[lod])
   for i,(u,v) in enumerate(((18,69.5+(1.6 if h else 0)),(49.4,68))):cap_(f'red_knob{h}{i}','redknob',o.at(*q(u0+u,v)),5.6,9.)
 # blue screen in its frame
 s=f.at(-36.5,-9.5,0)
 with part('screen_frame'):ringed('r','bluerim',rr(73,121,3,3),0,3.9,2.,s)
 with onto('Lamp'):
  with part('screen',3,face=s.z):flat('screen_top','screen',s,box(65.6,113.6)[:-1],-2.4 if lod<1 else .3,dens=1.)
 if lod<3:
  with onto('Lamp'):
   for i,(u,k) in enumerate(((15,'lampyellow'),(33,'lampteal'),(41,'lampred'),(60,'lampblue'))):lampd(f'screen_lamp{i}',k,s.at((u-36.5)*.86,60.5-101,-2.4 if lod<1 else .3),1.9,.8)
 # digit module
 d=f.at(63.5,4,0);q=lambda u,v:(u-42.5,74-v)
 with part('digit_module'):plate('d',GN,rr(85,148,3,3),1.8,d,.4,dens=2.)
 o=d.at(0,0,1.8)
 for i,(u,w) in enumerate(((23,22),(55.5,27.5))):
  c=o.at(*q(u,29.5))
  if lod<3:
   with part(f'digit_frame{i}',0):ringed('r',BK,rr(w+4,37,1.6,2),-.1,2.,1.6,c)
  with onto('Lamp'):
   with part(f'digits{i}',3,face=c.z):flat(f'digits{i}_top',f'digits{i}',c,box(w+.2,33.2)[:-1],.5,dens=1.)
 if 1:
  for i,(u,v,a) in enumerate(((25.7,75.7,-30),(57,75,48),(56.5,119,95))):dial(f'small_knob{i}','knobblack',o.at(*q(u,v)),9.6,13.,a,True)
  button('green_button','greenlit',o.at(*q(25.7,120)),9.4,True)
 # button module
 b=f.at(185,-6.5,0);q=lambda u,v:(u-38,71.5-v)
 with part('button_module'):plate('b',GN,rr(76,143,3,3),1.8,b,.4,dens=2.)
 o=b.at(0,0,1.8);c=o.at(*q(38.2,72.5))
 if 1:
  for i,(u,v,k) in enumerate(((24.4,35,'teal'),(53.6,35,'redbutton'),(24.4,106,'blackbutton'),(53.6,106,'bluebutton'))):button(f'button{i}',k,o.at(*q(u,v)),7.6)
  with part('window_frame',0):ringed('r',BK,rr(26,34,1.6,2),-.1,2.,1.8,c)
 with onto('Lamp'):
  with part('window',3,face=c.z):flat('window_top','window',c,box(22.2,30.2)[:-1],.6,dens=1.)
def dial(name,kind,fr,r,h,turned,skirt=False):
 "Pointer knob: fluted rim, flat top with a line; chrome skirt under it where the game shows one."
 k=fr.at(turn=turned);n=24 if r>11 else 18
 a=lambda rad,g:np.stack([(rad-g*(np.arange(2*n+1)%2))*np.cos(np.linspace(0,2*pi,2*n+1)),(rad-g*(np.arange(2*n+1)%2))*np.sin(np.linspace(0,2*pi,2*n+1))],1)
 if skirt:
  with part(name+'_ring',0,share='small_knob0_ring'):turn('r',CH,[(r+2.2,-.2),(r+2.2,.8),(r+1.4,1.6),(r-1,1.7)],k,24,tol=(1.,1.7,.7,1.)[lod])
 with part(name,3,orient=False):
  L=[(a(r,.5),.6),(a(r*.985,.5),h-1.6),(a(r*.93,.2),h-.5),(a(r*.86,0),h)];c=loops('k',kind,L,k,tol=(.02,.9,.8,.8)[lod],corners=False,dens=1.6,least=(2,7 if lod<3 else 6));q=L[-1][0][c[:-1]];flat('t',kind,k,q,h,dens=2.)
def cap_(name,kind,fr,r,h):
 with part(name,3,share=name[:-2]+'00' if name[-2:]!='00' else None):turn('k',kind,[(r,0),(r,h-1),(r*.72,h),(0,h)],fr,16,tol=(.8,.8,.8,1.5)[lod],dens=1.5)
def lampd(name,kind,fr,r,h=1.6):
 with onto('Lamp'):
  with part(name,0):turn('l',kind,[(r,-.2),(r*.8,h*.8),(0,h)],fr,12,tol=.5,dens=.9)
def button(name,kind,fr,r,lit=False):
 with part(name+'_ring',0,share='button0_ring' if name[:6]=='button' and name!='button0' else None):turn('r',CH,[(r+2.4,-.2),(r+2.4,1.6),(r+1.2,2.6),(r+.3,2.2)],fr,24,tol=(1.,1.4,.7,1.)[lod])
 with onto('Lamp' if lit else 'Case'):
  with part(name,3):turn('b',kind,[(r,0),(r,3.6),(r*.8,4.8),(0,5.1)],fr,20,tol=(1.,1.,1.,1.5)[lod],dens=1. if lit else 1.6)
def pin(fr,r,z0,z1):
 t=np.linspace(0,2*pi,7);sheet('p','brass',np.array([fr(r*np.cos(t),r*np.sin(t),z) for z in(z0,z1)]),grain='u',tol=(.01,.3,.3,.3)[lod],least=(2,4));t=t[:-1] if lod<1 else t[:-1:2];poly('p_end','brass',fr(r*np.cos(t),r*np.sin(t),z1),r*np.stack([np.cos(t),np.sin(t)],1))
def strip():
 T_=(.05,.9,.8,.8)[lod]
 if 1:
  for i,(y,n) in enumerate(((-46,3),(105,3))): # flat oval accessory sockets, three deep holes each
   s=FF.at(y,-2,0);L=rr(64,26,12.9,6);l=inset(L,.8)
   with part(f'socket{i}',3,orient=False):
    c=loops('edge',BK,[(L,0),(L,2.6),(l,3.4)],s,tol=(.5,.9,.8,.8)[lod],corners=False,dens=2.2,least=(2,7));H=[];q=l[c[:-1]]
    for j,x in enumerate((-19,0,19) if i==0 else (-19,-3,19)):
     o=circle(2.5,x,0,10)[::-1];H.append((s(o[:-1,0],o[:-1,1],3.4),o[:-1]))
     if lod<2:loops(f'h{j}',BK,[(o,3.4),(o,-8.)],s,tol=.05,corners=False,dens=1.2);pol(f'h{j}_end','dark',s(o[:-1,0],o[:-1,1],-8.),o[:-1])
    poly('face',BK,s(q[:,0],q[:,1],3.4),q,H if lod<2 else (),M0,'u',2.2)
  s=FF.at(32,-2,0) # four-pin round socket
  with part('round_socket',3,orient=False):turn('r',CH,[(12.2,-.1),(12.2,2.2),(10.6,3.),(10.6,8.6),(10.,9.2),(8.8,9.2),(8.8,4.)],s,24,tol=(1.4,1.4,.8,1.)[lod],dens=1.4)
  with part('round_core',2):turn('c','bluecore',[(8.9,4),(8.9,6),(0,6)],s,20,tol=1.4,dens=1.6)
  for j,(x,y) in enumerate(((-3.6,-3.6),(3.6,-3.6),(3.6,3.6),(-3.6,3.6))):
   with part(f'round_pin{j}',0,share='round_pin0' if j else None):pin(s.at(x,y),1.3,5.9,7.8)
  s=FF.at(-183,0,0);L=rr(26,37,2.4,3) # mains rocker, pressed at its upper end
  with part('rocker_frame',3,orient=False):loops('f',BK,[(L,0),(L,2.2),(inset(L,.8),3.),(rr(21,32,1.2,3),3.),(rr(21,32,1.2,3),-5)],s,tol=T_,corners=False,dens=1.6,least=(2,5),keep=None if lod<2 else (0,2,3,4));flat('back','dark',s,box(21,32)[:-1],-5,dens=1.6)
  a=[(-15.6,-4),(15.6,-4),(15.6,1.2),(12,2.),(0,3.4),(-13,8.2),(-15.6,7.4),(-15.6,-4)] # side view: height up, out to the front
  f=Fr(s(-10.2,0,0),s.y,s.z);f=Fr(s(-10.2,0,0),s.y,s.z)
  with part('rocker',3):plate('r',BK,np.array(a,float),20.4,f if f.z@s.x>0 else Fr(s(10.2,0,0),s.y,s.z),.5,tol=.2,dens=1.8)
 s=FF.at(-118.6,-2,0)
 if 1:
  with part('plug_ring',3,orient=False):turn('r',CH,[(11.8,-.1),(11.8,1.8),(11,2.6),(8.75,2.6),(8.75,-12)],s,24,tol=(1.,1.4,.7,1.)[lod])
 with part('plug',3):turn('p','ivory',[(8.65,-12),(8.65,8.4),(7.4,10.2),(7.4,12),(8.,12.8),(8.,15),(7.2,16),(7.2,17.4),(6.6,21),(4.4,34),(2.7,41)],s,18,tol=(1.1,.8,.8,.8)[lod],dens=1.6)
def smooth(C,m):
 C=np.array(C,float);V_=np.vstack([2*C[0]-C[1],C,2*C[-1]-C[-2]]);Q=[]
 for i in range(1,len(V_)-2):
  a,b,c,d=V_[i-1:i+3];Q+=[.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3) for t in np.arange(m)/m]
 return np.array(Q+[C[-1]])
def lead():
 "Blue hand-piece lead: from the white plug over the tray edge down to the middle shelf, two loose turns, pencil at its end."
 z0=471.2;P=[(XN-4+39,-118.6,765),(XN-4+47,-118.8,764),(262,-119.6,752),(268,-121,722),(266,-124,680),(254,-129,620),(232,-132,560),(202,-130,512),(168,-125,487),(128,-115,475.),(80,-106,z0)]
 for i,t in enumerate(np.linspace(0,1,17)): # laid down the way it falls: every turn runs on from the last one
  a=np.radians(-90-t*720);r=(104-24*t,96-24*t);P.append((8+r[0]*np.cos(a),r[1]*np.sin(a),z0))
 P+=[(-50,-66,z0+2.4),(-82,-59,z0+6.),(-104,-55,z0+6.),(-128,-50,z0+3.),(-150,-46,474.4)];Q=smooth(P,4);Q[:,2]=np.maximum(Q[:,2],z0)
 with part('lead',3):along('l','bluecable',circle((2.6,2.7,3.2,3.6)[lod],n=6),Q,carry(Q),caps=False,tol=(.8,1.8,1.7,1.7)[lod],least=(nn(10,10,7,6),nn(7,5,5,4)),dens=1.2)
 if lod<3:
  e=Q[-1];f=Fr(e,(0,1,0),(0,0,1));d=unit(Q[-1]-Q[-2]);f=Fr(e-d*3,np.cross((0,0,1.),d),(0,0,1));f=f if f.z@d>0 else Fr(f.o,-f.x,(0,0,1))
  with part('pencil',0):turn('p','bluepen',[(0,-2),(3.4,-2),(4.8,8),(5.,96),(3.4,122),(2.6,132),(0,132)],f,14,tol=(.9,.8,.6,.6)[lod],dens=1.4)
  with part('pencil_keys',0):plate('k','yellowkey',rr(5,20,2,2),2.2,Fr(f(0,4.,92),f.x,f.z) if Fr(f(0,4.,92),f.x,f.z).z[2]>0 else Fr(f(0,4.,92),-f.x,f.z),.5,dens=1.6)
  with part('pencil_tip',0):along('t',CH,box(2.4,.6),[f(0,0,131),f(0,0,150)],f.x,tol=.2,dens=1.2)
def carry(P):
 "Side direction carried along the line without twist."
 R=[np.array([0,1.,0])]
 for i in range(1,len(P)):t=unit(P[min(i+1,len(P)-1)]-P[i-1]);R.append(unit(R[-1]-t*(R[-1]@t)))
 return np.array(R)
def rear():
 with part('back_plate'):plate('p','backp',rr(440,140,4,2),2 if lod<3 else 8,B0.at(0,0,0 if lod<3 else -6),.4,dens=1.7)
 for i,(x,y) in enumerate(((-190,46),(190,46),(190,-46),(-190,-46))):
  with part(f'back_foot{i}',3):turn('f','rubber',[(22,1.9),(22,27.4),(20,29.4),(8,29.4),(7,24),(0,24)],B0.at(x,y),24,tol=(1.2,1.4,1.2,1.)[lod])
 T_=(.05,.9,.8,.8)[lod]
 b=B0.at(0,0,2)
 for i,(x,y) in enumerate(((-150,64),(-50,64),(50,64),(150,64),(-150,-64),(-50,-64),(50,-64),(150,-64))):screw(f'back_screw{i}',b.at(x,y,-.1,i*31%90),4,2.2,'blackscrew')
 for j,y in enumerate((30,-16)): # two foot switch sockets
  s=b.at(-120,y,0)
  with part(f'pedal_socket{j}',3,share='pedal_socket0' if j else None):turn('r',CH,[(15.4,-.1),(15.4,2.4),(14.2,3.2),(12.6,3.2),(12.6,11),(12,11.8),(10.4,11.8),(10.4,8)],s,24,tol=(1.2,1.2,.7,1.)[lod])
  with part(f'pedal_core{j}',2,share='pedal_core0' if j else None):turn('c','bluecore',[(10.5,7),(10.5,8.6),(0,8.6)],s,20,tol=1.2,dens=1.4)
  for k in range(5 if lod<3 else 0):
   a=2*pi*k/5+.3
   with part(f'pedal_pin{j}{k}',0,share='pedal_pin00' if j or k else None):pin(s.at(6*cos(a),6*sin(a)),1.3,8.5,10.6)
 with part('ground_stud',0):turn('g',ZN,[(7,-.1),(7,1.4),(3.2,1.6),(3.2,12),(2.4,13),(0,13)],b.at(-52,-44,0),16,tol=.6)
 dial('volume','knobblack',b.at(128,44,0),7.6,12,-20)
 s=b.at(96,16,0)
 with part('breaker',2):plate('f',BK,rr(28,30,2,1),3,s.at(0,0,-.1),.5,dens=1.4)
 with part('breaker_key',0):plate('k',BK,np.array([(-9,0),(9,0),(9,1.6),(0,3.4),(-9,7),(-9,0)],float),14,Fr(s(-7,0,2.8),s.y,s.z) if Fr(s.o,s.y,s.z).z@s.x>0 else Fr(s(7,0,2.8),s.y,s.z),.4,tol=.2,dens=1.4)
 # mains inlet with the steel strap that keeps the plug in
 p=b.at(96,-26,0);n=lambda w,h,c:np.array([(-w/2,-h/2),(w/2,-h/2),(w/2,h/2-c),(w/2-c,h/2),(-w/2+c,h/2),(-w/2,h/2-c),(-w/2,-h/2)],float)
 with part('inlet',3,orient=False):
  fl=rr(50,28,3,2);i=n(24.2,16.6,4.6);c=loops('rim',BK,[(fl,0),(fl,3)],p,tol=T_,corners=False,least=(2,5));a=fl[c[:-1]];c=i[::-1][:-1];pol('front',BK,p(a[:,0],a[:,1],3),a,[(p(c[:,0],c[:,1],3),c)],1.4);loops('well',BK,[(i,3),(i,.4)],p,tol=.01,corners=False);c=i[:-1];flat('floor','dark',p,c,.4)
 for j,(x,y) in enumerate(((-7,-2),(7,-2),(0,2.4))):
  with part(f'blade{j}',0,share='blade0' if j else None):plate('b',ZN,rr(2,4,.3,1),2.4,p.at(x,y,.3),.2,dens=1.2)
 for j,x in enumerate((-20.5,20.5)):screw(f'inlet_screw{j}',p.at(x,0,2.9,40*j+12),2.6,1.4,ZN)
 L=[(-34,-.1),(-34,1.4),(-31.6,1.4)]
 for s_ in(-1,1):
  with part(f'strap_ear{s_}',3):along('e',ZN,box(16,1.6),[p(s_*42,3,.7),p(s_*31,3,.7),p(s_*30,3,2),p(s_*30,3,34)],p.y,tol=.05,dens=1.2)
  screw(f'strap_screw{s_}',p.at(s_*37,3,1.4,30+s_*20),3,1.8,ZN)
 with part('strap',3):along('s',ZN,box(16,1.6),[p(-30.8,3,33.4),p(30.8,3,33.4)],p.y,tol=.05,dens=1.2)
def oval(cx,cy,w,h,r,n):return rr(w,h,r,n)+[cx,cy]
def trays():
 for nm,(L,zb,zf,zt) in dict(top_plate=(lambda d:oval(-68.5,0,615-2*d,520-2*d,66-d,7),684.,701.,708.),mid_shelf=(lambda d:oval(-87.5,0,481-2*d,347.8-2*d,54-d,6),454.,468.,474.)).items():
  R=[(14,zf-1.8),(14,zb),(0,zb),(0,zt-1.6),(1.4,zt),(3.2,zt),(4.6,zt-1.4),(5.4,zf+1.8),(9,zf)];K=(None,(0,1,2,3,5,8),(1,2,3,5,8),(1,2,4,8))[lod];d0,z0=R[K[0] if K else 0]
  with part(nm,orient=False):
   c=loops('rim',ST,[(L(d),z) for d,z in R],W,tol=(.7,1.2,1.4,.9)[lod],corners=False,least=(2,9),keep=K);q=L(9)[c[:-1]];flat('floor',ST,W,q,zf)
   q=L(14)[c[:-1]];flat('under',UN,Fr((0,0,0),(1,0,0),(0,-1,0)),(q*[1,-1])[::-1],-z0,dens=.6)
def frames():
 zc=(180+699)/2;H=699-179.4
 for i,y in enumerate((-196.5,196.5)):
  f=Fr((-150,y+22.5,zc-.3),(1,0,0),(0,0,1)) # third direction is -y
  L=box(276,H);h=box(190,414,0,438-zc)
  with part(f'frame{i}',orient=False):
   b=3.5;K=None if lod<1 else (0,2,3,5)
   R=[(0,b),(.29*b,.29*b),(b,0)] if b else [(0,0)];F=lambda s:s
   o=[(inset(L,x) if x else L,k) for k,x in R]+[(inset(L,x) if x else L,45-k) for k,x in R[::-1]];n=[(inset(h,-x)[::-1] if x else h[::-1],k) for k,x in R]+[(inset(h,-x)[::-1] if x else h[::-1],45-k) for k,x in R[::-1]]
   loops('out',ST,o,f,tol=.05,corners=False,dens=1.,keep=K);loops('in',ST,n,f,tol=.05,corners=False,dens=.8,keep=K)
   a,k=(inset(L,b) if b else L)[:-1],(inset(h,-b) if b else h)[:-1];flat('face',ST,f,a,45,[k[::-1]]);g=Fr(f.o,-f.x,f.y);flat('rear',ST,g,(a*[-1,1])[::-1],0,[(k*[-1,1])])
  if lod<3:
   for j,x in enumerate((-90,90)):
    bolt(f'leg_bolt{i}{j}',W.at(-150+x*.72,y,231.2,17*j+31*i),13,5.5,True,ZN,1 if 0 else 0)
    bolt(f'top_bolt{i}{j}',Fr((-150+x*.72,y,645.),(1,0,0),(0,-1,0)).at(turn=13+20*j),13,5.5,True,ZN,0)
  if lod<3:
   s=np.sign(y)
   for j,x in enumerate((-250,-50)): # angle under the middle shelf
    with part(f'angle{i}{j}',0,share='angle00' if i or j else None):along('a',ST,np.array([(0,0),(28,0),(28,-2.4),(2.4,-2.4),(2.4,-28),(0,-28),(0,0)],float),[(x-18,s*174,466.),(x+18,s*174,466.)] if s<0 else [(x+18,s*174,466.),(x-18,s*174,466.)],(0,-s,0),tol=(.05,.05,1.5,1.5)[lod])
    hexb(f'angle_bolt{i}{j}',Fr((x,s*171.6,449),(1,0,0),(0,0,s*1.)) if Fr((0,0,0),(1,0,0),(0,0,s*1.)).z@A(0,-s,0)>0 else Fr((x,s*171.6,449),(-1,0,0),(0,0,s*1.)),10,4)
XB=335.
def base():
 zt=lambda x:179.-np.maximum(0,x-XB)*18/63.
 def L(d):
  r=max(5-d,.3);n=2;x0,x1,y=-392+d,404-d,273.8-d;c=lambda x,y_,a:[(x-np.sign(x)*r+r*cos(a+k),y_-np.sign(y_)*r+r*sin(a+k)) for k in np.linspace(0,pi/2,n+1)] if n else [(x,y_)]
  p=c(x1,-y,-pi/2)+c(x1,y,0)+[(XB,y)]+c(x0,y,pi/2)+c(x0,-y,pi)+[(XB,-y)];return np.array(p+p[:1])
 S=lambda q:np.array([[(x,y,(zt(x)-k if m else k)) for x,y in L(d)] for d,k,m in q])
 with part('base',orient=False):
  R=[(1.8,1.8,1),(16,137.6,0),(16,136,0),(1.4,136,0),(0,137.4,0),(0,2.2,1),(2.2,0,1)];K=(None,(0,1,2,4,5,6),(0,2,4,6),(2,4,6))[lod];k0=K[0] if K else 0
  _,c=sheet('rim',ST,S(R),tol=(.3,.8,.8,.8)[lod],grain='u',even=True,least=(2,6),rows=K);l=L(R[-1][0])[c[:-1]]
  for nm,s in(('deck',l[l[:,0]<=XB+.1]),('ramp',l[l[:,0]>=XB-.1])):pol(nm,ST,np.c_[s,zt(s[:,0])],s)
  l=L(R[k0][0])[c[:-1]]
  if 1:
   for nm,s in(('udeck',l[l[:,0]<=XB+.1]),('uramp',l[l[:,0]>=XB-.1])):s=s[::-1];pol(nm,UN,np.c_[s,np.where(k0>0,136.,zt(s[:,0])-1.8)],s*[1,-1],dens=.6)
 if lod<3:
  for i,x in enumerate((-260,299)): # channels the casters are bolted to
   with part(f'channel{i}',1):along('c',UN,np.array([(-36,0),(-36,-31),(36,-31),(36,0),(-36,0)],float),[(x,268,177.2),(x,-268,177.2)],(1,0,0),tol=.05,dens=.7)
def hexb(name,fr,af,h):
 "Plain hexagon head for the bolts underneath."
 with part(name,2):
  t=np.linspace(0,2*pi,7 if lod<2 else 5);r=af/2/cos(pi/6);sheet('side',ZN,np.array([fr(r*np.cos(t),r*np.sin(t),z) for z in(-.2,h)]),grain='u',tol=.01);t=t[:-1];poly('crown',ZN,fr(r*np.cos(t),r*np.sin(t),h),r*np.stack([np.cos(t),np.sin(t)],1))
def caster(n,x,y,turned,brake):
 f=W.at(x,y,0,turned);T=27.;R=52.;H=146.;wx=Fr(f(-T,0,R),-f.x,(0,0,1))
 if lod<3:
  with part(f'cplate{n}',2):plate('p',ZN,rr(94,68,8,1),3,f.at(0,0,H-2.9),0,tol=1.)
  for i,(u,v) in enumerate(((-36,-23),(36,-23),(36,23),(-36,23))):hexb(f'caster_bolt{n}{i}',Fr(f(u,v,H-2.8),f.x,-f.y),10,4)
 with part(f'race{n}',2):turn('r',ZN,[(12,124),(28,126.4),(30,133),(23,143.6)],f,20,tol=(1.6,1.8,1.35,1.)[lod])
 with part(f'bridge{n}',3):plate('b',ZN,np.array([(22,-20.5),(22,20.5),(-25,20.5),(-25,-20.5),(22,-20.5)],float),3 if lod<3 else 14.4,f.at(0,0,123),0)
 for s in(-1,1):
  a=np.linspace(-.35,pi+.25,9);e=[(-T+13*cos(t),R-13*sin(t)) for t in a];L=[(22,124),(-25,124),(-T-12.8,72)]+e[::-1]+[(9,88)]
  L=np.array(L+[L[0]],float)
  if (L[:-1,0]*L[1:,1]-L[1:,0]*L[:-1,1]).sum()<0:L=L[::-1]
  with part(f'cheek{n}{s}',3):plate('c',ZN,L,2.8,Fr(f(0,s*19.5+1.4,0),f.x,(0,0,1)),0,tol=(.6,1.2,1.,.9)[lod])
  if lod<3:bolt(f"axle{n}{s}",Fr(f(-T,s*20.9,R),f.x*s*-1.,(0,0,1)),14,6,True,ZN,0)
 with part(f'wheel{n}'): # dark tire, light ring, dished grey hub with five bosses
  turn('w','tread',[(11,-18.1),(18,-10),(37,-9.6),(39.8,-14.2),(48.8,-14.),(51.8,-9.4),(51.8,9.4),(48.8,14.),(39.8,14.2),(37,9.6),(18,10),(11,18.1)],wx,32,tol=(1.45,1.75,2.1,1.1)[lod],dens=1.4)
 if brake and lod<3:
  P=[(-6,0,124),(20,0,122.6),(40,0,114),(60,0,104),(82,0,102),(90,0,103)] if brake<2 else [(-6,0,124),(20,0,122),(38,0,108),(56,0,95),(76,0,88),(84,0,87)]
  with part(f'brake{n}',2):along('b','black',rr(34,4,1.2,1),np.array([f(*q) for q in P]),f.y,tol=(.8,1.2,1.,1.)[lod],least=(3,5),dens=1.2)
def model():
 with onto('Case'):case();panel();strip();rear();lead()
 with onto('Cart'):
  trays();frames();base()
  for i,(x,y,t,b) in enumerate(((300,-212,168,2),(300,212,-166,1),(-258,-214,14,0),(-258,214,-31,0))):caster(i,x,y,t,b)
