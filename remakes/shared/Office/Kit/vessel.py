"""Round vessels: glass, sheet steel, blown bottles. Read after steel_file.py. One closed skin per vessel, from the foot ring up the outside,
over the rim and down inside; every level keeps a subset of the same rows and columns, so all levels wear one sheet of paint."""
PIECE=1500 # a wall is one piece of paint all the way round
N_=32
def arcp(cx,cz,r,a,b,n):return [(cx+r*cos(t),cz+r*sin(t)) for t in np.radians(np.linspace(a,b,n))]
class Vessel:
 """prof: (radius, height, last level that keeps this ring). spout: dict(turn, reach, half, drop, z0) pulls the rim out on one side."""
 def __init__(s,prof,spout=None,n=N_,turn=0.,rim=None):
  s.prof=np.array([q[:2] for q in prof],float);s.keep=[i for i,q in enumerate(prof) if q[2]>=lod];s.spout=spout;s.back=0;s.turn=np.radians(turn);f=[i for i,q in enumerate(prof) if q[2]>2];s.ends=f[0],f[-1];s.inside=s.prof[-1,1]<s.prof[:,1].max()-5;s.rim=rim if rim is not None else s.prof[:,1].max()
  g=2*n;step=(2,4,4,8)[lod] if n==32 else (2,4,4,6)[lod] if n==24 else (2,4,8,8)[lod]
  c=set(range(0,g+1,step))
  if spout:c|={0:{1,3,g-1,g-3},1:{2,g-2},2:{2,g-2},3:set()}[lod] if n==32 else {0:{1,g-1},1:{2,g-2}}.get(lod,set())
  s.c=sorted(c);s.th=np.linspace(0,2*pi,g+1)
  if spout and spout.get('round'):a=np.angle(np.exp(1j*s.th[1:-1]));s.th[1:-1]-=.45*a*np.exp(-(a/.25)**2) # columns stand closer in the spout, so its tip is a round channel and no fold
  gap=2*pi*step/g;s.out=1+.5*(1/cos(gap/2)-1)*(lod>0) # few sides cut inside the circle: meet it half way
 def pts(s,r,z,th,out=None):
  "Point of the skin at radius r and height z, spout included."
  r,z,th=np.broadcast_arrays(np.asarray(r,float),z,th);z=z.copy();R=r*(s.out if out is None else out)
  if s.spout:
   q=s.spout;d=np.abs(np.angle(np.exp(1j*th)))*r;k=np.clip((z-q['z0'])/(q.get('top',s.rim-4)-q['z0']),0,1)**q.get('pow',2.);w=np.clip(1-d/q['half'],0,1);w=w*w*(3-2*w)*.45+w*.55
   if q.get('round'):w=np.clip(1-(d/q['half'])**2,0,1)**2
   if 'wall' in q:R=np.where((R>q['wall'])&(z>q['z0']),q['wall']+(R-q['wall'])*(1-q.get('thin',.6)*(lod<3)*w),R) # the rolled edge runs out into the lip
   R=R+q['reach']*w*k-s.back*(w>0)*k**.5;z=z-q['drop']*w*k
  t=th+s.turn;return np.stack([R*np.cos(t),R*np.sin(t),z],-1)
 def skin(s,name,kind,dens=1.,cones=()):
  "cones: (z low, z high, radius low, radius high) of steep cones. Each is laid on the sheet as the fan it unrolls to, so print does not run in a zigzag on far levels. The low and high end are rows every level keeps."
  i,j=s.ends;top=int(np.argmax(s.prof[:,1]));q=np.arange(i,j+1);s.back=((q>top)&(s.prof[q,1]<s.rim-3))[:,None]*(.35,.7,1.5,(s.spout or {}).get('reach',2.5))[lod];P=s.pts(s.prof[i:j+1,:1],s.prof[i:j+1,1:2],s.th[None]);s.back=0;n0=len(cur['f']);s.lay(name,kind,P,i,j,dens,cones);s.name=name
  if s.spout:s.fold(n0)
  s.disc('under',kind,s.prof[i,0],s.prof[i,1],dens,[k for k in s.keep if k<i][::-1])
  if s.inside:s.disc('floor',kind,s.prof[j,0],s.prof[j,1],dens,[k for k in s.keep if k>j])
  elif s.prof[j,0]>.5:s.disc('floor',kind,s.prof[j,0],s.prof[j,1],dens)
 def lay(s,name,kind,P,i,j,dens,cones):
  keep=[k for k in s.keep if i<=k<=j]
  if not cones:sheet(name,kind,P,even=True,rows=[k-i for k in keep],cols=s.c,dens=dens);return
  top=int(np.argmax(s.prof[:,1]));own={}
  for k in range(i,j): # which cone the strip between two rows lies on
   m=s.prof[k:k+2,1].mean();n=next((n for n,(a,b,_,_) in enumerate(cones) if m<b),9);own[k]=n+10*(n<9 and k>=top)
  runs=[];k=i
  while k<j:
   e=k
   while e<j and own[e]==own[k]:e+=1
   runs.append((k,e,own[k]));k=e
  for n,(a,b,o) in enumerate(runs):
   R=[k-a for k in keep if a<=k<=b];Q=P[a-i:b-i+1]
   if o==9:sheet(f'{name}{n}',kind,Q,even=True,rows=R,cols=s.c,dens=dens);continue
   za,zb,ra,rb=cones[o%10];L=np.hypot(zb-za,ra-rb);si=(ra-rb)/L;q=s.prof[a:b+1];l=np.r_[0,np.hypot(*np.diff(q,axis=0).T).cumsum()];low=int(np.argmin(np.abs(q[:,1]-za)));w=1 if q[0,1]<q[-1,1] else -1
   rho=ra/si-w*(l-l[low]);t=(s.th-pi)*si*w;F_=np.stack([rho[:,None]*np.sin(t),-rho[:,None]*np.cos(t)],-1);sheet(f'{name}{n}',kind,Q,flat=F_,rows=R,cols=s.c,dens=dens)
 def fold(s,n0):
  "The spout's faces are bent: inside and outside are split along the same crease, from the lip edge beside the tip down to the foot of the spout, so the two skins never cross."
  v=np.array(cur['v']);o=cur['f'][:n0]
  for q,uv,key in cur['f'][n0:]:
   p=v[q]
   if len(q)==4 and abs(np.dot(unit(np.cross(p[1]-p[0],p[2]-p[0])),p[3]-p[0]))>.01:
    d=np.abs(np.angle(np.exp(1j*(np.arctan2(p[:,1],p[:,0])-s.turn))));near=d<np.sort(d)[1:3].mean();low=p[:,2]<np.sort(p[:,2])[1:3].mean();k=int(np.flatnonzero(near&low)[0]) if (near&low).any() else 0
    o+=[([q[(k+a)%4] for a in t],[uv[(k+a)%4] for a in t],key) for t in((0,1,2),(0,2,3))]
   else:o.append((q,uv,key))
  cur['f'][:]=o
 def disc(s,nm,kind,r,z,dens=1.,rings=()):
  "Flat round face, laid on the sheet by its full circle so far levels wear the same spot. rings: rows of the outline further in, for a raised middle."
  P=s.pts(r,z,s.th[s.c[:-1]])
  if rings:
   key=island(nm,2*r,2*r,kind,'u',dens,M0);n=len(P);Q=[P]+[s.pts(s.prof[k,0],s.prof[k,1],s.th[s.c[:-1]]) for k in rings];T=np.clip(np.concatenate(Q)[:,:2]+r,0,2*r)
   add(np.concatenate(Q),[(a*n+b,a*n+(b+1)%n,a*n+n+(b+1)%n,a*n+n+b) for a in range(len(Q)-1) for b in range(n)]+[tuple((len(Q)-1)*n+b for b in range(n))],T,key);return
  key=island(nm,2*r,2*r,kind,'u',dens,M0);from mathutils import Vector
  T=np.clip(P[:,:2]+r,0,2*r);add(P,[tuple(t) for t in tessellate_polygon([[Vector((a,b,0)) for a,b in P[:,:2]]])],T,key)
 def inner(s,z):
  "Radius of the inside at height z, on this level's own wall."
  k=[i for i in s.keep if i>=int(np.argmax(s.prof[:,1]))];q=s.prof[k][::-1];return float(np.interp(z,q[:,1],q[:,0]))
 def outer(s,z):
  k=[i for i in s.keep if i<=int(np.argmax(s.prof[:,1]))];q=s.prof[k];return float(np.interp(z,q[:,1],q[:,0]))
 def liquid(s,name,kind,z,climb=2.,dens=1.):
  "Surface of what stands inside, climbing a little where it meets the glass."
  with part(name,face=(0,0,1)):
   rr_=[(s.inner(z+climb)-.15,z+climb),(s.inner(z)-1.6,z+.5),(s.inner(z)-5,z)];k=(0,1,2) if lod<1 else (0,2) if lod<2 else (0,)
   if lod>1:rr_[0]=(s.inner(z+.4),z+.4)
   if len(k)>1:sheet('edge',kind,s.pts(np.array([[q[0]] for q in rr_]),np.array([[q[1]] for q in rr_]),s.th[None]),even=True,rows=k,cols=s.c,dens=dens)
   r,h=rr_[k[-1]];r0=s.inner(z)-5+5*(lod>1);s.disc('top',kind,r,h,dens)
 def wrap(s,name,kind,a0,a1,z0,z1,off=.12,dens=1.6,upto=3,arc=0.):
  "Label or tape lying flat on the outside, from angle a0 to a1 (degrees, measured from the front, -y). It stands on this level's own sides."
  off=max(off,(0,.2,.5,1.1)[lod]);a0,a1=np.radians([a0-90,a1-90])-s.turn;m=s.th[s.c];m=np.concatenate([m-2*pi,m,m+2*pi]);t=np.unique(np.round(np.concatenate([[a0],m[(m>a0+.02)&(m<a1-.02)],[a1]]),6))
  zs=[z1]+[s.prof[i,1] for i in s.keep if i<int(np.argmax(s.prof[:,1])) and z0+.8<s.prof[i,1]<z1-.8][::-1]+[z0]
  def at(z):
   r=s.outer(z);p=s.pts(r,z,s.th[s.c]);x=np.arctan2(p[:,1],p[:,0]);o=[]
   for q in t+s.turn: # where the ray at this angle meets the flat side
    k=np.clip(np.searchsorted(s.th[s.c],(q-s.turn)%(2*pi),'right')-1,0,len(p)-2);a,b=p[k],p[k+1];d=np.array([cos(q),sin(q)]);M=np.array([d,-(b-a)[:2]]).T;u=np.linalg.solve(M,a[:2]);n=unit(np.array([(b-a)[1],-(b-a)[0]]));o.append(np.r_[d*u[0]+n*off/max(.2,1),z])
   return np.array(o)
  P=np.array([at(z) for z in zs]);R=np.mean([s.outer(z) for z in zs])
  w,h=R*(a1-a0),z1-z0;F_=np.stack([np.repeat(((t-a0)*R)[None],len(zs),0),np.repeat(np.array([[z1-z] for z in zs]),len(t),1)],-1)
  with part(name,upto,face=np.r_[np.cos((t[0]+t[-1])/2+s.turn),np.sin((t[0]+t[-1])/2+s.turn),0]):
   key=island('l',w,h,kind,'u',dens,M0);n=len(t);add(P.reshape(-1,3),[(i*n+j,i*n+j+1,i*n+n+j+1,i*n+n+j) for i in range(len(zs)-1) for j in range(n-1)],F_.reshape(-1,2),key)
def ribbed(kind,r,z0,z1,ribs,deep,dens=2.4,soft=1.8):
 "Screw cap: smooth band below that stands out a little, ribs above, well rounded crown (soft: its radius). The ribs are real close by; farther away the painter draws them."
 b=z0+(z1-z0)*.2
 with part('cap_band',2):turn('b',kind,[(0,z0),(r+.45,z0),(r+.25,b-.35),(r-.35,b+.02),(0,b+.02)],W,32,tol=1.4,least=8,dens=dens)
 n=2*ribs if lod==0 else (0,32,16,8)[lod];t=np.linspace(0,2*pi,n+1);R=np.full(n+1,r-.05);c=z1-soft*(lod<3);b=b if lod<3 else z0
 if lod==0:R[1::2]-=deep
 tl=np.linspace(0,2*pi,ribs+1) if lod==0 else t;m=len(tl)-1;ring_=lambda q,z:np.c_[q*np.cos(tl[:-1]),q*np.sin(tl[:-1]),np.full(m,z)]
 with part('cap'):
  H=z1-.8-z0;key=island('side',2*pi*r,H,kind,'u',dens,M0);P=np.concatenate([np.c_[R*np.cos(t),R*np.sin(t),np.full(n+1,z)] for z in(b,c)]);add(P,[(i,i+1,i+n+2,i+n+1) for i in range(n)],np.c_[np.tile(t*r,2),np.repeat([b-z0,min(c,z1-.8)-z0],n+1)],key)
  key=island('crown',2*r,2*r,kind,'u',dens,M0);O=P[n+1:-1]
  if lod>2:O[:,2]=z1;add(O,[tuple(range(n))],O[:,:2]+r,key);return
  Q=[O]+([ring_(r-.3*soft,z1-.3*soft)] if lod==0 and ribs<80 else [])+[ring_(r-soft,z1)];f=[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)] if lod else [q for i in range(m) for q in((2*i,2*i+1,n+i),(2*i+1,(2*i+2)%n,n+(i+1)%m,n+i))]
  if lod==0 and ribs<80:f+=[(n+i,n+(i+1)%m,n+m+(i+1)%m,n+m+i) for i in range(m)]
  Q=np.concatenate(Q);add(Q,f+[tuple(len(Q)-m+i for i in range(m))],Q[:,:2]+r,key)
def weld(n0,moves):
 "Pushes corners of the faces made since n0 onto a neighbour, moves: (from, to) points. They take that neighbour's texture place too; faces lose doubled corners, and what is left without area goes."
 r3=lambda p:tuple(np.round(p,3)+0.);go={r3(a):r3(b) for a,b in moves};v=[r3(p) for p in cur['v']];o=cur['f'][:n0];U={(key,v[a]):b for q,uv,key in cur['f'][n0:] for a,b in zip(q,uv)};at={p:i for i,p in enumerate(v)}
 for q,uv,key in cur['f'][n0:]:
  t=[go.get(v[a],v[a]) for a in q];uv=[U.get((key,p),b) if p!=v[a] else b for a,b,p in zip(q,uv,t)];q=[at[p] if p!=v[a] else a for a,p in zip(q,t)];k=[i for i in range(len(q)) if t[i]!=t[i-1]]
  if len(k)>2:o.append(([q[i] for i in k],[uv[i] for i in k],key))
 cur['f'][:]=o
