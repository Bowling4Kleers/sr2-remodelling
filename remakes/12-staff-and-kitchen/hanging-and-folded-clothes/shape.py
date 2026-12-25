"""Folded white dress shirt lying flat: three soft layers with round fold edges, shallow pulls running from the neck to the sides, and a real collar made of one folded sheet (stand and fall). Millimetres, floor at z 0, collar end toward +y. Outline, height and every collar corner are the old model's (a flat sided slab with a ring of eight faces there)."""
PIECE=1500
PULLS=((-88,20,-152,-70,2.6,11),(-62,-28,-128,-165,2.2,13),(74,10,150,-80,2.5,11),(52,-36,104,-178,2.1,13),(-34,-70,-52,-190,1.3,9),(112,70,158,40,1.9,10),(-108,84,-158,62,1.8,10),(30,-90,66,-186,1.4,10),(-8,-150,-96,-134,1.5,9),(24,-60,120,-112,1.3,9)) # from, to, height, half width
def smooth(t):t=np.clip(t,0,1);return t*t*(3-2*t)
def pull(x,y):
 "Height of the shallow folds."
 o=np.zeros(np.broadcast(x,y).shape)
 for x0,y0,x1,y1,h,w in PULLS:
  d=A(x1-x0,y1-y0);l=np.hypot(*d);d/=l;t=((x-x0)*d[0]+(y-y0)*d[1])/l;s=(x-x0)*d[1]-(y-y0)*d[0]-5*np.sin(3*t);ww=w*(.7+.7*np.clip(t,0,1));o=o+1.75*h*(np.exp(-(s/ww)**2)-.45*np.exp(-((s-1.7*ww)/ww)**2))*smooth((t+.12)/.3)*smooth((1.15-t)/.4)
 return o+.9*np.sin(x/47+.6)*np.sin(y/58+1.)+.6*np.sin(x/29-y/41)
def top(x,y):return 42.3+3.4*smooth((152-np.abs(x))/80)*smooth((192-np.abs(y))/80)+pull(x,y)*smooth((165-np.abs(x))/30)*smooth((200-np.abs(y))/30)
def outline():
 "Outer edge of the shirt, bowed as in the old model, with its outward direction."
 q=ring(326,400,24,10)[:-1];q=np.vstack([q,q[:1]]);D=np.vstack([np.linspace(a,b,max(1,int(np.hypot(*(b-a))/9)),endpoint=False) for a,b in zip(q,q[1:])]);D=D*np.stack([1-.045*(D[:,1]/200)**2,1-.055*(D[:,0]/163)**2],1);D=np.vstack([D,D[:1]])
 g=np.gradient(np.vstack([D[-2],D,D[1]]),axis=0)[1:-1];n=np.stack([g[:,1],-g[:,0]],1);return D,n/np.hypot(*n.T)[:,None]
def layer(name,off,z0,zc,z1,e0,e1,seed,cover):
 """One folded layer: its rim rolls from z0 over the widest line zc to z1. off is how far it stands out along the outline, e0 and e1 how far the roll reaches in below and above."""
 O,n=outline();k=np.linspace(0,2*pi,len(O));w=2.2*np.sin(2*k+seed)+1.7*np.sin(5*k+2.3*seed)+.6*np.sin(8*k+seed*1.7);v=smooth((-O[:,1]-150)/45);o=off[0]+(off[1]-off[0])*v+w;dz=1.5*np.sin(3*k+1.9*seed)+.9*np.sin(7*k+seed);rows=[]
 for t in np.radians(np.linspace(-90,90,13)):
  e=(e0 if t<0 else e1)*(1-cos(t));p=O+n*(o-e)[:,None]
  if t<0:z=zc+dz+(zc+dz-z0)*sin(t)
  else:z=zc+dz+((top(*(O+n*(o-e1)[:,None]).T) if cover else z1)-zc-dz)*sin(t)
  rows.append(np.column_stack([p,np.broadcast_to(z,len(O))]))
 R=np.array(rows);R[:,-1]=R[:,0]
 with part(name):
  _,c=sheet('rim','cotton',R,tol=(1.,1.3,1.,1.)[lod],grain='u',even=True,least=(3,9),rows=range(13) if lod<1 else None,cols=thin(R.transpose(1,0,2),.55) if lod<1 else None);c=c[:-1]
  poly('low','cotton',R[0][c],R[0][c,:2],dens=.42)
  if not cover:poly('up','cotton',R[-1][c],R[-1][c,:2],dens=.42)
  else:drape(R[-1][c],R[-1][:-1])
def insert(V_,T_,p):
 "Adds one corner to a triangle net: the triangles whose circle holds it are taken out and the hole is filled anew."
 X=np.array(V_);cr=lambda a,b,c:(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]);t0=next((t for t in T_ if all(cr(X[t[k]],X[t[(k+1)%3]],p)>=-1e-7 for k in range(3))),None)
 if t0 is None:return
 def inside(t):
  a,b,c=(X[i]-p for i in t);return (a@a)*(b[0]*c[1]-b[1]*c[0])-(b@b)*(a[0]*c[1]-a[1]*c[0])+(c@c)*(a[0]*b[1]-a[1]*b[0])>1e-6
 E={(t[k],t[(k+1)%3]):t for t in T_ for k in range(3)};hole={t0};todo=[t0]
 while todo:
  t=todo.pop()
  for k in range(3):
   o=E.get((t[(k+1)%3],t[k]))
   if o and o not in hole and inside(o):hole.add(o);todo.append(o)
 while True:
  rim=[(t[k],t[(k+1)%3],t) for t in hole for k in range(3) if E.get((t[(k+1)%3],t[k])) not in hole];bad=[t for a,b,t in rim if cr(X[a],X[b],p)<=1e-4 and t!=t0]
  if not bad:break
  hole-={bad[0]}
 n=len(V_);V_.append(np.array(p,float));T_[:]=[t for t in T_ if t not in hole]+[(a,b,n) for a,b,_ in rim if cr(X[a],X[b],p)>1e-4]
def drape(B,full):
 "Upper cloth: corners are added where the folds need them until the surface is met within the level's tolerance."
 need=(.6,1.2,2.4,5.5)[lod];x,y=np.meshgrid(np.arange(-150,151,6.),np.arange(-186,187,6.));C=np.column_stack([x.ravel(),y.ravel()]);f=full[:,:2];b=B[:,:2]
 e=np.roll(b,-1,0)-b;s=np.min([(e[i,0]*(C[:,1]-b[i,1])-e[i,1]*(C[:,0]-b[i,0]))/np.hypot(*e[i]) for i in range(len(b))],0);C=C[s>(6,9,14,24)[lod]];Z=top(*C.T);m=len(b);V_=[q for q in b];T_=[tuple(int(k) for k in t) for t in tessellate_polygon([[(q[0],q[1],0.) for q in b]])];T_=[t if (b[t[1]]-b[t[0]])[0]*(b[t[2]]-b[t[0]])[1]-(b[t[1]]-b[t[0]])[1]*(b[t[2]]-b[t[0]])[0]>0 else t[::-1] for t in T_]
 for p in ([A(-3.,-14.),A(-3.,-107.)] if lod<3 else []):insert(V_,T_,p)
 for _ in range(60):
  z=np.array([B[i,2] if i<m else top(*V_[i]) for i in range(len(V_))]);best=np.full(len(C),np.nan)
  for t in T_:
   a,q,r=V_[t[0]],V_[t[1]],V_[t[2]];d=(q[0]-a[0])*(r[1]-a[1])-(q[1]-a[1])*(r[0]-a[0])
   if abs(d)<1e-6:continue
   u=((C[:,0]-a[0])*(r[1]-a[1])-(C[:,1]-a[1])*(r[0]-a[0]))/d;v=((q[0]-a[0])*(C[:,1]-a[1])-(q[1]-a[1])*(C[:,0]-a[0]))/d;k=(u>=-1e-6)&(v>=-1e-6)&(u+v<=1+1e-6);best[k]=(z[t[0]]*(1-u-v)+z[t[1]]*u+z[t[2]]*v)[k]
  err=np.nan_to_num(np.abs(best-Z));new=[]
  for i in np.argsort(-err)[:200]:
   if err[i]<=need or len(new)>=14:break
   if all(np.hypot(*(C[i]-C[j]))>30 for j in new):new.append(i)
  if not new:break
  for i in new:insert(V_,T_,C[i])
 V_=np.array(V_);z=np.array([B[i,2] if i<m else top(*V_[i]) for i in range(len(V_))]);lo,hi=f.min(0),f.max(0);key=island('drape',*(hi-lo),'cotton','v',1.,M0);add(np.column_stack([V_,z]),[tuple(t) for t in T_],V_-lo,key)
def through(P,m):
 "Smooth line through the points, m steps in all, with as many between each two."
 P=np.array(P,float);k=np.r_[0,np.sqrt(np.hypot(*np.diff(P[:,:2],axis=0).T)).cumsum()];h=np.diff(k);n=len(k);M=np.eye(n);R=np.zeros((n,P.shape[1]))
 for i in range(1,n-1):M[i,i-1:i+2]=h[i-1],2*(h[i-1]+h[i]),h[i];R[i]=6*((P[i+1]-P[i])/h[i]-(P[i]-P[i-1])/h[i-1])
 s=np.linalg.solve(M,R);x=np.interp(np.linspace(0,n-1,m),np.arange(n),k);i=np.clip(np.searchsorted(k,x)-1,0,n-2);a=((k[i+1]-x)/h[i])[:,None];b=1-a;return a*P[i]+b*P[i+1]+((a**3-a)*s[i]+(b**3-b)*s[i+1])*(h[i]**2)[:,None]/6
def collar():
 "One sheet of doubled cloth: up as the stand, over a round fold, down as the fall with its two points."
 M=57;I=through([(-.6,33),(53,64),(83,114),(48,155),(-43,155),(-77,110),(-54,61),(-1.4,33)],M);C=through([(-.6,13),(60,54),(93,118),(55,170),(-49,171),(-88,113),(-62,51),(-1.4,13)],M);O=through([(50,-28),(77,44),(116,123),(67,188),(-61,188),(-111,117),(-81,40),(-53,-28)],M);t=np.linspace(0,1,M)
 lift=1.6+1.2*np.sin(9*t+.5)+5.5*np.exp(-((1-t)/.05)**2)+1.*np.exp(-(t/.05)**2);zt=86.8+.7*np.sin(8*t);ze=top(*O.T)+1.6+lift;S=[]
 for f,z in((-.02,41.5),(.22,54.),(.5,66.),(.74,77.)):S.append(np.column_stack([I+(C-I)*f,z+0*t]))
 a=C-(C-I)*.10;d=O-C;d/=np.hypot(*d.T)[:,None];r=3.6
 for g in np.radians((180,150,120,90,60,30)):S.append(np.column_stack([a+d*(r+r*cos(g)),zt-r+r*sin(g)]))
 for f in(.22,.42,.62,.82,1.):
  q=a+d*(2*r)+(O-a-d*2*r)*f;S.append(np.column_stack([q,(zt-r)*(1-f)+ze*f+3.2*np.sin(pi*f)]))
 S=np.array(S);gu=np.gradient(S,axis=0);gv=np.gradient(S,axis=1);n=np.cross(gu,gv);n/=np.linalg.norm(n,axis=2)[...,None]
 if n[0].mean(0)@A(0,0,1)>9:n=-n
 h=.95;K=len(S);e=S[-1]+unit3(S[-1]-S[-2])*.8;L=np.concatenate([S+n*h,e[None],(S-n*h)[::-1]]);L=np.concatenate([L,L[:1]]);g=(1.8,1.7,1.3,1.1)[lod]*TOL[lod];r0=[int(q) for q in thin(S,g)];c0=thin(S.transpose(1,0,2),g);r0=sorted({0,*r0,K-1}|({7} if lod>1 else set()));rr=r0+[K]+[2*K-k for k in r0[::-1]]+[2*K+1]
 with part('collar'):
  b=len(cur['f']);r_,c=sheet('c','collar',L,tol=.001,rows=rr,cols=c0,grain='u',even=True);new=[];w=len(c)-1
  for k,(q,t,i) in enumerate(cur['f'][b:]):new+=[([q[x] for x in T],[t[x] for x in T],i) for T in(((0,1,2),(0,2,3)) if r_[k//w]<K else ((0,1,3),(1,2,3)))] # both faces fold along the same lines
  cur['f'][b:]=new
  for i,m in((0,'a'),(M-1,'b')):
   q=L[r_[:-1],i];s=np.array([S[min(k,K-1) if k<=K else 2*K-k,i] for k in range(2*K+1)]);l=np.r_[0,np.linalg.norm(np.diff(S[:,i],axis=0),axis=1).cumsum()];uv=np.array([(l[min(k,K-1)]+(.8 if k==K else 0),h) if k<=K else (l[2*K-k],-h) for k in r_[:-1]]);strip(m,q,uv,r_[:-1],K)
def unit3(v):return v/np.linalg.norm(v,axis=-1,keepdims=True)
def strip(m,q,uv,ids,K):
 "Closes an end of the collar: a narrow band of triangles between its two faces."
 key=island('end_'+m,uv[:,0].max(),1.9,'collar','u',1.,M0);a=[i for i,k in enumerate(ids) if k<=K];b=[i for i,k in enumerate(ids) if k>K][::-1];F_=[];i=j=0
 while i<len(a)-1 or j<len(b)-1:
  if j>=len(b)-1 or(i<len(a)-1 and uv[a[i+1],0]<=uv[b[j+1],0]):F_.append((a[i],a[i+1],b[j]));i+=1
  else:F_.append((a[i],b[j+1],b[j]));j+=1
 add(q,F_,uv+A(0,.95),key)
def button(i,fr):
 with part(f'button{i}',2,share='button'):turn('b','button',[(0,-1.2),(5.2,-1.2),(5.7,-.4),(5.7,1.),(5.2,1.7),(4.4,1.8),(3.6,1.2),(0,1.1)],fr,24,tol=(1.,.7,.6,.6)[lod],dens=.9)
def lay(x,y):
 g=1.5;n=unit(A(top(x-g,y)-top(x+g,y),top(x,y-g)-top(x,y+g),2*g));return Fr((x,y,float(top(x,y))+.9),(1,0,-n[0]/n[2]),np.cross(n,(1,0,-n[0]/n[2])))
def model():
 layer('low',(-9.,-5.),0.,8.,17.5,8.,9.,1.3,False);layer('mid',(-7.,-1.5),10.,19.5,31.,9.,9.,2.9,False);layer('top',(-1.5,-9.),23.,32.,45.,9.,16.,4.4,True)
 collar();button(1,lay(-3.,-14.));button(2,lay(-3.,-107.));button(0,Fr((-1.,22.4,65.5),(1,0,0),(0,.406,-.914)).at(0,0,1.2))
