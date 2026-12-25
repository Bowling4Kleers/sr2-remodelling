"""Pipe hanger: two round rods hang from ceiling blocks and carry a steel beam; a curved strap runs under the beam with a web plate between.
Millimetres, x along the pipe (104 deep), y across, beam's lowest point at z 0. Beam, strap curve, rod places and blocks are the old model's. New: round rods in place of three sided ones, a web set back from the edges, rivets where the old picture shows them, square nuts on plate washers, sleeves half way up the rods, collars and bolts at the ceiling blocks."""
R,TOP=414.,2444.;YR=392.5 # strap radius outside, whole height, rod distance from the middle
def tidy(L):
 "Closed outline without points in the middle of straight edges."
 L=np.array(L,float);L=L[:-1] if np.allclose(L[0],L[-1]) else L;a_,b_=L-np.roll(L,1,0),np.roll(L,-1,0)-L;L=L[np.abs(a_[:,0]*b_[:,1]-a_[:,1]*b_[:,0])>1e-6];return np.r_[L,L[:1]]
def sec(w,h,r):return tidy(ring(w,h,(r,r*.9,0,0)[lod],(2,1,1,1)[lod]))
def beam():
 with part('beam'):along('b','iron',sec(104,56,5.),np.array([(0,-466,178),(0,466,178)],float),(1,0,0),least=(2,5),tol=.05)
 n=(12,6,4,3)[lod];t=np.radians(np.linspace(-50.6,50.6,n+1))
 with part('strap'):along('s','iron',tidy(ring(101,14,3. if lod<1 else 0,1)),np.stack([0*t,(R-7)*np.sin(t),R-(R-7)*np.cos(t)],1),(1,0,0),least=(n+1,5),tol=.05)
 e=radians(49.6);t=np.linspace(-e,e,n+1);q=np.stack([(R-13.5)*np.sin(t),R-(R-13.5)*np.cos(t)],1)
 q=np.r_[q,[(q[-1][0]-6,150.2),(q[0][0]+6,150.2)]]
 for k,x in enumerate((7,-7)):
  f=Fr((x,0,0),(0,1 if k<1 else -1,0),(0,0,1))
  with part(f'web{k}',share='web',face=f.z):g=q if k<1 else np.array(q);poly('w','iron',f(g[:,0],g[:,1],g[:,0]*0),g)
def rivets():
 for k in range(10):
  s=1 if k<5 else -1;y=(k%5-2)*140.;f=Fr((52*s,y,178),(0,s,0),(0,0,1))
  with part(f'rivet{k}',2,share='rivet',face=f.z if lod>0 else None):
   if lod<1:turn('r','pin',[(11,-.2),(8,5),(0,7.5)],f,12,tol=.8)
   else:q=circle(11,n=(6,4,4)[lod-1])[:-1];poly('r_t','pin',f(q[:,0],q[:,1],q[:,0]*0+.25),q)
def square(name,f,w,h,share,kind='pin',b=0):
 with part(name,2,share=share,face=f.z if lod>1 and share=='washer' else None):
  c=w/2;q=A((-c,-c),(c,-c),(c,c),(-c,c),(-c,-c))
  if lod>1 and share=='washer':q=q[:-1];poly('n',kind,f(q[:,0],q[:,1],q[:,0]*0+.4),q)
  else:plate('n',kind,q,h,f,b)
def rod(k):
 s=1 if k<1 else -1;w=Fr((0,s*YR,0),(s,0,0),(0,s,0));d=Fr((0,s*YR,0),(s,0,0),(0,-s,0))
 with part(f'rod{k}',share='rod'):turn('r','rod',[(23.5,(112,112,112,149.9)[lod]),(23.5,TOP-50)],w,16,tol=.8)
 with part(f'end{k}',share='end',face=d.z):q=circle(23.5 if lod<3 else 21.5,n=(16,8,6,5)[lod])[:-1];poly('e','rod',d(q[:,0],q[:,1],q[:,0]*0-(112,112,112,149.9)[lod]),q)
 square(f'wa{k}',w.at(0,0,205.8),78,8,'washer');square(f'wb{k}',d.at(0,0,-150.2),78,8,'washer')
 square(f'na{k}',w.at(0,0,213.6,9),54,26,'nut',b=1.5);square(f'nb{k}',d.at(0,0,-142.4,-14),54,26,'nut',b=1.5)
 if 1:
  with part(f'sleeve{k}',2,share='sleeve'):turn('s','pin',[(23.3,1244),(26,1245.5),(26,1334.5),(23.3,1336)],w,16,tol=1.)
  with part(f'collar{k}',2,share='collar'):turn('c','pin',[(23.3,TOP-74),(26,TOP-72.5),(26,TOP-55.8)],w,16,tol=1.)
 with part(f'block{k}',share='block'):along('b','iron',sec(104,147,5.),np.array([w(0,0,TOP-56),w(0,0,TOP)]),w.x,least=(2,5),tol=.05)
 for i,y in enumerate((-54,54)):square(f'bolt{k}{i}',d.at(0,y,-(TOP-55.8),20+40*i),22,12,'bolt')
def model():
 beam();rivets();rod(0);rod(1)
