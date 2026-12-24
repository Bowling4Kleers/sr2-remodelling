"""Round vessels: glass, sheet steel, blown bottles. Read after steel_file.py. One closed skin per vessel, from the foot ring up the outside,
over the rim and down inside; every level keeps a subset of the same rows and columns, so all levels wear one sheet of paint."""
PIECE=1500 # a wall is one piece of paint all the way round
N_=32
def arcp(cx,cz,r,a,b,n):return [(cx+r*cos(t),cz+r*sin(t)) for t in np.radians(np.linspace(a,b,n))]
class Vessel:
 """prof: (radius, height, last level that keeps this ring). spout: dict(turn, reach, half, drop, z0) pulls the rim out on one side."""
 def __init__(s,prof,spout=None,n=N_,turn=0.,rim=None):
  s.prof=np.array([q[:2] for q in prof],float);s.keep=[i for i,q in enumerate(prof) if q[2]>=lod];s.spout=spout;s.turn=np.radians(turn);s.rim=rim if rim is not None else s.prof[:,1].max()
  g=2*n;step=(2,4,4,8)[lod] if n==32 else (2,4,4,6)[lod] if n==24 else (2,4,8,8)[lod]
  c=set(range(0,g+1,step))
  if spout:c|={0:{1,3,g-1,g-3},1:{2,g-2},2:{2,g-2},3:{4,g-4}}[lod] if n==32 else {0:{1,g-1},1:{2,g-2}}.get(lod,set())
  s.c=sorted(c);s.th=np.linspace(0,2*pi,g+1)
  gap=2*pi*step/g;s.out=1+.5*(1/cos(gap/2)-1)*(lod>0) # few sides cut inside the circle: meet it half way
 def pts(s,r,z,th,out=None):
  "Point of the skin at radius r and height z, spout included."
  r,z,th=np.broadcast_arrays(np.asarray(r,float),z,th);z=z.copy();R=r*(s.out if out is None else out)
  if s.spout:
   q=s.spout;d=np.abs(np.angle(np.exp(1j*th)))*r;k=np.clip((z-q['z0'])/(s.rim-q['z0']),0,1)**q.get('pow',2.);w=np.clip(1-d/q['half'],0,1);w=w*w*(3-2*w)*.45+w*.55;R=R+q['reach']*w*k;z=z-q['drop']*w*k
  t=th+s.turn;return np.stack([R*np.cos(t),R*np.sin(t),z],-1)
 def skin(s,name,kind,dens=1.):
  P=s.pts(s.prof[:,:1],s.prof[:,1:2],s.th[None]);sheet(name,kind,P,even=True,rows=s.keep,cols=s.c,dens=dens);s.name=name
  for nm,i in(('under',s.keep[0]),('floor',s.keep[-1])):
   if s.prof[i,0]>.5:s.disc(nm,kind,s.prof[i,0],s.prof[i,1],dens)
 def disc(s,nm,kind,r,z,dens=1.):
  "Flat round face, laid on the sheet by its full circle so far levels wear the same spot."
  P=s.pts(r,z,s.th[s.c[:-1]]);key=island(nm,2*r,2*r,kind,'u',dens,M0);from mathutils import Vector
  T=np.clip(P[:,:2]+r,0,2*r);add(P,[tuple(t) for t in tessellate_polygon([[Vector((a,b,0)) for a,b in P[:,:2]]])],T,key)
 def inner(s,z):
  "Radius of the inside at height z, on this level's own wall."
  k=[i for i in s.keep if i>=int(np.argmax(s.prof[:,1]))];q=s.prof[k][::-1];return float(np.interp(z,q[:,1],q[:,0]))
 def outer(s,z):
  k=[i for i in s.keep if i<=int(np.argmax(s.prof[:,1]))];q=s.prof[k];return float(np.interp(z,q[:,1],q[:,0]))
 def liquid(s,name,kind,z,climb=2.,dens=1.):
  "Surface of what stands inside, climbing a little where it meets the glass."
  with part(name,face=(0,0,1)):
   rr_=[(s.inner(z+climb),z+climb),(s.inner(z)-1.6,z+.5),(s.inner(z)-5,z)];k=(0,1,2) if lod<1 else (0,2) if lod<2 else (0,)
   if lod>1:rr_[0]=(s.inner(z+.4),z+.4)
   if len(k)>1:sheet('edge',kind,s.pts(np.array([[q[0]] for q in rr_]),np.array([[q[1]] for q in rr_]),s.th[None]),even=True,rows=k,cols=s.c,dens=dens)
   r,h=rr_[k[-1]];r0=s.inner(z)-5+5*(lod>1);s.disc('top',kind,r,h,dens)
 def wrap(s,name,kind,a0,a1,z0,z1,off=.12,dens=1.6,upto=3,arc=0.):
  "Label or tape lying flat on the outside, from angle a0 to a1 (degrees, measured from the front, -y). It stands on this level's own sides."
  a0,a1=np.radians([a0-90,a1-90])-s.turn;m=s.th[s.c];m=np.concatenate([m-2*pi,m,m+2*pi]);t=np.unique(np.round(np.concatenate([[a0],m[(m>a0+.02)&(m<a1-.02)],[a1]]),6))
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
