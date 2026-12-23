"""Cloth mouse pad, real millimetres, user at -Y. Size and sloped edge from the original SR2 mesh (246.6 x 179 x 5.56), layers from photos: knit cloth rolled over a black sponge rubber base."""
import json,math,numpy as np
from pathlib import Path
from math import pi,cos,sin,radians
D=Path(__file__).resolve().parent
HX,HY,R=123.3,89.6,22.
CLOTH=(256.,192.) # mm covered by both maps
class Mesh:
 def __init__(s):s.v=[];s.n=[];s.f=[];s.uv=[];s.m=[];s.c=0
 def add(s,v,f,uv,mat):
  v=np.asarray(v,float);s.v.append(v);s.n.append(np.zeros_like(v));uv=np.asarray(uv,float)
  for t in f:s.f.append(tuple(int(i)+s.c for i in t));s.uv.append(uv[list(t)]);s.m.append(mat)
  s.c+=len(v)
def start(l):
 global lod,G;lod=l;G=Mesh()
SEG=[8,3,1,0]                                              # pieces per round corner
TOPS=[(-80,),(-84,),(),()]                      # extra points on the far edge, where the corner starts to curl
LEFT=[(38,),(25,),(),()]               # and on the left edge, which is no longer flat
def loop(i):
 """Rounded rectangle, i mm inside the widest outline. Points and outward normals, counterclockwise. Points sit only on the round corners and where an edge really bends."""
 r=max(R-i,2.);a,b=HX-i-r,HY-i-r;P=[];N=[];n=SEG[lod]
 for q,(sx,sy) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
  if not n:P.append((sx*(a+.8*r),sy*(b+.8*r)));N.append((sx*.7071,sy*.7071)) # farthest level: a plain corner
  for t in range(n+1 if n else 0):
   f=q*pi/2+t/n*pi/2;d=0. if n>1 else .28*r*(1 if t else -1) # a one piece corner is cut half way between inside and outside of the curve
   g=2/(1+cos(pi/4/n)) if 0<t<n else 1.;P.append((sx*a+r*g*cos(f)-d*sin(f)*-1*(1 if n==1 else 0),sy*b+r*g*sin(f)+d*cos(f)*-1*(1 if n==1 else 0)));N.append((cos(f),sin(f)))
  e=np.array([(0,1),(-1,0),(0,-1),(1,0)][q],float)
  for v in (TOPS[lod] if q==0 else LEFT[lod] if q==1 else ()):P.append((v,b+r) if q==0 else (-a-r,v) if q==1 else (v,-b-r));N.append(tuple(e))
 return np.array(P),np.array(N)
def warp(p):
 """The far left corner has curled up and the left edge is no longer flat."""
 x,y=p[:,0],p[:,1];t=np.clip((-x*.707+y*.707-112)/29,0,1.4);e=np.clip((-x-98)/25,0,1.2)
 return 2.7*t**2+.45*e**2*np.maximum(0,np.sin(y/21.+.5))
def lean(p,n):
 """Tilt normals n with the curl."""
 e=.05;g=np.stack([(warp(p+[e,0])-warp(p-[e,0]))/(2*e),(warp(p+[0,e])-warp(p-[0,e]))/(2*e)],-1);o=np.c_[n[:,:2]-g*n[:,2:],n[:,2]];return o/np.linalg.norm(o,axis=1)[:,None]
def rings(prof,mat,up):
 """prof: inset, z, starting at the rim of the flat face. The texture runs outward by true length, so it is never stretched on the slope."""
 d=np.diff(np.array(prof,float),axis=0);sg=np.stack([d[:,1],d[:,0]],-1);sg=np.stack([sg[:,0]*-up,-sg[:,1]*up],-1);sg/=np.linalg.norm(sg,axis=1)[:,None];sg=np.vstack([[0,up],sg])  # outward and upward part of each band's normal
 def nor(k,j):
  """Normal at ring k for band j. Bends under 60 degrees are shaded round, sharper ones stay an edge."""
  o=k if j==k+1 else k+1
  if o>=len(sg) or k==0 and up<0:return sg[j]
  if sg[j]@sg[o]<.5:return sg[j]
  v=sg[j]+sg[o] if k else sg[0];return v/np.linalg.norm(v)
 L=[];s=0.
 for k,(i,z) in enumerate(prof):
  if k:s+=math.hypot(i-prof[k-1][0],z-prof[k-1][1])
  p,nn=loop(i);q=loop(prof[0][0]-s)[0]
  L.append((p,z,q/CLOTH+.5,nn))
 m=len(L[0][0])
 for k in range(len(prof)-1):
  V=[];U=[];N=[]
  for r in(k,k+1):p,z,u,nn=L[r];V.append(np.c_[p,z+warp(p)]);U.append(u);w=nor(r,k+1);N.append(lean(p,np.c_[nn*w[0],np.full(m,w[1])]))
  F=[(j,m+j,m+(j+1)%m,(j+1)%m) if up>0 else (j,(j+1)%m,m+(j+1)%m,m+j) for j in range(m)];G.add(np.concatenate(V),F,np.concatenate(U),mat);G.n[-1]=np.concatenate(N)
 flat(L[0][0],prof[0][1],mat,up)
def flat(rim,z,mat,up):
 """The flat face. Corners step down to fewer points a little way in, and only the curled corner has points inside."""
 from mathutils.geometry import delaunay_2d_cdt
 P=[];A=[(4,45,86),(),(),()][lod]
 for q in (1,): # only the curled corner bends
  c=((1,1),(-1,1),(-1,-1),(1,-1))[q];P+=[(c[0]*(HX-R)+8*cos(radians(q*90+f)),c[1]*(HY-R)+8*sin(radians(q*90+f))) for f in A]
 if lod==0:P+=[(-93,57)]
 n=len(rim);v,_,f,*_=delaunay_2d_cdt([tuple(p) for p in np.vstack([rim]+([np.array(P)] if P else []))],[(j,(j+1)%n) for j in range(n)],[],1,1e-6);v=np.array([tuple(a) for a in v])
 f=[t if (np.cross(v[t[1]]-v[t[0]],v[t[2]]-v[t[0]])>0)==(up>0) else t[::-1] for t in map(tuple,f)]
 G.add(np.c_[v,z+warp(v)],f,v/CLOTH+.5,mat);G.n[-1]=lean(v,np.tile([0,0,float(up)],(len(v),1)))
TOP=[[(5.6,5.56),(2.7,4.75),(.95,2.95),(1.5,2.75)],[(5.6,5.5),(2.2,4.4),(.95,2.85)],[(4.6,5.4),(.9,2.9)],[]]
LOW=[[(.8,0),(.25,.5),(1.5,2.75)],[(.6,0),(.95,2.85)],[(.5,0),(.9,2.9)],[(.5,0),(1.6,5.35)]]
def pad():
 if lod<3:rings(TOP[lod],'Cloth',1)
 else:flat(loop(LOW[3][-1][0])[0],LOW[3][-1][1],'Cloth',1)
 rings(LOW[lod],'Sponge',-1)
