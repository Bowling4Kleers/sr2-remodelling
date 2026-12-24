"""White china toilet of a prison cell: two-piece, deep bowl on a narrow foot, open-front seat without cover, tank with overhanging lid, lever high on the right of the tank front. Millimetres, front toward -y, wall at y 433, floor z 0. Outlines at the floor, 210 and 420 above it, seat, tank and lever are measured on the old model."""
PIECE=900
NB=(50,26,18,12)
def cubic(t,y):
 "Natural cubic curve through the points."
 n=len(t);h=np.diff(t);M=np.eye(n);R=np.zeros((n,)+y.shape[1:]);d=np.diff(y,axis=0)/h.reshape((-1,)+(1,)*(y.ndim-1))
 for i in range(1,n-1):M[i,i-1:i+2]=h[i-1],2*(h[i-1]+h[i]),h[i];R[i]=6*(d[i]-d[i-1])
 m=np.linalg.solve(M,R.reshape(n,-1)).reshape(R.shape)
 def f(x):
  i=np.clip(np.searchsorted(t,x)-1,0,n-2);s=lambda v:v.reshape(v.shape+(1,)*(y.ndim-1));a,b,k=s(t[i+1]-x),s(x-t[i]),s(h[i]);return m[i]*a**3/(6*k)+m[i+1]*b**3/(6*k)+(y[i]/k-m[i]*k/6)*a+(y[i+1]/k-m[i+1]*k/6)*b
 return f
# half outlines (half width, y) from the front to the wall
CTRL=np.array([[(0,-240),(78,-203),(116,-109),(103,0),(84,140),(80,425)],[(0,-246),(82,-206),(120,-109),(106,0),(77,140),(73,425)],[(0,-343),(128,-288),(204,-130),(180,49),(92,210),(80,425)],[(0,-424),(176,-346),(262,-146),(228,88),(112,240),(93,425)],[(0,-433),(181,-351),(272,-144),(239,91),(122,246),(96,425)]],float)
ZC=np.array([0.,92.,210.,330.,420.]);LEV=cubic(ZC,CTRL)
def spread(D,n,mix=None):
 "n+1 points along a dense curve: half by length, half by how sharply it turns."
 mix=(.45,.45,.45,.75)[lod] if mix is None else mix;d=np.diff(D,axis=0);l=np.hypot(*d.T);w=np.abs(np.diff(np.unwrap(np.arctan2(d[:,1],d[:,0])),prepend=np.arctan2(d[0,1],d[0,0])));w=np.convolve(w,np.ones(41)/41,'same');e=np.r_[0,np.cumsum(mix*l/l.sum()+(1-mix)*w/max(w.sum(),1e-9))];k=np.linspace(0,1,n+1)*e[-1];return np.stack([np.interp(k,e,D[:,i]) for i in(0,1)],1)
def dense(H):
 "Closed-front curve through a half outline, left wall end to right wall end."
 P=np.vstack([H[:0:-1]*A(-1,1),H]);t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1)**.6)];return cubic(t,P)(np.linspace(0,t[-1],1601))
def body(z,i=0.):
 L=spread(dense(LEV(np.array([float(z)]))[0]),NB[lod]);n=np.gradient(L,axis=0);n=np.stack([n[:,1],-n[:,0]],1);n/=np.linalg.norm(n,axis=1)[:,None];n[0],n[-1]=(-1,0),(1,0);L=L-n*i;L[:,1]=np.minimum(L[:,1],425);return L
def egg(y0,y1,w,yw,n,p=2.15):
 "Oval from y0 to y1, w to each side at its widest place yw."
 t=np.linspace(0,2*pi,1601)-pi/2;g=lambda v:np.sign(v)*np.abs(v)**(2/p);s=g(np.sin(t));D=np.stack([w*g(np.cos(t)),yw+np.where(s<0,yw-y0,y1-yw)*s],1);return np.vstack([spread(D,n,.5)[:-1],D[:1]])
up=lambda q,z:np.stack([q[:,0],q[:,1],0*q[:,0]+z],1)
def loops(name,kind,R,dens=1.,**k):P=np.array([up(q,z) for q,z in R]);return P,sheet(name,kind,P,tol=.01,rows=range(len(P)),grain='u',dens=dens,**k)[1]
def bowl():
 N=NB[lod]
 with part('bowl'):
  Z=(0.,12.,14.2,17.,21.,28,62,94,108,122,137,155,178,205,236,270,310,384) if lod<1 else (0,15,92,150,210,276,345) if lod<2 else (0,92,150,210,330) if lod<3 else (0,92,210,330)
  R=[(body(z,{0.:-8.,12.:-8.,14.2:-6.,17.:-3.1,21.:-1.,15:-5.}.get(z,0) if lod<2 else 0),z) for z in Z]+([(body(420,0),z) for z in(410.,)]+[(body(420,i),z) for i,z in((1.2,415.4),(4.4,418.8),(9,420))] if lod<1 else [(body(420,0),411),(body(420,6),420)] if lod<2 else [(body(420,0),420)])
  P,c=loops('out','china',R,split=(0,N));a=R[-1][0][c]
  M=(48,24,18,12)[lod];e=lambda k,o=0:egg(-376+k*250-o,166-k*66+o,(222+o)*(1-k)+k*92,-128+k*96,M)
  I0=[(e(0,8),420),(e(0,3.6),418.4),(e(0,.8),414.4),(e(0),404),(e(.03,4),384),(e(.09),364),(e(.18),345),(e(.29),327),(e(.41),310),(e(.54),295.5),(e(.67),284.5),(e(.80),276),(e(.93),270)];I=I0 if lod<1 else [(e(0,5),420),(e(0),411),(e(.03),384),(e(.24),334),(e(.55),294),(e(.93),270)] if lod<2 else [(e(0),420),(e(.24),334),(e(.55),294),(e(.93),270)] if lod<3 else [(e(0),420),(e(.24),334),(e(.55),294),(e(.93),270)]
  b=I[0][0];Q=np.array([up(q[::-1],z) for q,z in I]);w=np.array([0,-32.]);d=Q[...,:2]-w;g=np.linalg.norm(d,axis=2);Q0=np.array([up(q[::-1],z) for q,z in I0]);g0=np.linalg.norm(Q0[...,:2]-w,axis=2)
  far=g0[-1]+np.r_[np.zeros((1,g0.shape[1])),np.linalg.norm(np.diff(Q0[::-1],axis=0),axis=2).cumsum(0)][::-1]
  if lod:far=np.stack([np.interp(Q[:,0,2],Q0[::-1,0,2],v[::-1]) for v in far.T],1) # far levels wear the places of the full curve
  sheet('in','china',Q,tol=.01,rows=range(len(Q)),grain='u',flat=d/g[...,None]*far[...,None]*A(-1,1))
  poly('rim','china',up(a,420),a,[(up(b[:-1],420),b[:-1])],dens=1.);isl['bowl/rim'].pop('holes',None)
  w=I[-1][0][:-1];poly('water','water',up(w,270.),w,dens=1.3)
  z=[r[1] for r in R];q=np.array([r[0][[N,0]] for r in R]);V=np.array([(k*96 if 0 else x[0],h) for x,h in zip(q[:,0],z)]+[(x[0],h) for x,h in zip(q[::-1,1],z[::-1])]);O=np.array([[*q[i,0],z[i]] for i in range(len(z))]+[[*q[i,1],z[i]] for i in range(len(z))[::-1]]);poly('back','china',O,V*A(-1,1),dens=.4);u=R[0][0][c][::-1];poly('floor','rubber',up(u,0.),u*A(-1,1),dens=.5)
def slab(name,kind,R,w,h,r,cx,cy,n,low=True,top=True,dens=1.,tri=None):
 "Upright rounded box from (inset, height[, inset at the back]) rows."
 P=[]
 for v in R:q=ring(w-2*v[0],h-2*v[0],max(r-v[0],2),n);P.append(np.stack([cx+q[:,0],cy+q[:,1],0*q[:,0]+v[1]],1))
 P=np.array(P);_,c=sheet(name,kind,P,tol=.01,rows=range(len(P)),grain='u',split=tuple(k*(n+1)+e for k in range(4) for e in(0,n) if k*(n+1)+e),dens=dens)
 for on,k,m in((low,0,'low'),(top,-1,'top')):
  if on:q=P[k][c[:-1]];poly(name+m,kind,q,q[:,:2],dens=dens*(.5 if k==0 else 1.))
def tank():
 n=(6,3,1,1)[lod]
 with part('shelf'):slab('s','china',[(0,416),(0,447),(1.8,450.6),(6,452)] if lod<1 else [(0,416),(0,447),(5,452)] if lod<2 else [(0,416),(0,452)],196,162,20,0,341.5,(5,2,1,1)[lod],low=False)
 with part('gasket',3):slab('g','rubber',[(0,450),(0,463)],150,84,12,0,341,(4,2,1,1)[lod],low=False,top=False)
 with part('tank'):
  R=[(36,461),(23,462.4),(13.5,466),(6.6,472),(2.4,480),(.4,491),(0,506),(-3,816)] if lod<1 else [(30,461),(9,470),(1,496),(-3,816)] if lod<2 else [(36,461),(13.5,466),(2.4,480),(0,506),(-3,816)] if lod<3 else [(30,461),(1,488),(-3,816)]
  slab('t','china',R,508,166,26,0,341,n,top=False)
 with part('lid'):
  R=[(6,814),(1,815.6),(0,819),(0,838),(1.2,844),(4.6,849),(10,852.2),(20,854)] if lod<1 else [(3,814),(0,818),(0,840),(4,849.5),(16,854)] if lod<2 else [(0,814),(0,843),(10,854)] if lod<3 else [(0,814),(3,854)]
  slab('l','china',R,559,186,26,0,340,n)
def lathe(name,kind,prof,fr,n,shut=False):
 "Turned part whose sides are given per level. shut closes its first end."
 if shut:prof=[(0,prof[0][1])]+list(prof)
 turn(name,kind,prof,fr,n=n,tol=.001,shape=lambda t,r:1.)
def lever():
 f=Fr((222,256.5,760),(1,0,0),(0,0,1))
 with part('collar',3):lathe('c','chrome',[(17,-3),(17,2.4),(15,4.8),(9.5,6),(8,12),(0,12.6)] if lod<1 else [(17,-6),(17,5),(0,9.5)],f,n=(24,32,40,32)[lod])
 X=[(232,245.4),(222,244.6),(208,245.2),(190,248),(174,249),(166,247.6),(162.5,246)] if lod<1 else [(232,245.4),(208,245.2),(180,249),(163,246.4)] if lod<2 else [(236,245.6),(162,246.4)]
 w=dict(zip(range(7),(.72,1,.96,.82,.8,.74,.42))) if lod<1 else {0:.8,1:.96,2:.8,3:.55} if lod<2 else {0:1,1:.75}
 with part('handle'):along('h','chrome',ring(17,8.6,4.,(2,2,0,0)[lod] or 1) if lod<2 else ring(17,8.6,0),[(x,y,760-(236-x)*.05) for x,y in X],(0,0,1),scale=lambda i,s:s*A(w[i],1 if i else .8),tol=.01,least=(2,4))
def seat():
 "Open horseshoe: across from the inner to the outer edge, along from one front end round the back to the other."
 m=(43,26,12,9)[lod];ins=np.array([(0,109),(66,87),(127,4),(160,-150),(140,-300),(105,-414)],float);out=np.array([(0,218),(128,194),(239,82),(282,-150),(243,-310),(159,-404)],float)
 def side(H,half):
  D=dense(H*A(1,-1))*A(1,-1);return D # left front end, back, right front end
 I,O=side(ins,0),side(out,0);k=spread(.5*(I+O),m,.5);t=np.array([np.argmin(np.hypot(*(.5*(I+O)-q).T)) for q in k]);I,O=I[t],O[t]
 nose=((-13.,.80),(-20.5,.52),(-24.,.26)) if lod<1 else ((-16.,.6),) if lod<2 else () # rounded ends
 def end(k,s):
  a,b=I[k],O[k];c=(a+b)/2;d=unit((I[k]+O[k])/2-(I[k-s]+O[k-s])/2);o=[(c+(a-c)*w-d*(-g),c+(b-c)*w-d*(-g)) for g,w in [(-x,y) for x,y in nose]];return o
 a=end(0,-1);b=end(-1,1);S=(-24. if lod<1 else -16.) if nose else 0
 if nose:I,O=I.copy(),O.copy();I=np.vstack([[q[0] for q in a[::-1]],I,[q[0] for q in b]]);O=np.vstack([[q[1] for q in a[::-1]],O,[q[1] for q in b]])
 J=[(.0,424),(0,440),(.012,446.5),(.045,451),(.11,453.6),(.3,452.4),(.5,451.6),(.72,452.6),(.90,454),(.96,451),(.99,446),(1,439),(1,428),(.985,424)] if lod<1 else [(0,424),(0,444),(.05,451.5),(.3,452.2),(.7,452.6),(.95,452),(1,443),(1,424)] if lod<2 else [(0,424),(.02,453),(.97,453),(1,424)] if lod<3 else [(0,419.),(.02,453),(.97,453),(1,419.)]
 P=np.array([np.column_stack([I+(O-I)*u,np.full(len(I),h)]) for u,h in J])
 with part('seat'):
  R=P[::-1];cut=(0,4,len(P)-5,len(P)-1) if lod<1 else (0,2,5,7) if lod<2 else (0,1,2,3);c=None
  for k,(a_,b_) in enumerate(zip(cut,cut[1:])):
   Q=R[a_:b_+1];c=sheet('o'+'uti'[k],'seat',Q,tol=.01,rows=range(len(Q)),grain='u',least=(2,6),**(dict(flat=Q[...,:2]*A(1,1)) if k==1 else dict(even=True)))[1]
  c=np.array(c);u=np.array([P[0][c],P[-1][c]]);sheet('under','seat',u,tol=.01,rows=(0,1),grain='u',dens=.45,least=(2,6),flat=u[...,:2]*A(-1,1))
  for j,s in((0,1),(len(I)-1,-1)):q=P[:,j];v=np.stack([np.hypot(*(q[:,:2]-q[0,:2]).T),q[:,2]],1);q,v=(q[::-1],v[::-1]) if s>0 else (q,v);poly('end'+str(int(s>0)),'seat',q,v*A(s,1)*A(1,1))
 for i,s in enumerate((-1,1)):
  with part(f'hinge{i}',3,share='hinge'):slab('h','seat',[(0,419),(0,452),(1.8,456.6),(6,458.4)] if lod<1 else [(0,419),(0,454),(4,458.4)] if lod<2 else [(0,419),(0,458)],36,50,10,s*78,216,(3,2,1,0)[lod],low=False)
  for j,(x,y,g) in enumerate(((178,-322,56),(243,-110,86))):
   with part(f'bumper{i}{j}',1,share='bumper'):
    t=radians(g if s>0 else 180-g);q=ring(40,17,6,(3,1,0,0)[lod]);q=q@np.array([[cos(t),sin(t)],[-sin(t),cos(t)]]);sheet('b','rubber',np.array([up(q+A(s*x,y),419.3),up(q+A(s*x,y),425)]),tol=.01,rows=(0,1),even=True)
def small():
 for i,s in enumerate((-1,1)):
  x=float(np.interp(118,body(6)[NB[lod]//2:,1],body(6)[NB[lod]//2:,0]))+6;f=Fr((s*x,118,1.5),(1,0,0),(0,1,0))
  if i:
   with part('cap',2):lathe('c','seat',[(20,0),(19.6,10),(17.6,18),(12.6,24.6),(6,27.6),(0,28.4)] if lod<1 else [(20,0),(18.6,14),(11,25.6),(0,28.4)] if lod<2 else [(20,0),(0,27)],f,n=(20,32,40,64)[lod],shut=True)
  else: # this cap is gone
   with part('washer',2):lathe('w','rust',[(17,0),(16.6,16.4),(0,17)] if lod<2 else [(17,0),(0,17)],f,n=(18,28,32,64)[lod],shut=True)
   with part('nut',1):lathe('n','rust',[(9,16),(9,21),(6.6,26.4),(4,28),(4,37),(0,38)] if lod<1 else [(9,16),(7,25),(0,37)],f,n=(14,16,24,40)[lod])
 g=Fr((-196,433,165),(1,0,0),(0,0,1))
 with part('flange',2):lathe('f','chrome',[(29,0),(28,4),(20,8),(11,10),(10.4,34)] if lod<1 else [(29,0),(20,8),(10.4,10),(10.4,34),(0,34)] if lod<2 else [(29,0),(10,10),(0,34)],g,n=(22,32,40,64)[lod],shut=True)
 with part('valve',3):lathe('v','chrome',[(9,-15),(12.6,-13),(12.6,13),(9,16),(8,26),(0,26)] if lod<1 else [(12,-15),(12,14),(0,26)] if lod<3 else [(12,-15),(12,22),(0,22)],Fr((-196,392,165),(1,0,0),(0,1,0)),n=(18,24,32,32)[lod],shut=True)
 with part('knob',2):turn('k','chrome',[(0,-4),(6,-4),(6,8),(17,10),(19,14),(17,19),(0,20)] if lod<1 else [(0,-4),(7,-4),(19,12),(0,20)],Fr((-196,382,165),(1,0,0),(0,0,1)),n=(18,24,32,64)[lod],tol=.001,shape=lambda t,r:.82+.18*np.cos(2*t))
 with part('hose',3):
  t=np.linspace(0,1,(13,8,7,5)[lod]);p=np.stack([-196+26*np.sin(pi*2*t)*(1-.35*t)-14*t,392-44*t,188+272*t],1);along('h','hose',ring(12,12,6,(2,2,1,1)[lod]) if lod<2 else ring(11,11,0),[tuple(q) for q in p],(1,0,0),tol=.01,least=(2,5),caps=False)
 with part('hosenut',2):lathe('n','seat',[(16,0),(17,2),(17,17),(12,19),(5,19)] if lod<1 else [(16,0),(17,17),(5,19)],Fr((-210,348,452),(1,0,0),(0,1,0)),n=(18,24,32,64)[lod],shut=True)
def model():bowl();tank();lever();seat();small()
