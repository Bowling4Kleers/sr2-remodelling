"""Trapeze bar on the head board of the prison ward's bed. Millimetres in the bed's own frame: x to the head end, y across, z up from the floor.
Our own addition, not in SR2. Parts follow the photographed Invacare 7740 offset trapeze bar. The wall stands 4 mm behind the bed's bumpers, so the bar is clamped on the pillow side."""
exec(compile((K/'steel_file.py').read_text(encoding='utf8'),'steel_file.py','exec'))
PIECE=1500;CR='cream';ZN='zinc';GR='rubber';AL='alu';R1=lambda t,r:1.
PX,PY=1426.5,466.;ZU,ZL=1232.,1084.                      # post axis; middle heights of the two clamp plates
X_=A(0,-1,0);UP=A(0,0,1);PF=lambda x,z:Fr((x,PY,z),X_,UP) # plate frame: a across, b up, c to the pillow
SD=unit(A(-1,-1,0));SN=np.cross(SD,UP);SP=lambda s,z:A(PX,PY,0)+SD*s+UP*z # the slanting plane of the boom: an eighth of a turn, the octagon tubes fit each other only so
HOOK=700.;TIP=912.;RISE=.03;boom=lambda s:2010+RISE*(s-350)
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
def octa(r,c=1.7):
 "Octagon tube: r from the middle to a flat, corners rounded over c. Always 16 points and the closing one, plain corners farther away."
 a=np.radians(22.5+45*np.arange(8));P=np.c_[np.cos(a),np.sin(a)]*r/cos(pi/8)
 if lod<1:q=np.vstack([[p+unit(P[i-1]-p)*c,p+unit(P[(i+1)%8]-p)*c] for i,p in enumerate(P)])
 elif lod<3:q=P
 else:q=P[::2]*np.array([[1.04,1.04]])
 return np.vstack([q,q[:1]])
def octpath(r,rad,a0,a1,o=(0,0)):
 "Way of a strap bent round the octagon tube: r to the middle of the strap, from corner a0 to corner a1 (degrees)."
 n=int(round(abs(a1-a0)/45));a=np.radians(np.linspace(a0,a1,n+1));return [(o[0]+cos(t)*r/cos(pi/8),o[1]+sin(t)*r/cos(pi/8)) for t in a]
def soft(P,r):
 "Bends of radius r at the inner points of a strap."
 return bent([A(*p,0) for p in P],r,1)[:,:2] if lod<1 else np.array(P,float)
def tubes():
 f=Fr((PX,PY,0),(1,0,0),(0,1,0))
 Z1=1394.5;up_=(1,0,0)
 with part('lower'):
  along('t',CR,octa(15.875),[(PX,PY,z_) for z_ in((1022,Z1) if lod>1 else (1022,1120,1230,1340,Z1))],up_,caps=False,tol=.3,least=(2,(17,9,9,5)[lod]))
  if lod>2:o_=octa(15.875)[:-1][::-1];poly('rim',CR,np.c_[o_[:,0]+PX,PY+o_[:,1],np.full(len(o_),1022.)],o_)
  if lod<3:
   h_=octa(13.8,1.5);o_=octa(15.875)
   poly('rim',CR,np.c_[o_[:-1][::-1][:,0]+PX,PY+o_[:-1][::-1][:,1],np.full(len(o_)-1,1022.)],o_[:-1][::-1],[(np.c_[h_[:-1][:,0]+PX,PY+h_[:-1][:,1],np.full(len(h_)-1,1022.)],h_[:-1])])
   along('in',CR,h_[::-1],[(PX,PY,1022),(PX,PY,1052)],up_,caps=False,tol=.3,least=(2,(17,9,9,5)[lod]));poly('plug','dark',np.c_[h_[:-1][::-1][:,0]+PX,PY+h_[:-1][::-1][:,1],np.full(len(h_)-1,1052.)],h_[:-1][::-1])
 P=[SP(0,1395.2 if lod<3 else Z1),SP(0,1560),SP(315,2010-1),SP(TIP,boom(TIP))];Q=bent(P,110,8)
 with part('upper'):
  along('t',CR,octa(15.875)[::-1] if 0 else octa(15.875),fill(Q),SN,caps=False,tol=(.6,.6,1.3,1.1)[lod],least=(4,(17,9,9,5)[lod]))
 if lod<1:
  with part('insert',0):along('i','dark',octa(15.5),[(PX,PY,Z1-1.5),(PX,PY,1397.)],(1,0,0),caps=False) # inner tube, seen in the seam
 a,b=SP(13,1492),SP(470,boom(470)-13);d=unit(b-a);T=lambda s:a+d*s if s>=0 else b+d*s;P=[T(0),T(14),T(34),T(52),T(200),(a+b)/2,T(-200),T(-52),T(-34),T(-14),T(0)*0+b]
 k=np.array([(.42,1.3),(.42,1.3),(.62,1.2),(1,1),(1,1),(1,1),(1,1),(1,1),(.62,1.2),(.42,1.3),(.42,1.3)]) # ends pressed flat before welding; a = in the plane, b = across
 with part('brace',3):rod('b',CR,P,9.5,np.cross(SN,d),n=(12,8,3,3)[lod],scale=lambda i,q:np.array(q)*k[i],tol=.6)
 for i,(p,ax) in enumerate(((a,UP),(b,BX))):
  out=unit(np.cross(SN,ax))*(1 if i==0 else -1);out=out if out@(d if i==0 else -d)>0 else -out
  c=p-out*13;L=rounded([(-14.2,-7.4),(14.2,-7.4),(14.2,7.4),(-14.2,7.4)],[3]*4,2);L=np.vstack([L[:1],(L[0]+L[-2])/2*0+L[1]*0+L[0]])[:0] if False else L # round the pressed end, on the curve of the tube
  k_=np.arcsin(L[:,0]/17.6);bead(f'brace_weld{i}',[c+ax*u+(out*cos(a_)+SN*sin(a_))*16.4 for a_,u in zip(k_,L[:,1])],2.3,ax if 0 else out,ends=1.)
 # snap pin 1/4 in through both tubes, its spring wire laid over the end, and the ball chain that keeps it
 sd=unit(np.cross(SN,UP)*1.);sd=A(0,1,0);J=A(PX,PY,1413.);fw=A(-1,0,0)
 if lod<3:
  p_=Fr(J,A(1,0,0),np.cross(sd,A(1,0,0)));p_=p_ if p_.z@sd>0 else Fr(J,A(-1,0,0),np.cross(sd,A(-1,0,0)))
  with part('snap_pin',2):turn('p',ZN,[(0,-26.5),(4.4,-26.5),(5.2,-25.6),(5.2,-21.4),(4.6,-20.6),(3.175,-20.6),(3.175,21.5),(2.4,23.),(0,23.)] if lod<2 else [(0,-26.5),(4.6,-26.5),(3.4,-20.6),(3.4,22.6),(0,22.6)],p_,12,tol=(.5,1.,1.6)[lod],least=(10,6,5)[lod])
 if lod<2:
  t=np.linspace(0,pi,13 if lod<1 else 7);W=[J-sd*23.5]+[J+(-sd*cos(q)*23.2+(fw*.62-UP*.785)*sin(q)*34.) for q in t]+[J+sd*21.2]
  with part('snap_wire',1):rod('w',ZN,W[1:-1],1.16,sd,n=(6,3)[lod],tol=.5,least=(6,(7,4)[lod]))
 if lod<2: # ball chain 2.4 mm: from the head of the pin up round the foot of the brace and back
  hd=J-sd*23.5+SD*2;m_=(32,6)[lod]
  for i_,(sg_,o_) in enumerate(((-1,3.),(1,8.))):
   tp=SP(25,1504)+SN*9.*sg_;q_=np.linspace(0,1,m_);C_=hd+(tp-hd)*q_[:,None]+SD*o_*np.sin(pi*q_)[:,None]-UP*(3*i_*np.sin(pi*q_))[:,None];K_=np.array([1.,.34]*16) if lod<1 else np.ones(6)*.8
   with part(f'ball_chain{i_}',1):along('c','wire',circle(1.2,n=(5,3)[lod]),C_,SN,scale=lambda i,q:np.array(q)*K_[i],tol=.02,least=((32,6),(6,4))[lod],dens=.8)
 e=Fr(SP(TIP,boom(TIP)),SN,np.cross(BX,SN))
 with part('cap'):turn('c',GR,[(16,-24),(18.4,-24),(19.1,-22.5),(19.1,-16),(18.,-11),(17.3,-7.5),(17.7,-4),(19.5,.5),(20.8,5),(21,8),(20.2,14),(17.8,19.5),(13.8,24),(7.5,27.8),(0,29)],e,24,tol=(.35,.7,1.,2.6)[lod],least=8 if lod<3 else 6)
def barrel(name,fr):
 "Clamp screw of the upper bracket: long hollow barrel with a flat wing at each side of its outer end."
 f=fr
 with part(name,3):turn('hub',ZN,[(8.4,-.2),(8.4,2.),(6.6,3.2),(6.2,25.),(5.4,26.),(3.6,26.),(3.6,22.),(0,22.)] if lod<2 else [(8.,-.2),(6.2,4.),(6.,26.),(0,26.)] if lod<3 else [(0,-.2),(7.,-.2),(6.,26.),(0,26.)],f,12,tol=.6 if lod<3 else 1.6,least=6 if lod<3 else 4)
 for s in(-1,1):
  L=np.array([(4.8,13.),(9.,14.2),(22.,23.6),(24.,26.4),(23.4,28.4),(21.,28.6),(9.,23.),(4.8,22.)])
  with part(f'{name}_w{(s>0)*1}',1):plate('p',ZN,L if lod<1 else L[[0,2,4,7]],3.2,Fr(f(0,s*1.6,0),f.x*s,f.z),.8,tol=.8)
def wing(name,fr,w,h,kind,upto=1,turned=0.,t=2.6):
 "Wing nut: round hub with two upswept wings pressed from one piece."
 f=fr.at(0,0,0,turned);r=w*.19
 with part(name,3):turn('hub',kind,([(0,-.2)] if lod>2 and name=='thumb' else [])+[(r*1.12,-.2),(r*1.12,1.),(r*1.,h*.45),(r*.72,h*.5),(0,h*.5)],f,12,tol=.6 if lod<3 else 1.6,least=6 if lod<3 else 4)
 for s in(-1,1):
  L=np.array([(r*.7,.6),(w*.32,h*.22),(w*.44,h*.52),(w*.5,h*.86),(w*.47,h*.98),(w*.40,h),(w*.33,h*.92),(w*.27,h*.62),(r*.75,h*.46),(r*.7,.6)])
  with part(f'{name}_w{(s>0)*1}',upto):plate('p',kind,L if lod<1 else L[[0,2,3,5,7,8,9]] if lod<2 else L[[0,2,5,8,9]],t,Fr(f(0,s*t/2,0),f.x*s,f.z),.7,tol=.8,dens=1.)
def clamp(n,z,back,crest):
 "Plate with two J hooks over the rail. back = x of the plate's rail side, crest(a) = height of the hook legs."
 f=PF(back,z);w,h=215,70;lz=[crest(s*85)-z for s in(-1,1)]
 with part(f'{n}_plate'):plate('p',CR,rr(w,h,6,3) if lod<2 else box(w,h),5,f,.8,tol=.8)
 for s,b in zip((-1,1),lz):
  g=lambda a,q,c:f(a,q,c);a=s*85;far=-(46+5.6+(back-1451.5));r=11
  t=np.linspace(0,pi/2,7);J=[(b,54.),(b,30),(b,8),(b,-10),(b,far+r)]+[(b-r*(1-cos(q)),far+r-r*sin(q)) for q in t[1:]]+[(b-34,far)]
  J=np.array([g(a,q,c) for q,c in J])
  S_=np.vstack([[g(a,b,-3.)],J[4:-1],[g(a,b-38,far)]]) if lod<2 else np.array([g(a,b,-3.),g(a,b,far-1.),g(a,b-41,far-1.)]);sl=lambda:rod('s',GR,S_,5. if lod<2 else 6.9,X_,n=(10,6,3,3)[lod],tol=.5)
  with part(f'{n}_hook{(s>0)*1}',3):
   rod('h',ZN,J if lod<3 else np.array([g(a,b,54.),g(a,b,-5.)]),3.6 if lod<3 else 5.6,X_,n=(8,4,3,3)[lod],tol=.4)
   if lod>2:sl() # far away hook and sleeve are one piece
  k=len(J)-3-(len(t)-1)+0
  if lod<3:
   with part(f'{n}_sleeve{(s>0)*1}',2):sl()
  h_=f.at(a,b,5.)
  with part(f'{n}_boss{(s>0)*1}',1):turn('t',CR,[(7.5,-.4),(7.5,12.5),(7,13),(3.4,13)],h_,16,tol=.7,least=8)
  with part(f'{n}_washer{(s>0)*1}',0):turn('t',ZN,[(9,12.9),(9,14.4),(3.4,14.6)],h_,16)
  wing(f'wing_{n}{(s>0)*1}',h_.at(0,0,14.5),32,16,ZN,1,(37,-64,12,78)[(n=='low')*2+(s>0)])
  with part(f'{n}_tip{(s>0)*1}',3):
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
 band('low_ring',soft([(-29,1.2),(-23,1.6),(-17.7,7)]+octpath(17.7,4,157.5,22.5,(0,c0))+[(17.7,7),(23,1.6),(29,1.2)],4.),38,f,tol=(.4,.4,.7,1.7)[lod])
 for s in(-1,1):bead(f'ring_weld{(s>0)*1}',[f(s*(30.2),b,.6) for b in np.linspace(-19,19,9)],2.2,f.z)
 # upper clamp: fixed cheek on the plate, front half swinging on a pin, thumb screw through both ears
 f=PF(1446.4,ZU);H=45
 band('up_fixed',[(-20.6,-.6),(-20.4,9),(-20.4,c0-3)],H,f,upto=2);band('up_ear',[(19.2,-.6),(19.,8),(19.4,c0-6.5),(21.6,c0-3.6),(45,c0-3.4)],H,f,tol=(.4,.4,.8,1.7)[lod])
 band('up_front',soft([(-20.8,c0+3.0),(-17.7,c0+4.6)]+octpath(17.7,4,157.5,22.5,(0,c0))+[(18.4,c0+4.6),(22.4,c0+2.8),(45,c0+2.6)],2.2),H,f,tol=(.4,.4,.4,1.7)[lod])
 g=Fr(f(-23.2,-H/2,c0),f.x,-f.z)
 for i,(a,b) in enumerate(((0,9.2),(9.9,19.6),(20.3,29.6),(30.3,45.))):
  with part(f'knuckle{i}',1):turn('k',CR,[(2.9,a),(5,a),(5.4,a+.5),(5.4,b-.5),(5,b),(2.9,b)],g,16,tol=.6,least=8)
 with part('hinge_pin',0):turn('p',ZN,[(0,1.6),(3.,1.6),(3.,43.),(0,43.)],g,12)
 for s in(-1,1):bead(f'cheek_weld{(s>0)*1}',[f(s*(20 if s<0 else 19)+s*2.2,b,.7) for b in np.linspace(-21,21,9)],2.2,f.z)
 h=f.at(33,0,c0+3.9)
 with part('thumb_shaft',1):turn('t',ZN,[(0,-19),(3,-19),(3.9,-18),(3.9,10)],h,12,tol=.6,least=6)
 with part('thumb_nut',1):t=circle(7.6,n=6)
 bolt('thumb_nut',Fr(h(0,0,-8.8),h.x,-h.y),13,5.5,False,ZN,1)
 with part('thumb_washer',0):turn('t',ZN,[(9,-.1),(9,1.4),(3.9,1.5)],h,16)
 barrel('thumb',h.at(0,0,1.5,-38))
def link(i,f,extra=0):
 "One link of straight link coil chain 1/0: wire 4.5, inside 31.75 by 7.9 mm. Long axis f.y, flat in f.x."
 if lod<3:
  n=(7,2,1)[lod];L=[(6.2*cos(t),11.92+6.2*sin(t)) for t in np.linspace(0,pi,n+1)]+[(6.2*cos(t),-11.92+6.2*sin(t)) for t in np.linspace(pi,2*pi,n+1)];L.append(L[0]);P=np.array([f(a,b,0) for a,b in L])
  if lod>1:P=np.array([f(a,b,0) for a,b in((6.2,-17),(6.2,17),(-6.2,17),(-6.2,-17),(6.2,-17))])
  # closed ring: rows built by hand so the ends meet square
  q=P[:-1];m=(5,3,3)[lod];th=np.linspace(0,2*pi,m+1);rows=[]
  for j in range(len(q)+1):k=j%len(q);u=unit(q[(k+1)%len(q)]-q[k-1]);x=np.cross(f.z,u);rows.append(q[k]+(2.25,2.25,2.9)[lod]*np.cos(th)[:,None]*x+(2.25,2.25,2.9)[lod]*np.sin(th)[:,None]*f.z)
  with part(f'link{i}',1):sheet('l','wire',np.array(rows),M0,.01,'v',1.,(len(q)+1,m+1),even=True)
 else:
  with part(f'link{i}',3 if extra==0 else 2):along('l','wire',circle(4.5,n=3),[f(0,-17,0),f(0,17,0)],f.x,tol=.01)
def shook(name,o,x,y,h=63.5,r=3.8,shut=0.):
 "S hook in the x, y plane, middle at o; upper and lower eye pressed closed by `shut`."
 R=(h/2-r)/2-.6;c=R+.4;up=[(R*cos(t)*1.0,c+R*sin(t)) for t in np.linspace(radians(-150+shut*25),radians(150),(15,7,5,3)[lod])][::-1] # from the free end of the top eye round to the middle
 up=[(-a,b) for a,b in up][::-1];P=np.array(up+[(-a,-b) for a,b in up[::-1]]);P=np.array([o+x*a+y*b for a,b in P]);r=r*(1,1,1.1,1.6)[lod];z=np.cross(x,y)
 if lod>1:P[0]+=z*r*1.3;P[-1]-=z*r*1.3 # the closed eye passes beside itself, not through
 with part(name,3):rod('s','wire',P,r,z,n=(10,5,3,3)[lod],tol=(.1,.3,.3,.3)[lod],least=((26,5,5,5)[lod],(9,6,4,4)[lod]))
def carriage():
 o=SP(HOOK,boom(HOOK));c=Fr(o,SN,np.cross(BX,SN));c=c if c.y[2]>0 else Fr(o,-SN,np.cross(BX,-SN)) # a across, b up, c along the boom
 r=17.7;S_=soft([(11,-57),(9.2,-52),(9.2,-27),(11.2,-20.5)]+octpath(r,4,-22.5,202.5)+[(-11.2,-20.5),(-9.2,-27),(-9.2,-52),(-11,-57)],3.5)
 with part('carriage',3):along('s',CR,ring(60,2.6,.7 if lod<1 else 0,1),[c(a,b,0) for a,b in S_],c.z,tol=(.35,.35,.5,1.3)[lod],least=(4,5),scale=lambda i,q:np.array(q)*[1 if 1<i<len(S_)-2 else .9,1])
 g=Fr(c(0,r+4.6,-29),c.x,c.y)
 for i,(a,b) in enumerate(((0,18.6),(19.4,38.6),(39.4,58))):
  with part(f'top_knuckle{i}',1):turn('k',CR,[(2.4,a),(4.3,a),(4.6,a+.5),(4.6,b-.5),(4.3,b),(2.4,b)],g,10,tol=.6,least=6)
 with part('top_pin',0):turn('p',ZN,[(0,-1.4),(2.5,-1.4),(2.5,59.4),(0,59.4)],g,10)
 h=Fr(c(10.4,-34,0),c.z,c.x);h=h if h.z@c.x>0 else Fr(h.o,-h.x,h.y);h=Fr(h.o,h.x,np.cross(c.x,h.x))
 with part('knob_shaft',3):turn('t',ZN,[(0,-27),(3.,-27),(3.7,-26),(3.7,6)],h,12,tol=.6,least=6)
 bolt('knob_nut',Fr(h(0,0,-20.8),h.x,-h.y),15,6.5,False,ZN,3)
 # the key: round hub along the bolt with two broad flat wings
 with part('knob',3):turn('h',AL,[(0,.2),(8.2,.2),(8.6,.8),(8.6,3.6),(7.,5.4),(6.6,8),(6.6,28.6),(5.4,30),(0,30)],h,18,tol=(.3,.6,1.,2.2)[lod],least=(16,9,6,4)[lod])
 a=radians(52);v=h.x*cos(a)+h.y*sin(a);w=Fr(h.o,h.z,v);w=Fr(w(0,0,-1.9),w.x,w.y)
 for i in(0,1):
  L=rounded([(5.5,3.5),(26.5,3.5),(24.5,13),(27.5,28.5),(7.5,28.5)],[.6,.6,6,2.6,2.6],2) if lod<2 else [(5.5,3.5),(26.5,3.5),(27.5,28.5),(7.5,28.5),(5.5,3.5)]
  L=[tuple(p) for p in L]
  with part(f'knob_w{i}',3 if lod<4 else 0):plate('p',AL,L if i<1 else [(p,-q) for p,q in L][::-1],3.8,w,(.7,.7,0,0)[lod],(),tol=.4)
 return c(0,-34,0),c
def chain(o,c):
 "Hangs straight down from the pin; every link a little out of true."
 g=np.random.default_rng(4);z=o[2]+3.7-15.9;x0=o[:2];a=np.arctan2(c.x[1],c.x[0])+pi/2 # first link stands across the pin
 ang=a;Fs=[]
 for i in range(6):
  t=ang+radians(g.uniform(-9,9))*(i>0);lean=radians(g.uniform(-2.,2.))*(i>0);u=A(cos(t),sin(t),0);Fs.append(Fr(A(*x0,z-31.75*i),u,unit(UP+u*lean)));ang+=pi/2
 for i in(3,0,1,2,4,5):link(i,Fs[i]) # all links wear one island: the free middle one is drawn first, so its light and not the top one's is baked
 last=z-31.75*5
 # two spare links hang from the last one, beside the hook
 t=ang+.5;u=A(cos(t),sin(t),0);v=unit(UP*1.-A(-sin(t),cos(t),0)*.42);link(6,Fr(A(*x0,last-10.5)-v*16.+u*4.,u,v),1);w=A(cos(t+1.4),sin(t+1.4),0);link(7,Fr(A(*x0,last-10.5)-v*47.6+u*4-UP*2,w,UP),1)
 s=last-15.9-31.75+7.6;yaw=radians(25)+np.arctan2(SD[1],SD[0])+pi/2;gx=A(cos(yaw),sin(yaw),0)
 gx90=A(-sin(yaw),cos(yaw),0);shook('shook0',A(*x0,s),gx90,UP,shut=1.);return A(*x0,s-31.75+3.8*2+.2),gx,gx90
def grip(o,x,y):
 "Triangle of tube, both ends pressed flat into one eye. o = where the hook carries the eye."
 f=Fr(o,x,UP);n=(10,6,6,6)[lod];H=196.;W2=150.;r=50.
 cr=[(-W2,-H),(W2,-H)];P=[(0,-2.)]+cr+[(0,-2.)]
 q=bent([A(*p,0) for p in P],r,n);q=np.vstack([[(-6,-8,0),(-13.,-18.5,0),(-26.5,-36,0)],q[1:-1],[(26.5,-36,0),(13.,-18.5,0),(6,-8,0)]])
 m=len(q)
 k=np.ones((m,2))
 k[[0,-1]]=(1.2,.4);k[[1,-2]]=(1.15,.52)
 with part('grip'):rod('g',CR,[f(*p) for p in q],9.5 if lod<3 else 11.,f.z,n=(14,6,4,4)[lod],scale=lambda i,s:np.array(s)*k[i][::-1],tol=(.4,.4,.4,.9)[lod],least=(6,(15,7,5,4)[lod]))
 e=Fr(f(0,0,-4.2),f.x,f.y);L=rounded([(-17,-20),(17,-20),(17,-6),(9,9),(-9,9),(-17,-6)],[6,6,8,8,8,8],2)
 with part('eye',3):plate('p',CR,L,8.4,e,1.2,[circle(5.6,0,0,12)] if lod<2 else (),tol=.5 if lod<3 else 2.2)
 z=-104.;h_=q[:m//2+1];a=float(np.interp(-z,-h_[:,1],-h_[:,0]))-3.
 with part('crossbar',3):rod('c',CR,[f(-a,z,0),f(0,z,0),f(a,z,0)],6.5 if lod<3 else 7.6,f.z,n=(12,8,4,4)[lod],caps=False)
 for s_ in(-1,1):
  t=np.linspace(0,2*pi,(15,9,9,9)[lod]);
  if 1:
   with part(f'bar_weld{(s_>0)*1}',0):
    b=Fr(f(s_*(a-6.5),z,0),f.z,f.y*(1 if np.cross(f.z,f.y)@f.x*s_>0 else -1));turn('w','weld',[(6.2,-5.),(8.,-3.),(9.,0),(9.4,2.6),(5.,3.2),(0,3.2)],b,14)
def label(n,kind,f,r,z,w,h,turn_):
 "Sticker bent round the tube, a hair above the paint."
 cur['face']=f(cos(turn_),sin(turn_),0)-f.o;R=15.875+.3;hf=R*np.tan(pi/8);B=np.array([-w/2,-hf-1.4,-hf+1.4,hf-1.4,hf+1.4,w/2]) if lod<1 else np.array([-w/2,-hf,hf,w/2])
 def on(b):
  "Point b mm along the flats, counted from the middle of the front one."
  k_=0 if abs(b)<=hf else np.sign(b);t_=turn_+k_*pi/4;q_=b-k_*2*hf;return R*cos(t_)-q_*sin(t_),R*sin(t_)+q_*cos(t_)
 XY=np.array([on(b) for b in B]);t=np.array([-6.,6.])
 if lod>2: # farthest: only the middle of the sticker, flat on the side of the tube that faces out
  k=island('s',w,h,kind,'u',1.8,M0);add(np.array([f(*np.array(on(q))*1.03,c) for q,c in((-6,z+h/2),(6,z+h/2),(6,z-h/2),(-6,z-h/2))]),[(0,1,2,3)],[(w/2-6,0),(w/2+6,0),(w/2+6,h),(w/2-6,h)],k);return
 sheet(n,kind,np.array([f(XY[:,0],XY[:,1],q) for q in(z+h/2,z-h/2)]),M0,.35,'u',1.8)
LEAN_=unit(SP(315,2009)-SP(0,1560));LF=Fr(SP(150,1560+150*449/315.),SN,np.cross(LEAN_,SN))
def labels():
 with part('load',3):label('s','load',Fr((PX,PY,0),(1,0,0),(0,1,0)),16,1318,28,80,pi)
 with part('maker',2):label('s','maker',LF,16,0,20,60,float(np.round(np.arctan2((UP*.6+A(-.2,.8,0))@LF.y,(UP*.6+A(-.2,.8,0))@LF.x)/(pi/4))*(pi/4)))
def model():
 tubes();clamps();o,c=carriage();p,x,y=chain(o,c);grip(p,x,y);labels()
