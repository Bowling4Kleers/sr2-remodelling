"""Steel prison bunk: four square posts, three rails at each end, two closed decks, two mattresses in sheets and two pillows lying askew. Millimetres, long side along x, floor z 0. Every place is measured on the old model."""
PIECE=2600
CUT=lambda n:tuple(k*(n+1)+e for k in range(4) for e in((0,n) if n else (0,)) if k*(n+1)+e)
CN=(2,1,1,1)
PX,PY=1261.5,472.
DECK=(428.,1476.)
def loop(w,h,i,r,z,cx=0.,cy=0.,n=None):
 n=CN[lod] if n is None else n;q=ring(w-2*i,h-2*i,max(r-i,.5) if n else 0,max(n,1));return np.stack([cx+q[:,0],cy+q[:,1],0*q[:,0]+z],1)
def solid(name,kind,R,w,h,r,cx=0.,cy=0.,low=True,top=True,dens=1.,ld=.6):
 "Upright box from (inset, height) rows, closed below and above."
 P=np.array([loop(w,h,i,r,z,cx,cy) for i,z in R]);n=CN[lod];_,c=sheet(name,kind,P,tol=.01,rows=range(len(P)),grain='u',split=CUT(n) if n else (),dens=dens)
 for on,k,m,d in((low,0,'low',ld),(top,-1,'top',1.)):
  if on:q=P[k][c[:-1]];poly(name+m,kind,q,q[:,:2]*A(1,1),dens=d)
def frame():
 for i,(sx,sy) in enumerate(((-1,-1),(-1,1),(1,-1),(1,1))):
  sec=ring(37,37,3 if lod<2 else 0,(2,1,0,0)[lod] or 1)
  with part(f'post{i}',share='post'):along('p','enamel',sec,[(sx*PX,sy*PY,9.),(sx*PX,sy*PY,1920.)],(sx,0,0),tol=.05,caps=lod>1)
  with part(f'cap{i}',2,share='cap'):solid('c','plug',[(0,1919.),(0,1922.5),(2.2,1925.)] if lod<1 else [(0,1919.),(1.5,1925.)],37.4,37.4,3,sx*PX,sy*PY,low=False)
  with part(f'foot{i}',2,share='foot'):solid('f','plug',[(3,0.),(0,3.),(0,12.)] if lod<1 else [(0,0.),(0,12.)],39.,39.,3,sx*PX,sy*PY)
  for k,z in enumerate(DECK):
   with part(f'bolt{i}{k}',2,share='bolt'):turn('b','bolt',[(9,-.5),(8.6,2.2),(5.4,4.8),(0,5.6)] if lod<1 else [(9,-.5),(6,4.4),(0,5.6)] if lod<2 else [(9,-.5),(0,5.)],Fr((sx*(PX+18.4),sy*PY,z+36),(0,sx,0),(0,0,1)),n=(14,16,16,16)[lod],tol=.001,shape=lambda t,r:1.)
 for i,s in enumerate((-1,1)):
  for k,z in enumerate((738.,1602.,1905.)):
   with part(f'rail{i}{k}',share='rail'):along('r','enamel',ring(37,36,3,(2,1,1,1)[lod]),[(s*PX,-455.,z),(s*PX,455.,z)],(s,0,0),tol=.05,caps=False)
def deck(k,z):
 with part(f'deck{k}',share='deck'):
  R=[(5,z+48),(5,z+1.),(3.6,z),(1.4,z),(0,z+1.4),(0,z+68.6),(1.4,z+70.5),(44,z+70.5)] if lod<1 else [(5,z+48),(5,z),(0,z),(0,z+70.5),(44 if lod<2 else 78,z+70.5)]
  P=np.array([loop(2488,1051,i,6,h) for i,h in R]);n=CN[lod];_,c=sheet('s','enamel',P,tol=.01,rows=range(len(P)),grain='u',split=CUT(n) if n else ());q=P[0][c[:-1]];poly('under','enamel',q,q[:,:2],dens=.75)
 for j,x in enumerate((-430.,430.)):
  with part(f'hat{k}{j}',2,share='hat'):plate('h','enamel',np.array([(-30,0),(30,0),(20,-22),(-20,-22),(-30,0)][::-1],float),1036.,Fr((x,518.,z+48.6 if lod<2 else z+.5),(1,0,0),(0,0,1)),0)
def both(q):
 "ring() has a point in the middle of the lower side only; without one on the upper side too, the mattress splits along its middle line."
 q=np.asarray(q,float);i=int(np.argmax((q[:-1,1]>0)&(q[1:,1]>0)&(q[:-1,0]*q[1:,0]<0)));return np.vstack([q[:i+1],[[0,q[i,1]]],q[i+1:]])
def bed(k,z):
 T=z+(70.4 if lod<2 else 72.) # sheet pulled round the mattress; a hollow in the middle, soft waves toward the sides
 g=lambda x,y,s:np.exp(-(x/s[0])**2-(y/s[1])**2)
 def sag(x,y,gap):return 3-21*g(x-80,y,(700,290))-9*g(x+820,y,(260,240))+(4.6*np.sin(x/61+y/104+1.+.8*np.sin(y/170))+3.2*np.sin(x/118-y/71+2.2)+2.2*np.sin(y/52+x/240))*step_(gap,30,150)
 L=ring(2442,1016,80,8 if lod<2 else 3)
 def tuck(a,b,c): # the tucked sheet bulges between its pulls
  a,b,c=np.broadcast_arrays(a,b,c)
  if lod<2:
   y=b+np.sign(b)*step_(np.abs(b),380,505)*(2.6*np.sin(a/62+1)+1.8*np.sin(a/109+2+(b>0)*2.));a=a+np.sign(a)*step_(np.abs(a),1090,1215)*(2.4*np.sin(b/47+1)+1.7*np.sin(b/88+(a>0)));b=y
  return np.stack([a,b,c],-1)
 if lod>1: # far away: rings round the outline, so that the corners stay round; laid out as the close skin is
  n=(4,2)[lod-2];O=both(ring(2442,1016,80,n));a=np.linspace(0,1,80);dz=np.hypot(np.diff(a)*24,76*np.diff(np.sqrt(1-(1-a)**2)));m0=float((dz-np.diff(a)*24).sum());R=[]
  for d,h in((0.,0.),(5.,None),(24.,76.),(190.,None))[::1 if lod<3 else 2]:
   q=both(ring(2442-2*d,1016-2*d,max(80-d,4),n));k_=min(d/24,1);z_=76*np.sqrt(1-(1-k_)**2);c=np.sign(O)*np.maximum(np.abs(O)-A(1141,428),0)/80;c=np.where(np.abs(c)<1e-6,0,c);w=float(np.interp(k_,a,np.r_[(dz-np.diff(a)*24)[::-1].cumsum()[::-1],0]));R.append((q,q+c*w,z_+sag(q[:,0],q[:,1],d)*min(d/19.2,1)))
  q=np.stack([np.clip(O[:,0]*.8,-820,820),0*O[:,1]],1);R.append((q,q,76+sag(q[:,0],0*q[:,0],400.)))
  with part(f'mat{k}'):sheet('skin','sheet',np.array([np.column_stack([q,T+h]) for q,_,h in R]),M0,.01,'u',1.,(len(R),len(O)),flat=np.array([u for _,u,_ in R]),rows=range(len(R)))
  return
 cushion(f'mat{k}',L,tuck,T,76.,24.,sag,(30,14,7,5)[lod],(20,12,6,5)[lod],(1.,1.,.35,.35)[lod],1.,'sheet',M0,back=False)
def step_(x,a,b):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def pillow(k,cx,cy,z,turn_):
 nu,nv=((14,16),(10,10),(4,4),(3,3))[lod];a,b=232.,306.
 def s(n,half): # strips spaced by how sharply the pillow turns: narrow at the rim, wide on top
  t=np.linspace(-pi/2,pi/2,2001);v=np.hypot(half*np.cos(t),70*np.sin(t))**-.5;c=np.r_[0,np.cumsum((v[1:]+v[:-1])/2)];o=np.sin(np.interp(np.linspace(0,c[-1],n+1),c,t));o[0],o[-1]=-1,1;return o
 u,v=np.meshgrid(s(nu,a),s(nv,b))
 x=a*u*(1-.075*(1-v**2)*np.abs(u)**2);y=b*v*(1-.055*(1-u**2)*np.abs(v)**2);f=((1-u**2)*(1-v**2))**.9;f=f*(1-.16*np.exp(-((u+.1)/.45)**2-((v-.08)/.4)**2))+.05*f*np.sin(3.1*u+1.2)*np.sin(4.3*v)
 t=radians(turn_);X,Y=cx+x*cos(t)-y*sin(t),cy+x*sin(t)+y*cos(t);S0=z+16-9*(np.abs(u)*np.abs(v))**3
 with part(f'pillow{k}',share='pillow'):
  for m,h,d in(('top',92.,1.3),('low',-20.,.4)):sheet(m,'pillow',np.stack([X,Y,S0+h*f],-1),tol=.0001,rows=range(nv+1),least=(nv+1,nu+1),dens=d)
def model():
 frame()
 for k,z in enumerate(DECK):deck(k,z);bed(k,z)
 pillow(0,-915.,-20.,571.-6,6.5);pillow(1,-915.,-114.,1619.-6,-10.9)
