"""Closed head steel drum. Millimetres, standing on z 0. Height, width, hoop heights and the plug are the old model's (a drum 1.2 times life size); rims, plugs and hoops follow the photos."""
M=72;Q=np.linspace(0,2*pi,M+1)-pi/2 # starts at the front
def lay(name,kind,P,uv,r,c,dens=1.):
 "Grid of points with given flat places; keeps rows r and columns c."
 r,c=list(r),list(c);uv=uv[r[0]:r[-1]+1,c[0]:c[-1]+1];P=P[r[0]:r[-1]+1,c[0]:c[-1]+1];r=[i-r[0] for i in r];c=[i-c[0] for i in c]
 uv=uv-uv.reshape(-1,2).min(0);w=len(c);key=island(name,*uv.reshape(-1,2).max(0),kind,'u',dens,M0);i=np.ix_(r,c)
 add(P[i].reshape(-1,3),[(a*w+b,a*w+b+1,a*w+w+b+1,a*w+w+b) for a in range(len(r)-1) for b in range(w-1)],uv[i].reshape(-1,2),key)
def dent(a,z):
 "Pushed in places: angle in degrees from the front, height, half width in mm, half height, depth."
 d=0*a
 for A0,Z0,w,h,k in((118,430,150,120,9.),(-150,170,130,90,7.),(-60,735,120,80,5.)):
  s=(np.degrees(a)+90-A0+180)%360-180;d=d+k*np.exp(-(np.radians(s)*350/w)**2-((z-Z0)/h)**2)
 return d
HOOP=[(-26,0),(-19,2.2),(-11,8.),(-4,11.6),(4,11.6),(11,8.),(19,2.2),(26,0)]
#      radius, height, levels that keep it
LOW=[(344.5,16,3),(344.8,6.5,0),(346.3,2.3,1),(348.7,0,0),(351.3,0,3),(353.7,2.3,0),(355.3,6.5,1),(354.8,11.5,0),(352,15.5,0),(347.5,18.5,2)]
MID=[(349.8,142,0)]+[(347.5+k,287+d,2 if abs(d)==4 and d<0 else 1 if abs(d) in(26,11) else 0) for d,k in HOOP]+[(350.2,435,0)]+[(347.5+k,582+d,2 if abs(d)==4 and d<0 else 1 if abs(d) in(26,11) else 0) for d,k in HOOP]+[(350.,742,0)]
SIDE=LOW+MID+[(r,895-z,l) for r,z,l in LOW[::-1]]
HEAD=[(344.5,16,3),(338,16.5,0),(322,15.5,0),(314,12.5,0),(306,15.5,0),(200,17.5,0)]
HALF=(range(0,37),range(0,37,2),range(0,37,6),(0,7,14,22,29,36)) # steps of half the round, per level
def side():
 q=np.array([(r,z) for r,z,_ in SIDE],float);R,Z=q[:,:1]*np.ones(M+1),q[:,1:]*np.ones(M+1)
 k=(1,1.004,1.012,1.012)[lod];D=np.where((R>340)&(Z>30)&(Z<865),dent(Q[None]*np.ones_like(R),Z),0) if lod<2 else 0*R;R=(R-D)*k;P=np.stack([R*np.cos(Q),R*np.sin(Q),Z],-1)
 v=np.concatenate([[0],np.linalg.norm(np.diff(q,axis=0),axis=1).cumsum()]);uv=np.stack(np.meshgrid((Q-Q[0])*350,v),-1);r=[i for i,s in enumerate(SIDE) if s[2]>=lod]
 for h in(0,36):lay(f'wall{h}','drum',P,uv,r,[h+i for i in HALF[lod]])
def head(name,up):
 q=np.array([(r,z) for r,z,_ in HEAD],float);k=(1,1.004,1.012,1.012)[lod];X,Y=q[:,:1]*k*np.cos(Q),q[:,:1]*k*np.sin(Q);Z=q[:,1:]*np.ones(M+1);P=np.stack([X,Y,895-Z if up else Z],-1)
 r=[i for i,s in enumerate(HEAD) if s[2]>=lod and(up or s[2]>0 or i==len(HEAD)-1)];c=[*HALF[lod],*[36+i for i in HALF[lod]][1:]];o=np.stack([X,Y],-1).reshape(-1,2).min(0);lay(name,'drum',P,np.stack([X,Y],-1),r,c)
 c=list(c)[:-1];j=r[-1];add(P[j][c],[tuple(range(len(c)))],np.stack([X,Y],-1)[j][c]-o,cur['share']+'/'+name)
def plug(name,x,y,r,turned):
 f=Fr((x,y,878.4),(1,0,0),(0,1,0)).at(0,0,0,turned)
 with part(name,3):turn('ring','steel',[(r+5,-1),(r+4,6),(r-2,7.5),(r-5,6),(r-6,2.5),(0,2.5)],f,n=32)
 for i in(0,1):
  with part(f'{name}lug{i}',0):
   a=r-9;w=r*.11;L=[(-a,-w),(a,-w),(a,w),(-a,w),(-a,-w)];plate('lug','steel',L,4.6 if i else 4.4,f.at(0,0,2.,90*i),.8)
def model():
 with part('drum'):side();head('top',True);head('foot',False)
 plug('large',0,-247,43,20);plug('small',12,262,21,50)
