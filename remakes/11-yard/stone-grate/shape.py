"""Broken storm drain mouth below the tower: a tall oval ring of 22 dressed stones, 3.65 x 4.78 m, with an iron liner and a grid of 78 mm bars, 8 upright and 7 across, torn open on the right. Millimetres.
Built in the ring's own flat view (x right, y into the wall, z up) and turned 12.4 degrees into its place. All corners, breaks and bent ends are the old model's. New: a real joint between the stones, uneven faces, round bars, upright bars behind the level ones instead of through them."""
PIECE=1700
R=Fr((0,0,0),(.21498,-.97662,0),(.97662,.21498,0))
OUTER=np.array([(-28,-213,0),(631,-160,105),(1185,-113,426),(1595,-78,915),(1814,-60,1516),(1814,-60,2097),(1814,-60,2678),(1814,-60,3258),(1595,-78,3859),(1182,-113,4349),(631,-160,4669),(-30,-214,4775),(-630,-177,4668),(-1184,-137,4349),(-1596,-107,3859),(-1815,-91,3258),(-1815,-91,2678),(-1815,-91,2097),(-1815,-91,1516),(-1596,-107,915),(-1184,-137,426),(-629,-177,106)],float)
INN=np.array([(-27,-217,571),(441,-176,645),(820,-144,864),(1102,-120,1202),(1253,-107,1616),(1253,-107,2130),(1253,-107,2644),(1253,-107,3159),(1102,-120,3573),(820,-144,3911),(441,-176,4130),(-24,-217,4204),(-435,-189,4131),(-818,-161,3910),(-1102,-140,3572),(-1253,-129,3159),(-1253,-129,2644),(-1253,-129,2130),(-1253,-129,1616),(-1102,-140,1202),(-818,-161,864),(-435,-189,644)],float)
def tangents(K):
 "Straight sides, and between them one even bend over the top and one round the bottom."
 m=np.zeros((22,3));m[4:8,2]=590;m[15:19,2]=-590
 for a,b in((7,15),(18,26)):
  Q=K[np.arange(a,b+1)%22];n=len(Q)-2;B=3*(Q[2:]-Q[:-2]);B[0]-=m[a%22];B[-1]-=m[b%22];m[np.arange(a+1,b)%22]=np.linalg.solve(np.eye(n)*4+np.eye(n,k=1)+np.eye(n,k=-1),B)
 return m
def curve(K,u):
 u=np.asarray(u,float);i=np.floor(u).astype(int);t=(u-i)[...,None];m=tangents(K);a,b=K[i%22],K[(i+1)%22];p,q=m[i%22].copy(),m[(i+1)%22].copy();w=np.isin(i%22,(4,5,6,15,16,17));p[w]=q[w]=(b-a)[w]
 return (2*t**3-3*t**2+1)*a+(t**3-2*t**2+t)*p+(3*t**2-2*t**3)*b+(t**3-t**2)*q
# broken ends, from the inner to the outer edge: (share of the way, x, z)
CUT={('e',8):[(0,820,3911),(.2,905,4000),(.38,1010,4010),(.52,1046,4120),(.64,1150,4092),(.78,1176,4226),(.9,1290,4190),(1,1362,4136)],('s',9):[(0,820,3911),(.2,880,4030),(.34,884,4134),(.5,985,4176),(.62,975,4286),(.75,1062,4322),(.87,1010,4448),(1,890,4540)],
 ('e',15):[(0,-1256,2650),(.14,-1322,2652),(.27,-1408,2656),(.42,-1490,2684),(.56,-1585,2664),(.7,-1688,2676),(.84,-1748,2716),(1,-1815,2770)]}
SPAN={8:((8.,9.),(8.,8.56)),9:((9.,10.),(9.53,10.)),15:((15.,15.985),(15.,15.84))} # how far each edge of a broken stone runs
GRID={4:(.1,.22,.34,.46,.58,.7,.82,.92),5:(.1,.22,.34,.46,.58,.7,.82,.92),8:(.2,.38,.52,.64,.78,.9),9:(.2,.34,.5,.62,.75,.87),15:(.05,.14,.27,.42,.56,.7,.84),16:(.05,.12,.2),17:(.05,.12,.2)}
SPALL=(((1240,1927),(1407,1906),(1496,1838),(1654,1800),(1735,1850),(1700,1960),(1745,2060),(1650,2154),(1588,2277),(1605,2341),(1548,2447),(1406,2462),(1300,2557),(1240,2640)),((-1240,2356),(-1318,2169),(-1351,2124),(-1304,2056),(-1277,1990),(-1240,1951)),((-1240,2901),(-1300,2889),(-1306,2832),(-1330,2771),(-1371,2733),(-1405,2690),(-1420,2640),(-1240,2640)))
def spall(x,z):
 "How deep the face has broken away."
 o=np.zeros(np.shape(x))
 for k,q in enumerate(SPALL):
  q=np.array(q,float);b=np.roll(q,-1,0);c=np.zeros(np.shape(x),bool);d=np.full(np.shape(x),9e9)
  for a,e in zip(q,b):
   v=e-a;t=np.clip(((x-a[0])*v[0]+(z-a[1])*v[1])/(v@v),0,1);d=np.minimum(d,np.hypot(x-a[0]-t*v[0],z-a[1]-t*v[1]));w=(a[1]>z)!=(e[1]>z);c^=w&(x<a[0]+v[0]*(z-a[1])/(v[1] if v[1] else 1e-9))
  s=np.clip(d/38,0,1)*c;o=np.maximum(o,s*(34+44*np.exp(-np.abs(np.abs(x)-1250)/70)) if k<1 else s*30)
 return o
def rough(g,n):
 "Unevenness of a face in mm; the narrow strips at the joints go along with the face beside them."
 q=g.normal(0,1.7,n);q[0]=q[1];q[-1]=q[-2];return q
def stone(i):
 g=np.random.default_rng(900+i);bs,be=('s',i) in CUT,('e',i) in CUT;(i0,i1),(o0,o1)=SPAN.get(i,((i,i+1),(i,i+1)));bent=i not in(4,5,6,15,16,17);n=8 if bent else 9 if i in(4,5) else 6 if i in GRID else 1
 L=np.linalg.norm(OUTER[(i+1)%22]-OUTER[i]);b=7./L;t=np.concatenate([[0,b],np.linspace(0,1,n+1)[1:-1],[1-b,1]]);W_=560.;s=np.array([0,*GRID.get(i,()),1]);T,S_=t[:,None],s[None,:,None]
 I,O=curve(INN,i0+(i1-i0)*t),curve(OUTER,o0+(o1-o0)*t);E=[]
 for k,a in((('s',i),0),(('e',i),-1)):
  E.append(np.stack([np.interp(s,*np.array(CUT[k]).T[[0,1]]),I[a,1]+(O[a,1]-I[a,1])*s,np.interp(s,*np.array(CUT[k]).T[[0,2]])],1) if k in CUT else I[a]+(O[a]-I[a])*s[:,None])
 T=T[...,None];P=(1-S_)*I[:,None]+S_*O[:,None]+(1-T)*(E[0]-I[0]-(O[0]-I[0])*s[:,None])[None]+T*(E[1]-I[-1]-(O[-1]-I[-1])*s[:,None])[None]
 back=P.copy();back[...,1]+=153
 nz=g.normal(0,2.2,back.shape);nz[1]=nz[0];nz[-2]=nz[-1];back+=nz # the back is only roughly hewn
 P[...,1]+=spall(P[...,0],P[...,2])+rough(g,P.shape[:2])+g.normal(0,2.5) # dressed by hand: never quite flat, never quite flush
 for f,a in((bs,0),(be,-1)):
  if not f:P[a,:,1]+=17
 for q in(P,back):
  if i==15:q[...,1]+=-52+101*s;q[...,0]-=34-14*s # this one has slipped forward
  if i==9:q[...,1]+=-37*(1-t)[:,None]
 F_=np.concatenate([back[:,:1],P,back[:,-1:]],1);m=len(s);N_=len(t);G_=range(1,m-1);wild=bs or be
 ch=unit((O[-1]-O[0])[[0,2]]);rot=lambda q:np.stack([q[...,0]*ch[0]+q[...,2]*ch[1],-q[...,0]*ch[1]+q[...,2]*ch[0]],-1);X_=rot(F_);h=X_[:,-2]-X_[:,1];h=np.repeat(h.mean(0)[None],N_,0) if wild else h;h/=np.linalg.norm(h,axis=1)[:,None];X_[:,0]=X_[:,1]-h*np.abs(F_[:,0,1]-F_[:,1,1])[:,None];X_[:,-1]=X_[:,-2]+h*np.abs(F_[:,-1,1]-F_[:,-2,1])[:,None]
 for f,a,q in((bs,0,-10),(be,-1,10)):
  if not f:X_[a,1:-1,0]+=q
 # texture of a broken stone laid out flat, walls folded down
 row=[range(N_),[0,1,*(range(3,N_-2,2 if bent else 3) if N_>5 else ()),N_-2,N_-1],[0,N_//2,N_-1] if bent or i in GRID else [0,N_-1],[0,N_-1]][lod]
 grid=[list(G_),list(G_)[::2],(list(G_)[::2] if i in(8,9) else list(G_)[len(G_)//2:][:1]) if wild else [],[]][lod];col=[0,1,*[v+1 for v in grid],m,m+1]
 with part(f'stone{i:02d}'):
  sheet('f','stone',R(P[...,0],P[...,1],P[...,2]),flat=X_[:,1:-1],rows=row,cols=[0,*grid,m-1])
  for q,c in(('i',(0,1)),('o',(m,m+1))): # inner and outer wall, each laid out by its own length and depth
   Q=F_[:,c];l=np.r_[0,np.linalg.norm(np.diff(F_[:,0 if q=='i' else m+1][:,[0,2]],axis=0),axis=1).cumsum()];sheet(q,'stone',R(Q[...,0],Q[...,1],Q[...,2]),flat=np.stack([Q[...,1]*(-1 if q=='i' else 1),np.repeat(l[:,None],2,1)],-1),rows=row,cols=[0,1])
  kb=[0,*(grid if wild else []),m-1];sheet('b','back',R(back[...,0],back[...,1],back[...,2]),flat=rot(back),dens=.45,rows=row,cols=kb)
  for f,a,q in((bs,0,'s'),(be,N_-1,'e')):
   if f or wild:k=[0,*grid,m-1];Q=np.stack([P[a],back[a]]);sheet(q,'core' if f else 'back',R(Q[...,0],Q[...,1],Q[...,2]),even=True,rows=[0,1],cols=k)
   else:
    j=[*col];U=np.concatenate([[0],s,[1]])[j]*W_;V_=F_[a,j,1];poly(q,'back',R(F_[a,j,0],F_[a,j,1],F_[a,j,2]),np.stack([U,V_],1),dens=.45)
def liner():
 "Flat iron ring the bars are set in; its right side is torn out over 900 mm."
 u=np.concatenate([[6.0,6.02],np.arange(6.125,26.2,.125)]);P=curve(INN,u);P=P[np.array([True]+[bool(np.linalg.norm(a-b)>1) for a,b in zip(P[1:],P)])];n=len(P);sec=np.array([(0,-9),(153,-9),(153,138),(0,138),(0,-9)],float)
 def torn(i,q):
  q=np.array(q);k=min(i,n-1-i)
  return (q-A(76,64))*(.93,.97)[k]+A(76,64)+(A(2,-2) if k<1 else 0) if k<2 and lod<2 else q
 with part('liner'):along('l','iron',sec[::1],R(P[:,0],P[:,1]+118,P[:,2]),R.y,scale=torn,tol=(1.,1.,1.,2.)[lod],least=(2,len(sec)))
def bar(name,P,torn=False,seed=0):
 "Round bar 78 mm thick, a little bowed and eaten by rust."
 g=np.random.default_rng(seed);P=np.array(P,float);n=len(P);f=1-np.abs(g.normal(0,.02,n)) if torn else np.full(n,1-abs(g.normal(0,.025)));sec=circle(39.,n=((26 if torn else 20),10,6,4)[lod])
 if torn:f[:]=1;f[-3:]=(.97,.84,.55)
 with part(name):along('b','bar',sec,R(P[:,0],P[:,1],P[:,2]),R.y if abs(P[1,1]-P[0,1])<abs(P[1]-P[0]).max()*.5 else R.x,scale=lambda i,q:np.array(q)*f[i],caps=True,tol=.24 if lod<1 else .8,least=(2,len(sec)))
def bend(K,n=9):
 "Smooth line through a few places."
 K=np.array(K,float);d=np.diff(K,axis=0);m=np.vstack([d[:1],(d[1:]*np.linalg.norm(d[:-1],axis=1)[:,None]+d[:-1]*np.linalg.norm(d[1:],axis=1)[:,None])/(np.linalg.norm(d[1:],axis=1)+np.linalg.norm(d[:-1],axis=1))[:,None],d[-1:]]);o=[]
 for i in range(len(d)):
  l=np.linalg.norm(d[i])
  for t in np.arange(n)/n:p=m[i]/max(np.linalg.norm(m[i]),1e-9)*l;q=m[i+1]/max(np.linalg.norm(m[i+1]),1e-9)*l;o.append((2*t**3-3*t**2+1)*K[i]+(t**3-2*t**2+t)*p+(3*t**2-2*t**3)*K[i+1]+(t**3-t**2)*q)
 P=np.array(o+[K[-1]]);l=np.r_[0,np.linalg.norm(np.diff(P,axis=0),axis=1).cumsum()];q=np.linspace(0,l[-1],int(l[-1]/6)+1);P=np.stack([np.interp(q,l,P[:,k]) for k in range(3)],1);w=np.exp(-(np.arange(-12,13)*6/34.)**2);w/=w.sum() # iron bends in an even sweep, not in a kink
 E_=np.vstack([P[0]-(P[1]-P[0])*np.arange(12,0,-1)[:,None],P,P[-1]+(P[-1]-P[-2])*np.arange(1,13)[:,None]]);return np.stack([np.convolve(E_[:,k],w,'valid') for k in range(3)],1)[::2]
def grid():
 y=lambda x:57+.0095*x
 for k,(x,a,b) in enumerate(((-1026,1245,3515),(-728,881,3969),(-460,729,4050),(-161,670,4126),(137,670,4126),(436,762,4026),(751,955,3865))):bar(f'up{k}',[(x,y(x)+14,a),(x,y(x)+14,b)],seed=k)
 for k,(z,a,b) in enumerate(((1275,-1349,1259),(1686,-1223,1155),(2446,-1349,1259),(2856,-1223,1155),(3204,-1261,1167),(3593,-1349,1259))):bar(f'level{k}',[(a,y(a)-22,z),(b,y(b)-22,z)],seed=20+k)
 bar('low',np.vstack([[(1049,81,1339)],bend([(1049,81,1790),(1046,40,1905),(1020,-65,1962),(1001,-153,1980),(981,-241,1970)])]),True,40)
 bar('high',np.vstack([[(1049,81,3515)],bend([(1049,81,2560),(1047,68,2380),(1003,-6,2292),(940,-76,2251)])]),True,41)
 bar('across',np.vstack([[(-1260,24,2057)],bend([(700,42,2057),(850,36,2057),(944,-12,2055),(1035,-65,2027),(1114,-169,1996)])]),True,42)
def model():
 for i in range(22):stone(i)
 liner();grid()
