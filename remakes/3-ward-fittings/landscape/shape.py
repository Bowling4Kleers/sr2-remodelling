"""Ward: framed lake view, 712 by 621 mm over the frame, hung on two D-rings and a wire. Millimetres; wall at y 0, front toward -y, z 0 at the middle of the picture.
Size, frame width and picture from the game. Flat stained moulding with rounded lip and rebate, glass, print, board held by framer's points, kraft dust cover with a tear, single hole D-rings, twisted wire, felt pads."""
exec(compile((K/"steel_file.py").read_text(encoding="utf8"),"steel_file.py","exec"))
PIECE=1000.;HX,HZ=356.,310.5;FW,DP,RB=60.,28.,52.   # half size, face width, depth, where the rebate starts
FR=Fr((0,-4.2,0),(1,0,0),(0,0,1));BK=Fr((0,-4.2,0),(-1,0,0),(0,0,1)) # front looks to -y, back to the wall
QY=DP-5.2 # the glass lies against the lip, 5.2 mm behind the face
def sec():
 "Cut through a bar: a from the outer edge inward, c from the back forward."
 if lod<1:return [(RB,0),(.8,0),(0,.8),(0,DP-1.5),(.44,DP-.44),(1.5,DP),(FW-1.8,DP),(FW-.5,DP-.5),(FW,DP-1.8),(FW,QY)]
 if lod<2:return [(RB,0),(0,0),(0,DP-1.),(1.,DP),(FW-1.2,DP),(FW,DP-1.2),(FW,QY)]
 if lod<3:return [(RB,0),(0,0),(0,DP),(FW,DP),(FW,QY-.3)]
 return [(RB,0),(0,0),(0,DP),(FW,DP),(FW,QY-.3)]
def bar(name,L,fr,share):
 "One bar with mitred ends: b runs along it, 0 in the middle."
 S=sec();P=np.array([[fr(s*(L-a),-a,c) for s in(-1,1)] for a,c in S]);G=lod<1
 sheet(name,'wood',P[1:],rows=range(len(S)-1),cols=(0,1),grain='u');sheet(name+'_b','wood',P[:2],rows=(0,1),cols=(0,1),grain='u',dens=.3)
 if G:q=np.array([[fr(s*(L-a),-a,c) for s in(-1,1)] for a,c in((RB,QY),(RB,0.))]);sheet(name+'_r','bare',q,rows=(0,1),cols=(0,1),grain='u',dens=.4)
def frame():
 with part('frame',orient=True):
  for n,L,o,x,y in(('top',HX,(0,-4.2,HZ),(1,0,0),(0,0,1)),('low',HX,(0,-4.2,-HZ),(-1,0,0),(0,0,-1)),('left',HZ,(-HX,-4.2,0),(0,0,1),(-1,0,0)),('right',HZ,(HX,-4.2,0),(0,0,-1),(1,0,0))):bar(n,L,Fr(o,x,y),n)
def glass():
 g=8. if lod<3 else 0
 w,h=HX-FW+(g and 8.),HZ-FW+(g and 8.);q=box(2*w,2*h)[:-1]
 with part('glass',face=(0,-1,0)):poly('front','pane',FR(q[:,0],q[:,1],QY),q,mat='Clear')
def print_():
 "Paper in the frame: swells a little in its lower half where it took up moisture."
 w,h=((HX-FW+6.),(HZ-FW+6.)) if lod<3 else (HX-FW,HZ-FW);nx,nz=((4,4),(2,2),(2,2),(2,2))[lod];X,Z=np.meshgrid(np.linspace(-w,w,nx),np.linspace(-h,h,nz));e=np.clip((w-np.abs(X))/60,0,1)*np.clip((h-np.abs(Z))/60,0,1)
 s=1.2*e*np.where(Z<0,1.,.35)*(1+.5*np.sin(X/70.));c=QY-2.9+(s if lod<2 else 0) if lod<3 else DP-.0
 with part('print',face=(0,-1,0)):sheet('p','artwork',FR(X,Z,c if lod<3 else DP-1.5),rows=range(nz),cols=range(nx),flat=np.dstack([X,Z]),dens=1.,mat='Print')
TX,TZ=-262.,-196. # tear in the dust cover, beside the board's edge (seen from the front: left, low)
HOLE=np.array([(-298.,-150.),(-291.,-196.),(-293.,-240.),(-272.,-232.),(-261.,-206.),(-268.,-182.),(-281.,-160.)])
def cover():
 "Kraft paper glued round the back 4 mm inside the edge. It tore along the board; the flap curls away."
 w,h=HX-4,HZ-4;j=np.random.default_rng(3)
 if lod<1:
  n=2;q=[]
  for i,(a,b) in enumerate((((-w,-h),(w,-h)),((w,-h),(w,h)),((w,h),(-w,h)),((-w,h),(-w,-h)))):
   for t in np.arange(n)/n:p=(1-t)*A(*a)+t*A(*b);q.append(p-np.sign(p)*np.where(np.abs(p)>=A(w,h)-.01,j.uniform(0,1.6),0))
  q=np.array(q)
 else:q=box(2*w,2*h)[:-1]
 q=q*[-1,1];q=q[::-1];H=HOLE*[-1,1]
 with part('cover',face=(0,1,0)):poly('k','kraft',BK(q[:,0],q[:,1],.25),q,[(BK(H[:,0],H[:,1],.25),H)] if lod<1 else (),dens=.5)
 if lod<1: # the torn piece still hangs on its lower end and stands 4 mm off, as far as the wall lets it
  e=H[[3,4,5,6]];r=np.array([(262.,-236.),(243.,-214.),(247.,-186.),(259.,-170.)]);k=np.array([.3,2.6,3.9,3.]);m=(e+r)/2+[-1.5,0]
  F=np.array([BK(e[:,0],e[:,1],.3),BK(m[:,0],m[:,1],k*.75+.2),BK(r[:,0],r[:,1],k)])
  with part('flap',face=(0,1,0)):sheet('f','kraft_in',F,rows=range(3),cols=range(4),flat=np.stack([e,m,r]),dens=.8)
  with part('flap_back',face=(0,-1,0)):B=F-[0,.12,0];sheet('f','kraft_in',B[:,::-1],rows=range(3),cols=range(4),flat=(np.stack([e,m,r])*[-1,1])[:,::-1],dens=.5)
  with part('board',face=(0,1,0)):q=box(607.4,516.4)[:-1];poly('b','board',BK(q[:,0],q[:,1],-(QY-6.2)),q,dens=.34)
  with part('point',face=(0,1,0)):f=BK.at(297.,-196.,-(QY-6.6));q=np.array([(5,-2.5),(5,2.5),(-3.6,2.5),(-5,1.2),(-5,-1.2),(-3.6,-2.5)]);plate('p','zinc',np.vstack([q,q[:1]]),.5,f,.1,tol=.2,dens=2.)
def sticker():
 if 0:return
 q=box(72,62)[:-1]
 with part('sticker',face=(0,1,0)):f=BK.at(-250,-232,.42,1.2);poly('s','label',f(q[:,0],q[:,1],0),q,dens=1.25)
def ringpath(n):
 "Outline of the D in its own plane: straight side in the strap, 25 by 14 mm over all, wire 2 mm."
 t=np.linspace(0,pi,n);a=np.concatenate([[0.,-11.5],11.5*np.cos(t)[::-1],[11.5,0.]]);b=np.concatenate([[0.,0.],1.6+10.4*np.sin(t),[0.,0.]]);return np.column_stack([a,b])
ZR=HZ-207.;XR=325. # a third down from the top, screw in the middle of the solid part of the bar
AP=np.array([(-9.,45.),(-3.,47.6),(3.,47.6),(9.,45.)]) # where the wire bends over the hook in the wall
def hanger(i):
 s=-1 if i else 1;an=np.degrees(np.arctan2(45,XR-28))
 f=BK.at(-s*XR,ZR,.35,-s*(90-an)) # b axis points to the hook
 with part(f'strap{i}'): # strip folded round the straight side of the ring, both ends under the screw
  L=((lambda w,l:np.array([(-w,-l+3),(-w+3,-l),(w-3,-l),(w,-l+3),(w,14.),(-w,14.)]))(6.5,6.5)) if lod<2 else box(13,13)[:-1]
  if lod<1:
   plate('t','zinc',np.vstack([L,L[:1]]),1.6,f.at(0,0,0),.25,tol=.2,dens=1.25)
   C=np.array([(13.4,1.6),(15.9,3.1),(18.1,2.4),(18.7,1.),(17.9,0.)]);sheet('c','zinc',np.array([[f(x,b,c) for x in(6.,-6.)] for b,c in C]),rows=range(5),cols=(0,1),dens=1.25)
   for k in(-1,1):q=np.array([(13.7,0.),*C[[4,3,2,1,0]][0:],]);poly(f's{k}','zinc',np.array([f(6.*k,b,c) for b,c in q]),q,dens=1.)
  elif lod<2:q=np.vstack([L[:-2],[(6.5,18.),(-6.5,18.)]]);q=np.vstack([q,q[:1]]);w=np.array([f(q[:,0],q[:,1],c) for c in(0.,1.7)]);sheet('t_edge','zinc',w,rows=(0,1),cols=range(7),even=True,dens=1.25);poly('t_top','zinc',f(q[:-1,0],q[:-1,1],1.7),q[:-1],dens=1.25)
  else:q=box(13,24.5,0,5.75)[:-1];poly('t_top','zinc',f(q[:,0],q[:,1],1.7),q,dens=1.25)
 g=Fr(f(0,16.1,1.5),f.x,f.y)
 if lod<3:
  R=ringpath((12,6,4)[lod]);R=R+0 if lod<1 else np.vstack([R[1:-1],R[1:2]+[.2,0]])
  with part(f'ring{i}',2):along('r','zinc',circle((1.,1.1,1.3)[lod],0,0,(6,4,3)[lod]),g(R[:,0],R[:,1],0),g.z,caps=False,tol=.05,least=(len(R),(7,5,4)[lod]),dens=1.25)
 screw(f'screw{i}',f.at(0,-.6,1.6),3.34,1.95)
 return g(0,12.,0),f
def wire(E):
 a,b=E;h=np.array([BK(x,ZR+z,1.2) for x,z in AP]);p=np.array([b[0],*h,a[0]]) if b[0][0]>a[0][0] else np.array([a[0],*h[::-1]*1,b[0]][:]);p=p[np.argsort(p[:,0])]
 if lod<3:
  with part('wire',2):along('w','wire',circle((.6,.75,1.)[lod],0,0,(5,3,3)[lod]),p,(0,0,1),caps=False,tol=.05,least=(len(p) if lod<2 else 4,(6,4,4)[lod]),dens=1.2)
 if lod<2: # the loose end wound back over the wire, eight turns drawing out toward its end
  for i,(o,q) in enumerate(((p[0],p[1]),(p[-1],p[-2]))):
   d=unit(q-o);f=Fr(o+d*4.4,np.cross(d,(0,1,0)),(0,1,0));f=f if f.z@d>0 else Fr(o+d*4.4,-np.cross(d,(0,1,0)),(0,1,0));m=(6,3)[lod];N=(7,4)[lod];z=np.concatenate([[0],np.cumsum((1.9+.42*np.arange(6)) if lod<1 else (4.6,5.8,7.3))]);t=np.linspace(0,2*pi,N+1) # rows climb one pitch in going round: a real winding
   ro=[np.full(N+1,-.6)];ra=[np.full(N+1,.7)]
   for k in range(m-1):
    u=t/(2*pi);w0,w1=z[k+1]-z[k],z[k+2]-z[k+1]
    for q,r in((.0,1.0),(.5,2.0)):ro.append(z[k]+w0*q+u*(w0*(1-q)+w1*q));ra.append(np.full(N+1,r if lod<1 else 1.5))
   ro.append(z[m]+t/(2*pi)*(z[m]-z[m-1])+.3);ra.append(np.full(N+1,.62));ro,ra=np.array(ro),np.array(ra)
   if lod:Z=z[-1];ro=np.array([(-.6,),(.4,),(Z-.6,),(Z+1.8,)])+0*t;ra=np.array([(.7,),(1.5,),(1.6,),(.62,)])+0*t
   with part(f'coil{i}',1):sheet('c','wire',f(ra*np.cos(t),ra*np.sin(t),ro),rows=range(len(ro)),cols=range(N+1),even=True,dens=1.2)
def knots(E):
 "The wire goes twice round the ring before it is wound back."
 if lod>1:return
 for i,(o,f) in enumerate(E):
  n=(6,4)[lod];t=np.linspace(0,2*pi,n+1);Q=o+np.outer(1.75*np.cos(t),f.y)+np.outer(1.75*np.sin(t),f.z);R=np.outer(np.ones(n+1),f.x);S=np.array([(-1.15,-.5),(1.15,-.5),(.9,.6),(-.9,.6),(-1.15,-.5)])
  P=np.array([o+S[:,:1]*f.x+(1.75+S[:,1:])*(np.cos(b)*f.y+np.sin(b)*f.z) for b in t])
  with part(f'knot{i}',1):sheet('k','wire',P,rows=range(n+1),cols=range(5) if lod<1 else (0,1,2,4),even=True,dens=1.2)
def pads():
 "Felt discs keep the frame off the wall."
 if lod>2:return
 for i,x in enumerate((-326.,326.)):
  n=(12,8,6)[lod];t=np.linspace(0,2*pi,n+1);f=BK.at(x,-282.,0);h=3.7 if i else 4.2
  with part(f'pad{i}',2):
   sheet('f_wall','felt',np.array([f(6.2*np.cos(t),6.2*np.sin(t),0*t),f(5.9*np.cos(t),5.9*np.sin(t),h+0*t)]),rows=(0,1),cols=range(n+1),even=True);q=5.9*np.stack([np.cos(t),np.sin(t)],1)[:-1];poly('f_top','felt',f(q[:,0],q[:,1],h),q)
def model():
 frame();glass();print_()
 cover();sticker()
 if lod<3:E=[hanger(0),hanger(1)];wire(E);knots(E);pads()
