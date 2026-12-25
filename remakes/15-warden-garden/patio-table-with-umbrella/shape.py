"""Round tile table on a cast foot with a vented market umbrella in its middle. Millimetres, floor at 0. Two game models in one, placed as they stand in the warden's garden.
From the old models: every outer size, eight cloth panels with drawn-in edges, tile grid of 165, eight sided foot, runner, hub and collar places. New: separate vent cap, sagging cloth with two sides, bent ribs, struts with clips, rim, spider under the board, stepped foot."""
PIECE=1500
WAY=[330,430,520,588,650,720,800,890,990,1100,1210,1310,1371] # rows of the cloth, way out from the middle
KEEP=(list(range(13)),[0,2,4,6,8,10,12],[0,4,8,12],[0,4,12]) # the ones each level keeps; the ribs bend at the same places
def spline(P,x):
 "Soft curve z(x) through P."
 P=np.array(P,float);X,Z=P.T;m_=len(X);h=np.diff(X);M=np.eye(m_);R=np.zeros(m_)
 for i in range(1,m_-1):M[i,i-1:i+2]=h[i-1],2*(h[i-1]+h[i]),h[i];R[i]=6*((Z[i+1]-Z[i])/h[i]-(Z[i]-Z[i-1])/h[i-1])
 m=np.linalg.solve(M,R);x=np.asarray(x,float);i=np.clip(np.searchsorted(X,x)-1,0,m_-2);a=(X[i+1]-x)/h[i];b=1-a;return a*Z[i]+b*Z[i+1]+((a**3-a)*m[i]+(b**3-b)*m[i+1])*h[i]**2/6
RIB=[(40,2480),(330,2452),(588,2393),(800,2296),(1100,2134),(1371,1980)] # top of the cloth over a rib
def rev(name,kind,prof,n=64,cols=None,tol=1.,rows=None,**k):
 t=np.linspace(0,2*pi,n+1);return sheet(name,kind,np.array([(np.r_[r*np.cos(t[:-1]),r],np.r_[r*np.sin(t[:-1]),0],np.full(n+1,z)) for r,z in prof]).transpose(0,2,1),grain='u',tol=tol,cols=cols,rows=rows,even=True,**k)
def disc(name,kind,r,z,cols,n=64,**k):q=circle(r,n=n)[cols][:-1];poly(name,kind,np.c_[q,np.full(len(q),z)],q,**k)
def cloth(i,r,z,sag,pull,lift,c):
 "One panel between two ribs: rows along the rib, columns across."
 r=np.asarray(r,float)[:,None];z=np.asarray(z,float)[:,None];s=np.linspace(-1,1,c+1)[None];t=(r-r.min())/np.ptp(r);b=1-s*s;h=pi/8;R=r*cos(h)-pull*t**4*b;y=r*sin(h)*s;a=i*pi/4+h
 return np.stack([R*cos(a)-y*sin(a),R*sin(a)+y*cos(a),np.broadcast_to(z-sag*np.sin(pi*t)*b+lift*t**5*b,y.shape)],-1)
def skin(name,kind,P,rows,cols):
 "Sheet cut into triangles the same way above and below, mirrored about the middle of the panel, so neither side shows through the other."
 b=len(cur['f']);sheet(name,kind,P,rows=rows,cols=cols);new=[]
 for k,(q,t,i) in enumerate(cur['f'][b:]):
  j=k%(len(cols)-1);new+=[([q[c] for c in T],[t[c] for c in T],i) for T in (((0,1,2),(0,2,3)) if j<(len(cols)-1)/2 else ((0,1,3),(1,2,3)))]
 cur['f'][b:]=new
def roof(name,r,z,sag,pull,lift,c,cols,rows,hem):
 "Two sided cloth of eight panels."
 T=[cloth(i,r,z,sag,pull,lift,c) for i in range(8)]
 with part(name):
  for i,P in enumerate(T):
   Q=P-[0,0,3];skin(f'top{i}','canvas',P,rows,cols);skin(f'low{i}','lining',Q,rows,cols)
   n=A(cos(i*pi/4+pi/8),sin(i*pi/4+pi/8),0);e=np.array([P[-1],P[-1]+n*hem-[0,0,1.5],Q[-1]]);e[1,[0,-1]]=(e[0,[0,-1]]+e[2,[0,-1]])/2+(P[-1][[0,-1]]*[1,1,0])/np.linalg.norm(P[-1][0,:2])*hem
   sheet(f'hem{i}','canvas',e,rows=[0,1,2] if lod<1 and name!='cap' else [0,2],cols=cols,grain='u');name!='cap' and sheet(f'in{i}','canvas',np.array([P[0],Q[0]]),rows=[0,1],cols=cols,grain='u')
def bar(w,h,c=2.):
 w,h=w/2,h/2;return np.array([(w-c,-h),(w,-h+c),(w,h-c),(w-c,h),(-w+c,h),(-w,h-c),(-w,-h+c),(-w+c,-h),(w-c,-h)])
def umbrella():
 roof('canopy',WAY,spline(RIB,WAY),32,23,20,6,([0,1,2,3,4,5,6],[0,2,4,6],[0,3,6],[0,3,6])[lod],KEEP[lod],1.2)
 r=[13,130,280,430,530,590,602];roof('cap',r,[2557,2529,2492,2454,2427.6,2411.7,2408.5],11,0,0,6,([0,1,2,3,4,5,6],[0,2,4,6],[0,3,6],[0,6])[lod],(list(range(7)),[0,3,6],[0,6],[0,6])[lod],1.2)
 r=np.array([34,110,200,300,400,480,540,588,640,700,760,820,900,1000,1120,1240,1335.] if lod<1 else [34]+[WAY[k] for k in KEEP[lod][:-1]]+[1335.]);z=spline(RIB,r)-14.5;J=640;zj=float(spline(RIB,J))-14.5
 for i in range(8):
  a=i*pi/4;d,q=A(cos(a),sin(a),0),A(-sin(a),cos(a),0);up=A(0,0,1)
  with part(f'rib{i}',share='rib'):along('r','enamel',bar(13,18,2.),r[:,None]*d+z[:,None]*up,q,tol=(1.3,1.6,1.4,3.)[lod],dens=.8,least=(2,4),caps=lod<3)
  s=A(J-30,0,zj-2040);n=unit(A(-s[2],0,s[0]))
  with part(f'strut{i}',share='strut'):along('s','enamel',bar(10,15),np.array([d*26+up*2040,d*J+up*(zj-4)]),q,dens=.8,least=(2,4),caps=lod<3)
  g=float(np.gradient(spline(RIB,[J-9,J,J+9]),9)[1]);v=unit(d+up*g)
  with part(f'clip{i}',2,share='clip'):along('c','fitting',bar(21,24,1.5),np.array([d*J+up*(zj-6)-v*21,d*J+up*(zj-6)+v*21]),q)
 with part('pole'):turn('p','enamel',[(20.5,804),(20.5,2553)],W,tol=1.)
 with part('ferrule',2):turn('f','fitting',[(20,1476),(23,1477),(23.6,1479),(23.6,1529),(23,1531),(20,1532)],W)
 with part('collar'):turn('c','fitting',[(30,805),(37.5,805.5),(38,807),(38,838),(36.5,842),(32,845.5),(24,850),(20,851)],W,tol=(1.,1.,1.,1.6)[lod])
 with part('runner'):turn('n','fitting',[(20,2002),(31,2003),(33,2005.5),(33,2024),(30,2026.5),(30,2047),(33,2049.5),(33,2061),(31,2063),(20,2064)],W,tol=(1.,1.,1.,1.6)[lod])
 with part('hub'):turn('h','fitting',[(20,2445),(43,2446),(45,2449),(45,2482),(43,2485),(24,2487),(24,2526),(20,2528)],W)
 with part('finial'):turn('k','steel',[(20,2546),(21.5,2548),(22.5,2552),(21.5,2557),(19,2560.5),(12,2562),(11.4,2565),(14,2568.5),(15,2571.5),(13.5,2573.6),(9.5,2575.4),(0,2576.2)],W,start=.07) # turned a little: the fit check counts edges that lie exactly on its grid as two faces
 with part('pin',2):along('p','fitting',circle(3.2,n=8)[::-1],A((-31,0,1993),(36,0,1993)),(0,1,0));
 with part('knob',2):turn('k','fitting',[(0,-1),(7,-1),(8.4,.4),(8.4,5),(7,6.6),(0,7)],Fr((35,0,1993),(0,1,0),(0,0,1)))
def table():
 co=list(range(0,65,(1,2,4,4)[lod]))
 with part('board'):
  co=rev('rim','steel',[(697,806),(697.6,808.6),(699.2,810),(711.4,810),(713.6,809),(714.4,806.6),(714.4,767.4),(713.6,765),(711.4,764),(688,764),(686.6,765),(686,767)],cols=co,rows=(None,[0,2,4,5,6,8,9,11],[0,2,4,7,8,11],[0,4,7,11])[lod],tol=.5)[1]
  disc('tiles','tile',697,806,co);disc('low','cement',686,767,co)
 for i in range(4):
  a=pi/4+i*pi/2;d,q=A(cos(a),sin(a),0),A(-sin(a),cos(a),0)
  with part(f'arm{i}',2,share='arm'):along('a','enamel',bar(42,9),np.array([d*60+A(0,0,764.2),d*330+A(0,0,764.2)]),q)
  screw(f'screw{i}',Fr(d*305+A(0,0,759.7),d,-q),7,3.2,'fitting')
 with part('flange',2):turn('f','enamel',[(29,739),(33,742),(39,751),(99,751),(102,753),(102,768.4),(0,768.5)],W,tol=1.1)
 with part('post'):turn('p','enamel',[(30,152.9),(30,768.2)],W)
def foot():
 n=48;t=np.linspace(0,2*pi,n+1);h=pi/8;o=np.minimum(325*cos(h)/np.cos((t%(2*h))-h),320.5)/325
 pr=[(322,0,0),(325,2.5,0),(325,31.5,0),(323.8,34.2,0),(321,36,0),(290,47,.12),(255,61,.55),(219,76,1),(216.4,78,1),(215,82,1),(213,85.4,1),(209,87.4,1),(172,101,1),(136,114,1),(133.6,116,1),(132.4,120,1),(130.6,123.2,1),(127,125,1),(68,132,1),(61,135,1),(57,143,1),(54,148.6,1),(49,151.6,1),(29.6,153,1)]
 R=np.array([(r*(o*(1-w)+w)) for r,z,w in pr]);P=np.stack([R*np.cos(t),R*np.sin(t),np.repeat(np.array([z for _,z,_ in pr])[:,None],n+1,1)],-1);P[:,-1]=P[:,0];L=np.r_[0,np.hypot(*np.diff(np.array(pr)[:,:2],axis=0).T).cumsum()];L=(L[-1]-L+29.6)[:,None]*R/np.array(pr)[:,:1];co=list(range(0,49,(1,2,3,6)[lod]))
 with part('foot'):
  rw=([0,2,3,4,6,7,9,11,13,15,17,18,20,22,23],[0,2,4,6,8,11,14,17,18,21,23],[0,2,4,7,10,14,17,21,23],[0,2,14,23])[lod];sheet('f','iron',P,grain='u',rows=rw,cols=co,flat=L[...,None]*np.stack([np.cos(t),np.sin(t)],-1));q=P[0][co[:-1]];poly('low','iron',q,q[:,:2]*[-1,1],dens=.35)
 for i in range(4):a=pi/4+i*pi/2;screw(f'bolt{i}',Fr((97*cos(a),97*sin(a),128.4),(cos(a),sin(a),-.118),(-sin(a),cos(a),0)),12,7,'fitting',False)
def model():umbrella();table();foot()
