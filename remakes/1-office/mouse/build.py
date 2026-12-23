"""Mouse geometry. Every visible panel is its own piece with a rolled edge and a wall behind it, as moulded. Real millimetres."""
import sys,json,math,numpy as np
from pathlib import Path
from math import pi,cos,sin,radians
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D))
import form as q
from mathutils.geometry import delaunay_2d_cdt
from mathutils import Vector
DUMP=None
BITS=(60.,60.)
class Mesh:
 """Pieces with their own normals. n None means shade by angle."""
 def __init__(s):s.tag='';s.v=[];s.n=[];s.f=[];s.uv=[];s.m=[];s.c=0
 def add(s,v,f,uv,mat,n=None):
  """v (k,3), f list of index tuples, uv (k,2) per vertex."""
  v=np.asarray(v,float);s.v.append(v);s.n.append(np.zeros_like(v) if n is None else np.asarray(n,float));uv=np.asarray(uv,float)
  if s.tag:PIECES[lod][s.tag]+=sum(len(t)-2 for t in f)
  for t in f:s.f.append(tuple(int(i)+s.c for i in t));s.uv.append(uv[list(t)]);s.m.append(mat)
  s.c+=len(v)
PIECES={}
def start(l):
 global lod,hi,mid,G;lod=l;hi=l==0;mid=l<3;G=Mesh()
def tag(n):G.tag=n;PIECES.setdefault(lod,{}).setdefault(n,0)
def inside(p,poly):
 x,y=p[:,0],p[:,1];c=np.zeros(len(p),bool);b=np.roll(poly,1,0)
 for(x1,y1),(x2,y2) in zip(poly,b):
  if y1!=y2:c^=((y1>y)!=(y2>y))&(x<(x2-x1)*(y-y1)/(y2-y1)+x1)
 return c
def edge_dist(p,polys):
 d=np.full(len(p),9e9)
 for poly in polys:
  a=poly;b=np.roll(poly,-1,0);e=b-a;L=(e*e).sum(1)+1e-12
  for i in range(len(a)):
   t=np.clip(((p-a[i])@e[i])/L[i],0,1);d=np.minimum(d,np.hypot(*(p-a[i]-t[:,None]*e[i]).T))
 return d
TOL=[.02,.10,.35,.5];TOLP=TOL
def simplify(poly,step):
 """Fewest points that stay within TOL of the outline. Real corners are kept, no piece is longer than step."""
 poly=np.asarray(poly,float);poly=poly[np.hypot(*(poly-np.roll(poly,1,0)).T)>1e-5];a=poly-np.roll(poly,1,0);b=np.roll(poly,-1,0)-poly;t=np.degrees(np.abs(np.arctan2(a[:,0]*b[:,1]-a[:,1]*b[:,0],(a*b).sum(1))))
 k=np.nonzero(t>28)[0];k=k if len(k) else np.array([0]);out=[]
 for n,i in enumerate(k):
  j=k[(n+1)%len(k)];j=j if j>i else j+len(poly);run=poly[np.arange(i,j+1)%len(poly)];p=0;s=np.r_[0,np.cumsum(np.hypot(*np.diff(run,axis=0).T))]
  while p<len(run)-1:
   out.append(run[p]);best=p+1
   for e in range(p+2,len(run)):
    if s[e]-s[p]>step:break
    d=run[e]-run[p];q=run[p+1:e]-run[p];l=max(1e-9,np.hypot(*d))
    if np.abs(q[:,0]*d[1]-q[:,1]*d[0]).max()/l>TOL[lod]:break
    best=e
   if len(run)-1-best<3 and s[-1]-s[best]<.25*(s[best]-s[p]):best=len(run)-1
   p=best
 return np.array(out)
def simplify_old(poly,step):
 """Resample a closed outline, keeping real corners."""
 poly=np.asarray(poly,float);keep=np.hypot(*(poly-np.roll(poly,1,0)).T)>1e-5;poly=poly[keep];a=poly-np.roll(poly,1,0);b=np.roll(poly,-1,0)-poly;t=np.degrees(np.abs(np.arctan2(a[:,0]*b[:,1]-a[:,1]*b[:,0],(a*b).sum(1))));out=[];acc=0;turn=0
 for i in range(len(poly)):
  acc+=np.hypot(*a[i]);turn+=t[i]
  if t[i]>28 or acc>=step or turn>TURN[lod]:
   if out and acc<step*.28 and t[i]<=28:continue
   out.append(poly[i]);acc=0;turn=0
 return np.array(out)
TURN=[11,20,28,45]
def signed(p):x,y=np.asarray(p).T;return .5*np.sum(x*np.roll(y,-1)-np.roll(x,-1)*y)
def fill(polys,step,extra=(),fine=None):
 """Triangles over outlines (first outer, rest holes) with an even scatter of points inside. Returns points and faces; outline points come first."""
 pts=np.concatenate(polys);E=[];o=0
 for p in polys:E+=[(o+i,o+(i+1)%len(p)) for i in range(len(p))];o+=len(p)
 lo,up=polys[0].min(0),polys[0].max(0);add=[]
 if step:
  h=step*.866;rows=np.arange(lo[1]+h/2,up[1],h);g=np.concatenate([np.stack([np.arange(lo[0]+(i%2)*step/2,up[0],step),np.full(len(np.arange(lo[0]+(i%2)*step/2,up[0],step)),y)],-1) for i,y in enumerate(rows)])
  if fine: # closer points only where the surface bends: fine is (step, test)
   s2,test=fine;h2=s2*.866;f_=np.concatenate([np.stack([np.arange(lo[0]+(i%2)*s2/2,up[0],s2),np.full(len(np.arange(lo[0]+(i%2)*s2/2,up[0],s2)),y)],-1) for i,y in enumerate(np.arange(lo[1]+h2/2,up[1],h2))]);f_=f_[test(f_)]
   g=g[~test(g)];g=np.concatenate([g[np.min(np.hypot(g[:,None,0]-f_[None,:,0],g[:,None,1]-f_[None,:,1]),1)>s2*.8],f_])
  if len(extra):g=np.concatenate([g[np.min([np.hypot(*(g-e).T) for e in extra],0)>(fine[0] if fine else step)*.55],np.asarray(extra)])
  k=inside(g,polys[0])
  for p in polys[1:]:k&=~inside(g,p)
  g=g[k];lim=np.full(len(g),(fine[0] if fine else step)*.5)
  if len(extra):
   ex={tuple(np.round(e,6)) for e in np.asarray(extra)};lim=np.array([.35 if tuple(np.round(a,6)) in ex else (fine[0] if fine else step)*.5 for a in g])
  g=g[edge_dist(g,polys)>lim];add=g
 P=np.concatenate([pts,add]) if len(add) else pts
 if DUMP is not None:DUMP.append(polys)
 v,_,f,ov,_,_=delaunay_2d_cdt([Vector(a) for a in P],E,[],0,1e-6);v=np.array([tuple(a) for a in v]);
 if len(v)!=len(P):print('CROSSED',len(v),len(P),v[len(P):][:4].tolist())
 f=np.array([list(t) for t in f]);c=v[f].mean(1);k=inside(c,polys[0])
 for p in polys[1:]:k&=~inside(c,p)
 f=f[k];s=v[f];a=(s[:,1,0]-s[:,0,0])*(s[:,2,1]-s[:,0,1])-(s[:,1,1]-s[:,0,1])*(s[:,2,0]-s[:,0,0]);f[a<0]=f[a<0][:,::-1];return v,f[abs(a)>1e-7]
flat_=None
def panel(mat,outline,surf,step,uvname,r=.4,deep=2.2,flip=False,extra=(),holes=(),nrm=None,rolls=None,edge=None,fine=None):
 """One moulded panel cut from a surface. outline and holes in map coordinates, on the cut line. flip for the underside."""
 polys=[simplify(p,edge or step) if len(p)>8 else np.asarray(p,float) for p in [outline,*holes]]
 polys[0]=polys[0] if signed(polys[0])>0 else polys[0][::-1]
 for i in range(1,len(polys)):polys[i]=polys[i] if signed(polys[i])<0 else polys[i][::-1]
 N=nrm or (lambda a:q.normal(a,surf))
 if not mid:r=0
 inner=[];rows=[]
 for p in polys:
  X=surf(p);n=N(p);a=X-np.roll(X,1,0);b=np.roll(X,-1,0)-X;sg=-1 if flip else 1
  un=lambda t:t/np.maximum(np.linalg.norm(t,axis=1,keepdims=True),1e-9)
  da,db=[un(np.cross(n,un(t)))*sg for t in(a,b)];m=da+db;m=un(m)/np.maximum(.45,(un(m)*da).sum(1))[:,None]
  if r:
   e=.05;pj=p*.994 if surf is not flat_ else p;Ju=(surf(pj+[e,0])-surf(pj-[e,0]))/(2*e);Jv=(surf(pj+[0,e])-surf(pj-[0,e]))/(2*e)
   # outline sits on the rim of the map, where one-sided steps are needed
   Jr=np.stack([Ju,Jv],-1);want=m*r;dq=np.stack([np.linalg.lstsq(j,w,rcond=None)[0] for j,w in zip(Jr,want)]);l=np.hypot(*dq.T)[:,None];dq=dq*np.minimum(1,r*2.2/np.maximum(l,1e-9));pi_=p+dq
  else:pi_=p
  inner.append(pi_);rows.append((X,n,m,p))
 v,f=fill(inner,step,extra,fine);P=surf(v);nn=N(v)
 if flip:f=f[:,::-1]
 G.add(P,f,q.uv(uvname,v),mat,nn)
 o=0
 for (X,n,m,p),pi_ in zip(rows,inner):
  k=len(p);ring=[(P[o:o+k],nn[o:o+k],pi_)];o+=k;um=m/np.maximum(np.linalg.norm(m,axis=1,keepdims=True),1e-9)
  if mid:
   for t in((30,60,90) if hi else (90,)):a=radians(t);ring.append((X+m*r*(1-sin(a))-n*r*(1-cos(a)),n*cos(a)-um*sin(a),pi_+(p-pi_)*(t/90)))
   out=(p-pi_)/np.maximum(np.hypot(*(p-pi_).T)[:,None],1e-6);ring.append((X-n*deep,-um,p+out*min(deep,1.4)))
  V=np.concatenate([a[0] for a in ring]);Q=np.concatenate([a[2] for a in ring]);M=np.concatenate([a[1] for a in ring]);fs=[]
  for j in range(len(ring)-1):
   for i in range(k):
    a,b=j*k+i,j*k+(i+1)%k;t=(a,a+k,b+k,b);fs.append(t[::-1] if flip else t)
  if len(ring)>1:G.add(V,fs,q.uv(uvname,Q),mat,M)
def tube(rows,uvs,mat,caps=(False,False),capuv=None):
 """Rings of equal length joined into a skin, shaded by angle. Rows run so that their normal points outward."""
 k=len(rows[0]);V=np.concatenate(rows);U=np.concatenate([np.asarray(u,float) for u in uvs]);kk=len(uvs[0]);f=[]
 closed=kk==k
 for j in range(len(rows)-1):
  for i in range(k):
   a,b=j*k+i,j*k+(i+1)%k;ids=(a,b,b+k,a+k);ua,ub=j*kk+i,j*kk+((i+1)%k if closed else i+1);G_face(V[list(ids)],U[[ua,ub,ub+kk,ua+kk]],mat)
 for e,row in((0,rows[0][::-1]),(1,rows[-1])):
  if caps[e]:c=np.asarray(row);G_face(c,(capuv(c) if capuv else np.zeros((len(c),2))),mat)
def tubes(rows,mat,u0,v0,width,caps=(False,False),capuv=None,size=BITS,taper=False):
 """Tube whose texture follows the real distance along the skin. width: texture width in mm of a full turn."""
 R_=np.array([np.asarray(a) for a in rows]);g=np.r_[0,np.cumsum(np.linalg.norm(np.diff(R_,axis=0),axis=2).mean(1))];n=len(rows[0]);t=np.arange(n+1)/n;U=[]
 for a,d in zip(R_,g):
  w=width if not taper else np.linalg.norm(np.roll(a,-1,0)-a,axis=1).sum();U.append(np.stack([(u0+width/2+(t-.5)*w)/size[0],np.full(n+1,(v0+d)/size[1])],-1))
 tube(rows,U,mat,caps,capuv);return g
def G_face(P,U,mat):G.add(P,[tuple(range(len(P)))],U,mat)
circ=lambda r,n,z,x=0,y=0,s=1:np.array([(x+r*cos(2*pi*i/n*s),y+r*sin(2*pi*i/n*s),z) for i in range(n)])
def plate(mat,polys,z,fn,up=True,step=0):
 """Flat face at height z between outlines."""
 P=[np.asarray(p,float) for p in polys];P[0]=P[0] if signed(P[0])>0 else P[0][::-1];v,f=fill(P,step)
 G.add(np.c_[v,np.full(len(v),z)],f if up else f[:,::-1],fn(v),mat,np.tile([0,0,1. if up else -1.],(len(v),1)))
def wallz(mat,poly,z0,z1,uv0,uv1,out=True):
 """Upright wall along a closed outline. out: seen from outside of the outline."""
 p=np.asarray(poly,float);p=p if (signed(p)>0)==out else p[::-1];k=len(p)
 a=np.c_[p,np.full(k,z0)];b=np.c_[p,np.full(k,z1)]
 u0,u1=uv0(p),uv1(p)
 for i in range(k):
  j=(i+1)%k;G_face(np.array([a[i],a[j],b[j],b[i]]) if z1>z0 else np.array([a[j],a[i],b[i],b[j]]),np.array([u0[i],u0[j],u1[j],u1[i]] if z1>z0 else [u0[j],u0[i],u1[i],u1[j]]),mat)
def rrect(x,y,w,h,r,n):
 return np.array([(x+i*(w/2-r)+r*cos((k+j/n)*pi/2),y+l*(h/2-r)+r*sin((k+j/n)*pi/2)) for k,(i,l) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))) for j in range(n+1)])
# ---- atlas for the small parts, 60 mm square: name -> centre of a planar patch
BIT=60.
def bit(cx,cy,s=1.):return lambda p:np.stack([(cx+np.asarray(p)[:,0]*s)/BIT,(cy+np.asarray(p)[:,1]*s)/BIT],-1)
def case():
 """Palm shell and two buttons."""
 st=[6.4,8.6,13.,14.5][lod];ed=[3.4,5.6,10.,13.][lod];roll=lambda p:(lambda a:(a>.45)&(a<.97))(np.hypot(p[:,0],p[:,1])/(q.K*q.R(np.arctan2(p[:,1],p[:,0]))));bend=([3.6,5.6,10.][lod],roll) if lod<3 else None;g=q.SEAM if mid else 0;c=q.CENT if mid else 0;TOP=1.
 fine=np.linspace(-1,1,401)
 # the seam across the case, one line each for palm (s=-1) and buttons (s=+1)
 def cross(s):
  xs=np.linspace(-31.0,31.0,241);Q=np.stack([xs*1.2,q.seam(xs)*1.2],-1)
  # walk out from the middle so every solve starts beside the last
  out={};
  for side in(1,-1):
   z=q.solve([[0,q.seam(0)*1.2+s*g]],[[0,q.seam(0)+s*g]]);x=0.;pts=[z[0]]
   while True:
    x+=side*.35;w=[[x,q.seam(x)+s*g]];z2=q.solve(z+(z-pts[-2] if len(pts)>1 else 0),w);a=np.hypot(*z2[0])/(q.K*q.R(np.arctan2(z2[0,1],z2[0,0])))
    if a>=.985 or abs(q.F(z2,0)[0,0]-x)>.02:break
    pts.append(z2[0]);z=z2
   # finish down the side: find the bearing where the case reaches the seam plane
   f=math.atan2(pts[-1][1],pts[-1][0]);a0=np.hypot(*pts[-1])/(q.K*float(q.R(f)))
   for a in np.linspace(a0,1,6)[1:]:
    for _ in range(40):
     h=1e-4;fn=lambda t:(lambda P:P[1]-q.seam(P[0])-s*g)(q.F(q.rim(t,a),0));e=fn(f);d=(fn(f+h)-e)/h;f-=np.clip(e/d,-.05,.05)
    pts.append(q.rim(f,a))
   out[side]=pts
  return np.array(out[-1][::-1]+out[1][1:])
 low,high=cross(-1),cross(1)
 fa=lambda p:math.atan2(p[1],p[0])
 # palm: seam from left to right, then round the back
 a,b=fa(low[-1]),fa(low[0]);b2=b-2*pi if b>a else b
 tag('Palm shell');back=q.rim(np.linspace(a,b2,400)[1:-1]);panel('Shell',np.concatenate([low,back]),q.F,st,'Shell',edge=ed,fine=bend)
 # buttons
 ftop=13.2;nx=3.5
 yc=np.linspace(q.seam(0)+g+.02,60,400)
 def centre(s,y0,y1,n):
  y=np.linspace(y0,y1,n);z=np.stack([np.full(n,s*c),y*1.25],-1);return q.solve(z,np.stack([np.full(n,s*c),y],-1))
 slot=q.SLOT
 n=[24,10,5,1][lod]
 for s in(1,-1):
  tag('Right button' if s>0 else 'Left button');T=high[len(high)//2] if c==0 else None
  half_=[p for p in high if (q.F(p,0)[0]*s)>=max(c,1e-3)+.03];half_=np.array(half_)
  if s==1:half_=half_[np.argsort(q.F(half_,0)[:,0])] if False else half_
  order=half_ if s==1 else half_[::-1]              # from the middle outwards
  y0=float(q.seam(c)+g);start_=centre(s,y0,y0+.01,1)
  if mid:
   w,h=slot;a=[(s*(w/2)*sin(t),q.WY-h/2+w/2-(w/2)*cos(t)) for t in np.linspace(math.asin(c/(w/2)),pi/2,n+1)]+[(s*(w/2)*cos(t),q.WY+h/2-w/2+(w/2)*sin(t)) for t in np.linspace(0,pi/2-math.asin(c/(w/2)),n+1)]
   a=np.array(a);mid_=q.solve(a*1.2,a);l1=centre(s,y0,a[0][1],30)[:-1]
   # down the front to the cable notch: x held, height falling
   yb=a[-1][1];ys=np.linspace(yb,49.4,60);l2=q.solve(np.stack([np.full(60,s*c),ys*1.35],-1),np.stack([np.full(60,s*c),ys],-1));e=q.F(l2,0);l2=l2[(e[:,2]>ftop+.4)&(abs(e[:,0]-s*c)<.004)&(abs(e[:,1]-ys)<.01)]
   d=l2[-1];pts=[d]
   for z in np.linspace(q.F(d,0)[2],ftop,6)[1:]:d=q.solve([d],[[s*c,z]],(0,2))[0];pts.append(d)
   l2=np.concatenate([l2[1:],pts[1:]])
   top=[]
   for x in np.linspace(c,nx,5)[1:]:d=q.solve([d],[[s*x,ftop]],(0,2))[0];top.append(d)
   side=[];f0=None
   for z in np.linspace(ftop,q.ZP+.35,7)[1:]:d=q.solve([d],[[s*nx,z]],(0,2))[0];side.append(d)
   f1=fa(side[-1]);
   path=[l1,mid_,l2,np.array(top),np.array(side)]
  else:
   ys=np.linspace(y0,49.6,60);l=q.solve(np.stack([np.zeros(60),ys*1.3],-1),np.stack([np.zeros(60),ys],-1));f1=pi/2;l=l[np.hypot(*l.T)<q.K*float(q.R(pi/2))*.99];path=[l]
  f2=fa(order[-1])
  if f2<0:f2+=2*pi
  round_=q.rim(np.linspace(f1,f2,200)[1 if mid else 0:-1]);poly=np.concatenate(path+[round_,order[::-1]])
  ex=[]
  if hi:
   v=np.linspace(-.95,.95,24);w=8.9*(1-v*v)**.85
   for k in(.93,1.07):
    p=np.stack([s*(w*k+(k>1)*.15),q.DY+q.DL*v],-1);p=p[abs(p[:,0])>.9];ex.append(q.solve(p*1.25,p))
   ex=np.concatenate(ex)
  panel('Keys',poly,q.F if mid else (lambda a:q.F(a,False)),st,'Keys',extra=ex,deep=2.2,edge=ed,fine=bend)
 return
def tray():
 """Lower case: walls and the underside with everything sunk into it."""
 m=[80,40,22,14][lod];f=np.linspace(-pi,pi,1441);xy=np.stack([np.cos(f),np.sin(f)],-1)*(q.R(f)-.5*q.inset(f))[:,None];e=np.diff(xy,axis=0);turn=np.abs(np.diff(np.unwrap(np.arctan2(e[:,1],e[:,0]))));s_=np.r_[0,np.cumsum(np.r_[turn,turn[-1]]/(2*pi)+.6*np.hypot(*e.T)/np.hypot(*e.T).sum())];f=np.interp(np.linspace(0,s_[-1],m,endpoint=False),s_,f) # points follow the bend of the outline
 tag('Tray');rows=[0,.12,.27,.46,.7,1.] if hi else [0,.3,.65,1] if lod<2 else [0,.5,1]
 # cable notch in the front of the tray
 R=[q.wall(f,b) for b in rows];U=[q.wall_map(f,b) for b in rows]
 if mid:R[-1]=R[-1]-[0,0,.18] # room for the buttons to go down
 nrm=lambda f_,b:(lambda a,c:np.cross(a,c)/np.linalg.norm(np.cross(a,c),axis=-1,keepdims=True))(q.wall(f_+1e-3,b)-q.wall(f_-1e-3,b),q.wall(f_,min(1,b+.01))-q.wall(f_,max(0,b-.01)))
 V=np.concatenate(R);N=np.concatenate([nrm(f,b) for b in rows]);Q=np.concatenate(U);fs=[]
 for j in range(len(rows)-1):
  for i in range(m):fs.append((j*m+i,j*m+(i+1)%m,(j+1)*m+(i+1)%m,(j+1)*m+i))
 G.add(V,fs,q.uv('Tray',Q),'Tray',N)
 if mid:
  # lip of the tray going in under the top case, with its own small round
  n=N[-m:];n=n*[1,1,0];n/=np.linalg.norm(n,axis=1,keepdims=True);a=R[-1];r=.28;L=[a,a+[0,0,r*.7]-n*r*.3,a+[0,0,r]-n*r,a+[0,0,r-1.1]-n*1.9];qq=U[-1];o=qq/np.hypot(*qq.T)[:,None];M=[n,(n+[0,0,1])*.707,np.tile([0,0,1.],(m,1)),np.tile([0,0,1.],(m,1))]
  J=[0,1,2,3] if hi else [0,2,3] if lod<2 else [0,3];G.add(np.concatenate([L[j] for j in J]),[(j*m+i,j*m+(i+1)%m,(j+1)*m+(i+1)%m,(j+1)*m+i) for j in range(len(J)-1) for i in range(m)],q.uv('Tray',np.concatenate([qq+o*(0,.2,.4,1.4)[j] for j in J])),'Tray',np.concatenate([M[j] for j in J]))
 ident=lambda p:q.uv('Tray',np.asarray(p)[:,:2]*[1,1]);rim_=q.floor_rim(f);cx,cy,cr=q.RING
 nc=[36,20,12,8][lod];C=lambda x,y,r,k:circ(r,k,0,x,y)[:,:2]
 holes=[]
 if lod<3:holes=[C(cx,cy,cr+.3,nc)]
 if hi:holes+=[C(x,y,r+.35,16) for x,y,r in q.FEET]
 if mid:holes+=[C(q.SCREW[0],q.SCREW[1],q.SCREW[2],[16,10,6][lod])]
 lab=label_outline([5,3,1][lod]) if mid else None
 if mid:holes.append(lab)
 plate('Tray',[rim_]+holes,q.ZF,ident,False)
 z=q.ZF
 if lod==3: # flat stand-ins on the one closed face: ball, feet and screw keep their place and colour
  tag('Ball');x,y=cx,cy;c=circ(q.BALL[3],8,z-.12,x,y,-1);G_face(c,bit(14,14)(c-[x,y,0]),'Parts')
  for i,(x,y,r) in enumerate(q.FEET):tag('Foot');c=circ(r,6,z-.12,x,y,-1);G_face(c,bit(8+13*i,48)(c-[x,y,0]),'Parts')
  x,y,r=q.SCREW;tag('Screw');c=circ(r,5,z-.12,x,y,-1);G_face(c,np.zeros((5,2)),'Ink');return
 if mid:
  # sunken legend panel with a sloped edge
  c0=np.array([q.LABEL[0],q.LABEL[1]]);tag('Legend panel');inn=label_outline([5,3,1][lod],.35);k=len(lab);a=np.c_[lab,np.full(k,z)];b=np.c_[inn,np.full(k,z+.32)]
  for i in range(k):j=(i+1)%k;P=np.array([a[i],a[j],b[j],b[i]]);P=P if np.cross(P[1]-P[0],P[2]-P[0])[2]<0 else P[::-1];G_face(P,ident(P),'Tray')
  plate('Tray',[inn],z+.32,ident,False)
 # ring: clear gap, rolled rim, face, ball opening
 K=nc
 def lathe(prof,mat='Tray',cx=cx,cy=cy,k=K,out=1):
  # out 1 unfolds the wall outward from its first ring, -1 inward from its first ring, 2 inward so that it ends on its last ring
  rows=[circ(r,k,zz,cx,cy) for r,zz in prof];p=np.array(prof);g=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]
  ur=p[0,0]+out*g if abs(out)==1 else p[-1,0]+(g[-1]-g);tube(rows,[ident(circ(max(.05,a),k,0,cx,cy)) for a in ur],mat)
 BR=q.BALL[3];E=cr-.05
 tag('Retaining ring')
 if mid:
  if hi:lathe([(cr+.3,z),(cr+.24,z+1.5)]);lathe([(cr+.24,z+1.5),(cr-.1,z+1.5)],out=-1);lathe([(cr-.1,z+1.5),(cr-.06,z+.3),(cr-.3,z)],out=2)
  else:lathe([(cr+.3,z),(cr+.1,z+1.2)]);lathe([(cr+.1,z+1.2),(cr-.3,z)],out=2)
  sect(cx,cy,z,cr-.3,BR+1.1,ident)
  lathe([(BR+1.1,z),(BR+.5,z+.12),(BR+.15,z+.5),(BR,z+1.3),(BR+.05,z+2.6)] if hi else [(BR+1.1,z),(BR,z+.7),(BR,z+2.2)],out=-1)
 else:
  plate('Tray',[circ(cr+.3,nc,0,cx,cy)[:,:2],circ(BR,nc,0,cx,cy)[:,:2]],z,ident,False)
 # ball: rests on the pad, so its lowest point is height 0
 tag('Ball');b=q.BALL[2];n=[24,14,8][lod];top=[56,56,60][lod];an=np.radians([[10,24,40,56],[14,34,56],[26,60]][lod]);bu=lambda r:bit(14,14,1)(circ(r,n,0))
 row=[circ(b*sin(a),n,b-b*cos(a),cx,cy,-1) for a in an[::-1]];uu=[bit(14,14)(circ(b*a*.75,n,0,0,0,-1)) for a in an[::-1]]
 tube(row,uu,'Parts',(False,True),lambda c:bit(14,14)((c-[cx,cy,0])*[-1,1,1] if 0 else c-[cx,cy,0]))
 tag('Ball well')
 if mid:
  # dark shaft behind the ball so nothing is see-through
  lathe([(BR+.05,z+2.6),(BR+3.6,z+3.2),(BR+3.8,z+12)],'Ink')
 # feet: polyethylene discs in their glue recesses
 for i,(x,y,r) in enumerate(q.FEET):
  tag('Foot');k=[16,12,8][lod];U_=bit(8+13*i,48)
  if hi:
   lathe([(r+.35,z),(r+.3,z+.3)],cx=x,cy=y,k=k);plate('Tray',[circ(r+.3,k,0,x,y)[:,:2]],z+.3,ident,False)
  rr=[(r,z+.25),(r-.05,.16),(r-.35,0)] if hi else [(r,z+.02),(r-.2,0)]
  rows=[circ(a,k,zz,x,y,-1) for a,zz in rr];tube(rows,[U_(circ(a+zz*.8,k,0,0,0,-1)) for a,zz in rr],'Parts',(False,True),lambda c,x=x,y=y,U_=U_:U_(c[:,:2]-[x,y]))
 if hi:
  tag('Screw');x,y,r=q.SCREW;lathe([(r,z),(r-.25,z+.25),(r-.3,z+3.4)],cx=x,cy=y,k=16);plate('Ink',[circ(r-.3,16,0,x,y)[:,:2]],z+3.4,lambda p:np.zeros((len(p),2)),False);screwhead(x,y,z+3.3,2.6)
 elif mid: # the sunk screw with its cross
  k=[16,10,6][lod];tag('Screw');x,y,r=q.SCREW;lathe([(r,z),(r-.05,z+1.6)],'Ink',cx=x,cy=y,k=k);plate('Metal',[circ(r-.05,k,0,x,y)[:,:2]],z+1.6,lambda c:bit(54,54)((np.asarray(c)[:,:2]-[x,y])*.9),False)
  a,b=.36,1.4;c=np.array([(b,-a),(b,a),(a,a),(a,b),(-a,b),(-a,a),(-b,a),(-b,-a),(-a,-a),(-a,-b),(a,-b),(a,-a)])*[1,1]+[x,y];plate('Ink',[c],z+1.55,lambda p:np.zeros((len(p),2)),False)
def label_outline(n,k=0):
 """Rounded panel whose rear edge bows round the ball ring, as on the photographed underside."""
 x,y,w,h,r=q.LABEL;w-=2*k;h-=2*k;r=max(.4,r-k);p=rrect(x,y,w,h,r,n);cx,cy,cr=q.RING;rr=cr+1.9+k;out=[]
 lowy=y-h/2;hit=math.sqrt(max(0,rr*rr-(lowy-cy)**2))
 for a in p:
  out.append(tuple(a))
  if abs(a[0]-(x-w/2+r))<1e-6 and abs(a[1]-lowy)<1e-6 and hit>0:
   t0=math.atan2(lowy-cy,-hit);t1=math.atan2(lowy-cy,hit);m=[10,6,3,1][lod];out+=[(cx+rr*cos(t),cy+rr*sin(t)) for t in np.linspace(t0,t1,m+1)]
 return np.array(out)
def sect(cx,cy,z,ro,ri,ident):
 """Face of the retaining ring: two plain sectors, two sunk ribbed ones front and back."""
 A=radians(41);n=[10,6,4][lod];ro2,ri2=ro-1.0,ri+1.0
 full=lambda r:circ(r,[36,20,12][lod],0,cx,cy)[:,:2]
 holes=[]
 for c in(pi/2,-pi/2):
  a=np.linspace(c-A,c+A,n);holes.append(np.r_[np.stack([cx+ro2*np.cos(a),cy+ro2*np.sin(a)],-1),np.stack([cx+ri2*np.cos(a[::-1]),cy+ri2*np.sin(a[::-1])],-1)])
 plate('Tray',[full(ro),full(ri)]+holes,z,ident,False)
 for h in holes:
  k=len(h);d=.2;a=np.c_[h,np.full(k,z)];b=np.c_[h,np.full(k,z+d)]
  for i in range(k):
   j=(i+1)%k;P=np.array([a[i],a[j],b[j],b[i]]);e=h[j]-h[i];nn=np.array([-e[1],e[0]]);m=(h[i]+h[j])/2+nn*1e-3/np.hypot(*nn);v=np.cross(P[1]-P[0],P[2]-P[0])[:2]@nn
   if (v>0)!=inside(m[None],h)[0]:P=P[::-1]
   c_=h.mean(0);Q=P.copy();up_=P[:,2]>z+.1;o_=(-nn/np.hypot(*nn))*(1 if inside(m[None],h)[0] else -1);Q[up_,:2]+=o_*.4;G_face(P,ident(Q),'Tray')
  plate('Tray',[h],z+d,ident,False)
def screwhead(x,y,z,r):
 """Pan head with a cut cross, facing down."""
 k=14;U=bit(54,54);u=lambda c:U(np.asarray(c)[:,:2]-[x,y]);rows=[circ(a,k,zz,x,y,-1) for a,zz in((r,z),(r,z-.5),(r*.86,z-1.15),(r*.62,z-1.45))]
 tube(rows,[u(circ(a,k,0,x,y,-1)) for a in(r+.5,r,r*.86,r*.62)],'Metal')
 a,b=r*.12,r*.5;c=np.array([(b,-a),(b,a),(a,a),(a,b),(-a,b),(-a,a),(-b,a),(-b,-a),(-a,-a),(-a,-b),(a,-b),(a,-a)])+[x,y]
 zt=z-1.45;plate('Metal',[circ(r*.62,k,0,x,y)[:,:2],c],zt,u,False);inn=[x,y]+(c-[x,y])*.6
 for i in range(12):
  j=(i+1)%12;P=np.array([(*c[i],zt),(*c[j],zt),(*inn[j],zt+1.),(*inn[i],zt+1.)]);G_face(P[::-1] if np.cross(P[1]-P[0],P[2]-P[0])@(np.array([x,y,zt])-P.mean(0))<0 else P,u(P),'Metal')
 plate('Metal',[inn],zt+1.,u,False)
def wheel():
 """Rubber tyre with cross ribs, as drawn on the original, on its hub."""
 tag('Scroll wheel');R,W=q.WR,q.WW;n=[28,12,8,5][lod]*2;ribs=28
 prof=[(-W/2,R-3.4),(-W/2,R-1.5),(-W/2+.5,R-.6),(-W/2+1.4,R-.14),(-W/6,R),(W/6,R),(W/2-1.4,R-.14),(W/2-.5,R-.6),(W/2,R-1.5),(W/2,R-3.4)] if hi else [(-W/2,R-3.4),(-W/2,R-1.9),(-W/2+1.2,R-.42),(-W/7,R),(W/7,R),(W/2-1.2,R-.42),(W/2,R-1.9),(W/2,R-3.4)] if lod<2 else [(-W/2,R-3.4),(-W/2,R-1.4),(-W/5,R),(W/5,R),(W/2,R-1.4),(W/2,R-3.4)] if mid else [(-W/2,R-1.4),(-W/4,R),(W/4,R),(W/2,R-1.4)]
 # map: across the tread and round it. Tread band 0..78.5 mm round is folded into three 26.2 mm rows
 th=[];
 if hi:
  for i in range(ribs):
   p=2*pi/ribs;th+=[(i*p,0),(i*p+p*.56,0),(i*p+p*.66,.42),(i*p+p*.9,.42)]
 else:th=[(2*pi*i/n,0) for i in range(n)]
 s=np.r_[0,np.cumsum(np.hypot(*np.diff(np.array(prof),axis=0).T))]
 for i in range(len(th)):
  (a,d),(b,e)=th[i],th[(i+1)%len(th)];b=b if b>a else b+2*pi
  if (a%pi>.02 or 1) and not visible(a,b):continue
  row=lambda t,dd:[(x,q.WY+(r-(dd if 1<k<len(prof)-2 and mid else 0))*cos(t),q.WZ+(r-(dd if 1<k<len(prof)-2 and mid else 0))*sin(t)) for k,(x,r) in enumerate(prof)]
  A,B=np.array(row(a,d)),np.array(row(b,e))
  for k in range(len(prof)-1):
   U=lambda t,ss:np.array([(30+ss)/BIT,(1.5+(t%pi)*R)/BIT]);UV_=lambda d,e:(b-a)*R
   G_face(np.array([A[k],B[k],B[k+1],A[k+1]]),np.array([U(a,s[k]),U(a,s[k])+[0,UV_(d,e)/BIT],U(a,s[k+1])+[0,UV_(d,e)/BIT],U(a,s[k+1])]),'Parts')
def hub():
 """Plain moulded disc on each side, set back inside the rim of the tyre so nothing shows through. The tyre keeps its shape."""
 tag('Wheel hub');R,W=q.WR,q.WW;k=[24,24,16,10][lod];U=lambda c:np.stack([(52+(c[:,1]-q.WY)*.7)/BIT,(36.3+(c[:,2]-q.WZ)*.7)/BIT],-1);r=R-3.4 if mid else R-1.4;d=.5 if mid else .02
 for s in(1,-1):
  t=2*pi*np.arange(k)/k*s;P=lambda r,x:np.stack([np.full(k,x),q.WY+r*np.cos(t),q.WZ+r*np.sin(t)],-1);X=s*(W/2-d);rim=P(r+(.05 if mid else 0),X)
  if mid: # short step from the tyre's rim back to the disc
   o=P(r,s*W/2);b=P(r,X)
   for i in range(k):
    j=(i+1)%k;F_=np.array([o[i],o[j],b[j],b[i]]);G_face(F_ if np.cross(F_[1]-F_[0],F_[2]-F_[0])@(np.array([0,q.WY,q.WZ])-F_.mean(0))>0 else F_[::-1],U(F_) if np.cross(F_[1]-F_[0],F_[2]-F_[0])@(np.array([0,q.WY,q.WZ])-F_.mean(0))>0 else U(F_)[::-1],'Parts')
   c=b
  else:c=P(r,X)
  if lod==3:c=c[c[:,1]>q.WY-.9*r] # only the part above the shell
  G_face(c if np.cross(c[1]-c[0],c[2]-c[0])[0]*s>0 else c[::-1],U(c) if np.cross(c[1]-c[0],c[2]-c[0])[0]*s>0 else U(c)[::-1],'Parts')
def visible(a,b):return .12<((a+b)/2)%(2*pi)<pi-.12
def liner():
 """Black inner skin just under the panels, with the wheel well, so gaps end in darkness instead of open air."""
 if not mid:return
 tag('Inner skin');m=[24,18,12][lod];rows=[.985,.9,.75,.5,.25] ;V=[];sl=[]
 def S(p):return q.F(p,False)-q.normal(p)*3.2
 f=np.linspace(-pi,pi,m,endpoint=False)
 slot=rrect(0,q.WY,q.SLOT[0]+1.4,q.SLOT[1]+1.4,1,2);qs=q.solve(slot*1.25,slot);v,fc=fill([q.rim(f,.985),qs if signed(qs)<0 else qs[::-1]],18)
 G.add(S(v),fc,np.zeros((len(v),2)),'Ink')
 P=S(qs);k=len(P)
 for i in range(k):
  j=(i+1)%k;a,b=P[i],P[j];w=np.array([a,b,[*b[:2],12],[*a[:2],12]]);c=np.array([0,q.WY,20.]);G_face(w if np.cross(w[1]-w[0],w[2]-w[0])@(c-w.mean(0))>0 else w[::-1],np.zeros((4,2)),'Ink')
 plate('Ink',[slot],12,lambda p:np.zeros((len(p),2)))
def grommet():
 """Cable exit: a small square collar in the notch, then a tapered sleeve. LEAD is where the cable meets it."""
 tag('Cable sleeve');z=10.4;y0=float(q.R(pi/2));U=lambda c,s:None
 n=[4,2,1,1][lod];sec=lambda w,h,r,y,zz=z:np.array([(a,y,zz+b) for a,b in rrect(0,0,w,h,r,n)])[::-1]
 rows=[sec(4.6,3.,.6,y0-3),sec(4.6,3.,.6,y0-1.3),sec(6.2,4.9,.9,y0-1.),sec(6.2,4.9,.9,y0+.9),sec(5.6,4.3,1.1,y0+1.4),sec(5.4,5.2,2.3,y0+1.5),sec(5.2,5.2,2.5,y0+2.6),sec(4.9,4.9,2.4,y0+3.7),sec(4.6,4.6,2.25,y0+4.0)] if mid else [sec(6,5,1,y0-3),sec(5,5,1.6,y0+4.0)]
 if lod==2:rows=[rows[i] for i in(0,1,2,3,5,8)]
 tubes(rows,'Parts',43.2,2.,16.,(False,True),lambda c:np.stack([(50+c[:,0])/BIT,(22+c[:,2]-z)/BIT],-1),BITS,True) # one scale along the skin, steps included
CORD=4.4                    # lead diameter at world size
LEADAT=(0,50.4+4.0,10.4)    # where the lead starts, pointing +Y
