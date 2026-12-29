"""Magazine file on the office desks with a blue binder in it. Millimetres, z up.
Outline, slanted cut with its step, size, turn on the desk and the leaning binder are the old model's. New: folded board with round corners and a real wall thickness, open inside down to the floor, a bound cover with a round spine, a block of sheets."""
UX=np.array([220,107.])/np.hypot(220,107);UY=np.array([-UX[1],UX[0]])
def at(x,y,z):x,y,z=np.broadcast_arrays(np.asarray(x,float),y,z);return np.stack([x*UX[0]+y*UY[0],x*UX[1]+y*UY[1],z],-1)
T=4.
def loop(o):
 "Clockwise from above, from the middle of the rear; o goes inward. x, y, height of the rim."
 X,Y,r=128-o,40-o,max(5.-o,1.);q=np.linspace(0,pi/2,7);P=[(X,0,337)]
 for cx,cy,a in((X-r,-Y+r,0),(-X+r,-Y+r,-pi/2),(-X+r,Y-r,-pi),(X-r,Y-r,-3*pi/2)):
  h=337 if cx>0 else 169;P+=[(cx+r*cos(a-t),cy+r*sin(a-t),h) for t in q]
  if a==0:P+=[(30,-Y,337),(30,-Y,318),(-105,-Y,169)]
  if a==-pi:P+=[(-105,Y,169),(30,Y,318),(30,Y,337)]
 return np.array(P+[(X,0,337)],float)
def model():
 A,B=loop(0),loop(T);s=lambda L:np.r_[0,np.cumsum(np.hypot(*np.diff(L[:,:2],axis=0).T))];t=(.25,.8,1.6,4.)[lod];n=len(A)
 with part('box'):
  f=lambda L,z:np.array([np.stack([s(L),np.full(n,z)],1),np.stack([s(L),L[:,2]],1)])
  rs=np.r_[0,np.cumsum(np.linalg.norm(np.diff(A,axis=0),axis=1))]
  _,c=sheet('out','board',np.array([at(A[:,0],A[:,1],0.),at(*A.T)]),'Box',flat=f(A,0.),rows=[0,1],tol=t,**(dict(cols=[0,4,8,9,10,14,21,25,26,27,31,35]) if lod>2 else {}));k=list(c)
  sheet('rim','cut',np.array([at(*A.T),at(*B.T)]),'Box',flat=np.array([np.stack([rs,np.zeros(n)],1),np.stack([rs,np.full(n,T)],1)]),rows=[0,1],cols=k)
  sheet('in','board',np.array([at(*B.T),at(B[:,0],B[:,1],T)]),'Box',flat=f(B,T)[::-1],rows=[0,1],cols=k,dens=.6)
  a,b=A[k[:-1]],B[k[:-1]];d=lambda P:P[[i for i in range(len(P)) if np.hypot(*(P[i]-P[i-1])[:2])>.01]]
  a,b=d(a),d(b);poly('bot','board',at(a[:,0],a[:,1],0.),a[:,:2],mat='Box',dens=.5);poly('fl','board',at(b[:,0],b[:,1],T),b[:,:2],mat='Box',dens=.5)
 lean=lambda x,z:12.5+1.5*x/120-10*(z-4)/356 # the right cover leans over
 q=np.linspace(0,pi/2,7);w=2.6;R=6.
 def cover(z):
  hi=lambda x:lean(x,z);y0=-34.5;O=[(-121,y0)]+[(117+R*sin(v),y0+R-R*cos(v)) for v in q]+[(117+R*cos(v),hi(117)-R+R*sin(v)) for v in q]+[(-121,hi(-121))]
  I=[(-121,hi(-121)-w),(116.,hi(116)-w),(120.4,hi(116)-w-4.4),(120.4,y0+w+4.4),(116.,y0+w),(-121,y0+w)];return np.array(O+I+O[:1],float)
 lo,up=cover(3.8),cover(360.)
 with part('cover'):
  _,c=sheet('c','cover',np.array([at(lo[:,0],lo[:,1],3.8),at(up[:,0],up[:,1],360.)]),'File',rows=[0,1],tol=t);k=list(c)[:-1]
  poly('t','cover',at(up[k,0],up[k,1],360.),up[k,:2],mat='File');poly('b','cover',at(lo[k,0],lo[k,1],3.8),lo[k,:2],mat='File',dens=.6)
 y=lambda x,z,m:-31.6+m*(lean(x,z)-w-.9+31.6) # sheets as one block, the lines between the stacks are painted: every level shows the same
 C=[(-113,0),(115.6,0),(115.6,1),(-113,1),(-113,0)];ix=list(range(5))
 with part('papers'):
  R=np.array([at([x for x,_ in C],[y(x,z,m) for x,m in C],z) for z in(3.7,351.5)]);sheet('s','paper',R,'File',rows=[0,1],cols=ix)
  for nm,r,z in(('t',1,351.5),('b',0,3.7)):poly(nm,'paper',R[r][ix[:-1]],np.array([(C[i][0],y(C[i][0],z,C[i][1])) for i in ix[:-1]]),mat='File',dens=1. if r else .6)
