"""Wall shelf: thick laminated board on two brackets, each one flat steel bar bent to a closed loop. Millimetres, wall side toward +y, lowest point of the brackets at z 0. Outline and bracket places are the old model's, bends, screws and broken edges follow the photos."""
CH=[(1,838,46,17),(1,-318,30,8),(1,214,50,9),(0,-560,38,10),(0,545,26,8)] # edge (0 lower front, 1 upper front), place, half length, depth
B0,B1=245.,296.;BX=(-728.5,696.)
def points(X,Q):
 G=np.zeros((len(X),len(Q),3))
 for j,(y,z,e,_) in enumerate(Q):
  d=0*X
  for k,c,w,h in CH:
   if k==e:d=np.maximum(d,h*np.clip(1-np.abs((X-c)/w),0,1)**.7)
  n=unit(A(-1.,1.)) if e==1 else unit(A(-1.,-1.)) if e==0 else A(0,0);G[:,j]=np.stack([X,y-d*n[0],z-d*n[1]],1)
 for i,s in((0,-1),(len(X)-1,1)):G[i,:,0]=s*(839-7*(G[i,:,2]-B0)/(B1-B0))
 return G
def board():
 from mathutils.geometry import delaunay_2d_cdt
 from mathutils import Vector
 f=lambda t:-270+7*t/(B1-B0)
 Q=[(f(0)+15,B0,-1,3),(f(0)+2.5,B0,0,1),(f(0)+.7,B0+.7,0,3),(f(2.5),B0+2.5,0,1),(f(14),B0+14,-1,1),(f(37),B0+37,-1,1),(f(48),B1-3,1,1),(f(50),B1-.9,1,3),(f(51)+3,B1,1,1),(f(51)+15,B1,-1,1),(268.5,B1,-1,1),(269.6,B1-.4,-1,3),(270.,B1-1.5,-1,1),(270.,B0,-1,3)]
 Q=[q for q in Q if q[3]>=lod];X=[-839.,839.]+[c+s*w for _,c,w,h in CH for s in(-1,-.5,0,.5,1) if abs(c+s*w)<815 and (lod<1 or s in(-1,0,1)) and (lod<2 or (h>9 and s==0))]+([793.,815.] if lod<2 else [780.] if lod<3 else []);X=np.array(sorted(X)) if lod<3 else A(-839,839)
 G=points(X,Q);Y=np.array([q[:2] for q in Q]);v=np.concatenate([[0],np.linalg.norm(np.diff(Y,axis=0),axis=1).cumsum()])
 with part('board'):
  key=island('skin',1678,665,'laminate','u',1.,M0);U=[];P=[];E=[]
  for j,q in enumerate(Q):
   near=[Q[k][2] for k in(j-1,j,j+1) if 0<=k<len(Q)];K=[i for i in range(len(X)) if i in(0,len(X)-1) or any(c[0] in near and abs(X[i]-c[1])<=c[2]+.1 and (q[2]>=0 or min(abs(X[i]-c[1]-t*c[2]) for t in(-1,0,1))<.1 or X[i] in(793.,780.)) for c in CH)];n=len(U)
   U+=[(X[i]+839,v[j]) for i in K];P+=[G[i,j] for i in K];E+=[(n+k,n+k+1) for k in range(len(K)-1)]
  q=delaunay_2d_cdt([Vector(u) for u in U],E,[],0,1e-4);o=[k[0] for k in q[3]];add(P,[tuple(o[i] for i in t) for t in q[2]],U,key)
  key=island('below',1678,515,'laminate','u',.7,M0);q=[G[0,0],G[-1,0],G[-1,-1],G[0,-1]];add(q[::-1],[(0,1,2,3)],[(a[0]+839,a[1]+245) for a in q[::-1]],key)
  for i,s in((0,-1),(len(X)-1,1)):
   L=G[i];q=[(a[1],a[2]) for a in L];T=tessellate_polygon([[Vector((*a,0)) for a in q]]);nrm=[np.cross(L[t[1]]-L[t[0]],L[t[2]]-L[t[0]])[0]*s for t in T];key=island(f'end{(s+1)//2}',541,52,'laminate','u',1.,M0);add(L,[tuple(t) if k>0 else tuple(t[::-1]) for t,k in zip(T,nrm)],np.array(q)-A(-270,B0),key)
def hoop(name,kind,sec,path,tol,least):
 "Bar bent to a closed loop: every corner mitred, the last row is the first one, so there is no end inside the steel."
 P=np.asarray(path,float);n=len(P);rows=[]
 for i in range(n+1):
  a=unit(P[i%n]-P[i-1]);b=unit(P[(i+1)%n]-P[i%n]);t=unit(a+b);x=A(1.,0,0);y=np.cross(a,x);q=sec[:,:1]*x+sec[:,1:2]*y;rows.append(P[i%n]+q-(q@t)[:,None]*a/(a@t))
 sheet(name,kind,np.array(rows),M0,tol,'v',1.,least,even=True)
def brackets():
 L=rounded([(265,241.2),(-184,241.2),(188,4),(265,4)],[8,7 if lod<3 else 12,14,10],(6,4,2,2)[lod]) # closed, the seam lies where a bend begins
 for b,x in enumerate(BX):
  with part(f'loop{b}',share='loop'):hoop('bar','steel',ring(23,8,1.4,2) if lod<2 else ring(23,8,0),[(x,p[0],p[1]) for p in L[:-2]],tol=(.4,.4,.4,.15)[lod],least=(len(L)-1 if lod>2 else 2,5 if lod>1 else 3))
  for j,(y,z,o) in enumerate(((261.,196.,(0,-1,0)),(261.,58.,(0,-1,0)),(176.,237.2,(0,0,-1)),(-62.,237.2,(0,0,-1)))):
   with part(f'screw{b}{j}',share='screw'):turn('s','screw',[(4.735,-.4),(4.735,1.),(3.9,2.4),(2.1,3.2),(0,3.38)] if lod<2 else [(4.735,-.4),(3.9,2.5),(0,3.38)],Fr((x,y,z),(1,0,0),np.cross(o,(1,0,0))),n=12,tol=(.5,.9,1.6,3)[lod],least=(3,2))
def model():board();brackets()
