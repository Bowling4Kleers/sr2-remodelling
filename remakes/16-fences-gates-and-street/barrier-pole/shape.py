"""Concrete filled steel guard post. Millimetres, standing on z 0. Height and width are the old model's; the round pipe and the poured dome follow the photo of the yellow post."""
M=48;Q=np.linspace(0,2*pi,M+1)+pi/2 # starts at the back
HALF=(range(0,25),range(0,25,2),range(0,25,4),range(0,25,6)) # steps of half the round, per level
def lay(name,kind,P,uv,r,c,dens=1.):
 "Grid of points with given flat places; keeps rows r and columns c."
 r,c=list(r),list(c);uv=uv[r[0]:r[-1]+1,c[0]:c[-1]+1];P=P[r[0]:r[-1]+1,c[0]:c[-1]+1];r=[i-r[0] for i in r];c=[i-c[0] for i in c]
 uv=uv-uv.reshape(-1,2).min(0);w=len(c);key=island(name,*uv.reshape(-1,2).max(0),kind,'u',dens,M0);i=np.ix_(r,c)
 add(P[i].reshape(-1,3),[(a*w+b,a*w+b+1,a*w+w+b+1,a*w+w+b) for a in range(len(r)-1) for b in range(w-1)],uv[i].reshape(-1,2),key)
def dent(a,z):
 "Bumper dents: angle from the front in degrees, height, half width, half height, depth."
 d=0*a
 for A0,Z0,w,h,k in((28,560,78,95,7.5),(-105,430,70,80,5.),(150,740,74,90,4.5)):
  s=(np.degrees(a)+90-A0+180)%360-180;d=d+k*np.exp(-(np.radians(s)*119/w)**2-((z-Z0)/h)**2)
 return d
#      radius, height, levels that keep it
SIDE=[(118.6,0,3),(118.6,200,1),(119,430,1),(118,560,1),(120.6,740,0),(118.6,905,0),(119.6,1232,3),(118.4,1238,0)]
B=np.radians([54.4,43.5,32.5,21.5,10.5]);TOP=[(118.4,1238,0),(115.6,1240.4,1),(113.6,1239.6,0)]+[(139*np.sin(b),1303-139+139*np.cos(b)-2*(b*6)/6,l) for b,l in zip(B,(1,0,3,1,3))]
def model():
 k=(1,1.005,1.022,1.035)[lod]
 with part('post'):
  q=np.array([(r,z) for r,z,_ in SIDE],float);R,Z=q[:,:1]*np.ones(M+1),q[:,1:]*np.ones(M+1);R=(R-(dent(Q[None]*np.ones_like(R),Z) if lod<2 else 0))*k;P=np.stack([R*np.cos(Q),R*np.sin(Q),Z],-1)
  uv=np.stack(np.meshgrid((Q-Q[0])*119,q[:,1]),-1);r=[i for i,s in enumerate(SIDE) if s[2]>=lod]
  if lod==0:r=list(range(len(SIDE)))
  for h in(0,24):lay(f'side{h}','post',P,uv,r,[h+i for i in HALF[lod]])
  q=np.array([(r,z) for r,z,_ in TOP],float);r=[i for i,s in enumerate(TOP) if s[2]>=lod]
  if lod:q[0]=SIDE[-2][:2];r=[0]+[i for i in r if i>0]
  c=[*HALF[lod],*[24+i for i in HALF[lod]][1:]];X,Y=q[:,:1]*k*np.cos(Q),q[:,:1]*k*np.sin(Q);U0=np.stack([X,Y],-1);P=np.stack([X,Y,q[:,1:]*np.ones(M+1)],-1);o=U0.reshape(-1,2).min(0)
  lay('dome','post',P,U0,r,c);c=c[:-1];add(P[-1][c],[tuple(range(len(c)))],U0[-1][c]-o,cur['share']+'/dome')
  X,Y=118.6*k*np.cos(Q),118.6*k*np.sin(Q);e=np.stack([X,-Y],-1)[c];key=island('foot',240*k,240*k,'post','u',.4,M0);add(np.stack([X,Y,0*X],-1)[c][::-1],[tuple(range(len(c)))],e[::-1]+118.6*k,key)
