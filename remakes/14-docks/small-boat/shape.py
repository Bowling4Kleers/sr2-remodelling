"""Ship's propeller lying flat: three twisted blades on a hollow hub with a conical cap. Millimetres, shaft axis upright.
Diameter, blade outline and twist, hub, cap and tilt of the blades are the old model's. New: round edges, blades thick at the root and thin at the rim, fillets into the hub, ring of twelve square headed bolts, bore on the underside."""
PIECE=6000
C0=A(489.8,122.7);HUB=A(493.,97.5)
# edge of one blade, axis at 0: up the leading side, round the tip, back down the trailing side
RIM=A((-297,-415,457),(-1150,-575,640),(-1995,-678,786),(-2336,-636,855),(-2674,-470,873),(-2924,-215,814),(-3063,89,682),(-3067,412,497),(-2928,702,308),(-2675,917,170),(-2342,1041,101),(-1967,1047,108),(-1732,1000,136),(-930,745,258),(-100,460,390))
def spline(x,Y,q):
 "Natural cubic through the stations."
 n=len(x);h=np.diff(x);M=np.eye(n);R=np.zeros_like(Y)
 for i in range(1,n-1):M[i,i-1:i+2]=h[i-1],2*(h[i-1]+h[i]),h[i];R[i]=6*((Y[i+1]-Y[i])/h[i]-(Y[i]-Y[i-1])/h[i-1])
 m=np.linalg.solve(M,R);q=np.asarray(q,float);i=np.clip(np.searchsorted(x,q)-1,0,n-2);a=((x[i+1]-q)/h[i])[...,None];b=1-a;return a*Y[i]+b*Y[i+1]+((a**3-a)*m[i]+(b**3-b)*m[i+1])*(h[i]**2)[...,None]/6
SS=np.concatenate([[0],np.linalg.norm(np.diff(RIM,axis=0),axis=1).cumsum()]);TIP=SS[7]
def rim(t,side):
 "t runs from 0 at the hub to 1 at the tip."
 t=np.asarray(t,float);return spline(SS,RIM,t*TIP if side<1 else SS[-1]-t*(SS[-1]-TIP))
T0=.085;COL=np.array([T0,.13,.165,.20,.24,.30,.40,.50,.59,.67,.74,.795,.84,.878,.910,.937,.959,.977,.990]);FR=A(0,.08,.27,.5,.73,.92,1)
def skins():
 "Top and under side as grids (across, along, 3), and the middle of the edge."
 a,b=rim(COL,0),rim(COL,1);d=b-a;e=1e-3;m=(rim(COL+e,0)+rim(COL+e,1)-rim(COL-e,0)-rim(COL-e,1));n=np.cross(d,m);n/=np.linalg.norm(n,axis=1)[:,None];n*=np.sign(n[:,2:]);w=np.linalg.norm(d,axis=1)
 k=np.clip((COL-T0)/(1-T0),0,1);rt=np.exp(-k/.30);fl=np.clip((.30-COL)/.14,0,1)**2;th=np.clip(w/1100,0,1)**1.6
 P=[];Q=[]
 for f in FR:
  g=4*f*(1-f);c=a+d*f;P.append(c+n*(11+3*rt+g*(-30*th*(1-rt)+42*rt+15*fl))[:,None]);Q.append(c-n*(11+3*rt+g*(66*th*(1-.6*rt)+30*rt+15*fl))[:,None])
 o=unit;E=[];
 for c,s in((a,-1),(b,1)):E.append(c+s*d/w[:,None]*8)
 return np.array(P),np.array(Q),E,w
def blade(i):
 t=np.radians(120*i);f=Fr((*C0,0),(cos(t),sin(t),0),(-sin(t),cos(t),0));P,Q,E,w=skins();n=len(COL);keep=np.arange(n) if lod<1 else np.union1d(thin(np.stack([P[0],P[3],P[-1],Q[3]],1),(0,5,14,30)[lod]),[n-1]).astype(int)
 R=(range(7),(0,2,3,4,6),(0,3,6),(0,3,6))[lod];R=list(R);m=len(keep);pt=lambda G:f(G[...,0],G[...,1],G[...,2])
 fl=np.concatenate([P[...,:2].reshape(-1,2),Q[...,:2].reshape(-1,2)]);lo,hi=fl.min(0)-2,fl.max(0)+2
 with part(f'blade{i}',share='blade'):
  for nm,G in(('top',P),('low',Q)):
   g=G[np.ix_(R,keep)];add(pt(g).reshape(-1,3),[(r*m+j,r*m+j+1,r*m+m+j+1,r*m+m+j) for r in range(len(R)-1) for j in range(m-1)],(g[...,:2].reshape(-1,2)-lo),island(nm,*(hi-lo),'steel','u',1. if nm=='top' else .72,M0))
  for s,(k,e) in enumerate(((0,E[0]),(6,E[1]))):
   L=[P[k],e,Q[k]];rows=(0,1,2) if lod<2 else (0,2);u=np.concatenate([[0],np.linalg.norm(np.diff(e,axis=0),axis=1).cumsum()]);g=np.array([L[r] for r in rows])[:,keep]
   add(pt(g).reshape(-1,3),[(r*m+j,r*m+j+1,r*m+m+j+1,r*m+m+j) for r in range(len(rows)-1) for j in range(m-1)],[(u[j],18.*r) for r in rows for j in keep],island(f'edge{s}',u[-1],36.,'steel','u',1.,M0))
  # blunt ends: at the tip and inside the hub
  for nm,j in(('end',-1),('root',0)):
   mid=[E[0][j]] if lod<2 else [];mi2=[E[1][j]] if lod<2 else [];L=np.array([P[r][j] for r in R]+mi2+[Q[r][j] for r in R[::-1]]+mid);x=unit(P[6][j]-P[0][j]);poly(nm,'steel',pt(L),np.stack([(L-L[0])@x,(L-L[0])@unit(np.cross(x,P[3][-1]-P[3][0]))],-1),dens=.5)
HULL=[(716,0),(898,0),(920,8),(928,28),(932,190),(932,555),(928,716),(920,736),(898,744),(878,744),(860,734),(850,652),(836,640),(690,640)]
DEEP=[(0,470),(205,470),(222,455),(238,258),(252,250),(338,250),(358,308),(690,308),(702,294),(709,12),(716,0)]
CAP=[(690,625),(742,625),(742,664),(738,674),(728,678),(712,682)]+[(825-.701*(z-519)+16*sin(pi*(z-690)/560),z) for z in(700,840,980,1120,1215)]+[(309,1254),(296,1267),(55,1357.5),(0,1360)]
def model():
 h=Fr((*HUB,0),(1,0,0),(0,1,0))
 with part('hub'):turn('h','steel',HULL,h,48,tol=1.7);turn('d','steel',DEEP,h,48,tol=1.32,dens=.5)
 with part('cap'):turn('c','steel',CAP,h,48,tol=1.4)
 for i in range(12):
  t=radians(30*i+8);q=np.linspace(0,2*pi,5);b=Fr(h(797*cos(t),797*sin(t),636.),(cos(t+i),sin(t+i),0),(-sin(t+i),cos(t+i),0))
  stamp_(f'bolt{i}',Fr(b(0,0,0),b.x,b.y),37,'bolt')
  with part(f'bolt{i}',2,share='bolt'):plate('b','bolt',np.stack([42*np.cos(q),42*np.sin(q)],1),34.,b,5.,tol=.3,dens=1.5)
 for i in range(3):blade(i)
