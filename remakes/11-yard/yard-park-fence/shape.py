"""Yard park fence: one thick steel tube bent into two legs and a top rail, a thin lower rail and five thin bars welded in. Millimetres, origin on the ground under the middle, x along the fence.
Outline, tube sizes and the uneven places of the bars are the old model's: the rail is 113 thick, the legs are pressed flatter (66 seen from the front, 118 from the side). New: round tubes, smooth bends, weld beads."""
PIECE=2600
LX,HZ,BR=1756.,922.,130. # middle of the legs, middle of the top rail, bend radius
RB,RL=15.5,17.2;LOW=213. # bars, lower rail and its height
BARS=(-1302.,-723.,2.,727.,1306.)
BEND=16
def oval(w,d,n):t=np.linspace(0,2*pi,n+1);return np.stack([w/2*np.cos(t),d/2*np.sin(t)],-1)
def hoop():
 N=(32,16,8,6)[lod];st=(1,2,4,8)[lod]
 def leg(s):
  out=[]
  for z in(0.,):out.append([(s*(LX+x),y,z) for x,y in oval(66.,117.,N)])
  for k in range(0,BEND+1,st):
   a=k/BEND*pi/2;w=66+47*(.5-.5*cos(pi*k/BEND));out.append([(s*(LX-BR+(BR+x)*cos(a)),y,HZ-BR+(BR+x)*sin(a)) for x,y in oval(w,117.,N)])
  return np.array(out)
 L,R=leg(-1),leg(1);M=np.array([[(0.,y,HZ+x) for x,y in oval(113.,117.,N)]])
 with part('hoop'):
  for n,G in(('l',L),('r',R)):sheet(n,'steel',G,tol=.001,rows=range(len(G)),cols=range(N+1),even=True,dens=1.)
  for n,G in(('tl',np.concatenate([L[-1:],M])),('tr',np.concatenate([M,R[-1:]]))):sheet(n,'steel',G,tol=.001,rows=(0,1),cols=range(N+1),even=True,dens=1.)
  for n,G,s in(('el',L,-1),('er',R,1)):poly(n,'steel',G[0,:-1],oval(66.,117.,N)[:-1]*(s,1),dens=.6)
def tube(n,a,b,x,r,k,dens=1.):
 a,b=A(*a),A(*b);t=unit(b-a);x=A(*x);y=np.cross(t,x);q=np.linspace(0,2*pi,k+1)
 G=np.array([[o+r*(cos(f)*x+sin(f)*y) for f in q] for o in(a,b)])
 sheet(n,"steel",G,tol=.001,rows=(0,1),cols=range(k+1),even=True,dens=dens)
def weld(n,o,up,ax,r,R,k):
 "Bead where a round bar (radius r, direction up) lands on a tube of radius R that runs along ax; o is the middle of that tube."
 o,up,ax=A(*o),A(*up),A(*ax);sd=np.cross(up,ax);f=np.linspace(0,2*pi,k+1);x=r*np.cos(f);ph=np.arcsin(np.clip(r*np.sin(f)/R,-1,1));y=R*ph
 g=np.linspace(0,2*pi,721);gx,gy=r*np.cos(g),R*np.arcsin(np.clip(r*np.sin(g)/R,-1,1));dx,dy=np.gradient(gx,g),np.gradient(gy,g);l=np.hypot(dx,dy);nx,ny=np.interp(f,g,dy/l),np.interp(f,g,-dx/l)
 on=lambda u,v,e:o+np.outer(u,ax)+np.outer((R+e)*np.sin(v/R),sd)+np.outer((R+e)*np.cos(v/R),up)
 s0=on(x,y,0)-0;top=s0+5.*up-np.outer(np.cos(f)*.6,ax)-np.outer(np.sin(f)*.6,sd);out=on(x+5.5*nx,y+5.5*ny,-.7);mid=on(x+3.4*nx,y+3.4*ny,2.6)
 sheet(n,'weld',np.array([out,mid,top] if lod<1 else [out,top]),tol=.001,rows=range(3 if lod<1 else 2),cols=range(k+1),even=True,dens=1.)
def bars():
 k=(16,8,6,4)[lod];w=(12,8)[min(lod,1)]
 for i,x in enumerate(BARS):
  with part(f'bar{i}',orient=False):
   tube('t',(x,0,LOW+4),(x,0,HZ-48),(1,0,0),RB,k)
   if lod<2:weld('wl',(x,0,LOW),(0,0,1),(1,0,0),RB,RL,w);weld('wu',(x,0,HZ),(0,0,-1),(1,0,0),RB,56.6,w)
 with part('low',orient=False):
  tube('t',(-1729.,0,LOW),(1729.,0,LOW),(0,0,1),RL,k,.56)
  if lod<2:
   for s in(-1,1):weld(f'w{s}',(s*(1723+103.),0,LOW),(-s,0,0),(0,0,1),RL,103.,w)
def model():hoop();bars()
