"""Trapeze bar on the head board of the prison ward's bed. Millimetres in the bed's own frame: x to the head end, y across, z up from the floor.
Our own addition, not in SR2. Parts follow the photographed Invacare 7740 offset trapeze bar. The wall stands 4 mm behind the bed's bumpers, so the bar is clamped on the pillow side."""
exec(compile((K/'steel_file.py').read_text(encoding='utf8'),'steel_file.py','exec'))
PIECE=1500;CR='cream';ZN='zinc';GR='rubber';AL='alu';R1=lambda t,r:1.
PX,PY=1426.5,466.;ZU,ZL=1232.,1084.                      # post axis; middle heights of the two clamp plates
X_=A(0,-1,0);UP=A(0,0,1);PF=lambda x,z:Fr((x,PY,z),X_,UP) # plate frame: a across, b up, c to the pillow
SD=unit(A(-706.5,-466,0));SN=np.cross(SD,UP);SP=lambda s,z:A(PX,PY,0)+SD*s+UP*z # the slanting plane of the boom
HOOK=846.;RISE=.03;boom=lambda s:2010+RISE*(s-350)
BX=unit(SD+UP*RISE)
def bent(P,r,n):
 "Path with its inner corners rounded to radius r."
 o=[P[0]]
 for a,p,b in zip(P,P[1:],P[2:]):
  u,v=unit(a-p),unit(b-p);h=np.arccos(np.clip(u@v,-1,1))/2;d=r/np.tan(h);c=p+unit(u+v)*r/sin(h);s,e=p+u*d-c,p+v*d-c;w=np.arccos(np.clip(s@e/r/r,-1,1));o+=[c+(s*sin((1-t)*w)+e*sin(t*w))/sin(w) for t in np.linspace(0,1,n+1)]
 return np.array(o+[P[-1]])
def fill(P,step=130):
 "Extra points on long straights, so strips can be cut."
 o=[P[0]]
 for a,b in zip(P,P[1:]):n_=max(1,int(np.linalg.norm(b-a)//step));o+=[a+(b-a)*i/n_ for i in range(1,n_+1)]
 return np.array(o)
def rod(name,kind,P,r,right,n=None,caps=True,scale=None,tol=1.,dens=1.,least=None):along(name,kind,circle(r,n=n or (16,10,6,4)[lod]),P,right,caps=caps,scale=scale,tol=tol,least=least or (2,(17,11,7,5)[lod]),dens=dens)
def bead(name,P,r,up,upto=0,ends=.35):
 "Weld bead lying in a corner."
 with part(name,upto):P=np.asarray(P,float);k=np.full(len(P),1.);k[[0,-1]]=ends;along('b','weld',circle(r,n=(5,3,3,3)[lod]),P,up,scale=lambda i,q:np.array(q)*k[i],tol=(.5,.5,1.2,1)[lod],least=(3,(6,4,4,4)[lod]),dens=1.2)
def tubes():
 f=Fr((PX,PY,0),(1,0,0),(0,1,0))
 with part('lower'):turn('t',CR,[(0,1022),(13.8,1022),(13.8,985),(16,985),(16,1452)],f,24,grain='v',tol=.7,least=8,start=pi+.35-pi/8)
 k3=1.1 if lod>2 else 1.
 with part('flare',3):turn('t',CR,[(r_*k3,z_) for r_,z_ in((16,1369),(18.2,1369),(18.4,1370),(18.4,1452),(18,1456),(16.3,1466),(15.9,1466.4))],f,24,grain='v',tol=(.7,.7,.5,.6)[lod],least=8,start=pi+.35-pi/8)
 P=[SP(0,1440),SP(0,1560),SP(315,2010-1),SP(HOOK+66,boom(HOOK+66))];Q=bent(P,110,8)
 with part('upper'):rod('t',CR,fill(Q),16,SN,n=(20,8,4,4)[lod],caps=False,tol=.6 if lod<3 else 1.1,least=(4,(21,9,5,5)[lod]))
 a,b=SP(13,1492),SP(470,boom(470)-13);d=unit(b-a);T=lambda s:a+d*s if s>=0 else b+d*s;P=[T(0),T(14),T(34),T(52),T(200),(a+b)/2,T(-200),T(-52),T(-34),T(-14),T(0)*0+b]
 k=np.array([(.42,1.3),(.42,1.3),(.62,1.2),(1,1),(1,1),(1,1),(1,1),(1,1),(.62,1.2),(.42,1.3),(.42,1.3)]) # ends pressed flat before welding; a = in the plane, b = across
 with part('brace',3):rod('b',CR,P,9.5,np.cross(SN,d),n=(12,8,3,3)[lod],scale=lambda i,q:np.array(q)*k[i],tol=.6)
 for i,(p,ax) in enumerate(((a,UP),(b,BX))):
  out=unit(np.cross(SN,ax))*(1 if i==0 else -1);out=out if out@(d if i==0 else -d)>0 else -out
  c=p-out*13;L=rounded([(-14.2,-7.4),(14.2,-7.4),(14.2,7.4),(-14.2,7.4)],[3]*4,2);L=np.vstack([L[:1],(L[0]+L[-2])/2*0+L[1]*0+L[0]])[:0] if False else L # round the pressed end, on the curve of the tube
  k_=np.arcsin(L[:,0]/17.6);bead(f'brace_weld{i}',[c+ax*u+(out*cos(a_)+SN*sin(a_))*16.4 for a_,u in zip(k_,L[:,1])],2.3,ax if 0 else out,ends=1.)
 for i,(sg,z) in enumerate(((1,1412),(-1,1412))):rivet(f'button{i}',Fr(f(0,sg*18.2,z),(1,0,0),(0,0,-sg)),4,4.2,ZN,1)
 e=Fr(SP(HOOK+66,boom(HOOK+66)),SN,np.cross(BX,SN))
 with part('cap'):turn('c',GR,[(16,-24),(17.6,-24),(18,-23.4),(18,-17),(19,-16),(19,-13),(18,-12),(18,-7),(19,-6),(19,-3),(18,-2),(18,3),(17,6),(13,8),(0,8.6)],e,24,tol=.6,least=8)
def wing(name,fr,w,h,kind,upto=1,turned=0.,t=2.6):
 "Wing nut: round hub with two upswept wings pressed from one piece."
 f=fr.at(0,0,0,turned);r=w*.19
 with part(name,3):turn('hub',kind,([(0,-.2)] if lod>2 and name=='thumb' else [])+[(r*1.12,-.2),(r*1.12,1.),(r*1.,h*.45),(r*.72,h*.5),(0,h*.5)],f,12,tol=.6 if lod<3 else 1.6,least=6 if lod<3 else 4)
 for s in(-1,1):
  L=np.array([(r*.7,.6),(w*.32,h*.22),(w*.44,h*.52),(w*.5,h*.86),(w*.47,h*.98),(w*.40,h),(w*.33,h*.92),(w*.27,h*.62),(r*.75,h*.46),(r*.7,.6)])
  with part(f'{name}_w{s}',upto):plate('p',kind,L if lod<1 else L[[0,2,3,5,7,8,9]] if lod<2 else L[[0,2,5,8,9]],t,Fr(f(0,s*t/2,0),f.x*s,f.z),.7,tol=.8,dens=1.)
def clamp(n,z,back,crest):
 "Plate with two J hooks over the rail. back = x of the plate's rail side, crest(a) = height of the hook legs."
 f=PF(back,z);w,h=215,70;lz=[crest(s*85)-z for s in(-1,1)]
 with part(f'{n}_plate'):plate('p',CR,rr(w,h,6,3) if lod<2 else box(w,h),5,f,.8,tol=.8)
 for s,b in zip((-1,1),lz):
  g=lambda a,q,c:f(a,q,c);a=s*85;far=-(46+5.6+(back-1451.5));r=11
  t=np.linspace(0,pi/2,7);J=[(b,54.),(b,30),(b,8),(b,-10),(b,far+r)]+[(b-r*(1-cos(q)),far+r-r*sin(q)) for q in t[1:]]+[(b-34,far)]
  J=np.array([g(a,q,c) for q,c in J])
  with part(f'{n}_hook{s}',3):rod('h',ZN,J if lod<3 else np.array([g(a,q,c) for q,c in((b,54.),(b,far),(b-34,far))]),3.6 if lod<3 else 4.4,X_,n=(8,4,3,3)[lod],tol=.4)
  k=len(J)-3-(len(t)-1)+0
  S_=np.vstack([[g(a,b,-3.)],J[4:-1],[g(a,b-38,far)]])
  with part(f'{n}_sleeve{s}',1):rod('s',GR,S_,5.,X_,n=(10,6,3,3)[lod],tol=.5)
  h_=f.at(a,b,5.)
  with part(f'{n}_boss{s}',1):turn('t',CR,[(7.5,-.4),(7.5,12.5),(7,13),(3.4,13)],h_,16,tol=.7,least=8)
  with part(f'{n}_washer{s}',0):turn('t',ZN,[(9,12.9),(9,14.4),(3.4,14.6)],h_,16)
  wing(f'wing_{n}{s}',h_.at(0,0,14.5),32,16,ZN,1,(37,-64,12,78)[(n=='low')*2+(s>0)])
  with part(f'{n}_tip{s}',3):
   if lod<3:turn('t',GR,[(3.5,27),(5.4,27.),(5.6,27.6),(5.6,50.5),(4.6,52.4),(0,53)],h_,16,tol=(.8,1.3,1.8)[lod],least=8)
   else:rod('t',GR,np.array([h_(0,0,27.),h_(0,0,52.)]),6.2,X_,n=4,caps=True)
def band(name,P,w,f,t=2.5,upto=3,tol=.4):
 "Strap w high along a plan path (a, c) in the plate's frame."
 with part(name,upto):along('s',CR,ring(w,t,.7 if lod<1 else 0,1),[f(a,0,c) for a,c in P],f.y,tol=tol,least=(4,5))
def clamps():
 up=lambda a:1252.8+5.2-.044*a*(-1)*1. # the top rail falls away toward the corner of the board
 slope=lambda a:1258.0+.030*a
 clamp('up',ZU,1451.4,slope);clamp('low',ZL,1451.4,lambda a:1110.2)
 if 1:
  if lod<3:
   with part('low_pad',1):plate('p',GR,rr(204,24,2,1),5.4,PF(1456.7,1090),.6)
  else:
   g_=PF(1456.7,1090);q_=box(204,24)[:-1]
   q_=q_[::-1]
   with part('low_pad',3,face=-g_.z):poly('p_low',GR,g_(q_[:,0],q_[:,1],4.9),q_)
 # lower clamp: strap round the post, welded to the plate at both sides
 f=PF(1446.4,ZL-2);th=np.linspace(pi,0,13);c0=1446.4-PX;r=17.5 if lod<3 else 19.
 band('low_ring',[(-29,1.2),(-22,1.8),(-r,8)]+[(r*cos(q),c0+r*sin(q)) for q in th]+[(r,8),(22,1.8),(29,1.2)],38,f,tol=(.4,.4,.7,1.7)[lod])
 for s in(-1,1):bead(f'ring_weld{s}',[f(s*(30.2),b,.6) for b in np.linspace(-19,19,9)],2.2,f.z)
 # upper clamp: fixed cheek on the plate, front half swinging on a pin, thumb screw through both ears
 f=PF(1446.4,ZU);H=45
 band('up_fixed',[(-20.6,-.6),(-20.4,9),(-20.4,c0-3)],H,f,upto=2);band('up_ear',[(19.2,-.6),(19.,8),(19.4,c0-6.5),(21.6,c0-3.6),(45,c0-3.4)],H,f,tol=(.4,.4,.8,1.7)[lod])
 band('up_front',[(-20.4,c0+3.4),(-r,c0+5)]+[(r*cos(q),c0+r*sin(q)) for q in th[1:-2]]+[(r+.4,c0+7),(20.6,c0+3.2),(45,c0+2.6)],H,f,tol=(.4,.4,.4,1.7)[lod])
 g=Fr(f(-23.2,-H/2,c0),f.x,-f.z)
 for i,(a,b) in enumerate(((0,14.4),(15.2,29.8),(30.6,45))):
  with part(f'knuckle{i}',1):turn('k',CR,[(2.9,a),(5,a),(5.4,a+.5),(5.4,b-.5),(5,b),(2.9,b)],g,16,tol=.6,least=8)
 with part('hinge_pin',0):turn('p',ZN,[(0,-1.6),(2.4,-1.6),(3.1,-.8),(3.1,45.8),(2.4,46.6),(0,46.6)],g,12)
 for s in(-1,1):bead(f'cheek_weld{s}',[f(s*(20 if s<0 else 19)+s*2.2,b,.7) for b in np.linspace(-21,21,9)],2.2,f.z)
 h=f.at(33,0,c0+3.9)
 with part('thumb_shaft',1):turn('t',ZN,[(0,-19),(3,-19),(3.9,-18),(3.9,10)],h,12,tol=.6,least=6)
 with part('thumb_nut',1):t=circle(7.6,n=6)
 bolt('thumb_nut',Fr(h(0,0,-8.8),h.x,-h.y),13,5.5,False,ZN,1)
 with part('thumb_washer',0):turn('t',ZN,[(9,-.1),(9,1.4),(3.9,1.5)],h,16)
 wing('thumb',h.at(0,0,1.5),40,24,ZN,1,-28,3.)
def link(i,f,extra=0):
 "One chain link: long axis f.y, flat in f.x."
 if lod<3:
  n=(5,2,1)[lod];L=[(8*cos(t),8+8*sin(t)) for t in np.linspace(0,pi,n+1)]+[(8*cos(t),-8+8*sin(t)) for t in np.linspace(pi,2*pi,n+1)];L.append(L[0]);P=np.array([f(a,b,0) for a,b in L])
  if lod>1:P=np.array([f(a,b,0) for a,b in((8,-13),(8,13),(-8,13),(-8,-13),(8,-13))])
  # closed ring: rows built by hand so the ends meet square
  q=P[:-1];m=(5,3,3)[lod];th=np.linspace(0,2*pi,m+1);rows=[]
  for j in range(len(q)+1):k=j%len(q);u=unit(q[(k+1)%len(q)]-q[k-1]);x=np.cross(f.z,u);rows.append(q[k]+2*np.cos(th)[:,None]*x+2*np.sin(th)[:,None]*f.z)
  with part(f'link{i}',1):sheet('l','wire',np.array(rows),M0,.01,'v',1.,(len(q)+1,m+1),even=True)
 else:
  with part(f'link{i}',3 if extra==0 else 2):along('l','wire',circle(4.5,n=3),[f(0,-15,0),f(0,15,0)],f.x,tol=.01)
def shook(name,o,x,y,h=62.,r=3.5,shut=0.):
 "S hook in the x, y plane, middle at o; upper and lower eye pressed closed by `shut`."
 R=(h/2-r)/2-.6;c=R+.4;up=[(R*cos(t)*1.0,c+R*sin(t)) for t in np.linspace(radians(-150+shut*25),radians(150),(11,7,5,3)[lod])][::-1] # from the free end of the top eye round to the middle
 up=[(-a,b) for a,b in up][::-1];P=np.array(up+[(-a,-b) for a,b in up[::-1]]);P=np.array([o+x*a+y*b for a,b in P]);z=np.cross(x,y)
 if lod>1:P[0]+=z*r*1.3;P[-1]-=z*r*1.3 # the closed eye passes beside itself, not through
 with part(name,3):rod('s','wire',P,r,z,n=(8,5,3,3)[lod],tol=.4,least=(5,(9,6,4,4)[lod]))
def carriage():
 o=SP(HOOK,boom(HOOK));c=Fr(o,SN,np.cross(BX,SN));c=c if c.y[2]>0 else Fr(o,-SN,np.cross(BX,-SN)) # a across, b up, c along the boom
 th=np.linspace(-.62,pi+.62,17);r=17.8;S_=[(11,-57),(9.2,-52),(9.2,-26),(11,-20)]+[(r*cos(t),r*sin(t)) for t in th]+[(-11,-20),(-9.2,-26),(-9.2,-52),(-11,-57)]
 with part('carriage',3):along('s',CR,ring(60,2.6,.7 if lod<1 else 0,1),[c(a,b,0) for a,b in S_],c.z,tol=(.35,.35,.5,1.3)[lod],least=(4,5),scale=lambda i,q:np.array(q)*[1 if 1<i<len(S_)-2 else .9,1])
 g=Fr(c(0,r+4.6,-29),c.x,c.y)
 for i,(a,b) in enumerate(((0,18.6),(19.4,38.6),(39.4,58))):
  with part(f'top_knuckle{i}',1):turn('k',CR,[(2.4,a),(4.3,a),(4.6,a+.5),(4.6,b-.5),(4.3,b),(2.4,b)],g,10,tol=.6,least=6)
 with part('top_pin',0):turn('p',ZN,[(0,-1.4),(2.5,-1.4),(2.5,59.4),(0,59.4)],g,10)
 h=Fr(c(10.4,-34,6),c.z,c.x);h=h if h.z@c.x>0 else Fr(h.o,-h.x,h.y);h=Fr(h.o,h.x,np.cross(c.x,h.x))
 with part('knob_shaft',1):turn('t',ZN,[(0,-27),(3.6,-27),(4.6,-26),(4.6,6)],h,12,tol=.6,least=6)
 bolt('knob_nut',Fr(h(0,0,-20.8),h.x,-h.y),15,6.5,False,ZN,1)
 wing('knob',h,45,34,AL,2,52,4.6)
 q=Fr(c(0,-47,-12),c.z,c.x);q=Fr(q.o,q.x,np.cross(c.x,q.x))
 with part('pin',3):turn('p',ZN,[(0,-12),(4.6,-12),(4.6,12),(0,12)] if lod>2 else [(0,-14),(4,-13.6),(4.6,-12.6),(4.6,-10.7),(3,-10.6),(3,12.4),(2.6,13),(0,13)],q,12,tol=.6,least=6 if lod<3 else 4)
 return q.o,c
def chain(o,c):
 "Hangs straight down from the pin; every link a little out of true."
 g=np.random.default_rng(4);z=o[2]-3-2-14.+3;x0=o[:2];a=np.arctan2(c.x[1],c.x[0])+pi/2 # first link stands across the pin
 ang=a
 for i in range(7):
  t=ang+radians(g.uniform(-9,9))*(i>0);lean=radians(g.uniform(-2.,2.))*(i>0);u=A(cos(t),sin(t),0);link(i,Fr(A(*x0,z-28*i),u,unit(UP+u*lean)));ang+=pi/2
 last=z-28*6
 # two spare links hang from the last one, beside the hook
 t=ang+.5;u=A(cos(t),sin(t),0);v=unit(UP*1.-A(-sin(t),cos(t),0)*.42);link(7,Fr(A(*x0,last-10.5)-v*14.5+u*4.,u,v),1);w=A(cos(t+1.4),sin(t+1.4),0);link(8,Fr(A(*x0,last-10.5)-v*42.+u*4-UP*2,w,UP),1)
 s=last-8-(3.5+2)*0-31+7.2;yaw=radians(25)+np.arctan2(SD[1],SD[0])+pi/2;gx=A(cos(yaw),sin(yaw),0)
 gx90=A(-sin(yaw),cos(yaw),0);shook('shook0',A(*x0,s),gx90,UP,shut=1.);return A(*x0,s-31+3.5*2+.2),gx,gx90
def grip(o,x,y):
 "Triangle of tube, both ends pressed flat into one eye. o = where the hook carries the eye."
 f=Fr(o,x,UP);n=6;H=196.;W2=108.;r=35.5
 top=[(-5.,-15.),(-8.5,-26.),(-16,-44)];cr=[(-W2,-H),(W2,-H)];P=[(0,-2.)]+cr+[(0,-2.)]
 q=bent([A(*p,0) for p in P],r,n);q=np.vstack([[(-5,-9,0),(-9.4,-20,0),(-17.5,-36,0)],q[1:-1],[(17.5,-36,0),(9.4,-20,0),(5,-9,0)]])
 m=len(q)
 k=np.ones((m,2))
 k[[0,-1]]=(1.2,.4);k[[1,-2]]=(1.15,.52)
 with part('grip'):rod('g',CR,[f(*p) for p in q],9.5,f.z,n=(14,6,4,4)[lod],scale=lambda i,s:np.array(s)*k[i][::-1],tol=(.4,.4,.4,.9)[lod],least=(6,(15,7,5,4)[lod]))
 e=Fr(f(0,0,-4.2),f.x,f.y);L=rounded([(-13,-22),(13,-22),(16,-6),(9,9),(-9,9),(-16,-6)],[5,5,8,8,8,8],2)
 with part('eye',3):plate('p',CR,L,8.4,e,1.2,[circle(5.6,0,0,12)] if lod<2 else (),tol=.5 if lod<3 else 2.2)
 z=-104.;h_=q[:m//2+1];a=float(np.interp(-z,-h_[:,1],-h_[:,0]))-3.
 with part('crossbar',3):rod('c',CR,[f(-a,z,0),f(0,z,0),f(a,z,0)],6.5,f.z,n=(12,8,4,4)[lod],caps=False)
 for s_ in(-1,1):
  t=np.linspace(0,2*pi,(15,9,9,9)[lod]);
  if 1:
   with part(f'bar_weld{s_}',0):
    b=Fr(f(s_*(a-6.5),z,0),f.z,f.y*(1 if np.cross(f.z,f.y)@f.x*s_>0 else -1));turn('w','weld',[(6.2,-5.),(8.,-3.),(9.,0),(9.4,2.6),(5.,3.2),(0,3.2)],b,14)
def label(n,kind,f,r,z,w,h,turn_):
 "Sticker bent round the tube, a hair above the paint."
 a=np.linspace(-w/2/r,w/2/r,13)+turn_;R=r+.3;cur['face']=f(cos(turn_),sin(turn_),0)-f.o;t=np.array([-6.,6.]);sheet(n,kind,np.array([f(R*np.cos(a),R*np.sin(a),q) if lod<3 else f(16.3*cos(turn_)-t*sin(turn_),16.3*sin(turn_)+t*cos(turn_),q) for q in(z+h/2,z-h/2)]),M0,.35,'u',1.8) # farthest: flat on the one side of the tube that faces out
LEAN_=unit(SP(315,2009)-SP(0,1560));LF=Fr(SP(150,1560+150*449/315.),SN,np.cross(LEAN_,SN))
def labels():
 with part('load',3):label('s','load',Fr((PX,PY,0),(1,0,0),(0,1,0)),16,1318,28,80,pi+.35)
 with part('maker',2):label('s','maker',LF,16,0,20,60,float(np.arctan2((UP*.6+A(-.2,.8,0))@LF.y,(UP*.6+A(-.2,.8,0))@LF.x)))
def model():
 tubes();clamps();o,c=carriage();p,x,y=chain(o,c);grip(p,x,y);labels()
