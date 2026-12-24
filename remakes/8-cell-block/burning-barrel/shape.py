"""Trash fire on the cell block floor: torn grey plastic bag spread like a skirt, ash and embers in its burnt opening, four charred boards and a thick post, a burnt pizza box, a rolled newspaper and two crushed cans. Millimetres, front toward -y. Heights are those of the old model: its floor lies at z 312, below it only the end of the post."""
PIECE=1200;ZF=312.
LV=(0,1,2,2) # the farthest level keeps the outline of the one before it, only the coals and cans go
def noise(seed,n):
 "Smooth random curve on 0..1."
 g=np.random.default_rng(seed);a=g.normal(0,.45,5);q=g.uniform(0,2*pi,5);return lambda s:np.clip(sum(x*np.sin((i+1)*2.6*np.asarray(s)+o) for i,(x,o) in enumerate(zip(a,q))),-1,1)
def around(seed,k):
 "Smooth random curve round a circle."
 g=np.random.default_rng(seed);a=g.normal(0,1,k)/np.arange(2,k+2)**.55;p=g.uniform(0,2*pi,k);return lambda t:sum(x*np.sin((i+2)*t+q) for i,(x,q) in enumerate(zip(a,p)))
RX=np.radians([-150.,-109,-71,-33,4,39,73,107,141,176]);RR=np.array([471.,459,459,471,490,509,519,519,509,490])
def rim(t):t=(np.asarray(t)-RX[0])%(2*pi)+RX[0];return np.interp(t,np.r_[RX,RX[0]+2*pi],np.r_[RR,RR[0]])
HOLE=(-12.,40.);wobr=around(3,7);wobh=around(8,8);wobz=around(11,5)
def fold(t,r):
 "Height of the loose folds: sharp crests that run outward and die toward the middle."
 a=t*13+1.4*np.sin(2*t+.6)+.9*np.sin(3*t)+.25*np.sin(r*5);b=t*29+2*np.sin(3*t+1);return 31*(1-np.abs(np.sin(a/2))**.7*1.5)*np.clip(r*1.25-.25,0,1)+9*np.sin(b)*np.clip(r-.35,0,1)
def relax(P,Q,n=8):
 "Lay the bag flat: let every edge pull its two ends toward the length it has on the model."
 Q=Q.copy();m=P.shape[1]-1;B=np.arange(m)
 for _ in range(n):
  D_=np.zeros((len(P),m,2));N_=np.zeros((len(P),m,1))
  for i,j in((0,1),(1,0),(1,1),(1,-1)):
   a=np.arange(len(P)-i);b=(B+j)%m;L_=np.linalg.norm(P[a+i][:,b]-P[a][:,B],axis=2);d=Q[a+i][:,b]-Q[a][:,B];l=np.linalg.norm(d,axis=2);w=1/np.maximum(L_,4.);q=(.5*(l-L_)/np.maximum(l,1e-6)*w)[...,None]*d
   D_[a]+=q;N_[a]+=w[...,None];np.add.at(D_,(a[:,None]+i,b[None]),-q);np.add.at(N_,(a[:,None]+i,b[None]),w[...,None])
  Q[:,:m]+=D_/N_*1.2;Q[:,m]=Q[:,0]
 return Q
def bag():
 n=(66,54,33,22)[lod];t=np.linspace(0,2*pi,n+1);ro=rim(t)*(1+.035*wobr(t));h0=205+16*wobh(t);c,s=np.cos(t),np.sin(t)
 K=[(1.02,0,1),(1.,9,1),(.95,42,1),(.87,108,1),(.77,172,1),(.65,228,1),(.52,268,1),(0,296,0),(-.05,300,0),(-.085,292,0),(-.08,262,0)] if LV[lod]<1 else [(1.01,0,1),(.94,50,1),(.80,156,1),(.62,238,1),(0,296,0),(-.08,248,0)] if lod<3 else [(1.01,0,1),(.80,156,1),(.62,238,1),(0,296,0),(-.08,248,0)] # coarser rings must keep the humps, or the boards under them come out
 rows=[]
 for k,z,o in K:
  if o:r=k*ro;x,y=r*c,r*s+32;f=fold(t,np.full_like(t,k)) if LV[lod]<3 else 0;q=np.clip(z/60,0,1);zz=ZF+z*(1+.10*wobz(t))+f*q;r2=1+.0011*f*(1-.4*q);x,y=x*r2,(y-32)*r2+32
  else:r=h0*(1+k);x,y=HOLE[0]+r*c,HOLE[1]+r*s;zz=ZF+z*(1+.05*wobz(t))+(5*np.sin(9*t)+4*np.sin(17*t+1) if LV[lod]<2 else 0)
  rows.append(np.stack([x,y,zz],1))
 P=np.array(rows);P[:,-1]=P[:,0]
 d_=np.linalg.norm(np.diff(P,axis=0),axis=2);d_=.15*d_.mean(1)[:,None]+.85*d_;j_=[i for i,q in enumerate(K) if q[2]<1][0];Z_=np.vstack([np.zeros(d_.shape[1]),d_.cumsum(0)]);Z_=np.maximum(205+Z_[j_]-Z_,40)
 with part('bag',orient=False):sheet('b','bag',P,tol=.01,rows=range(len(P)),grain='u',flat=relax(P,np.stack([Z_*np.cos(t),Z_*np.sin(t)],-1)));q=P[0][:-1];poly('u','bag',q,q[:,:2]*A(-1,1),dens=.45)
def ash():
 n=(30,16,9,7)[(0,1,1,2)[lod]];t=np.linspace(0,2*pi,n+1);g=around(21,6);R=[(1.,250),(.8,272),(.55,290),(.3,300),(.1,296)] if (0,1,1,2)[lod]<1 else [(1.,250),(.6,290),(.15,300)] if (0,1,1,2)[lod]<2 else [(1.,255),(.2,296)];h0=(205+16*wobh(t))*1.0
 P=np.array([np.stack([HOLE[0]+h0*k*np.cos(t),HOLE[1]+h0*k*np.sin(t),0*t+ZF+z+(9*g(t*1+k*9)*k if (0,1,1,2)[lod]<2 else 0)],1) for k,z in R]);P[:,-1]=P[:,0];F_=np.array([np.stack([h0*k*np.cos(t),h0*k*np.sin(t)],1) for k,_ in R])
 with part('ash',face=(0,0,1)):sheet('a','ash',P,tol=.01,rows=range(len(P)),flat=F_,dens=1.2);poly('m','ash',P[-1][:-1],F_[-1][:-1],dens=1.2)
 G=np.random.default_rng(14)
 for i in range(16):
  a,r,b=G.uniform(0,2*pi),G.uniform(20,148),G.uniform(0,pi);u,v,w=G.uniform(16,34),G.uniform(12,22),G.uniform(10,18);z=ZF+300-46*(r/205)**2+3
  with part(f'lump{i}',1,share='lump'):
   d=np.array([(-1,-1),(1,-.8),(.9,1),(-.8,.9)],float)+G.uniform(-.2,.2,(4,2));q=np.vstack([d,d[:1]]);C1,S1=cos(b),sin(b);f=lambda q,k,h:np.column_stack([HOLE[0]+r*cos(a)+(q[:,0]*u*C1-q[:,1]*v*S1)*k,HOLE[1]+r*sin(a)+(q[:,0]*u*S1+q[:,1]*v*C1)*k,np.full(len(q),z+h*w)+q[:,0]*3]);sheet('s','char',np.array([f(q,1.,-.8),f(q,*((.9,.75) if LV[lod]<1 else (.75,.9)))]),tol=.01,rows=range(2),grain='u',even=True);LV[lod]<1 and sheet('b','char',np.array([f(q,.9,.75),f(q,.6,1.)]),tol=.01,rows=range(2),flat=np.array([q*A(u,v)*.95,q*A(u,v)*.6]));poly('t','char',f(d,.6 if LV[lod]<1 else .75,1. if LV[lod]<1 else .9),d*A(u,v)*.6)
def lumber(name,o,ax,w,t,seed,burn,low=0.):
 "Sawn piece from corner o along ax, w wide and t thick, edges eaten by fire. burn: how strongly at start, middle and end."
 o,ax,w,t=[np.array(q,float) for q in(o,ax,w,t)];L=np.linalg.norm(ax);W_,T_=np.linalg.norm(w),np.linalg.norm(t);n=(13,6,3,2)[LV[lod]];S=np.linspace(low,1,n);S=S if LV[lod]>1 else np.unique(np.r_[S,low+(1-low)*.018,1-(1-low)*.018]);S=S if LV[lod]<2 else np.linspace(low,1,5 if lod<3 else 3)
 E_=[noise(seed*50+k,14) for k in range(8)];bn=lambda s:np.interp(s,[0,.5,1],burn);rows=[]
 for s in S:
  b=bn(s);tip=min(s-low,1-s)*L;c=[3+b*(6+3*E_[k](s))+(3*b if tip<4 else 0) for k in range(4)];m=[b*(4.5+4.5*E_[4+k](s))+(3*b if tip<4 else 0) for k in range(4)];x0,x1,y0,y1=m[0],W_-m[1],m[2],T_-m[3];c=[min(q,(y1-y0)*.42) for q in c]
  na=(4,1)[min(LV[lod],1)];q=[(X_+e*np.cos(v),Y_+e*np.sin(v)) for e,X_,Y_,a0 in((c[0],x0+c[0],y0+c[0],pi),(c[1],x1-c[1],y0+c[1],1.5*pi),(c[2],x1-c[2],y1-c[2],0),(c[3],x0+c[3],y1-c[3],.5*pi)) for v in a0+np.linspace(0,pi/2,na+1)[:None if LV[lod]<2 else 1]] if LV[lod]<2 else [(x0,y0),(x1,y0),(x1,y1),(x0,y1)];rows.append([o+ax*s+w*(a/W_)+t*(b_/T_) for a,b_ in q]+[o+ax*s+w*(q[0][0]/W_)+t*(q[0][1]/T_)])
 P=np.array(rows)
 with part(name):
  sheet('s','wood',P,tol=.01,rows=range(len(P)),even=True)
  for i,k in((0,'a'),(-1,'b')):q=np.array([((p-o)@w/W_,(p-o)@t/T_) for p in P[i][:-1]]);poly('e'+k,'end',P[i][:-1],q,dens=1.2)
def boards():
 lumber('post',(-37,-205,24),(62,-222,1090),(146,4,-8),(1,-78,-16),1,(1.,.9,.35),low=.245)
 lumber('wide',(-392,-230,642),(755,0,-224),(0,104,0),(16,0,54),2,(.5,1.,.8))
 lumber('longa',(-261,-253,663),(181,719,49),(56,-12,-40),(27,-10,41),3,(.9,1.,.4))
 lumber('longb',(35,469,689),(323,-628,-230),(58,36,-16),(18,-8,47),4,(.35,.8,1.))
 lumber('lean',(4,165,490),(309,-538,334),(80,47,2),(13,-20,-44),5,(1.,.9,.8))
def paper():
 A0,B0=A(-96,-8,722),A(362,206,458);ax=unit(B0-A0);x=unit(np.cross((0,0,1),ax));y=np.cross(ax,x);L=np.linalg.norm(B0-A0);n=(32,12,6,5)[LV[lod]];t=np.linspace(0,2*pi,n+1);g=around(31,4)
 S=[(0,1.),(.03,1.02),(.2,.98),(.42,.88),(.6,.93),(.8,.96),(.93,.86),(1.,.7)] if LV[lod]<1 else [(0,1.02),(.42,.88),(.85,.94),(1.,.72)] if LV[lod]<2 else [(0,1.),(1.,.8)]
 P=np.array([[A0+ax*(s*L+(8*g(a)*(s>.99) if LV[lod]<2 else 0))+x*cos(a)*49*k*(1+.022*g(a+s))+y*sin(a)*41*k*(1+.022*g(a+2*s+1)) for a in t] for s,k in S]);P[:,-1]=P[:,0]
 with part('paper'):
  sheet('r','paper',P,tol=.01,rows=range(len(P)),even=True)
  for i,k in((0,'a'),(-1,'b')):poly('e'+k,'roll',P[i][:-1],np.stack([49*np.cos(t[:-1]),41*np.sin(t[:-1])],1),dens=1.6)
def box():
 o=A(-469,-19,640);e1,e2,nn=unit((349,455,0)),unit((421,-323,-220)),unit((19,-15,59));g=noise(41,18)
 def loop(k,m):
  "Lid or tray outline: a square of 574 with one burnt corner eaten away in bays."
  u=np.linspace(0,1,(11,6,4,2)[LV[lod]]);a=np.stack([574-250*(1-u)**1.3+22*np.sin(u*17+k)*(LV[lod]<2),574-300*u**1.2+18*np.sin(u*13+1+k)*(LV[lod]<2)],1);a=np.clip(a,40,574-m);q=np.vstack([[(m,m),(574-m,m)],a[::-1],[(m,574-m)]]);q[:,1]=np.clip(q[:,1],m,574-m);return np.vstack([q,q[:1]])
 f=Fr(o,e1,e2);s=np.sign(f.z@nn);f=f if s>0 else Fr(o+e1*574,-e1,e2)
 with part('tray'):plate('t','board',loop(0.,0),44,f,.8)
 tilt=radians(4.2);e3=unit(e1*cos(tilt)+f.z*sin(tilt)) if s>0 else unit(-e1*cos(tilt)+f.z*sin(tilt));l=Fr(f.o+f.z*47 if hasattr(f,'o') else f(0,0,47),e3,f.y)
 with part('lid'):plate('l','lid',loop(.9,-3),4.,l,.6)
def cans():
 for i,(p,d,k) in enumerate((((-175,-318,458),(.86,-.45,.05),.74),((366,226,488),(-.5,.86,.1),.8))):
  z=unit(d);x=unit(np.cross((0,0,1),z));y=np.cross(z,x);R=[(24,-52),(28.6,-50.4),(31.6,-46.5),(33,-40),(31.4,-12),(33,14),(33,40),(31.6,46),(28.6,50),(25,52),(23.6,49),(0,48)] if LV[lod]<1 else [(25,-51),(33,-38),(30,0),(33,36),(24,51),(0,48)] if LV[lod]<2 else [(28,-50),(32,40),(0,50)]
  with part(f'can{i}',3,share='can'):n=(28,20,24,40)[LV[lod]];R=[(0,-48)]+R;turn('c','can',R,Fr(A(*p),x,y),n=n,tol=.001,shape=lambda t,r:np.sqrt(np.cos(t)**2+(k*np.sin(t))**2)*(1+.03*np.sin(5*t+i)))
def model():bag();ash();boards();paper();box();cans()
