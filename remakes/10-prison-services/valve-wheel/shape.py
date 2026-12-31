"""Cast iron hand wheel on a rising gate valve stem. Millimetres; the stem runs along x with the pipe side at -88.5, wheel centre 165 up.
Rim, spoke angle and total length are measured on the old model; sections, hub, nuts and thread follow the photos."""
S0=Fr((-88.5,0,165),(0,1,0),(0,0,1)) # third direction = away from the pipe
M=48;Q=np.linspace(0,2*pi,M+1)
def lay(name,kind,P,uv,r,c,dens=1.):
 "Grid of points with given flat places; keeps rows r and columns c."
 r,c=list(r),list(c);uv=uv[r[0]:r[-1]+1,c[0]:c[-1]+1];P=P[r[0]:r[-1]+1,c[0]:c[-1]+1];r=[i-r[0] for i in r];c=[i-c[0] for i in c]
 uv=uv-uv.reshape(-1,2).min(0);w=len(c);key=island(name,*uv.reshape(-1,2).max(0),kind,'u',dens,M0);i=np.ix_(r,c)
 add(P[i].reshape(-1,3),[(a*w+b,a*w+b+1,a*w+w+b+1,a*w+w+b) for a in range(len(r)-1) for b in range(w-1)],uv[i].reshape(-1,2),key)
def flat(P):
 u=np.concatenate([[0],np.linalg.norm(np.diff(P,axis=1),axis=2).mean(0).cumsum()]);v=np.concatenate([[0],np.linalg.norm(np.diff(P,axis=0),axis=2).mean(1).cumsum()]);return np.stack(np.meshgrid(u,v),-1)
def rev(name,kind,q,r,step,dens=1.,like=None):
 "Turned piece on the stem axis from (radius, height) pairs. A simplified outline is fitted into the texture place of the full one, given as like."
 T=lambda q:S0(q[:,:1]*np.cos(Q),q[:,:1]*np.sin(Q),q[:,1:]);P=T(A(*q));uv=flat(P)
 if like is not None:o=flat(T(A(*like))).reshape(-1,2).max(0);uv=uv/uv.reshape(-1,2).max(0)*o*A(1,.96)+A(0,.02*o[1])
 lay(name,kind,P,uv,r,range(0,M+1,step),dens)
def oval(w,h,e=.94):c,s=np.cos(Q),np.sin(Q);return w/2*np.sign(c)*np.abs(c)**e,h/2*np.sign(s)*np.abs(s)**e
SEC=lambda n=3:range(0,M+1,(n,4,8,12)[lod])
def arc(x,y,r,a,b,n=4):return [(x+r*cos(radians(t)),y+r*sin(radians(t))) for t in np.linspace(a,b,n)] # part of a circle in an outline
def rim():
 N=64;t=np.linspace(0,2*pi,N+1);a,b=oval(23,28);R=153.5+a
 P=S0(R[:,None]*np.cos(t),R[:,None]*np.sin(t),(111.5+b)[:,None]);u=np.stack(np.meshgrid(t*153.5,np.concatenate([[0],np.hypot(np.diff(a),np.diff(b)).cumsum()])),-1);s=(1,2,4,4)[lod]
 with part('rim'):
  for i in(0,32):lay(f'r{i}','iron',P,u,SEC(3),range(i,i+33,s))
def spokes():
 for i in(0,1):
  f=S0.at(0,0,0,52.6+180*i);x=np.r_[9.,np.linspace(29,147,10)];w=24+7*np.exp(-((x-26)/17)**2)+15*np.exp(-((x-147)/13)**2);h=14+5.6*np.exp(-((x-26)/18)**2)+3*np.exp(-((x-147)/12)**2);m=117-4*(x-9)/138
  rows=[]
  for X,wi,hi,mi in zip(x,w,h,m):
   a,b=oval(wi,hi,.7);b=b-5.*np.exp(-(a/4.6)**2)*(np.sin(Q)<0);rows.append(f(np.full(M+1,X),a,mi+b))
  P=np.array(rows)
  with part(f'spoke{i}'):lay('s','iron',P,flat(P),((0,1,2,4,6,8,9,10),(0,2,6,10),(0,5,10),(0,10))[lod],SEC(3))
def hub():
 q=[(12.,91),*arc(26.5,95,3.8,-86,0,4),(30.,126),*arc(24.4,130.2,5.6,-10,80,5),(12.,136.4)];n=len(q) # cast hub: soft edges as on g10-vw-wall
 with part('hub'):rev('h','iron',q,(range(n),(0,1,3,5,8,10,11),(0,1,5,8,10,11),(0,3,5,10,11))[lod],(1,3,6,8)[lod])
 bolt('nut',S0.at(0,0,136.3,17),41.3,13.9,False,'bronze',3)
def stem():
 z=153.5;q=[(12.7,40. if lod<2 else 31.),(12.7,z)]
 while z<172:q+=[(10.4,z+2.5),(12.7,z+5.)];z+=5
 q=[p for p in q if p[1]<174.6]+[(11.4,175.4),(0.,177.)];q=[q[0]]+sorted(q[1:],key=lambda p:p[1]);n=len(q)
 r=(range(n),(0,n-2,n-1),(0,n-2,n-1),(0,n-2,n-1))[lod]
 with part('stem'):rev('s','thread',q,r,(2,6,8,12)[lod])
def bonnet():
 q=[(33,0),*arc(29,26.5,4.,0,75,5),(12.,33)];n=len(q)
 with part('bonnet'):
  rev('b','iron',q,(range(n),(0,1,3,5,6),(0,2,5,6),(0,2,5,6))[lod],(1,3,6,8)[lod]);c=np.arange(0,M,(1,3,6,8)[lod]);poly('u','iron',S0(33*np.cos(Q[c]),33*np.sin(Q[c]),0.),np.stack([33*np.cos(Q[c]),33*np.sin(Q[c])],1),dens=.5)
 bolt('packing',S0.at(0,0,29.6,41),50,23.8,False,'iron',3)
def model():rim();spokes();hub();stem();bonnet()
