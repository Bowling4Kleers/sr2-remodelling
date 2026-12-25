"""Hollow concrete block and an old square post, two separate pieces lying side by side. Millimetres, floor at z 0.
Block: size, ears and both openings of the old model; new are the tapered cores with round corners, crumbled edges and one broken ear. Post: the old model's 110 x 90 x 2937, lying as in the yard; new are worn edges, a slight bow, a rotten end and three bent nails."""
PIECE=1900
EARS=[(-328,0),(328,0),(328,48),(303,48),(303,252),(331,252),(331,311),(-331,311),(-331,252),(-303,252),(-303,48),(-328,48)]
rnd=np.random.default_rng(11)
def core(x0,x1,g):
 "Opening with round corners, from its lower right corner; g wider all round. Returns points and their place round the opening."
 x0,x1,z0,z1=x0-g,x1+g,48-g,252+g;r=20.;n=(3,1,1,0)[lod];w,h=x1-x0,z1-z0;m=(x0+x1)/2;C=[(x1,z0,-90,w/2),(x1,z1,0,w/2+h),(x0,z1,90,w*1.5+h),(x0,z0,180,w*1.5+2*h)];Q=[];U=[]
 for x,z,a,u in C:
  sx,sz=(1 if x>m else -1),(1 if z>150 else -1)
  for j in range(n+1):
   t=np.radians(a+90*j/n) if n else 0;Q.append((x-sx*r+r*cos(t),z-sz*r+r*sin(t)) if n else (x,z));U.append(u+(2*j/n-1)*r if n else u)
 U[0]=w/2-r;return np.array(Q+[Q[0]],float),np.array(U+[U[0]+2*(w+h)]) # the seam sits at the lower right corner
def block():
 L=[];rn=np.random.default_rng(5)
 for i,p in enumerate(EARS):
  L.append(p);q=EARS[(i+1)%12]
  if lod<1 and i in(0,6):L+=[tuple(np.array(p)+(np.array(q)-p)*t+A(0,d*(1 if i<1 else -1))) for t,d in((.31,2.1),(.68,1.2))]
 L=np.array(L,float);n=len(L);u=np.append(0,np.hypot(*(np.roll(L,-1,0)-L).T)).cumsum();I=inset(np.vstack([L,L[:1]]),1.)[:-1]-L
 def broke(q): # the ear that fell off, front left
  q=q.copy()
  for a,b in(((-331,311),(-290,309)),((-331,252),(-305,271))):k=np.hypot(*(L-a).T).argmin();q[k]=b+(q[k]-L[k])
  return q
 cf,cb=(rn.uniform(3,9.5,n),rn.uniform(3,9.5,n)) if lod<1 else (np.zeros(n),np.zeros(n));B=broke if lod<2 else (lambda q:q);bi=L+I*cb[:,None];fi=B(L+I*cf[:,None])
 rows=[(bi,0*cb+146,0*cb-6),(L,146-cb,cb)] if lod<1 else [(L,0*cb+146,0*cb)]
 if lod<2:rows.append((L+I*2.4,0*cb-70,0*cb+216)) # pressed faces are a little hollow
 rows+=[(B(L),cf-146,292-cf),(fi,0*cf-146,0*cf+298)] if lod<1 else [(B(L),0*cf-146,0*cf+292)]
 c=lambda a:np.append(a,a[:1],0)
 with part('block'):
  sheet('rim','stone',np.array([np.column_stack([c(q)[:,0],c(y),c(q)[:,1]]) for q,y,_ in rows]),tol=.001,rows=range(len(rows)),cols=range(n+1),flat=np.array([np.column_stack([u,c(v)]) for _,_,v in rows]))
  K=[(-232.,-45.),(44.,231.)];f=[core(*k,3.) for k in K];b=[core(*k,-3.) for k in K]
  poly('front','stone',np.column_stack([fi[:,0],0*cf-146,fi[:,1]]),fi,[(np.column_stack([q[:-1,0],0*q[:-1,0]-146,q[:-1,1]]),q[:-1]) for q,_ in f]) if lod<4 else 0
  m=A(-1,1);poly('back','stone',np.column_stack([bi[:,0],0*cb+146,bi[:,1]]),bi*m,[(np.column_stack([q[:-1,0],0*q[:-1,0]+146,q[:-1,1]]),q[:-1]*m) for q,_ in b])
  for i in(0,1):
   (q,s),(q2,_)=f[i],b[i];sheet(f'core{i}','stone',np.array([np.column_stack([q[:,0],0*s-146,q[:,1]]),np.column_stack([q2[:,0],0*s+146,q2[:,1]])]),tol=.001,rows=(0,1),cols=range(len(q)),flat=np.array([np.column_stack([s,0*s]),np.column_stack([s,0*s+292])]),dens=.85)
LEN,WI,HI=2937.,110.,90.
def post():
 rn=np.random.default_rng(23);S=np.array([0,55,420,900,1330,1800,2240,2640,2850,LEN]);J=(range(10),(0,1,3,5,7,8,9),(0,4,8,9),(0,9))[lod];n=len(J)
 W_=rn.uniform(3,10,(4,10));W_[:,-1]+=9;W_[:,0]=3;W_=W_[:,J] # how far each long edge is worn
 s=S[list(J)];bow=5*np.sin(s/LEN*pi)*(lod<3);e=np.interp(s,(0,55,2850,LEN),(0,0,0,13))*(lod<3);j=np.where(np.arange(n)%2,3.6,0.)*(0<np.arange(n))*(np.arange(n)<n-1);y0=330-WI/2+e*.6+bow-2.5+j;y1=330+WI/2-e+bow-2.5-3.6+j;z0=0*s;z1=HI-e*.9-j
 a,b,c,d=W_ if lod<1 else 0*W_
 if lod<1:R=[(y0,z0+a),(y0,z1-b),(y0+b,z1),(y1-c,z1),(y1,z1-c),(y1,z0+d),(y1-d,z0),(y0+a,z0),(y0,z0+a)];V=[0*s,HI-b,HI+b,HI+WI-c,HI+WI+c,2*HI+WI-d,2*HI+WI+d,2*HI+2*WI-a,0*s+2*HI+2*WI]
 else:R=[(y0,z0),(y0,z1),(y1,z1),(y1,z0),(y0,z0)];V=[0*s+v for v in(0,HI,HI+WI,2*HI+WI,2*HI+2*WI)]
 x=s-LEN/2
 with part('post'):
  sheet('w','wood',np.array([np.column_stack([x,y,z]) for y,z in R]),tol=.001,rows=range(len(R)),cols=range(n),flat=np.array([np.column_stack([s,v]) for v in V]),grain='u')
  for k,(j,g) in enumerate(((0,-1),(-1,1))):q=np.array([(y[j],z[j]) for y,z in R[:-1]]);poly(f'e{k}','endwood',np.column_stack([0*q[:,0]+x[j],q]),(q-A(330,0))*A(g,1))
def nails():
 for i,(s,y,t) in enumerate(((380.,322.,35.),(905.,352.,160.),(2300.,318.,-70.))):
  X=s-LEN/2;d=A(cos(np.radians(t)),sin(np.radians(t)),0);B=lambda a,h:A(X,y,88.)+d*a+A(0,0,h)
  with part(f'nail{i}',2,share='nail'):
   r=2.6;k=5 if lod<1 else 4 if lod<2 else 3;th=np.linspace(0,2*pi,k+1);P_=[B(0,-4),B(0,11),B(6,22),B(17,29)] if lod<1 else [B(0,-4),B(0,14),B(17,29)] if lod<2 else [B(0,-4),B(17,29)];along('n','nail',np.column_stack([r*np.cos(th),r*np.sin(th)]),np.array(P_),np.cross(d,A(0,0,1)),tol=.001,least=(len(P_),k+1),dens=1.5,caps=False)
   if lod<2:ax=unit(A(*(d*11+A(0,0,7))));turn('h','nail',[(0,-1.4),(5.6,-1.4),(5.6,.7),(0,1.)],Fr(B(17,29),np.cross(ax,A(0,0,1)),np.cross(ax,np.cross(ax,A(0,0,1)))),8,dens=1.5)
def model():
 block();post();nails()
