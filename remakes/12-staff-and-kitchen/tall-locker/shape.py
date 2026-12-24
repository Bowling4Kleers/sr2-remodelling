"""Two-door steel locker of the prison staff room. Millimetres, front toward -y, ground at z 0. Outer sizes are the old model's."""
PIECE=1200
HX,YF,YR,HT=547.6,-289.5,330.5,2183.3 # half width, front face of the frame, rear, height
DOORS=((-508.,-16.),(17.,510.)) # left and right edge of each door
Z0,Z1=29.,2153.;YD=-306. # doors: lower and upper edge, front face
LZ=[1916.+52*i for i in range(4)]+[118.+52*i for i in range(4)] # lower lip of the louvers
def box(nm,kind,x0,x1,z0,z1,rows,front=1.,back=1.,R=3.):
 "Upright box from rounded outlines, rows are (inset, y) from front to rear; both ends get their own flat picture."
 cx,cz=(x0+x1)/2,(z0+z1)/2;o=lambda i:ring(x1-x0-2*i,z1-z0-2*i,max(R-i,.4),(3,1,1,1)[lod]) if lod<2 else ring(x1-x0-2*i,z1-z0-2*i,.001,1)
 P=np.array([np.stack([cx+q[:,0],q[:,0]*0+y,cz+q[:,1]],1) for i,y in rows for q in[o(i)]])
 if nm!='c':r,c=sheet(nm+'_s',kind,P,grain='u',tol=.8,even=True)
 else: # four sides, each its own flat picture from corner to corner, the same places at every level
  r,c=thin(P,TOL[lod]*.8),thin(P.transpose(1,0,2),TOL[lod]*.8);G=P[np.ix_(r,c)][:,:-1];m=G.shape[1];mid=G[len(r)//2]
  K=sorted(int(np.argmax(a_*mid[:,0]+b_*mid[:,2])) for a_ in(-1,1) for b_ in(-1,1))
  for j in range(4):
   i=[q%m for q in range(K[j],K[(j+1)%4]+(m if j>2 else 0)+1)];H=G[:,i];mm=H[len(r)//2];t=unit(mm[-1]-mm[0]);k=np.abs(t).argmax()
   u=np.concatenate([[0],np.linalg.norm(np.diff(mm,axis=0),axis=1).cumsum()]);v=np.concatenate([[0],np.linalg.norm(np.diff(H,axis=0),axis=2).mean(1).cumsum()]);sheet(f"c_{'x' if k==0 else 'z'}{'p' if t[k]>0 else 'n'}",kind,H,tol=.0001,rows=range(len(r)),flat=np.stack(np.meshgrid(u,v),-1),grain='u')
 for n_,k,d in(('f',0,front),('b',-1,back)):
  if d:q=P[k][c[:-1]];poly(nm+'_'+n_,kind,q,np.stack([q[:,0]-cx,q[:,2]-cz],1),dens=d)
def bend(r,y,s=1):n=(4,2)[min(lod,1)];return [(r-r*sin(a),y+s*(r-r*cos(a))) for a in np.linspace(0,pi/2,n)]
def louver(x,z):
 "Pocket pushed out of the door: smooth slope above, run-out ends, open straight lip below."
 W,H,D=98.,30.,8.;nz=(7,4,2,2)[lod];t=np.linspace(0,1,(8,3,2,2)[lod]);u=np.r_[-1+t*26/98,(1-t*26/98)[::-1]];v=np.linspace(0,1,nz)
 e=lambda a:np.sin(np.clip((1-np.abs(a))*W/26.,0,1)*pi/2);P=np.array([[(x+W*a,YD+.25-(D*e(a)*np.cos(v_*pi/2)**.8 if v_<1 else 0),z+H*v_*e(a)) for a in u] for v_ in v])
 sheet('l','door',P,tol=.35 if lod<2 else .001,dens=1.4,least=(3,5) if lod<2 else (2,4))
 lip=P[0];poly('e','dark',lip,lip[:,:2]-lip[:,:2].min(0),dens=1.4) # dark opening under the lip
def model():
 far=lod>1
 o=0.
 with part('case'):box('c','case',-HX-o,HX+o,0.,HT+o,(bend(3.,YF)+[(0,327.5)]+bend(3.,YR,-1)[::-1][1:]) if lod<2 else [(0,YF),(0,YR)],1.,.55)
 for i,(a,b) in enumerate(DOORS):
  with part(f'door{i}'):box('d','door',a,b,Z0,Z1,bend(3.,YD)+[(0,YF+.6),(3.,YF+.6)] if lod<2 else [(0,YD),(0,YF+.6)],1.15,0)
  if 1:
   for j,z in enumerate(LZ):
    with part(f'louver{i}{j}',3,share='louver'):louver((a+b)/2-3,z)
  # pull: flat bar bent to a C, as high and deep as the old one
  x=b-81.5;z=1057.
  path=[(x,YD-2.6,z+t) for t in(-104,-84)]+[(x,YD-23.,z-70),(x,YD-26.4,z-62),(x,YD-26.4,z+62),(x,YD-23.,z+70)]+[(x,YD-2.6,z+t) for t in(84,104)]
  if lod<1:
   w=np.array(path);q=[w[0]]
   for k in range(1,7):
    if k in(1,3,4,6) or 1:
     A_,B_,C_=w[k-1],w[k],w[k+1];r=min(5.,.45*np.linalg.norm(A_-B_),.45*np.linalg.norm(C_-B_));s_,e_=B_+unit(A_-B_)*r,B_+unit(C_-B_)*r;q+=[(1-t)**2*s_+2*t*(1-t)*B_+t*t*e_ for t in(0,.33,.67,1.)]
   path=q+[w[7]]
  elif lod>1:path=[path[k] for k in(0,1,3,4,6,7)] if lod<3 else [path[k] for k in(1,3,4,6)]
  with part(f'pull{i}',share='pull'):along('p','steel',np.asarray(rounded([(-6.5,-3),(6.5,-3),(6.5,3),(-6.5,3)],[2.2]*4,2),float) if lod<1 else np.array([(-6.5,-3),(6.5,-3),(6.5,3),(-6.5,3),(-6.5,-3)],float),path,(1,0,0),tol=.5 if lod<2 else .1,dens=1.6)
  if lod<3:
   for t in(-95,95):
    with part(f'screw{i}{t}',2,share='screw'):turn('s','steel',([(4.,-.5),(4.,1.),(2.8,2.2),(0,2.6)] if lod<1 else [(4.,-.5),(4.,1.),(0,2.6)]),Fr((x,YD-5.4,z+t),(1,0,0),(0,0,1)),12,tol=.7,dens=1.6)
  if lod<3:
   for k,z in enumerate((330.,1090.,1850.)):
    with part(f'hinge{i}{k}',2,share='hinge'):turn('h','hinge',[(0,0),(3.7,0),(4.6,.8),(4.6,61.2),(3.7,62.),(0,62.)] if lod<1 else [(0,0),(4.6,0),(4.6,62.),(0,62.)],Fr((a-4.2,YF-3.4,z)),12,tol=.8,dens=1.4)
