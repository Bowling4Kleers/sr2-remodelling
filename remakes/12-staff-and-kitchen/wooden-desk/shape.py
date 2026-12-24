"""Steel double pedestal desk of the prison staff room, wood laminate top with a dark band. Millimetres, drawers toward -y, floor at z 0. Outer sizes, drawer rows, label frames and latches sit where the old model has them; pulls and frames follow photos of steel filing cabinets."""
PIECE=3000
XA,XB,YF,YR=589.,1195.,-438.,438. # pedestal from the middle: inner and outer side; front of the drawers, rear
TW,TD,Z0T,Z1T=2476.,952.,851.,882. # top
YC=YF+6. # front of the case behind the drawer fronts
DR=((634.,835.,785.),(409.,610.,553.),(14.,383.,299.)) # drawer fronts: lower and upper edge, middle of the label frame
def box(nm,kind,x0,x1,z0,z1,rows,front=1.,back=1.,R=3.,top=True,dens=1.):
 "Upright box from rounded outlines, rows are (inset, y) from front to rear; every side is its own flat picture, the same places at every level."
 cx,cz=(x0+x1)/2,(z0+z1)/2;o=lambda i:ring(x1-x0-2*i,z1-z0-2*i,max(R-i,.4),(3,1,1,1)[lod]) if lod<2 else ring(x1-x0-2*i,z1-z0-2*i,.001,1)
 P=np.array([np.stack([cx+q[:,0],q[:,0]*0+y,cz+q[:,1]],1) for i,y in rows for q in[o(i)]]);r,c=thin(P,TOL[lod]*.8),thin(P.transpose(1,0,2),TOL[lod]*.8);G=P[np.ix_(r,c)][:,:-1];m=G.shape[1];mid=G[len(r)//2]
 K=sorted(int(np.argmax(a_*mid[:,0]+b_*mid[:,2])) for a_ in(-1,1) for b_ in(-1,1))
 for j in range(4):
  i=[q%m for q in range(K[j],K[(j+1)%4]+(m if j>2 else 0)+1)];H=G[:,i];mm=H[len(r)//2];t=unit(mm[-1]-mm[0]);k=np.abs(t).argmax()
  if k==0 and mm[:,2].mean()>cz and not top:continue
  u=np.concatenate([[0],np.linalg.norm(np.diff(mm,axis=0),axis=1).cumsum()]);v=np.concatenate([[0],np.linalg.norm(np.diff(H,axis=0),axis=2).mean(1).cumsum()]);low=k==0 and mm[:,2].mean()<cz
  sheet(f"{nm}_{'x' if k==0 else 'z'}{'p' if t[k]>0 else 'n'}",kind,H,tol=.0001,rows=range(len(r)),flat=np.stack(np.meshgrid(u,v),-1),grain='u',dens=dens*(.4 if low and not top else 1.))
 for n_,k,d in(('f',0,front),('b',-1,back)):
  if d:q=P[k][c[:-1]];poly(nm+'_'+n_,kind,q,np.stack([q[:,0]-cx,q[:,2]-cz],1),dens=d)
def bend(r,y,s=1):return [(r-r*sin(a),y+s*(r-r*cos(a))) for a in np.linspace(0,pi/2,(4,2)[min(lod,1)])]
def loop(i,z,r=7.):
 q=ring(TW-2*i,TD-2*i,max(r-i,.6),(4,2,1,1)[lod]) if lod<2 else ring(TW-2*i,TD-2*i,.001,1);return np.stack([q[:,0],q[:,1],q[:,0]*0+z],1)
def top():
 with part('band'):
  R=[(26,Z0T),(7,Z0T),(4,Z0T+2.),(0,Z0T+21),(0,Z1T-4),(1.2,Z1T-1.1),(4,Z1T),(22,Z1T)] if lod<1 else [(26,Z0T),(6,Z0T),(0,Z0T+21),(0,Z1T-3),(3,Z1T),(22,Z1T)] if lod<2 else [(26,Z0T),(5,Z0T),(0,Z0T+21),(0,Z1T),(22,Z1T)] if lod<3 else [(26,Z0T),(2,Z0T),(0,Z1T),(22,Z1T)]
  e=[k for k,(i,z) in enumerate(R) if z==Z1T][-2];P=np.array([loop(i,z) for i,z in R])
  sheet('edge','band',P[1:e+1],tol=.01,rows=range(e),even=True,grain='u',dens=1.1)
  G=P[:,:-1];m=G.shape[1];K=sorted(int(np.argmax(a*G[0,:,0]+b*G[0,:,1])) for a in(-1,1) for b in(-1,1)) # rim and lower face: four strips, cut at the corners
  for j in range(4):
   i=[q%m for q in range(K[j],K[(j+1)%4]+(m if j>2 else 0)+1)];t=G[0,i[-1]]-G[0,i[0]];k=int(np.abs(t).argmax());nm_='xy'[k]+'pn'[int(t[k]<0)]
   for n_,H,f_,d in(('rim',G[e:][:,i],1,1.1),('low',G[:2][:,i],-1,.4)):sheet(n_+nm_,'band',H,tol=.0001,rows=(0,1),flat=H[...,:2]*A(f_,1),dens=d,grain='u')
 with part('board'):
  a,b=P[-1][:-1],P[0][:-1];q=lambda v:np.array([p for j,p in enumerate(v) if np.linalg.norm(p-v[j-1])>.2]);a,b=q(a),q(b);poly('lam','wood',a,a[:,:2],dens=1.25);poly('under','board',b[::-1],b[::-1][:,:2]*A(-1,1),dens=.4)
def frame(x,z,s):
 "Pressed label frame with a card in it."
 f=Fr((x,YF,z),(1,0,0),(0,0,1));o=lambda i:(ring(105-2*i,55-2*i,max(5-i,1.),(3,1,1,1)[lod]) if lod<2 else ring(105-2*i,55-2*i,.001,1));at=lambda i,h:f(o(i)[:,0],o(i)[:,1],h);H=2.6;C=(.35,.35,.35,H)[lod] # far levels: face slopes to the card (2) or rises from the drawer (3), no walls
 if lod<3:sheet('o','alu',np.array([at(0,-.3),at(0,H-.8),at(.8,H)] if lod<1 else [at(0,-.3),at(0,H)]),tol=.01,rows=range(3 if lod<1 else 2),even=True,grain='u',dens=2.)
 i0=.8 if lod<1 else 0.;sheet('f','alu',np.array([at(i0,H if lod<3 else -.3),at(9.,H if lod<2 else C)]),tol=.01,rows=(0,1),flat=np.array([o(i0),o(9.)]),dens=2.)
 if lod<2:sheet('i','alu',np.array([at(9.,H),at(9.,.35)]),tol=.01,rows=(0,1),even=True,grain='u',dens=2.)
 q=o(9.)[:-1];q=np.array([p for j,p in enumerate(q) if np.linalg.norm(p-q[j-1])>.2]);poly('card','card',f(q[:,0],q[:,1],C),q,dens=2.2)
def pull(x,z):
 "Flat strap bent to a shallow C."
 pa=[(-62,2.4),(-47,2.4),(-37,20.),(-30,23.6),(30,23.6),(37,20.),(47,2.4),(62,2.4)];w=[np.array([x+a,YF-b,z]) for a,b in pa]
 if lod<1:
  q=[w[0]]
  for k in range(1,7):
   r=min(6.,.42*np.linalg.norm(w[k]-w[k-1]),.42*np.linalg.norm(w[k+1]-w[k]));s_,e_=w[k]+unit(w[k-1]-w[k])*r,w[k]+unit(w[k+1]-w[k])*r;q+=[(1-t)**2*s_+2*t*(1-t)*w[k]+t*t*e_ for t in(0,.5,1.)]
  w=q+[w[7]]
 elif lod>1:w=[w[k] for k in((1,3,4,6) if lod<3 else (1,6))]
 sec=np.asarray(rounded([(-9,-2.4),(9,-2.4),(9,2.4),(-9,2.4)],[1.8]*4,2),float) if lod<1 else square([(-9,-2.4),(9,-2.4),(9,2.4),(-9,2.4)]);along('p','alu',sec,[tuple(q) for q in w],(0,0,1),tol=.5 if lod<2 else .1,dens=1.8,caps=lod<2)
def pedestal(k,s):
 a,b=sorted((s*XA,s*XB));side='lr'[k]
 with part('case'+side):box('c','case',a,b,0.,Z0T+1.5,(bend(3.,YC)+[(0,YR-3.)]+bend(3.,YR,-1)[::-1][1:]) if lod<2 else [(0,YC),(0,YR)],1.,1.,top=False)
 for j,(z0,z1,zl) in enumerate(DR):
  i=k*3+j;m=(a+b)/2-s*0.;x=m-1.5*s
  with part(f'drawer{i}'):box('d','front',a+24.,b-24.,z0,z1,bend(2.6,YF)+[(0,YC+.6)] if lod<2 else [(0,YF),(0,YC+.6)],1.,0,R=4.)
  with part(f'frame{i}'):frame(x,zl,s)
  with part(f'pull{i}',share='pull'):pull(x,zl-68.)
  if lod<3:
   with part(f'latch{i}',share='latch'):
    f=Fr((x+s*97.,YF-0.,zl-89.),(1,0,0),(0,0,1));plate('k','alu',np.asarray(rounded([(-11,-11),(11,-11),(11,11),(-11,11)],[3.]*4,3 if lod<1 else 1),float) if lod<2 else square([(-11,-11),(11,-11),(11,11),(-11,11)]),4.4,f.at(0,0,-.3),1.4,dens=1.8)
def knee():
 with part('knee'):
  L=[(YC,Z0T+1.5),(YC,702.),(YR-3.,702.),(YR-3.,Z0T+1.5)]
  P=np.array([[(x,y,z) for x in(-XA-2,XA+2)] for y,z in L]);sheet('kf','case',P[:2],tol=.01,rows=(0,1),grain='u',even=True,dens=.8);sheet('kb','case',P[1:3],tol=.01,rows=(0,1),grain='u',even=True,dens=.5);sheet('kr','case',P[2:],tol=.01,rows=(0,1),grain='u',even=True)
 with part('middrawer'):box('d','front',-568.,568.,712.,842.,bend(2.6,YF)+[(0,YC+.6)] if lod<2 else [(0,YF),(0,YC+.6)],1.,0,R=4.)
 f=Fr((0,YF,814.),(1,0,0),(0,0,1))
 with part('midpull'): # folded strip, gripped from below
  S=[(-.3,13.),(8.,13.),(12.4,10.6),(14.,6.),(14.,-13.),(11.8,-13.),(11.8,-1.),(-.3,-1.)];U=(range(8),(0,1,3,4,7),(0,1,3,4,7),(0,2,4,7))[lod]
  P=np.array([[f(x,v,h) for x in(-107.5,107.5)] for h,v in S]);sheet('s','alu',P,tol=.01,rows=U,grain='u',dens=1.6)
  for s in(-1,1):q=np.array(S,float)[list(U)][::-s];poly('e'+'ab'[s>0],'alu',np.array([f(s*107.5,v,h) for h,v in q]),q*A(s,1),dens=1.6)
 with part('lock',2):turn('l','alu',[(13.,-.4),(13.,2.6),(11.6,3.8),(9.4,3.8),(8.8,2.8),(0,2.8)] if lod<1 else [(13.,-.4),(13.,3.),(0,3.)],f.at(190.,-4.,0),20,tol=.6,dens=2.2)
def model():
 top();pedestal(0,-1);pedestal(1,1);knee()
