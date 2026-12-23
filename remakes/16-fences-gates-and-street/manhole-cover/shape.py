"""Cast iron manhole ring and cover, lies on the road at z 0. Millimetres. The picture's upper side points to -x as on the old model: right of the picture is +y."""
RO=488.5
def at(X,Y,z):return np.stack([-np.asarray(Y,float),np.asarray(X,float),np.broadcast_to(np.asarray(z,float),np.shape(X))],1)
def cut_round(q,R,n=48):
 "Convex shape cut by a circle."
 for i in range(n):
  a=(i+.5)*2*pi/n;m=A(cos(a),sin(a));d=[float(m@p)-R*cos(pi/n) for p in q];o=[]
  for j in range(len(q)):
   k=(j+1)%len(q)
   if d[j]<=0:o.append(q[j])
   if (d[j]<0<d[k]) or (d[k]<0<d[j]):o.append(q[j]+(q[k]-q[j])*(d[j]/(d[j]-d[k])))
  q=o
  if len(q)<3:return None
 k=[p for i,p in enumerate(q) if np.linalg.norm(p-q[i-1])>3.];return np.array(k) if len(k)>2 else None
def blocks():
 o=[]
 for i in range(-6,7):
  for j in range(-6,6):
   x,y=i*50.,(j+.5)*50.;h=20.;q=cut_round([A(x-h,y-h),A(x+h,y-h),A(x+h,y+h),A(x-h,y+h)],243.)
   if q is None:continue
   a=.5*abs(sum(q[k-1][0]*q[k][1]-q[k][0]*q[k-1][1] for k in range(len(q))));w=np.ptp(q,axis=0).min()
   if a>330 and w>14:o.append(q)
 return o
def model():
 from mathutils import Vector
 N_=72;k=np.arange(0,N_,(1,2,4,8)[lod]);t=k*2*pi/N_+pi/N_*0;co,si=np.cos(t),np.sin(t);m=len(k);uv=lambda X,Y:np.stack([X+RO,Y+RO],1)
 rows=[[(RO,0.),(484.5,6.),(480.,8.),(388.,8.6),(381.,7.6),(377.5,2.6),(374.5,2.6),(371.,8.),(366.,9.6),(263.,10.4),(258.,10.),(253.,5.2)],[(RO,0.),(484.,7.6),(381.,8.2),(377.,2.6),(371.,9.),(258.,10.2),(253.,8.6)],[(RO,0.),(483.,8.8)],[(RO,0.),(480.,9.)]][lod]
 with part('iron'):
  key=island('top',2*RO,2*RO,'iron','u',1.,M0)
  add(np.concatenate([at(R*co,R*si,z) for R,z in rows]),[(i*m+j,i*m+(j+1)%m,i*m+m+(j+1)%m,i*m+m+j) for i in range(len(rows)-1) for j in range(m)],np.concatenate([uv(R*co,R*si) for R,_ in rows]),key)
  R,z=rows[-1];C=np.stack([R*co,R*si],1)
  if lod==0: # the floor of the field runs round every block, the blocks grow out of it
   B=blocks();L=[C]+B;T=tessellate_polygon([[Vector((*p,0)) for p in q] for q in L]);W_=np.concatenate(L);cr=lambda f:(W_[f[1]]-W_[f[0]])[0]*(W_[f[2]]-W_[f[0]])[1]-(W_[f[1]]-W_[f[0]])[1]*(W_[f[2]]-W_[f[0]])[0]
   add(at(W_[:,0],W_[:,1],z),[tuple(f) if cr(f)>0 else tuple(f[::-1]) for f in T],uv(W_[:,0],W_[:,1]),key)
   for q in B:
    n=len(q);I_=inset(np.vstack([q,q[:1]]),3.2)[:-1];Q=np.vstack([q,I_]);add(np.vstack([at(q[:,0],q[:,1],z),at(I_[:,0],I_[:,1],10.4)]),[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]+[tuple(range(n,2*n))],uv(Q[:,0],Q[:,1]),key)
  else:add(at(C[:,0],C[:,1],z),[tuple(range(m))],uv(C[:,0],C[:,1]),key)
  C=np.stack([RO*co,-RO*si],1);poly('under','iron',at(C[:,0],C[:,1],0.),C,dens=.36)
 for i,a in enumerate((91,118,142,218,242,269)):
  a=radians(a);q=at([315*sin(a)],[315*cos(a)],9.2)[0]
  with part(f'dot{i}',0,share='dot'):turn('d','iron',[(9.5,-1.5),(9.5,.6),(7.8,2.6),(4.5,4.),(0,4.5)],Fr(tuple(q)),12,tol=.6)
