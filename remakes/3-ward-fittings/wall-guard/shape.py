"""Ward: wall guard, oak rail with a long recess between two grey vinyl rails. Millimetres; wall at y 0, front toward -y, z 0 at the lowest edge.
Lengths, heights and profile from the game. Made like Pawling's oak rail BR-3500 (aluminium channel, wood brackets, mitred wall returns) and round vinyl rail BR-1200 (snap-on cover on an aluminium retainer, molded brackets and wall returns)."""
exec(compile((K/"steel_file.py").read_text(encoding="utf8"),"steel_file.py","exec"))
PIECE=1000.;FAR=lambda n:range(n) if lod<3 else (0,n-1);HX=globals().get('LONG',1367.)/2;MID=1 if HX<900 else 3 # how often a straight run is cut for the paint
W3=lambda x,d,z:np.stack(np.broadcast_arrays(np.asarray(x,float),-np.asarray(d,float),np.asarray(z,float)),-1)
UP=dict(c=225.8,b=24.2,d=64.5,a=26.5,s=1);LO=dict(c=24.5,b=24.5,d=62.,a=22.,s=-1) # centre height, half height, distance to the wall, half depth; s: where the slot of the cover looks (1 down, -1 up)
_sheet,_poly=sheet,poly;MT=dict(oak="Wood",endgrain="Wood")
def sheet(n,k,P,**a):return _sheet(n,k,P,mat=MT.get(k,"Vinyl"),**a)
def poly(n,k,P,uv,h=(),**a):return _poly(n,k,P,uv,h,mat=MT.get(k,"Vinyl"),**a)
def bow(u,k):return k*np.sin(pi*(u+1)/2)
# ---------------------------------------------------------------- oak
def profile():
 "Oak section (z, t): t from the front face back. Lips 24 mm wide with a big outer round, a cove down to the recess, a slightly bellied floor. Farther levels keep some of these points."
 q=lambda z0,t0,r1,r2,a,b,m:[(z0+r1*np.cos(v),t0+r2*np.sin(v)) for v in np.radians(np.linspace(a,b,m+1))]
 H=q(69,14,14,14,180,270,4)+q(90.5,4.,4.5,4.,270,360,3)+[(95.6,9.),(97.6,12.),(101,13)] # 0..11
 L=[(55.,51.)]+H;M=[(247-z,t) for z,t in L[::-1]];S=np.array(L+[(123.5,12.2)]+M,float);h=((0,1,2,3,4,5,6,7,8,9,10,11,12),(0,1,3,5,6,8,10,12),(0,1,3,5,6,10),(0,1,5,6,10))[lod]
 return S,sorted({*h,*(26-i for i in h),*((13,) if lod<1 else ())})
XC=HX-102. # where the front face turns toward the wall
def oak():
 S,rw=profile();z,t=S.T;n=len(S);k=np.tan(pi/8)
 us=np.linspace(-1,1,MID+2);Xi=XC-t*k # mitre
 with part('rail',orient=True):
  P=np.stack([W3(u*Xi,102-t-bow(u,.5)*(t<45),z-bow(u,.8)) for u in us],1);sheet('mid','oak',P,rows=rw,cols=range(len(us)),grain='u')
  for s,nm in((-1,'left'),(1,'right')):
   E=np.stack([W3(s*Xi,102-t,z),W3(s*(HX-t*2**.5),0*t,z)],1);sheet(nm,'oak',E,rows=rw,cols=(0,1),grain='u')
   if 1:poly('end_'+nm,'endgrain',E[rw,1],np.column_stack([t,z])[rw],dens=.6)
  kx=XC-51*k;bk=(('back_lo',55,104),('back_hi',143,192))
  for nm,z0,z1 in bk:sheet(nm,'oak',np.array([[W3(u*kx,51,zz-bow(u,.8)) for u in us] for zz in(z0,z1)]),rows=(0,1),cols=range(len(us)),grain='u',dens=.35)
  for s,nm in((-1,'bl'),(1,'br')):sheet(nm,'oak',np.array([[W3(s*kx,51,zz),W3(s*(HX-51*2**.5),0,zz)] for zz in(55,192)]),rows=(0,1),cols=(0,1),grain='u',dens=.35)
# ---------------------------------------------------------------- grey rails
def ring_(R,n,o=0.,a0=-45.,a1=225.):v=np.radians(np.linspace(a0,a1,n+1));return (R['a']-o)*np.cos(v),R['s']*(R['b']-o)*np.sin(v)
JX=HX-76. # cover ends here; the molded return is three inches long
def grey(nm,R,gap):
 "Snap-on cover, open toward its brackets, on the aluminium retainer; molded returns at both ends."
 gap=gap if lod<1 else .35;n=16;us=np.linspace(-1,1,MID+2);g=((.35,.35),(.35,gap));e,h=ring_(R,n);d,c=R['d'],R['c']
 e2,h2=ring_(R,n,2.2);e=np.r_[e2[0],e,e2[-1]];h=np.r_[h2[0],h,h2[-1]];rw=(range(19),(1,3,5,7,9,11,13,15,17),(1,4,7,9,11,14,17),(1,5,9,13,17))[lod] # the skin is 2 mm thick, seen at the slot
 X=[-(JX-g[0][1])]+[u*JX for u in us[1:-1]]+[JX-g[1][1]]
 with part(f'cover_{nm}'):sheet('c','vinyl',np.stack([W3(x,d+e-bow(u,.4),c+h-bow(u,.9)) for x,u in zip(X,us)],1),rows=rw,cols=FAR(len(X)),grain='u')
  # retainer: its web closes the slot
 w=R['a']*np.cos(pi/4)-1.;y=c-R['s']*(R['b']*np.sin(pi/4)-1.6)
 with part(f'retainer_{nm}',3,face=(0,0,-R['s'])):sheet('w','alu',np.stack([np.stack([W3(x,d+v-bow(u,.4),y-bow(u,.9)) for v in(-w,w)]) for x,u in zip(X,us)],1),rows=(0,1),cols=FAR(len(X)),grain='u',even=True,dens=.5)
 m=8;rm=(range(9),(0,2,4,6,8),(0,2,4,6,8),(0,4,8))[lod];rc=(range(22),(0,2,4,6,8,10,12,14,16,19,21),(0,3,6,8,10,13,16,21),(0,4,8,12,16,21))[lod];A_,D_=76.-R['a'],R['d']
 for s,k in((-1,'l'),(1,'r')):
  U=np.radians(np.linspace(0,90,m+1));v=np.radians(np.r_[np.linspace(-45,225,17),np.linspace(225,315,6)[1:]]);P=[]
  for u in U:
   N=np.array([np.sin(u)*D_,np.cos(u)*A_]);N/=np.linalg.norm(N);q=R['a']*np.cos(v);P.append(W3(s*(JX+(g[1][1]*0+.0)+A_*np.sin(u)+N[0]*q),D_*np.cos(u)+N[1]*q,c+R['s']*R['b']*np.sin(v)))
  P=np.array(P)
  with part(f'return_{nm}_{k}'):
   sheet('r','molded',P,rows=rm,cols=rc)
   if 1:ix=list(rc)[:-1];poly('end','molded',P[-1][ix],np.column_stack([R['a']*np.cos(v[ix]),R['s']*R['b']*np.sin(v[ix])]),dens=.4)
 if lod<1: # what shows in the joints: the retainer runs on into the return
  for s,k in((-1,'l'),(1,'r')):
   t=np.linspace(0,2*pi,17);q=[W3(s*x,d+(R['a']-1.6)*np.cos(t),c+(R['b']-1.6)*np.sin(t)) for x in(JX-gap-2.,JX+1.)]+[W3(s*(JX+.3),d+(R['a']-.1)*np.cos(t),c+(R['b']-.1)*np.sin(t))]
   with part(f'sleeve_{nm}_{k}',0):sheet('s','alu',np.array(q),rows=range(3),cols=range(17),even=True,dens=1.)
BX=[u*(HX-190.) for u in np.linspace(-1,1,3 if HX<900 else 5)]
def arms(nm,R):
 "Molded bracket: a neck under the retainer, a ledge, and a foot that runs down (up at the lower rail) the wall. The front of the neck is cut flatter than the maker's, so it clears the oak rail."
 K_=np.array([(0,0),(3.4,-.6),(5.5,-15),(9,-18),(36,-18),(44,-15.5),(49,-10.5),(50,-6),(46,1.5),(83,1.5),(80.5,-6),(75,-11.4),(66,-14.5),(56,-17.4),(47,-21.5),(38,-27),(29,-33.6),(20,-40.8),(10,-49.2),(0,-58)],float)
 rw=(range(21),range(21),(0,3,4,8,9,12,19,20),(0,3,4,8,9,12,19,20))[lod]
 y0=R['c']-R['s']*(R['b']*np.sin(pi/4));d,z=K_.T;d=np.where(d>45,(d-64.5)*R['a']/26.5+R['d'],d);z=y0+R['s']*z;w=20.
 for i,x in enumerate(BX):
  if lod>2 and i%(len(BX)-1):continue
  with part(f'arm_{nm}{i}',3):
   L=np.r_[np.arange(len(d)),0];P=np.stack([W3(x-w,d,z),W3(x+w,d,z)],1)[L];sheet('rim','molded',P,rows=rw,cols=(0,1),dens=.9)
   for s,k in((-1,'a'),(1,'b')):ix=list(rw)[:-1];poly(k,'molded',W3(x+s*w,d[ix],z[ix]),np.column_stack([s*d,z])[ix],dens=.9)
def posts():
 "Oak bracket with its washer plate; two cap screws hold the plate to the nut plate in the channel."
 if lod>2:return
 for i,x0 in enumerate(BX):
  x=x0+(78. if i<len(BX)-1 else -78.)
  with part(f'post{i}',2):
   f=Fr((x,0,123.5),(1,0,0),(0,0,1));q=box(48,63)[:-1];w=np.array([[f(*p,c) for p in np.vstack([q,q[:1]])] for c in(47.6 if lod<2 else 51.,0.)]);sheet('w','oak',w,rows=(0,1),cols=range(5),grain='u',even=True,dens=.7);poly('foot','endgrain',f(q[::-1,0],q[::-1,1],0.),q[::-1],dens=.5)
  if lod>1:continue
  with part(f'backing_plate{i}',1):
   f=Fr((x,-47.4,123.5),(1,0,0),(0,0,1));q=box(96,50)[:-1];v=np.vstack([q,q[:1]]);sheet('e','zinc',np.array([[f(*p,c) for p in v] for c in(3.3,0.)]),rows=(0,1),cols=range(5),grain='u',even=True,dens=.8);poly('b','zinc',f(q[:,0],q[:,1],0.),q,dens=.8)
  if lod<1:
   for j,s in enumerate((-1,1)):cap(f'cap{i}_{j}',Fr((x+s*36.,-47.3,123.5),(-1,0,0),(0,0,1)))
def cap(name,f):
 "Socket head cap screw 1/4-20: head 9.5 mm across, 6.35 high, 4.8 mm socket."
 with part(name,0):
  t=np.linspace(0,2*pi,13);sheet('h','zinc',np.array([f(a*np.cos(t),a*np.sin(t),0*t+c) for a,c in((4.75,0),(4.75,5.9),(4.3,6.35))]),rows=range(3),cols=range(13),even=True,dens=1.2)
  o=np.stack([4.3*np.cos(t[:-1]),4.3*np.sin(t[:-1])],1);u=t[:-1:2]+pi/6;hx=2.75*np.stack([np.cos(u),np.sin(u)],1);poly('t','zinc',f(o[:,0],o[:,1],6.35),o,[(f(hx[:,0],hx[:,1],6.35),hx)],dens=1.5)
  hh=np.vstack([hx,hx[:1]]);sheet('s','zinc',np.array([f(hh[:,0],hh[:,1],0*hh[:,0]+c) for c in(3.2,6.35)]),rows=(0,1),cols=range(7),even=True,dens=1.);poly('f','zinc',f(hx[:,0],hx[:,1],3.2),hx,dens=1.)
def channel():
 "Aluminium C-channel let into the back of the oak rail: two lips flush with the wood, the web 9 mm deeper."
 if 0:return
 k=XC-51*np.tan(pi/8);us=np.linspace(-1,1,MID+2);C=[(104,51),(114,51),(114,60),(133,60),(133,51),(143,51)]
 with part('channel',3,face=(0,1,0)):sheet('c','alu',np.array([[W3(u*k,d,z-bow(u,.8)) for u in us] for z,d in C]),rows=range(6) if lod<2 else (0,5),cols=FAR(len(us)),grain='u',even=True,dens=.45)
def model():
 oak();grey('up',UP,.5);grey('low',LO,2.2);channel();arms('up',UP);arms('low',LO);posts()
