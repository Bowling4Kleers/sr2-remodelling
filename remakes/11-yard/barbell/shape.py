"""Loaded barbell: plain bar, three ribbed plates and a spring collar on each side. Millimetres, along x, lying on its large plates."""
H=190. # height of the bar's middle
# name, distance from the middle, radius, rim depth, hub depth, hub radius, rim width, field sunk by, rib width, turned by
PL=[('large',798.,190.,29.,42.,46.,28.,11.,27.,12.),('mid',840.,172.,29.,38.,42.,25.,10.,25.,-31.),('small',878.,126.,27.,34.,33.,18.5,8.,19.,47.)]
def side(s,x,t=0.):return Fr((s*x,0,H),(0,s,0),(0,0,1)).at(0,0,0,t) # third direction points outward
def lay(name,kind,P,rows,cols,dens=1.):
 "Grid of points; keeps the given rows and columns."
 u=np.concatenate([[0],np.linalg.norm(np.diff(P,axis=1),axis=2).mean(0).cumsum()]);v=np.concatenate([[0],np.linalg.norm(np.diff(P,axis=0),axis=2).mean(1).cumsum()]);uv=np.stack(np.meshgrid(u,v),-1);r,c=list(rows),list(cols);i=np.ix_(r,c);w=len(c)
 key=island(name,u[-1],v[-1],kind,'v',dens,M0);add(P[i].reshape(-1,3),[(a*w+b,a*w+b+1,a*w+w+b+1,a*w+w+b) for a in range(len(r)-1) for b in range(w-1)],uv[i].reshape(-1,2),key)
def disc(nm,s,x,R,T,hub,rh,rim,deep,wr,t):
 f=side(s,x,t);tol=(1.,1.,.75,.45)[lod];b=16.8 if lod<2 else 12.;F=T-deep
 with part(f'{nm}{s}',share=nm):
  back=[(b,0.),(R-5,0.)];rimw=[(R-5,0.),(R-1.4,1.5),(R,5.),(R,T-5.),(R-1.4,T-1.5),(R-5,T)] if lod<1 else [(R-5,0.),(R,3.),(R,T-3.),(R-5,T)] if lod<2 else [(R,0.),(R,T)]
  if lod>1:back[-1]=(R,0.)
  face=[(R-5,T),(R-rim+2,T),(R-rim-1,T-2),(R-rim-5,F+1.2),(R-rim-9,F),(rh+5,F),(rh+1.6,F+1.6),(rh,hub-3),(rh-3,hub),(b,hub)] if lod<1 else [(R-5,T),(R-rim,T),(R-rim-6,F),(rh+3,F),(rh,hub),(b,hub)] if lod<2 else [(R,T),(R-rim,T),(R-rim-6,F),(rh+3,F),(rh,hub),(b,hub)] if lod<3 else [(R,T),(R-rim-3,F),(b,hub)]
  even=dict(n=(48,48,48,80)[lod],shape=lambda t,r:1.,tol=tol) # the same sides in every ring of a plate, so nothing gapes
  if lod<3 or nm=='large':turn('b','iron',back,f,dens=.6 if nm=='large' else .35,**even)
  turn('e','iron',rimw,f,dens=.9,**even);turn('f','iron',face,f,dens={'large':1.1,'mid':1.,'small':1.5}[nm],**even)
 if lod<3:
  for k in range(3):
   a=radians(90+120*k);c,z=cos(a),sin(a);w=wr/2
   with part(f'rib{nm}{k}{s}',2,share='rib'+nm):
    q=[(-w-3.5,F-.8),(-w-.8,T-2.4),(-w+1.6,T-1.),(w-1.6,T-1.),(w+.8,T-2.4),(w+3.5,F-.8)];P=np.array([[f(r*c-o*z,r*z+o*c,h) for o,h in q] for r in(rh-4,R-rim+1.5)]);lay('r','iron',P,(0,1),(range(6),(0,2,3,5),(0,2,3,5))[lod])
def bar(s):
 f=side(s,0.)
 with part(f'bar{s}',share='bar'):
  bs=dict(n=(16,16,24,32)[lod],shape=lambda t,r:1.,tol=.8)
  if 1:turn('in','bar',[(17.5,0.),(17.5,510.)],f,dens=.8,**bs)
  turn('out','bar',[(17.5,510.),(17.5,1017.5),(15.2,1020.),(0,1020.)] if lod<2 else [(17.5,510.),(17.5,1020.),(0,1020.)],f,dens=.8,**bs)
def collar(s):
 f=side(s,912.4,-7.);t=np.radians(np.linspace(70,1190,51));R=20.9;n=len(t);co=np.stack([R*np.cos(t),R*np.sin(t),3.3+21.2*np.linspace(0,1,n)],1);i0=[(17.5,54.,-.0),(23.8,75.,.3),(27.,78.2,1.),(29.4,75.,2.),(24.5,55.,3.)];up=lambda q,c,g:[(g*x,z,c+g*-d*0+ (d if g>0 else -d)) for x,z,d in q]
 a=np.array(up(i0,3.3,1))[::-1];b=np.array(up(i0,24.5,-1));Q=np.vstack([a,co,b]);P=f(Q[:,0:1],Q[:,1:2],Q[:,2:3]);P=np.asarray(P).reshape(-1,3)
 T=np.gradient(Q,axis=0);T/=np.linalg.norm(T,axis=1,keepdims=True);o=np.array([0,0,1.])-T*T[:,2:3];o/=np.linalg.norm(o,axis=1,keepdims=True);z=np.cross(T,o);an=np.linspace(0,2*pi,7);k=(3.05,3.2,3.7,4.)[lod]
 G=Q[:,None]+k*(np.cos(an)[None,:,None]*o[:,None]+np.sin(an)[None,:,None]*z[:,None]);G=np.asarray(f(G[...,0].reshape(-1),G[...,1].reshape(-1),G[...,2].reshape(-1))).reshape(len(Q),7,3)
 m=len(Q);rows=(list(range(m)),[0,2,4]+list(range(5,m-5,2))[:-1]+[m-6,m-5,m-3,m-1],[2]+[5,9,13,17,21,25,29,33,37,41,45,49]+[m-6,m-3])[lod];rows=sorted(set(rows));cols=(range(7),(0,2,4,6),(0,2,4,6))[lod]
 with part(f'collar{s}',2,share='collar'):lay('w','spring',G,rows,cols,1.3)
def model():
 for s in(-1,1): # the right side comes last, the paint is laid out on it
  for q in PL:disc(q[0],s,*q[1:])
  bar(s)
  if lod<3:collar(s)
