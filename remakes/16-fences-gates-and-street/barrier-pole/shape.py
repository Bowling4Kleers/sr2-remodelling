"""Concrete filled steel guard post. Millimetres, standing on z 0. Height and width are the old model's; a round steel pipe, filled with concrete that is troweled into a low crown, as on the photo of the freshly filled posts and on the drawings (crown 1 in above the steel edge)."""
M=64;Q=np.linspace(0,2*pi,M+1)+pi/2 # starts at the back
HALF=(range(0,33),range(0,33,2),range(0,33,4),range(0,33,8)) # steps of half the round, per level
def lay(name,kind,P,uv,r,c,dens=1.):
 "Grid of points with given flat places; keeps rows r and columns c."
 r,c=list(r),list(c);uv=uv[r[0]:r[-1]+1,c[0]:c[-1]+1];P=P[r[0]:r[-1]+1,c[0]:c[-1]+1];r=[i-r[0] for i in r];c=[i-c[0] for i in c]
 uv=uv-uv.reshape(-1,2).min(0);w=len(c);key=island(name,*uv.reshape(-1,2).max(0),kind,'u',dens,M0);i=np.ix_(r,c)
 add(P[i].reshape(-1,3),[(a*w+b,a*w+b+1,a*w+w+b+1,a*w+w+b) for a in range(len(r)-1) for b in range(w-1)],uv[i].reshape(-1,2),key)
#      radius, height, farthest level that keeps it. The last rows are the cut edge of the pipe
SIDE=[(118.6,0,3),(118.8,620,0),(118.8,1266,3),(118.4,1273.6,1),(117.2,1275.8,1),(115.8,1275,3)]
crown=lambda r:1277+24*(1-(r/114.2)**2.4) # flat in the middle, falling faster toward the edge
TOP=[(115.8,1275,3),(114.2,1277,0)]+[(r,crown(r),l) for r,l in((99,2),(74,0),(46,3),(17,1))]
def model():
 k=(1,1.003,1.013,1.035)[lod]
 with part('pipe'):
  q=np.array([(r,z) for r,z,_ in SIDE],float);R,Z=q[:,:1]*k*np.ones(M+1),q[:,1:]*np.ones(M+1);P=np.stack([R*np.cos(Q),R*np.sin(Q),Z],-1)
  along=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))];uv=np.stack(np.meshgrid((Q-Q[0])*119,along),-1);r=[i for i,s in enumerate(SIDE) if s[2]>=lod]
  for h in(0,32):lay(f'side{h}','post',P,uv,r,[h+i for i in HALF[lod]])
  c=[*HALF[lod],*[32+i for i in HALF[lod]][1:-1]];X,Y=118.6*k*np.cos(Q),118.6*k*np.sin(Q);e=np.stack([X,-Y],-1)[c];key=island('foot',240*k,240*k,'post','u',.4,M0);add(np.stack([X,Y,0*X],-1)[c][::-1],[tuple(range(len(c)))],e[::-1]+118.6*k,key)
 with part('crown',face=(0,0,1)):
  q=np.array([(r,z) for r,z,_ in TOP],float);r=[i for i,s in enumerate(TOP) if s[2]>=lod];c=[*HALF[lod],*[32+i for i in HALF[lod]][1:]]
  X,Y=q[:,:1]*k*np.cos(Q),q[:,:1]*k*np.sin(Q);U0=np.stack([X,Y],-1);P=np.stack([X,Y,q[:,1:]*np.ones(M+1)],-1);o=U0[r[0]:r[-1]+1].reshape(-1,2).min(0)
  lay('dome','crown',P,U0,r,c);n_=len(c);add(np.vstack([P[r[-1]][c],[[0,0,1301.]]]),[(i,i+1,n_) for i in range(n_-1)],np.vstack([U0[r[-1]][c],[[0,0]]])-o,cur['share']+'/dome')
