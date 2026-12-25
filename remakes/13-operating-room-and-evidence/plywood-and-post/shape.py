"""Thick plywood sheet and an old square post, two separate pieces lying side by side. Millimetres, floor at z 0.
Sizes are the old model's: sheet 2625 x 1615 x 42, post 110 x 90 x 2937. New on the sheet: a corner broken off in layer steps, chipped edges, seven layers and four rusty nails. The post is the one of the prop wood-post-and-cinder-block, the same mesh in the game."""
PIECE=2900
SX,SY,TH=1312.4,807.3,42.
def sides():
 "Outline seen from above, counter clockwise, from one end of the broken corner +x +y round to the other, cut at the three whole corners."
 r=5.;d=lambda *q:list(q) if lod<1 else []
 c=lambda sx,sy:[(sx*SX,sy*(SY-r)),(sx*(SX-r),sy*SY)][::(1 if sx*sy>0 else -1)] if lod<1 else [(sx*SX,sy*SY)]
 a,b,e=c(-1,1),c(-1,-1),c(1,-1)
 return [[(SX-89,SY)]+d((200,SY),(182,SY-2.8),(120,SY-3.6),(96,SY))+a[:1],a+d((-SX,160),(-SX+3.6,142),(-SX+2.8,40),(-SX,20))+b[:1],b+d((-410,-SY),(-392,-SY+3.4),(-318,-SY+2.6),(-300,-SY))+e[:1],e+d((SX,-240),(SX-3,-226),(SX-2.6,-150),(SX,-138))+[(SX,SY-70)]]
def broken():
 "The broken corner: lower layers reach further out than the upper ones."
 hi=[(SX,SY-70),(SX-35,SY-58),(SX-44,SY-38),(SX-69,SY-31),(SX-89,SY)];lo=[hi[0],(SX,SY-52),(SX-17,SY-43),(SX-26,SY-22),(SX-49,SY-16),(SX-66,SY),hi[-1]]
 if lod>1:hi=lo=[hi[i] for i in((0,2,4) if lod<3 else (0,4))]
 return np.array(lo),np.array(hi)
def ply():
 b=1.2 if lod<1 else 0.;ZS=24.;M=sides();lo,hi=broken();full_=lambda c:np.array([q for m in M for q in m[:-1]]+[M[-1][-1]]+[tuple(q) for q in c[1:-1]],float)
 def wall(nm,L,ring_,Z):
  L=np.array(L,float);u=np.append(0,np.hypot(*np.diff(L,axis=0).T)).cumsum();I=inset(np.vstack([ring_,ring_[:1]]),1.)[:-1]-ring_;g=np.array([I[np.hypot(*(ring_-q).T).argmin()] for q in L])
  sheet(nm,'edge',np.array([np.column_stack([L+g*e,0*u+z]) for z,e in Z]),tol=.001,rows=range(len(Z)),cols=range(len(L)),flat=np.array([np.column_stack([u,0*u+z]) for z,_ in Z]))
 A_,B_=full_(lo),full_(hi);z0=[(0,b),(b,0)] if b else [(0,0)];z1=[(TH-b,0),(TH,b)] if b else [(TH,0)]
 with part('ply'):
  for i,m in enumerate(M):wall(f'm{i}',m,B_,z0+z1)
  wall('w0',lo,A_,z0+[(ZS,0)]);wall('w1',hi,B_,[(ZS,0)]+z1)
  if lod<2:q=np.vstack([lo,hi[::-1][1:-1]]);poly('step','torn',np.column_stack([q,0*q[:,0]+ZS]),q)
  q=inset(np.vstack([B_,B_[:1]]),b)[:-1] if b else B_;poly('top','face',np.column_stack([q,0*q[:,0]+TH]),q);q=inset(np.vstack([A_,A_[:1]]),b)[:-1] if b else A_;poly('bottom','face',np.column_stack([q,0*q[:,0]]),q*A(-1,1),dens=.5)
def ply_nails():
 for i,(x,y,t) in enumerate(((-1180.,-772.,60.),(-180.,-778.,200.),(610.,770.,-40.),(1270.,-300.,110.))):
  d=A(cos(np.radians(t)),sin(np.radians(t)),0);B=lambda a,h:A(x,y,40.)+d*a+A(0,0,h)
  with part(f'pin{i}',2,share='nail'):
   r=2.4;k=4 if lod<1 else 3;th=np.linspace(0,2*pi,k+1);P_=[B(0,-4),B(0,9),B(5,17),B(14,22)] if lod<1 else [B(0,-4),B(0,12),B(14,22)] if lod<2 else [B(0,-4),B(14,22)];along('n','nail',np.column_stack([r*np.cos(th),r*np.sin(th)]),np.array(P_),np.cross(d,A(0,0,1)),tol=.001,least=(len(P_),k+1),dens=1.5,caps=False)
   if lod<2:ax=unit(A(*(d*9+A(0,0,5))));turn('h','nail',[(0,-1.4),(5.6,-1.4),(5.6,.7),(0,1.)],Fr(B(14,22),np.cross(ax,A(0,0,1)),np.cross(ax,np.cross(ax,A(0,0,1)))),6,dens=1.5)
LEN,WI,HI=2937.,110.,90.
def post():
 rn=np.random.default_rng(23);S=np.array([0,55,420,900,1330,1800,2240,2640,2850,LEN]);J=(range(10),(0,1,3,5,7,8,9),(0,4,8,9),(0,9))[lod];n=len(J)
 W_=rn.uniform(3,10,(4,10));W_[:,-1]+=9;W_[:,0]=3;W_=W_[:,J] # how far each long edge is worn
 s=S[list(J)];bow=5*np.sin(s/LEN*pi)*(lod<3);e=np.interp(s,(0,55,2850,LEN),(0,0,0,13))*(lod<3);j=np.where(np.arange(n)%2,3.6,0.)*(0<np.arange(n))*(np.arange(n)<n-1);y0=1030-WI/2+e*.6+bow-2.5+j;y1=1030+WI/2-e+bow-2.5-3.6+j;z0=0*s;z1=HI-e*.9-j
 a,b,c,d=W_ if lod<1 else 0*W_
 if lod<1:R=[(y0,z0+a),(y0,z1-b),(y0+b,z1),(y1-c,z1),(y1,z1-c),(y1,z0+d),(y1-d,z0),(y0+a,z0),(y0,z0+a)];V=[0*s,HI-b,HI+b,HI+WI-c,HI+WI+c,2*HI+WI-d,2*HI+WI+d,2*HI+2*WI-a,0*s+2*HI+2*WI]
 else:R=[(y0,z0),(y0,z1),(y1,z1),(y1,z0),(y0,z0)];V=[0*s+v for v in(0,HI,HI+WI,2*HI+WI,2*HI+2*WI)]
 x=s-LEN/2
 with part('post'):
  sheet('w','wood',np.array([np.column_stack([x,y,z]) for y,z in R]),tol=.001,rows=range(len(R)),cols=range(n),flat=np.array([np.column_stack([s,v]) for v in V]),grain='u')
  for k,(j,g) in enumerate(((0,-1),(-1,1))):q=np.array([(y[j],z[j]) for y,z in R[:-1]]);poly(f'e{k}','endwood',np.column_stack([0*q[:,0]+x[j],q]),(q-A(1030,0))*A(g,1))
def nails():
 for i,(s,y,t) in enumerate(((380.,1022.,35.),(905.,1052.,160.),(2300.,1018.,-70.))):
  X=s-LEN/2;d=A(cos(np.radians(t)),sin(np.radians(t)),0);B=lambda a,h:A(X,y,88.)+d*a+A(0,0,h)
  with part(f'nail{i}',2,share='nail'):
   r=2.6;k=4 if lod<1 else 3;th=np.linspace(0,2*pi,k+1);P_=[B(0,-4),B(0,11),B(6,22),B(17,29)] if lod<1 else [B(0,-4),B(0,14),B(17,29)] if lod<2 else [B(0,-4),B(17,29)];along('n','nail',np.column_stack([r*np.cos(th),r*np.sin(th)]),np.array(P_),np.cross(d,A(0,0,1)),tol=.001,least=(len(P_),k+1),dens=1.5,caps=False)
   if lod<2:ax=unit(A(*(d*11+A(0,0,7))));turn('h','nail',[(0,-1.4),(5.6,-1.4),(5.6,.7),(0,1.)],Fr(B(17,29),np.cross(ax,A(0,0,1)),np.cross(ax,np.cross(ax,A(0,0,1)))),6,dens=1.5)
def model():
 ply();ply_nails();post();nails()
