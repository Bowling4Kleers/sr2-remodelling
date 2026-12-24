"""Black plastic letter tray with a stack of paper. Millimetres, low front to -x, floor at z 0; the whole tray stands 2 degrees askew as in the game.
Outline, wall heights, both foot strips and the size and sag of the paper are the old model's. New: one moulded shell with round corners and rims, a finger dip in the front lip, and paper in five uneven bundles with two loose sheets on top."""
PIECE=700
TURN=np.radians(2.04)
def Q(P):
 "From the straight tray to its place, turned."
 P=np.asarray(P,float);c,s=cos(TURN),sin(TURN);return np.stack([P[...,0]*c-P[...,1]*s,P[...,0]*s+P[...,1]*c,P[...,2]],-1)
X0,X1,Y=-158.,157.5,122.
low=lambda x:np.interp(x,(X0,X1),(3.,7.)) # underside of the tray
top=lambda x:np.interp(x,(-154,-89,X1-2),(23.,28.,81.))
def plan():
 "Tray from above, counter clockwise from the front right corner, with the place round the sharp outline, equal for every level."
 r=9.;n=(4,2,1,0)[lod];P=[];U=[];w,h=X1-X0,2*Y;B=(0,w,w+h,2*w+h)
 for k,(cx,cy,a) in enumerate(((X0,-Y,180),(X1,-Y,270),(X1,Y,0),(X0,Y,90))):
  sx,sy=(1 if cx<0 else -1),(1 if cy<0 else -1)
  for j in range(n+1):
   P.append((cx+sx*r+r*cos(np.radians(a+90*j/n)),cy+sy*r+r*sin(np.radians(a+90*j/n))) if n else (cx,cy));U.append(B[k]+(2*j/n-1)*r if n else B[k]-(r if k in(0,2) else 0))
  if k in(0,2):P.append((-89.,cy));U.append(69. if k<1 else w+h+X1+89.)
 return np.array(P+[P[0]],float),np.array(U+[U[0]+2*w+2*h])
def shell():
 L,u=plan();I=inset(L,1.)-L;I[-1]=I[0];x=np.clip(L[:,0],X0,X1);b,t=low(x),top(x)
 out=[(2.4,b),(.7,b+.7),(0,b+2.4),(0,t-1.1),(.35,t-.3),(1.2,t)] if lod<1 else [(0,b),(0,t-.6),(1.2,t)] if lod<2 else [(0,b),(0,t),(2.4,t)]
 f=b+3.;inn=[(5.8,f),(2.6,f+3.2),(2.4,t-1.1),(2.05,t-.3),(1.2,t)] if lod<1 else [(2.6,f),(2.4,t-.6),(1.2,t)] if lod<2 else [(2.6,f),(2.4,t)]
 def ring_(n,rows,k,mirror):
  P=np.array([np.column_stack([L+I*g,z]) for g,z in rows]);h=np.zeros(len(u))
  S=[];last=None
  for R in P:
   h=h+(0 if last is None else np.linalg.norm(R-last,axis=1));last=R;S.append(np.column_stack([u*mirror,h+(rows[0][1])]))
  S=np.array(S)
  if lod>1 and mirror>0:S[-1]=S[-2]+[0,.6] # the closest level's picture ends in the middle of the rim
  m=int(np.argmin(np.abs(u-(X1-X0+2*Y-9.))))
  for h_,(a,b) in enumerate(((0,m+1),(m,len(u)))):
   p,f_=P[:,a:b],S[:,a:b];p,f_=(p[:,::-1],f_[:,::-1]) if mirror<0 else (p,f_);sheet(f'{n}{h_}',k,Q(p),tol=.001,rows=range(len(rows)),cols=range(b-a),flat=f_)
 with part('tray',orient=False):
  ring_('out',out,'shell',1);ring_('in',inn,'shell',-1)
  whole=np.abs(L[:-1,0]+89)>.01;g=(L+I*inn[0][0])[:-1][whole];poly('floor','shell',Q(np.column_stack([g,low(g[:,0])+3.])),g,dens=.5)
  g=(L+I*out[0][0])[:-1][whole];poly('under','shell',Q(np.column_stack([g,low(g[:,0])])),g*A(-1,1),dens=.5)
def feet():
 for i,(x0,x1,y0,y1,z) in enumerate(((92.,146.,-112.,112.,7.),(-137.,-126.,-92.,89.,4.6))):
  with part(f'foot{i}',3):
   R=np.array([(x0,y0),(x1,y0),(x1,y1),(x0,y1),(x0,y0)]);g=1. if lod<1 else 0.;J_=inset(R,1.)-R;J_[-1]=J_[0];u=np.append(0,np.hypot(*np.diff(R,axis=0).T)).cumsum()
   rows=([(g,0.),(0.,g)] if g else [(0.,0.)])+[(0.,z)];sheet('s','shell',Q(np.array([np.column_stack([R+J_*a,0*u+h]) for a,h in rows])),tol=.001,rows=range(len(rows)),cols=range(5),flat=np.array([np.column_stack([u,0*u+h]) for _,h in rows]))
   q=(R+J_*g)[:-1];poly('b','shell',Q(np.column_stack([q,0*q[:,0]])),q*A(-1,1),dens=.7)
def high(x,y,t,lift=0.):
 "Height inside the stack: t 0 on the tray's floor, 1 on top. The stack sags in the middle; lift curls the front right corner."
 b=low(np.clip(x,X0,X1))+3.3;T=np.interp(x,(-139,148),(36.,52.))-4.*(1-np.clip(np.abs(y)/115,0,1)**2);return b+(T-b)*t+lift*np.clip(1-np.hypot(x+142,y+116)/95,0,1)**1.7
#        t from, to, turn, shift x, shift y
LEDGE=[]
BUN=[(0.,.21,.10,0.,.3),(.22,.44,-.18,.3,-.5),(.45,.60,.22,-.3,.4),(.61,.80,-.08,.2,-.3),(.81,.93,.18,-.2,.5),(.94,1.,-.18,.1,-.4)]
def place(x,y,a,dx,dy):c,s=cos(np.radians(a)),sin(np.radians(a));return x*c-y*s+4.5+dx,x*s+y*c+dy
def paper():
 hx,hy=143.,113.5;B=BUN if lod<1 else [(0.,.44,0.,1.,-.5),(.45,.80,.15,-.5,.2),(.81,1.,-.15,0.,0.)] if lod<2 else [(0.,1.,0.,0.,0.)]
 ny=(5,3,3,2)[lod];gx=np.array([-hx,hx]);gy=np.linspace(-hy,hy,ny)
 def at(b,t,x,y,up=0.):X_,Y_=place(np.asarray(x,float),np.asarray(y,float),*b);return np.stack([X_,Y_,high(X_,Y_,t,up)],-1)
 def around(gx,gy):x=np.concatenate([gx,0*gy[1:]+hx,gx[::-1][1:],0*gy[1:]-hx]);y=np.concatenate([0*gx-hy,gy[1:],0*gx[1:]+hy,gy[::-1][1:]]);return x,y,np.append(0,np.hypot(np.diff(x),np.diff(y))).cumsum()
 with part('stack',orient=False):
  x,y,u=around(gx,gy);R=[at(b[2:],t,x,y) for b in B for t in b[:2]];R=np.array(R);H=np.vstack([0*u,np.cumsum(np.linalg.norm(np.diff(R,axis=0),axis=2),0)])+R[0][:,2]
  if lod<1:LEDGE.append((H[-1]-R[-1][:,2]).mean())
  else:H=R[:,:,2]+np.linspace(0,LEDGE[0] if LEDGE else 9.,len(R))[:,None] # far levels run evenly over the same picture
  c=np.append(0,np.cumsum([1,ny-1,1,ny-1]))
  for k in range(4):q=range(c[k],c[k+1]+1);sheet(f'e{k}','pages',Q(R[:,list(q)]),tol=.001,rows=range(len(R)),cols=range(len(q)),flat=np.dstack([np.broadcast_to(u,H.shape),H])[:,list(q)],dens=1.3)
  X_,Y_=np.meshgrid(gx,gy);sheet('t' if lod<2 else 'lt','page',Q(at(B[-1][2:],1.,X_,Y_)),tol=.001,rows=range(ny),cols=(0,1),flat=np.dstack([X_,Y_]),dens=.6 if lod<2 else 1.) # far levels show the loose sheet's picture, not the shaded one below it
 if lod<2: # the loose sheet on top, its front right corner curls up
  b=(.5,-1.,.3);gx=np.array([-hx,-hx+60,hx]);gy=np.array([-hy,-hy+60,0,hy]);X_,Y_=np.meshgrid(gx,gy);G=np.dstack([X_,Y_]);x,y,u=around(gx,gy)
  with part('stack',orient=False):
   sheet('lt','page',Q(at(b,1.035,X_,Y_,6.)),tol=.001,rows=range(len(gy)),cols=range(len(gx)),flat=G);sheet('lb','page',Q(at(b,1.02,X_,Y_,6.))[:,::-1],tol=.001,rows=range(len(gy)),cols=range(len(gx)),flat=(G*A(-1,1))[:,::-1],dens=.5)
   R=[at(b,t,x,y,6.) for t in(1.02,1.035)];sheet('le','pages',Q(np.array(R)),tol=.001,rows=(0,1),cols=range(len(x)),flat=np.array([np.column_stack([u,r[:,2]*0+k]) for k,r in enumerate(R)]))
def model():
 shell();feet();paper()
