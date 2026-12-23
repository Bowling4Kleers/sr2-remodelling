"""Keyboard geometry in real millimetres. Unique faces are laid out as flat charts so every texel can be painted from its place on the object."""
import bpy,json,random
from math import cos,sin,pi,radians,degrees,tan
from contextlib import contextmanager
from mathutils import Vector as V,Matrix as M
from mathutils.geometry import tessellate_polygon
import layout as L
ATLAS={'Case':4096,'Keys':4096};GRAIN={'Putty':150.,'Rubber':60.,'Grip':40.,'Brass':30.,'Ink':80.,'Lens':40.,'Cord':120.}
def start(level,saved=None):
 global lod,hi,mid,v,f,m,uv,ch,frame,charts,tag,scale,plan,flat,steep,tags
 tags=[];flat=None;steep=False;lod=level;hi=level==0;mid=level<2;v=[];f=[];m=[];uv=[];ch=[];frame=M.Identity(4);charts={};tag='x';scale=1.;plan=saved
@contextmanager
def at(pos=(0,0,0),tilt=0,yaw=0,roll=0):
 global frame
 old=frame;frame=frame@M.Translation(pos)@M.Rotation(radians(yaw),4,'Z')@M.Rotation(radians(tilt),4,'X')@M.Rotation(radians(roll),4,'Y');yield;frame=old
@contextmanager
def onto(name):
 '''Every face looking along local up shares one flat chart, since none of them cover each other.'''
 global flat
 old=flat;flat=name;yield;flat=old
@contextmanager
def part(name,size=1.):
 global tag,scale
 old=tag,scale;tag=name;scale=size;yield;tag,scale=old
@contextmanager
def walls():
 '''Bevels and walls of an opening: only nearly level faces join the flat chart, so a round corner keeps the same paint as the straight sides.'''
 global steep
 old=steep;steep=True;yield;steep=old
def point(p):v.append(frame@V(p));return len(v)-1
def normal(ids):
 n=V((0,0,0))
 for i in range(len(ids)):a,b=v[ids[i-1]],v[ids[i]];n+=a.cross(b)
 return n.normalized()
def face(ids,mat):
 ids=list(ids);n=normal(ids);R=frame.to_3x3();l=R.inverted()@n;a=max(range(3),key=lambda i:abs(l[i])*(1.02 if i==2 else 1));a=max((0,1),key=lambda i:abs(l[i])) if steep and a==2 and abs(l[2])<.9 else a;s=1 if l[a]>0 else -1
 sc=1. if flat and a==2 and s>0 else scale;tg=flat if flat and a==2 and s>0 else tag
 # flat projection onto the nearest axis plane, seen from outside
 e=[V((0,s,0)),V((-s,0,0)),V((s,0,0))][a];g=[V((0,0,1)),V((0,0,1)),V((0,1,0))][a];e=R@e;g=R@g;q=[(e.dot(v[i])*sc,g.dot(v[i])*sc) for i in ids]
 f.append(ids);m.append(mat);tags.append(tag)
 if mat in ATLAS:
  k=f'{mat}|{tg}|{"xyz"[a]}{"+" if s>0 else "-"}'
  c=charts.setdefault(k,[1e9,1e9,-1e9,-1e9])
  for a_,b in q:c[0]=min(c[0],a_);c[1]=min(c[1],b);c[2]=max(c[2],a_);c[3]=max(c[3],b)
  uv.append(q);ch.append(k)
 else:uv.append([(a_/GRAIN[mat],b/GRAIN[mat]) for a_,b in q]);ch.append(None)
def stitch(lo,up,mat,skip=()):
 """Wall between two loops of equal length. lo runs counter-clockwise seen from outside above."""
 n=len(lo)
 for j in range(n):
  if j in skip:continue
  a,b=lo[j-1],lo[j];c,d=up[j],up[j-1];ids=[i for i in (a,b,c,d)]
  if (v[a]-v[b]).length<1e-6:ids=[b,c,d]
  elif (v[c]-v[d]).length<1e-6:ids=[a,b,c]
  face(ids,mat)
def gather(lo,up,mat,n,extra):
 '''Wall from a loop with two points per corner up to a finer one: n segments per corner, extra points on the sides after each corner.'''
 M=[]
 for c in range(4):M+=[2*c+(2*i>n) for i in range(n+1)]+[2*c+1 if 2*i+1<extra[c] else (2*c+2)%8 for i in range(extra[c])]
 for j in range(len(up)):
  a,b=M[j-1],M[j];face([lo[a],lo[b],up[j],up[j-1]] if a!=b else [lo[a],up[j],up[j-1]],mat)
def rr(x0,x1,y0,y1,r,n,south=(),east=(),north=(),west=()):
 """Rounded rectangle, counter-clockwise from the south east corner, with extra points on its sides."""
 o=[]
 for cx,cy,a0,extra in ((x1-r,y0+r,-90,[(x1,y) for y in east]),(x1-r,y1-r,0,[(x,y1) for x in north]),(x0+r,y1-r,90,[(x0,y) for y in west]),(x0+r,y0+r,180,[(x,y0) for x in south])):
  o+=[(cx+r*cos(radians(a0+90*i/max(1,n))),cy+r*sin(radians(a0+90*i/max(1,n)))) for i in range(n+1)] if n and r else [(cx+(r if a0 in(-90,0) else -r),cy+(r if a0 in(0,90) else -r))]
  o+=extra
 return o
def fill(mat,outer,idx,holes=()):
 """Flat face in the local plane with openings. Returns the vertex loops of the openings, counter-clockwise."""
 up=frame.to_3x3()@V((0,0,1));loops=[list(outer)]+[list(h)[::-1] for h in holes];pts=sum(loops,[]);z=(frame.inverted()@v[idx[0]]).z
 ids=[list(idx)]+[[point((*p,z)) for p in l] for l in loops[1:]];flat=sum(ids,[])
 for t in tessellate_polygon([[V((*p,0)) for p in l] for l in loops]):
  a,b,c=[pts[i] for i in t];w=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
  if abs(w)>1e-6:face([flat[i] for i in (t if w>0 else t[::-1])],mat)
 return [l[::-1] for l in ids[1:]]
def inset(p,b):
 o=[]
 for i in range(len(p)):
  a,c,n=[V((*p[k],0)) for k in (i-1,i,(i+1)%len(p))];d=(c-a).normalized();e=(n-c).normalized();s=V((-d.y,d.x,0));t=V((-e.y,e.x,0));q=c+(s+t)/max(.35,1+s.dot(t))*b;o.append((q.x,q.y))
 return o
def sink(mat,rim,outline,z,steps):
 """Walls of an opening going down. steps: (depth, inward offset). Returns the lowest loop and its outline."""
 last=rim
 for d,b in steps:
  p=inset(outline,b) if b else outline;now=[point((*q,z-d)) for q in p];stitch(now,last,mat) if 0 else [face([now[j],now[j-1],last[j-1],last[j]],mat) for j in range(len(now))];last=now
 return last,p
def solid(mat,rows,caps=(1,1)):
 """Closed body from loops running upward."""
 ids=[[point(p) for p in r] for r in rows]
 for a,b in zip(ids,ids[1:]):stitch(a,b,mat)
 if caps[0]:face(ids[0][::-1],mat)
 if caps[1]:face(ids[-1],mat)
 return ids
def block(mat,c,d,b=0.,r=0.):
 x,y,z=c;w,h,t=d
 if not mid:b=0
 g=lambda i,l:[(x+p[0],y+p[1],z+l) for p in rr(-w/2+i,w/2-i,-h/2+i,h/2-i,max(0,r-i),(4 if hi else 2) if r else 0)]
 solid(mat,[g(b,-t/2),g(0,-t/2+b),g(0,t/2-b),g(b,t/2)] if b else [g(0,-t/2),g(0,t/2)])
def disc(mat,c,rows,n):
 x,y,z=c;solid(mat,[[(x+r*cos(2*pi*i/n),y+r*sin(2*pi*i/n),z+l) for i in range(n)] for l,r in rows])
def ring(x,y,r,n):return [(x+r*cos(2*pi*i/n),y+r*sin(2*pi*i/n)) for i in range(n)]
def screw(x,y,z,r=3.):
 """Phillips pan head with a tapered cross pocket, facing local up, head top at z."""
 with part(f"screw{x:.0f}_{y:.0f}"):screw_(x,y,z,r)
def screw_(x,y,z,r):
 if lod:face([point((a,b,z)) for a,b in ring(x,y,r,6)],"Brass");return
 n=12;o=[(0,r,-r*.62),(1,r,-r*.45),(2,r*.86,-r*.16),(3,r*.62,0)]
 ids=[[point((*p,z+h)) for p in ring(x,y,q,n)] for _,q,h in o]
 for a,b in zip(ids,ids[1:]):stitch(a,b,'Brass')
 k=r*.5;w=r*.12;cross=[(k,-w),(k,w),(w,w),(w,k),(-w,k),(-w,w),(-k,w),(-k,-w),(-w,-w),(-w,-k),(w,-k),(w,-w)];cross=[(x+a,y+b) for a,b in cross]
 hole,=fill('Brass',ring(x,y,r*.62,n),ids[-1],[cross]);low,p=sink('Brass',hole,cross,z,[(r*.38,r*.03)]);face(low,'Ink')
# --- case
A,B=L.W/2,L.H/2;SL=tan(L.TH);deck=lambda y:(L.FRONT+L.REAR)/2+y*SL;seam=lambda y:7+(y+B)*.04
S1,S2=-71.2,24.6;zb=lambda y:2.6 if y<S1 else 1.8 if y<S2 else .8
EX=[(-165.,-157.),(-4.,4.),(157.,165.)];CH=(65.5,74.5);CZ=8.2
def outline(s,fr,bk,r=6.):
 n=[3,1,1,0][lod];e=.12;ys=[S1-e,S1+e,S2-e,S2+e] if mid else [];xs=sorted([q for a,b in EX for q in (a-e,a+e,b-e,b+e)]) if mid else []
 return rr(-A+s,A-s,-B+fr,B-bk,max(.3,r-min(s,3)),n,east=ys,west=ys[::-1],north=xs[::-1])
def notch(x,y):return mid and y>B-14 and any(a<x<b for a,b in EX)
def case():
 n=len(outline(0,0,0));rad=lambda p,s,fr,bk:s+((fr if p[1]<0 else bk)-s)*sin(min(1,max(0,(abs(p[1])-B+6)/6))*pi/2)
 rows=[]
 seam_=lambda x,y:seam(y)
 def add(s,fr,bk,z):rows.append([(x,y,z(x,y)) for x,y in outline(s,fr,bk)])
 low=lambda d:(lambda x,y:CZ if notch(x,y) else zb(y)+d if mid else 1.8+d)
 add(3.,5.5,3.,low(0.));
 if hi:add(1.9,3.,1.9,low(.5))
 add(1.2,1.4,1.2,low(2.)if hi else low(1.6))
 add(.1,.1,.1,lambda x,y:seam(y)-.3)
 if hi:add(.9,.9,.9,lambda x,y:seam(y)-.22);add(.9,.9,.9,lambda x,y:seam(y)+.22);add(0,0,0,lambda x,y:seam(y)+.3)
 if lod==1:add(.9,.9,.9,seam_);add(0,0,0,lambda x,y:seam(y)+.3)
 R=(2.4,5.2,3.2)
 for t in ([0,30,60,90] if hi else [0,45,90] if lod==1 else [0,90]):
  c,s=1-cos(radians(t)),1-sin(radians(t));o=outline(1.+R[0]*c,.2+R[1]*c,.8+R[2]*c);base=outline(0,0,0);rows.append([(x,y,deck(y)-rad(b,*R)*s) for (x,y),b in zip(o,base)])
 names=['skirt','base','base','base','upper']
 ids=[[point(p) for p in r] for r in rows]
 cutat=next(i for i,r in enumerate(rows) if abs(r[0][2]-seam(r[0][1]))<.5) # everything below the groove belongs to the lower half
 for j,(a,b) in enumerate(zip(ids,ids[1:])):
  if mid and cutat<=j<=cutat+(2 if hi else 1):stitch(a,b,'Putty')
  elif j<cutat:
   with at(roll=180),onto('under'),part('lower'):stitch(a,b,'Case')
  else:
   with at((0,0,deck(0)),tilt=degrees(L.TH)),onto('deck'),part('upper'):stitch(a,b,'Case')
 with onto('deck'):top(ids[-1],rows[-1])
 with onto('under'):under(ids[0],rows[0])
def top(idx,row):
 with at((0,0,deck(0)),tilt=degrees(L.TH)):
  loc=[frame.inverted()@v[i] for i in idx];o=[(p.x,p.y) for p in loc];r=1.6;n=[2,0,0,0][lod];W=[rr(*w,r if n else 0,n) for w in L.WELLS]+[list(L.ARROWS)]
  if lod>2: # farthest: the picture of the deck already shows the wells
   with part('deck'):fill('Case',o,idx)
   return
  lamp=rr(*L.LAMP,1.4 if n else 0,min(n,6));H=[inset(w,-.7) if mid else w for w in W]+[lamp]
  with part('deck'):loops=fill('Case',o,idx,H)
  for k,(rim,h,w) in enumerate(zip(loops,H,W)):
   with part(f'well{k}'),walls():
    low,p=sink('Case',rim,h,0,([(.25,.5),(.9,.7),(9.,.7)] if hi else [(3.7,.7)]) if mid else [(3.7,0)]) # farther away the floor comes up under the keys: only a dark slit shows, and they still stand on something
   with part(f'floor{k}',.4):fill('Case',p,low)
  with part('lampwall'):low,p=sink('Case',loops[-1],lamp,0,[(.55,.0 if not hi else .06)])
  slits=[rr(x-3.,x+3.,L.LEDT-1.,L.LEDT+1.,.5 if hi else 0,1 if hi else 0) for x in L.LEDS] if mid else []
  with part('lamp'):holes=fill('Case',p,low,slits)
  if lod==2:
   for x in L.LEDS:face([point((x+a,L.LEDT+b,-.45)) for a,b in((-3.,-1.),(3.,-1.),(3.,1.),(-3.,1.))],'Lens')
  for rim,s in zip(holes,slits):
   with part('slit'):low,p=sink('Ink',rim,s,-.55,[(.9,.08)]);face(low,'Lens')
def under(idx,row):
 """Underside, seen from below: local x mirrors world x, local y runs to the back."""
 P=[(p[0],p[1]) for p in row]
 with at((0,0,0),roll=180): # local (x,y,z) = world (-x,y,-z)
  Q=[(-x,y) for x,y in P][::-1];I=idx[::-1];N=len(Q);g=lambda sel:([Q[i] for i in sel],[I[i] for i in sel])
  if not mid:
   with part('front'):fill('Case',Q,I)
   for s in (-1,1):
    if lod==2:
     block('Rubber',(s*151,-59,-1.),(62,16.5,2.));block('Rubber',(s*153,54,-1.),(11,11,2.))
     q=lambda x0,x1,y0,y1,z:face([point((x,y,z)) for x,y in((x0,y0),(x1,y0),(x1,y1),(x0,y1))],'Putty');X=s*195
     with part(f'leg{s}'):q(X-12.6,X-8.5,40.9,72.5,-1.5);q(X+8.5,X+12.6,40.9,72.5,-1.5);q(X-12.6,X+12.6,36.8,40.9,-1.5);q(X-7.4,X+7.4,44.6,70.,-1.6)
   if lod==2:
    for x,y in[(x,-76) for x in(-216,-71,71,216)]+[(s*226,77.2) for s in(-1,1)]+[(s*71,69.8) for s in(-1,1)]:screw(x,y,-1.55)
   return
  roll=next(i for i in range(N) if Q[i][1]<Q[i-1][1]-1 and Q[i][0]<0 and Q[i][1]<B-12) if 0 else 0
  zone=lambda y:0 if y<S1 else 1 if y<S2 else 2
  # turn the loop so it starts at the front left, running counter-clockwise
  sel=[[i for i in range(N) if zone(Q[i][1])==z] for z in range(3)]
  def order(s):
   k=next((j for j in range(len(s)) if s[j]-s[j-1]!=1 and j),0);return s[k:]+s[:k]
  c=lambda x,y,r:ring(x,y,r,12 if hi else 6)
  # front strip with its four screws
  front=order(sel[0]);hs=[c(x,-76,3.6) for x in (-216,-71,71,216)]
  with part('strip'):holes=fill('Case',*g(front),hs)
  for rim,h,x in zip(holes,hs,(-216,-71,71,216)):
   with part(f'fs{x}'):low,p=sink('Case',rim,h,-2.6,[(.5,.25),(3.2,.35)])
   fill('Ink',p,low)
   if mid:screw(x,-76,-3.9)
  # middle plate: left and right edge points come in two runs
  a=[i for i in sel[1] if Q[i][0]>0];b=[i for i in sel[1] if Q[i][0]<0];a.sort(key=lambda i:Q[i][1]);b.sort(key=lambda i:-Q[i][1]);mp=a+b
  pads=[rr(s*151-31.8,s*151+31.8,-67.9,-50.1,.8 if hi else 0,2 if hi else 0) for s in (-1,1)]
  with part('front'):holes=fill('Case',*g(mp),pads)
  for rim,h,s in zip(holes,pads,(-1,1)):
   with part(f'pad{s}'):low,p=sink('Case',rim,h,-1.8,[(.9,.1)]);fill('Case',p,low)
   gr=lambda i,l:[(x,y,l) for x,y in rr(s*151-31+i,s*151+31-i,-67.2+i,-50.8-i,1.2 if hi else 0,2 if hi else 0)]
   solid('Grip',[gr(0,-2.8),gr(0,-.45),gr(.4,0.)] if hi else [gr(0,-2.8),gr(0,0.)],(0,1))
  fr=[i for i in sel[0]];lo=lambda s,side,big:max((i for i in s if Q[i][0]*side>0),key=lambda i:Q[i][1]*big)
  with part('steps'):
   for za,zc in ((0,1),(1,2)):face([I[lo(sel[za],1,1)],I[lo(sel[zc],1,-1)],I[lo(sel[zc],-1,-1)],I[lo(sel[za],-1,1)]][::1],'Case')
  rear(order(sel[2]),Q,I,c)
def rear(sel,Q,I,c):
 """Raised rear third: cable channel with three exits, leg pockets, feet, door and screws."""
 g=lambda s:([Q[i] for i in s],[I[i] for i in s]);H=[]
 edge=[i for i in sel if Q[i][1]>B-3.6 and any(abs(abs(Q[i][0])-abs(q))<.2 for e in EX for q in e)];edge.sort(key=lambda i:-Q[i][0]) # right to left
 # edge order: [165o,165i,157i,157o, 4o,4i,-4i,-4o, -157o,-157i,-165i,-165o]
 e=edge;y0,y1=CH;yb=Q[e[0]][1];n=3 if hi else 2;z=-.8;P=lambda x,y,l=z:point((x,y,l))
 k0=sel.index(e[0]);k1=sel.index(e[-1])
 assert k0<k1,(k0,k1)
 arc=lambda cx,cy,r,a0:[(cx+r*cos(radians(a0+90*i/n)),cy+r*sin(radians(a0+90*i/n))) for i in range(n+1)]
 xo=165.12;xi=156.88;R_=8.
 inner=[(xo,y1)]+arc(xo-R_,y0+R_,R_,0)[::-1][::-1] if 0 else None
 right=[(xo-R_+R_*cos(radians(-90*i/n)),y0+R_+R_*sin(radians(-90*i/n))) for i in range(n+1)] # down the outer bend
 left=[(-x,y) for x,y in right[::-1]]
 chan=right+left # right exit wall, floor edge, left exit wall
 cid=[P(*p) for p in chan]
 out=[Q[i] for i in sel[:k0+1]]+chan+[Q[i] for i in sel[k1:]];oid=[I[i] for i in sel[:k0+1]]+cid+[I[i] for i in sel[k1:]]
 corner=[c(s*226,77.2,3.5) for s in (-1,1)];feet=[ring(s*153,54,6.3,24 if hi else 8) for s in (-1,1)];pits=[ring(s*x,38,1.3,8 if hi else 6) for s in (-1,1) for x in (226,151)]
 pock=[rr(s*195-15.5,s*195+15.5,27,73.5,1.,1) for s in (-1,1)]
 door=rr(-16,16,39.6,65.,.4,1);H=corner+feet+pits+pock+[door]
 with part('rear'):
  loops=fill('Case',out,oid,H)
  # two rails behind the channel
  rails=[]
  for s in (1,-1):
   o4=[e[3],e[4]] if s>0 else [e[7],e[8]] # outer ends of this rail on the rear edge
   xs=(xi,4.12) if s>0 else (-4.12,-xi);a=P(xs[1],y1);b=P(xs[0],y1);q=[(xs[1],y1),(xs[0],y1),Q[o4[0]],Q[o4[1]]];ids=[a,b,I[o4[0]],I[o4[1]]];fill('Case',q,ids);rails.append(ids)
 # channel floor and walls
 fl=-CZ;fi=[P(x,y,fl) for x,y in chan]
 low=[(P(4.12,y1,fl),P(xi,y1,fl)),(P(-xi,y1,fl),P(-4.12,y1,fl))]
 poly=chan+[Q[e[10]],Q[e[9]],(-xi,y1),(-4.12,y1),Q[e[6]],Q[e[5]],(4.12,y1),(xi,y1),Q[e[2]],Q[e[1]]]
 pid=fi+[I[e[10]],I[e[9]],low[1][0],low[1][1],I[e[6]],I[e[5]],low[0][0],low[0][1],I[e[2]],I[e[1]]]
 sc=[c(s*71,69.8,3.2) for s in (-1,1)];gl=ring(8.,69.6,2.36,12 if hi else 6)
 with part('channel'):ho=fill('Case',poly,pid,sc+[gl])
 with part('chanout'):
  W=[(e[0],e[1])];a=[I[e[0]]]+cid+[I[e[11]]];b=[I[e[1]]]+fi+[I[e[10]]]
  for j in range(1,len(a)):face([b[j-1],b[j],a[j],a[j-1]][::-1] if 0 else [a[j-1],a[j],b[j],b[j-1]][::-1],'Case')
 with part('chanin'):
  for ids,(la,lb),(fa,fb) in ((rails[0],low[0],(e[5],e[2])),(rails[1],low[1],(e[9],e[6]))):
   a=[ids[3],ids[0],ids[1],ids[2]];b=[I[fa],la,lb,I[fb]]
   for j in range(1,4):face([a[j-1],a[j],b[j],b[j-1]][::-1],'Case')
 for rim,h,s in zip(ho,sc,(-1,1)):
  low_,p=sink('Putty',rim,h,fl,[(1.2,.15)]);fill('Ink',p,low_)
  if mid:screw(s*71,69.8,fl+.4,2.7)
 low_,p=sink('Putty',ho[2],gl,fl,[(3.4,.0)]);fill('Ink',p,low_)
 teeth=[(x,y,s) for x,y,s in ((26,y0,1),(60,y1,-1),(98,y0,1),(136,y1,-1),(-26,y0,1),(-60,y1,-1),(-98,y0,1),(-136,y1,-1))]
 for x,y,s in teeth:block('Putty',(x,y+s*.7,-2.2),(1.5,1.9,1.8),.25 if hi else 0)
 # corner screws, pits, feet
 for rim,h,s in zip(loops[:2],corner,(-1,1)):
  with part(f'rs{s}'):low_,p=sink('Case',rim,h,z,[(.4,.2),(5.4,.35)])
  fill('Ink',p,low_)
  if mid:screw(s*226,77.2,z-3.)
 for rim,h,s in zip(loops[2:4],feet,(-1,1)):
  low_,p=sink('Putty',rim,h,z,[(.6,.05)]);fill('Putty',p,low_);k=24 if hi else 8;disc('Rubber',(s*153,54,0),[(-1.4,5.9),(-.35,5.9),(0,5.1)] if hi else [(-1.4,5.9),(0,5.6)],k)
 for rim,h in zip(loops[4:8],pits):low_,p=sink('Putty',rim,h,z,[(1.6,.2)]);face(low_,'Ink')
 for rim,h,s in zip(loops[8:10],pock,(-1,1)):leg(rim,h,s)
 # access door with its latch
 with part('doorwall'):low_,p=sink('Case',loops[10],door,z,[(1.6,0)])
 fill('Ink',p,low_)
 with part('door'):
  d=[(-15.6,40.),(12.6,40.),(12.6,45.4),(15.6,45.4)] if 0 else [(-15.6,40.),(15.6,40.),(15.6,46.),(12.4,46.),(12.4,58.),(15.6,58.),(15.6,64.6),(-15.6,64.6)]
  t=[P(x,y,z-.06) for x,y in d];b=[P(x,y,z-1.8) for x,y in d];stitch(b,t,'Case');fill('Case',d,t)
 with part('latch'):
  d=[(13.1,46.9),(15.9,46.9),(15.9,57.1),(13.1,57.1)];t=[P(x,y,z-.35) for x,y in d];b=[P(x,y,z-1.8) for x,y in d];stitch(b,t,'Case');face(t,'Case')
def leg(rim,h,s):
 global tag
 old=tag;leg_(rim,h,s);tag=old
def leg_(rim,h,s):
 global tag
 """Ramped pocket with the folded U shaped leg, its hinge pins and the slotted tongue inside it."""
 z=-.8;D=lambda y:.25 if y<28.5 else .25+5.95*min(1,(y-28.5)/9)
 P=lambda x,y,l:point((x,y,l));x0,x1=s*195-15.5,s*195+15.5
 with part(f'pocket{s}'):
  now=[P(x,y,z-D(y)) for x,y in h];ys=[73.5,58,37.5,34.5,31.5,28.5]
  n=len(h);g=[]
  # floor in strips so the ramp is real
  A_=[[P(x0+.05,y,z-D(y)),P(x1-.05,y,z-D(y))] for y in ys[::-1]]
  for a,b in zip(A_,A_[1:]):face([a[0],a[1],b[1],b[0]],'Case')
  T=[[P(x0,y,z),P(x1,y,z)] for y in ys[::-1]];fr=[P(x0,27,z),P(x1,27,z)]
  face([fr[0],fr[1],A_[0][1],A_[0][0]],'Case')
  for a,b,c,d in zip(A_,A_[1:],T,T[1:]):face([a[0],b[0],d[0],c[0]][::-1] if 0 else [c[0],a[0],b[0],d[0]],'Case');face([a[1],c[1],d[1],b[1]],'Case')
  face([fr[0],A_[0][0],T[0][0]],'Case');face([fr[1],T[0][1],A_[0][1]],'Case');face([A_[-1][0],A_[-1][1],T[-1][1],T[-1][0]],'Case')
  # close the small corner radii of the opening back to the square pocket
  sq=[(x0,27),(x1,27),(x1,73.5),(x0,73.5)]
 tag=f'leg{s}'
 # U loop, after ref52: straight arms, round corners, the ramp starts at its bow
 c=s*195;n=4 if hi else 1;yh=70.5;zt=z-.7;yp=yh-.6;zp=zt-2.3
 def u(w,y,r):return [(c+w,yh)]+[(c+w-r+r*cos(radians(-90*i/n)),y+r+r*sin(radians(-90*i/n))) for i in range(n+1)]+[(c-w+r-r*sin(radians(90*i/n)),y+r-r*cos(radians(90*i/n))) for i in range(n+1)]+[(c-w,yh)]
 poly=u(12.6,36.8,7.)[::-1]+u(8.5,40.9,3.6)
 def plate(poly,lo,hi_,b=.7):
  steps=((0,lo),(0,hi_-b),(b,hi_)) if hi else ((0,lo),(0,hi_))
  ids=[[point((x,y,l)) for x,y in (inset(poly,q) if q else poly)] for q,l in steps]
  for a,b_ in zip(ids,ids[1:]):stitch(a,b_,'Putty')
  fill('Putty',inset(poly,steps[-1][0]),ids[-1])
 plate(poly,zt-4.,zt)
 # hinge pin into both pocket walls, with a knuckle on each arm and one on the tongue
 k=10 if hi else 5
 def bar(x0,x1,r,e=0.):
  rows=[(x0,r-e),(x0+e,r),(x1-e,r),(x1,r-e)] if e and hi else [(x0,r),(x1,r)];solid('Putty',[[(x,yp+q*cos(2*pi*i/k),zp+q*sin(2*pi*i/k)) for i in range(k)] for x,q in rows])
 bar(c-15.6,c+15.6,2.05)
 if mid:
  for a,b in ((-13.,-8.1),(-3.4,3.4),(8.1,13.)):bar(c+a,c+b,2.65,.35)
 # tongue: one plate from the hinge, split into three fingers by two slots that stay open at the hinge
 q=2 if hi else 1;w=7.4;yb=44.6;r=2.6;a0,a1=3.3,5.2;ye=50.2;rs=(a1-a0)/2
 end=lambda x:[(x+rs*cos(radians(t)),ye+rs*sin(radians(t))) for t in ([0,-60,-120,-180] if hi else [0,-90,-180])]
 t=[(c-w+r-r*cos(radians(90*i/q)),yb+r-r*sin(radians(90*i/q))) for i in range(q+1)]+[(c+w-r+r*sin(radians(90*i/q)),yb+r-r*cos(radians(90*i/q))) for i in range(q+1)]
 m_=(a0+a1)/2;t=t+[(c+w,yp),(c+a1,yp)]+end(c+m_)+[(c+a0,yp),(c-a0,yp)]+end(c-m_)+[(c-a1,yp),(c-w,yp)]
 plate(t,zt-3.4,zt-.5,.45)
 if mid:
  # lower lip in front of the tongue, and the two ribs of the pocket behind the slots
  t=rr(c-5.4,c+5.4,41.9,45.6,1.2 if hi else 0,q if hi else 0);plate(t,zt-3.4,zt-1.7,.45)
  for x in (-m_,m_):block('Putty',(c+x,72.75,-4.4),(1.1,1.9,5.6),.2)
def cord():
 """Strain relief and the start of the lead, ending flush with the centre exit. The desk cable carries on from art/cord.json."""
 from mathutils.geometry import interpolate_bezier
 if lod>2:return
 if lod==2:solid('Cord',[[(2.3*cos(radians(60*i)),y,3.9+2.3*sin(radians(-60*i))) for i in range(6)] for y in(B-1.5,B+.15)],(0,1));return
 p=[V((-8,69.6,CZ+3.2)),V((-8,69.6,CZ-2.)),V((-5.4,70.9,4.1)),V((0,76,3.8)),V((0,B-.4,3.9))];r=2.3;path=[];st=[3,1][lod]
 for j in range(4):
  a,b=p[j],p[j+1];h=(b-a).length*.33;t0=(b-p[max(0,j-1)]).normalized();t1=(p[min(4,j+2)]-a).normalized();path+=interpolate_bezier(a,a+t0*h,b-t1*h,b,st+1)[:-1]
 path.append(p[-1]);k=12 if hi else 6;rows=[];t=V((1,0,0))
 for j,q in enumerate(path):
  d=(path[min(j+1,len(path)-1)]-path[max(j-1,0)]).normalized();t=(t-d*t.dot(d)).normalized();u=d.cross(t);rows.append([q+(t*cos(2*pi*i/k)+u*sin(2*pi*i/k))*r for i in range(k)])
 solid('Cord',rows)
# --- keys: centre height above the deck and tilt of the top, per row
SCULPT=[(8.3,7.),(8.6,8.),(7.4,4.),(6.7,0.),(6.7,-5.),(7.2,-8.)]
def key(k):
 g=random.Random(900+k['id']);w,h,i=k['w'],k['h'],k['id'];U=L.U;bw,bd=w*U-.85,h*U-.85;tw,td=w*U-6.3,h*U-5.4;H,ti=SCULPT[k['row']] if h==1 else (7.2,-1.);space=w>5;zl=-2.6
 n=[1,0,0,0][lod];nx=[2,1,0,0][lod] if not space else 0;ny=3 if space and hi else 1 if space and mid else 0
 t0,s0=.7,0.
 caps=k['words']=='Caps Lock';full=(w*U-6.3)
 if caps:tw=1.25*U-6.3;s0=-(full-tw)/2
 sag=0 if space else .8 if w<1.4 else .95
 T=tan(radians(ti))
 def lp(x0,x1,y0,y1,r):
  xs=[-1+2*(j+1)/(nx+1) for j in range(nx)];mx,hx=(x0+x1)/2,(x1-x0)/2-r;ys=[-1+2*(j+1)/(ny+1) for j in range(ny)];my,hy=(y0+y1)/2,(y1-y0)/2-r
  return rr(x0,x1,y0,y1,r if n else 0,n,south=[mx+q*hx for q in xs],north=[mx-q*hx for q in xs],east=[my+q*hy for q in ys],west=[my-q*hy for q in ys])
 def zt(x,y):
  q=(x-s0)/(tw/2);p=(y-t0)/(td/2);return H+T*(y-t0)-sag*(1-q*q)-(0.75*p*p if space else 0)
 def rim(b,d,r=1.5):return [(x,y,zt(x,y)+d) for x,y in lp(s0-tw/2+b,s0+tw/2-b,t0-td/2+b,t0+td/2-b,max(.2,r-b*.4))]
 with at((k['x'],k['t'],g.gauss(0,.09)),tilt=g.gauss(0,.35),yaw=g.gauss(0,.22),roll=g.gauss(0,.3)):
  with part(f'k{i}'):
   base=[(x,y,zl) for x,y in (rr(-bw/2,bw/2,-bd/2,bd/2,.8,1) if hi else lp(-bw/2,bw/2,-bd/2,bd/2,.8))];rows=[base]
   if caps:
    zs=H-3.4;q=(zs-zl)/(H-zl);le=lambda a,b:a+(b-a)*q
    rows.append([(x,y,zs) for x,y in lp(le(-bw/2,-full/2),le(bw/2,full/2),le(-bd/2,t0-td/2),le(bd/2,t0+td/2),1.1)])
    if mid:rows.append([(x,y,zs+.02) for x,y in lp(le(-bw/2,-full/2)+.02,s0+tw/2+.7,le(-bd/2,t0-td/2)+.02,le(bd/2,t0+td/2)-.02,1.1)])
    else:rows.append([(x,y,zs+.02) for x,y in lp(le(-bw/2,-full/2)+.02,s0+tw/2+.7,le(-bd/2,t0-td/2)+.02,le(bd/2,t0+td/2)-.02,1.1)])
   if hi:rows+=[rim(-.12,-.55),rim(.45,0.)]
   else:rows+=[rim(0,0)]
   # farthest level: the backs of the keys and the sides that face another key a millimetre away cannot be seen;
   # their tops reach over to the neighbour, so no hole opens where the tapered sides are missing
   beside=lambda q:any(o['row']==k['row'] and o['h']==h==1 and abs(o['x']-k['x']-q*(o['w']+w)*U/2)<1. for o in L.KEYS);hid=([1] if beside(1) else [])+([2] if any(abs(o['x']-k['x'])<(o['w']+w)*U/2-1. and 0<o['t']-k['t']<U*1.35 for o in L.KEYS) else [])+([3] if beside(-1) else []) if lod==3 else []
   if hid:rows[-1]=[(-bw/2 if x<s0 and 3 in hid else bw/2 if x>s0 and 1 in hid else x,y,z) for x,y,z in rows[-1]]
   if 2 in hid: # and back over the gap to the row behind, whose front leans away from it
    y1=max(y for _,y,_ in rows[-1]);reach=bd/2+.85+1.9
    rows[-1]=[(x,y,z) if y<t0 else (x,reach,z+T*(reach-y1)) for x,y,z in rows[-1]]
   ids=[[point(p) for p in r] for r in rows]
   for j,(a,b) in enumerate(zip(ids,ids[1:])):gather(a,b,'Keys',n,(ny,nx,ny,nx)) if hi and not j else stitch(a,b,'Keys',hid)
   last=rows[-1];li=ids[-1]
   if space and mid:
    # rounded front to back: rows of quads across
    m_=len(last);half=m_//2;o=sorted(range(m_),key=lambda j:last[j][0]);R_=sorted([j for j in range(m_) if last[j][0]>0],key=lambda j:last[j][1]);L_=sorted([j for j in range(m_) if last[j][0]<0],key=lambda j:last[j][1])
    for a,b,c,d in zip(L_,R_,R_[1:],L_[1:]):face([li[a],li[b],li[c],li[d]],'Keys')
   elif mid:
    # the dish only curves left to right, so strips from front to back follow it exactly
    c=n+1;se,ne,no,nw,sw,so=li[:c],li[c:2*c],li[2*c:2*c+nx],li[2*c+nx:3*c+nx],li[3*c+nx:4*c+nx],li[4*c+nx:];S_=[sw[-1]]+so+[se[0]];N_=([ne[-1]]+no+[nw[0]])[::-1]
    for a,b,d,e in zip(S_,S_[1:],N_[1:],N_):face([a,b,d,e],'Keys')
    if n:face(se+ne,'Keys');face(nw+sw,'Keys')
   else:face(li,'Keys')
   if k['words'] in ('F','J') and lod<3:
    y=t0-td*.27
    with part(f'k{i}b'):block('Keys',(0,y,zt(0,y)+.1),(4.2,.75,.5),.12)
def keyboard():
 case();cord()
 with at((0,0,deck(0)),tilt=degrees(L.TH)):
  for k in L.KEYS:key(k)
