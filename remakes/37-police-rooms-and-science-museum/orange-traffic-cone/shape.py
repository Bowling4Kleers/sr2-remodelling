"""One-piece PVC road cone with two reflective collars. Millimetres, floor at z 0, cone on the z axis, collar overlap at the back.
Outline, foot, cut corners and band heights are measured on the old model; lip, hole, fillet, ribs and collars follow the photos."""
N=48;T=np.linspace(0,2*pi,N+1)+pi/2 # every surface of revolution shares these columns, so all edges meet
R0,Z0,R1,Z1=131.5,32.,22.6,549. # straight wall, foot end and top end
SL=(R0-R1)/(Z1-Z0);BANDS=((352.,403.),(429.,492.))
rad=lambda z:R0-(z-Z0)*SL
cols=lambda:np.arange(0,N+1,(1,2,3,4)[lod])
def lay(name,kind,P,uv,r,c,dens=1.):
 "Grid of points with given flat places; keeps rows r and columns c."
 uv=uv-uv.reshape(-1,2).min(0);w=len(c);key=island(name,*uv.reshape(-1,2).max(0),kind,'u',dens,M0);i=np.ix_(r,c)
 add(P[i].reshape(-1,3),[(a*w+b,a*w+b+1,a*w+w+b+1,a*w+w+b) for a in range(len(r)-1) for b in range(w-1)],uv[i].reshape(-1,2),key)
def round_(q):q=A(*q);return np.stack([q[:,:1]*np.cos(T),q[:,:1]*np.sin(T),np.repeat(q[:,1:],N+1,1)],-1)
def fan(name,kind,q,r,dens=1.):
 "Tapered wall laid out flat as a true cone: no stretch from the wide foot to the narrow top."
 q=A(*q);s=np.concatenate([[0],np.hypot(*np.diff(q,axis=0).T).cumsum()]);k=abs(q[-1,0]-q[0,0])/s[-1];s=q[:,0].min()/k+(s if q[-1,0]>q[0,0] else s[-1]-s);a=(T-T[0]-pi)*k
 P=round_(q);P[0,:,2]+=7. if lod>2 else 0 # the farthest level has no lip, so its wall reaches the full height
 lay(name,kind,P,np.stack([s[:,None]*np.sin(a),-s[:,None]*np.cos(a)],-1),r,cols(),dens)
def disc(name,kind,q,r,dens=1.):
 "Flat ring, each row at its true distance from the middle."
 q=A(*q);s=np.concatenate([[0],np.hypot(*np.diff(q,axis=0).T).cumsum()]);s=q[0,0]-s;lay(name,kind,round_(q),np.stack([s[:,None]*np.cos(T),s[:,None]*np.sin(T)],-1),r,cols(),dens)
def strip(name,kind,P,r,c,dens=1.):
 du=np.linalg.norm(np.diff(P,axis=1),axis=2).mean(0);dv=np.linalg.norm(np.diff(P,axis=0),axis=2).mean(1);u=np.concatenate([[0],du.cumsum()]);v=np.concatenate([[0],dv.cumsum()]);lay(name,kind,P,np.stack(np.meshgrid(u,v),-1),r,c,dens)
FILLET=[(R0,Z0),(133.4,26.6),(136.6,22.4),(142.,20.5)]
LIP=[(R1,Z1),(21.6,553.6),(18.8,556.6),(15.6,556.9),(14.,555.)]
HOLE=[(14.,555.),(14.,546.),(19.4,541.)]
INNER=[(19.4,541.),(130.,13.),(131.8,3.5)]
C=(175.,182.);CUT=32.;PTS=[(C[0]-CUT,-C[1]),(C[0],-C[1]+CUT),(C[0],C[1]-CUT),(C[0]-CUT,C[1]),(-C[0]+CUT,C[1]),(-C[0],C[1]-CUT),(-C[0],-C[1]+CUT),(-C[0]+CUT,-C[1])]
EDGE=[(4,20.5),(1.2,19.4),(0,16.8),(0,3.5),(1.2,2.4),(8,2.4),(10,13.)]
def body():
 LP=rounded(PTS,[9]*8,2);lc=np.arange(len(LP))
 if lod:LP=np.vstack([LP[1:-1],LP[1:3]]);LP=LP[:-1];lc=np.arange(0,len(LP),3)
 rows=[(inset(LP,i) if i else LP,z) for i,z in EDGE];P=np.array([np.column_stack([l,np.full(len(l),z)]) for l,z in rows]);c=cols()[:-1];ring3=lambda r,z:np.stack([r*np.cos(T[c]),r*np.sin(T[c]),np.full(len(c),z)],1)
 with part('body'):
  fan('wall','orange',[(R1,Z1)]+FILLET,(range(5),(0,1,2,4),(0,4),(0,4))[lod])
  er=(range(7),(0,2,3,5,6),(0,2,3),(0,3))[lod];strip('edge','orange',P,list(er),lc)
  t=P[0][lc[:-1]];h=ring3(142.,20.5);poly('foot','orange',t,t[:,:2],[(h,h[:,:2])],dens=1.)
  if lod<3:
   disc('lip','orange',LIP,(range(5),(0,2,4),(0,4))[lod]);strip('hole','inside',round_(HOLE),((0,1,2),(0,2),(0,2))[lod],cols());fan('inner','inside',INNER,(0,1) if lod<2 else (0,2))
   u=P[er[-1]][lc[:-1]];h=ring3(*INNER[1 if lod<2 else 2]);poly('under','under',u,u[:,:2],[(h,h[:,:2])])
  else:
   h=ring3(R1,Z1+7);poly('cap','orange',h,h[:,:2]);u=P[3][lc[:-1]];poly('under','under',u,u[:,:2])
def bands():
 for i,(a,b) in enumerate(BANDS):
  with part(f'band{i}',1):fan(f's','sheeting',[(rad(b)-.4,b),(rad(b)+.6,b-.15),(rad(a)+.6,a+.15),(rad(a)-.4,a)],range(4))
def ribs():
 # corners first, then two along every side
 J=[((sx*98.,sy*98.),(sx*150.,sy*155.)) for sx in(-1,1) for sy in(-1,1)]+[((sx*122.,sy*62.),(sx*166.,sy*70.)) for sx in(-1,1) for sy in(-1,1)]+[((sx*62.,sy*122.),(sx*70.,sy*173.)) for sx in(-1,1) for sy in(-1,1)]
 for i,(a,b) in enumerate(J):
  a,b=A(*a),A(*b);d=unit(b-a)
  with part(f'rib{i}',0):
   q=A((-2.6,0),(2.6,0),(2.6,1),(-2.6,1),(-2.6,0));L=np.hypot(*(b-a));fr=Fr((*a,0),(d[1],-d[0],0),(d[0],d[1],0));q=q*A(1,L)
   strip('s','under',np.array([fr(q[:,0],q[:,1],z) for z in(0.,13.6)]),(0,1),range(5));poly('e','under',fr(q[:-1,0],q[:-1,1],0.),q[:-1])
def model():body();bands();ribs()
