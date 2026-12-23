import form as q
from math import acos,atan2,degrees
MAPPER=None;SEAT=[];PARTS=[];TRUE=[]   # TRUE: point and normal of the curved skin, so its shading does not follow the facets
_stitch,_face=stitch,face
def small(ps):
 """Plain worn plastic from a spare corner of the sheet, for ribs, rails and hidden sides."""
 n=(ps[1]-ps[0]).cross(ps[2]-ps[0]);n=n.normalized() if n.length else V((0,0,1));t=V((1,0,0)) if abs(n.z)>.95 else V((0,0,1)).cross(n).normalized();t=(t-n*n.dot(t)).normalized();b=n.cross(t)
 a0,b0,w,h=q.MISC;c=[(t.dot(p),b.dot(p)) for p in ps];l=[min(k[i] for k in c) for i in(0,1)];g=max(1,(max(k[0] for k in c)-l[0])/w,(max(k[1] for k in c)-l[1])/h)
 free=[w-(max(k[0] for k in c)-l[0])/g,h-(max(k[1] for k in c)-l[1])/g];o=[free[0]*((l[0]*.37)%1),free[1]*((l[1]*.61)%1)]
 return [((a0+o[0]+(x-l[0])/g)/q.WIDE,1-(b0+o[1]+(y-l[1])/g)/q.WIDE) for x,y in c]
def face(ids,mat,special=None):
 ids=tuple(ids)
 if mat in('Case','Detail') and (not special or CURVED):
  ps=[v[i] for i in ids];special=MAPPER(ps) if MAPPER else small(ps) if mat=='Case' else [q.detail('red',.9,1.1)]*len(ids)
 if HEAD:special=HEAD([v[i] for i in ids])
 _face(ids,mat,special)
CURVED=False;HEAD=None
def stitch(r,s,mat,v0=0.):
 global CURVED
 CURVED=True
 try:return _stitch(r,s,mat,v0)
 finally:CURVED=False
@contextmanager
def mapped(fn):
 global MAPPER
 old=MAPPER;MAPPER=fn
 yield
 MAPPER=old
@contextmanager
def bent(place,uvof,lines,flip=False,also=None):
 """Build a piece flat, as (across, depth, along), then cut it on the bend lines and wrap it round the body."""
 global v,f,m,uv
 keep=(v,f,m,uv);v,f,m,uv=[],[],[],[]
 with mapped(lambda ps:[(0,0)]*len(ps)):yield
 part=(v,f,m,uv);v,f,m,uv=keep
 bm=bmesh.new();vs=[bm.verts.new(p) for p in part[0]];L=bm.loops.layers.uv.new('u');names=list(dict.fromkeys(part[2]));k=0
 for ids,mt in zip(part[1],part[2]):
  if len(set(ids))==len(ids):
   try:
    F_=bm.faces.new([vs[i] for i in ids]);F_.material_index=names.index(mt)
    for l,c in zip(F_.loops,part[3][k:k+len(ids)]):l[L].uv=c
   except ValueError:pass
  k+=len(ids)
 # one large face for each flat area before bending, so the bend lines cut the face and not every triangle of it
 bm.normal_update();bmesh.ops.dissolve_limit(bm,angle_limit=.004,use_dissolve_boundaries=False,verts=bm.verts[:],edges=bm.edges[:],delimit={'MATERIAL'})
 for axis,at_ in lines:
  no=[0,0,0];no[axis]=1;co=[0,0,0];co[axis]=at_
  bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],dist=2e-4,plane_co=co,plane_no=no)
 base=len(v);bm.verts.index_update();bm.normal_update()
 for F_ in bm.faces:
  mt=names[F_.material_index];ids=[l.vert.index+base for l in F_.loops]
  if mt in('Case','Detail'):
   n=F_.normal;wall=abs(n.y)<.6;cs=[(l.vert.co.x-(n.x*l.vert.co.y if wall else 0),l.vert.co.z-(n.z*l.vert.co.y if wall else 0)) for l in F_.loops];mid_=(sum(c[0] for c in cs)/len(cs),sum(c[1] for c in cs)/len(cs));us=[uvof(mt,a,b,mid_) for a,b in cs]
  else:us=[tuple(l[L].uv) for l in F_.loops]
  if flip:ids=ids[::-1];us=us[::-1]
  f.append(tuple(ids));m.append(mt);uv.extend(us)
 v.extend(frame@V(place(*p.co)) for p in bm.verts);bm.free()
def on_skin(x,d,s):
 (y,z),_,n=q.top.at(s)
 if not d:TRUE.append(((x,y,z),(0,*n)))
 return (x,y-n[0]*d,z-n[1]*d)
def skin_uv(mt,x,s,mid_):
 if mt=='Case':return q.case_skin(x,s)
 k='badge' if abs(mid_[0])<30 and 90<mid_[1]<170 else ('label' if mid_[0]>-30 else 'caution') if mid_[1]>270 else 'panel' if mid_[0]>0 else 'left'
 return q.detail(k,x,q.top.at(max(.01,s))[0][1] if k!='badge' else s-q.sy(q.BADGE[1]))
def side_lines():return [(0,b) for a,c,t in q.plan.arcs for b in [a+(c-a)*i/STEP for i in range(STEP+1)]]
def samples():
 S=[.0]
 for a,c,t in q.top.arcs:
  k=max(1,round((t/radians(11),t/radians(14),t/radians(40),1)[lod]));S+=[a+(c-a)*i/k for i in range(k+1)] if lod<3 else [(a+c)/2]
 S=sorted(S+[q.top.length])
 if 1:
  # where the side starts and stops bending, the rolled edge needs a point too
  D_=[q.top.length*i/900 for i in range(901)];U=[q.edge(s)[1][0] for s in D_]
  for _,b in side_lines():
   for i in range(900):
    if (U[i]-b)*(U[i+1]-b)<0:S.append(D_[i]+(D_[i+1]-D_[i])*(b-U[i])/(U[i+1]-U[i]))
 S=sorted(S);out=[S[0]]
 for s in S[1:]:
  if s-out[-1]>.05:out.append(s)
 return out
def quad(A,B,mat):
 """Strip between two rows of points."""
 for i in range(len(A)-1):
  k=[A[i],A[i+1],B[i+1],B[i]];k=[a for j,a in enumerate(k) if a!=k[j-1]]
  if len(k)>2:face(k,mat)
PIECES={} # names of the pieces each level really builds
def tag(n):part(n);PIECES.setdefault(lod,set()).add(n)
def tilt_(ps):
 n=V((0,0,0))
 for i in range(1,len(ps)-1):n+=(V(ps[i])-V(ps[0])).cross(V(ps[i+1])-V(ps[0]))
 return n.normalized() if n.length else V((0,0,1))
def boxed(cx,cy,cz,swap=0,down=0):
 """Small case-coloured parts: straight-on mapping from the side each face looks to, around one spot of the spare patch."""
 a0,b0,w_,h_=q.MISC;b0+=down;c=(cx,cy,cz)
 def fn(ps):
  n=(V(ps[1])-V(ps[0])).cross(V(ps[2])-V(ps[0]))
  if len(ps)>3:n+=(V(ps[2])-V(ps[0])).cross(V(ps[3])-V(ps[0]))
  k=max(range(3),key=lambda i:abs(n[i]));i,j=[(2,1),(2,0),(1,0)][k] if swap else [(1,2),(0,2),(0,1)][k]
  return [((a0+w_/2+p[i]-c[i])/q.WIDE,1-(b0+h_/2-p[j]+c[j])/q.WIDE) for p in ps]
 return fn
def cap(cx,cz):
 """Button caps: the smooth patch of the detail sheet, seen straight on."""
 g=lambda a:max(-8.4,min(8.4,a))
 def fn(ps):n=tilt_(ps);k=0 if abs(n.y)>.6 else 1;return [q.detail('key',g(p.x-cx-k*n.x*(p.y+101.5)),g(p.z-cz-k*n.z*(p.y+101.5))) for p in ps]   # sides folded in under the top
 return fn
_screw=screw
def screw(x,y,z,r=3,mat='Nickel'):
 """Screw with its finish laid on straight from above, so the dome shows no patches."""
 I=frame.inverted();g=GRAIN[mat];u0=.31+.017*(x%7);v0=.42+.013*(z%5)
 def fn(ps):
  L=[I@p for p in ps];low=[max(0,p.y-y+.6*r) for p in L];R_=[max(1e-6,((p.x-x)**2+(p.z-z)**2)**.5) for p in L]
  if max(R_)<.56*r:n=tilt_(L);s=0 if abs(n.y)>.6 else 1;return [(u0+(p.x-x-s*n.x*d)/g,v0+(p.z-z-s*n.z*d)/g) for p,d in zip(L,low)]   # drive recess
  return [(u0+(p.x-x)*(1+d/e)/g,v0+(p.z-z)*(1+d/e)/g) for p,d,e in zip(L,low,R_)]
 global HEAD
 HEAD=fn
 if hi:_screw(x,y,z,r,mat)
 elif lod<2:lathe(mat,(x,y,z),[(0,.97*r),(.42*r,.8*r)],8,'F')
 else:face([point((x+r*cos(i*pi/3),y-.15,z+r*sin(i*pi/3))) for i in range(6)],mat) # flat on its seat
 HEAD=None
class rear:
 """Work on the leaning back wall. x keeps the front view sign; the local face looks out of the wall."""
 def __init__(self,x,z,out=0.):self.a=(x,z,out)
 def __enter__(self):
  x,z,o=self.a;n=q.REAR;self.c=at(pos=(x,q.yr(z)+n[0]*o,z+n[1]*o),yaw=180,tilt=-q.LEAN);self.c.__enter__()
 def __exit__(self,*e):self.c.__exit__(*e)
def rect(a,b,c,d):return ('P',[(a,c),(b,c),(b,d),(a,d)])
def rr(a,b,c,d,r):return ((a+b)/2,(c+d)/2,b-a,d-c,r)
def body():
 """Housing: one skin from the front foot over the shoulders to the back foot, rolled into the two sides."""
 global FOOT
 E=[q.edge(s) for s in samples()];n=len(E);FOOT=dict(cuts=cuts_world());A=[e[0] for e in E];B=[e[1] for e in E];ends={}
 for i in(0,-1):
  # the rolled edge runs straight here, so slide its section along the crease down to the foot line
  C,n1,n2=[V(c) for c in E[i][2:]];g=n1.cross(n2)
  ends[i%n]=lambda p,C=C,g=g:(lambda P_:P_+g*((q.ZB-P_.z)/g.z))(C+V(p)*q.R)
  a_,b_=ends[i%n](n1),ends[i%n](n2);A[i]=(a_.x,0. if i==0 else q.top.length);B[i]=(q.plan.find(1,b_.y,0,q.plan.length),q.ZB)
 lines=[(2,a[1]) for a in A[1:-1]];cuts=[q.notch(k,3 if hi else 1 if lod<2 else 0) for k in(0,1)] if mid else [];outline=[(x,s) for x,s in A]+sum(cuts,[])+[(-x,s) for x,s in A[::-1]]
 G=q.GAP;S=q.SEAM;hole=[];fl={}
 def add(h,fl_=None):
  if fl_:fl[len(hole)]=fl_
  hole.append(h)
 z2s=lambda z:q.sf(z) if z<q.sf(59)+99 and z<64 else 0
 if near:e_=.15 if hi else 0;add(('P',q.door(G+e_,*((10,4) if hi else (6,2) if lod<2 else (4,1)))+[(S+e_,q.sr(q.BACK)+e_),(-S-e_,q.sr(q.BACK)+e_)],e_))   # its bevel ends at the true gap
 a,b,c,d=q.PANEL
 if mid:
  add(rr(a,b,q.sf(c),q.sf(d),2.5));add(rr(-b,-a,q.sf(c),q.sf(d),2.5))
  if lod<2:
   for x,y in q.WELLS:add((x,q.sy(y),9.4,9.4,4.7),(15.,[],'Case',.97))
  x,z,w,h=q.SWITCH;add(rr(x-w/2+1,x+w/2-1,q.sr(z+h/2-1),q.sr(z-h/2+1),1))
  if lod<2:
   a,b,c,d=q.LABEL;add(rr(a,b,q.sr(d),q.sr(c),13.),(3.2,[],'Detail',.985))
   a,b,c,d=q.CAUTION;add(rr(a,b,q.sr(d),q.sr(c),1.5),(.6,[],'Detail',.99))
  add(('P',q.hole(4 if hi else 2 if lod<2 else 1)),(7.,[],'Case',.9))
  x,z=q.INLET;add(('P',q.seat()),(q.INSINK,[rr(x-14,x+14,q.sr(z+9.4),q.sr(z-9.4),1)],'Case',1))
 tag('Housing')
 with bent(on_skin,skin_uv,lines):
  rim=[point((x,0,s)) for x,s in outline];cut('Case',0,outline,rim,hole,3.,.45 if hi else 0,fl)
  for c in cuts:
   # walls of the foot windows, back to the plates behind them
   d=q.PORTSINK;low=q.sr(q.ZB+q.REAR[1]*d);a_=[point((x,0,s)) for x,s in c];b_=[point((x,d,min(s,low))) for x,s in c]
   for j in range(1,len(c)):face([b_[j-1],b_[j],a_[j],a_[j-1]],'Case')
 if lod>1: # the shallow fields lie on the skin here
  tag('Label');W_=[rr(a,b,q.sr(d),q.sr(c),0) for a,b,c,d in(q.LABEL,q.CAUTION)]
  with bent(on_skin,skin_uv,[]):
   for x,z,w,h,_ in W_:P_=[(x+i*w/2,z+j*h/2) for i,j in((-1,-1),(1,-1),(1,1),(-1,1))];face([point((a,-.15,b)) for a,b in P_],'Detail')
 K=[3,2,1,1][lod]
 for sgn in(1,-1):
  tag('Rolled edge')
  rows=[]
  for (x1,s1),(u2,z2),C,n1,n2 in [(a,b,*e[2:]) for a,b,e in zip(A,B,E)]:
   row=[V(on_skin(x1,0,s1))];w=acos(max(-1,min(1,sum(i*j for i,j in zip(n1,n2)))))
   for k in range(1,K):
    t=k/K;p=[(sin((1-t)*w)*i+sin(t*w)*j)/sin(w) for i,j in zip(n1,n2)];P_=ends[len(rows)](p) if len(rows) in ends else V([c+q.R*g for c,g in zip(C,p)]);row.append(P_);TRUE.append(((sgn*P_.x,P_.y,P_.z),(sgn*p[0],p[1],p[2])))
   (x,y),_,_=q.plan.at(u2);row.append(V((x,y,z2)));row=[V((sgn*p.x,p.y,p.z)) for p in row];rows.append([point(p) for p in row])
  if sgn>0:FOOT.update(front=[v[i].copy() for i in rows[0]],back=[v[i].copy() for i in rows[-1]],side=(B[0][0],B[-1][0]))
  for i in range(n-1):
   for k in range(K):
    ids=[rows[i][k],rows[i+1][k],rows[i+1][k+1],rows[i][k+1]];g=[(sgn*(A[i][0]+7*k/K),A[i][1]),(sgn*(A[i+1][0]+7*k/K),A[i+1][1]),(sgn*(A[i+1][0]+7*(k+1)/K),A[i+1][1]),(sgn*(A[i][0]+7*(k+1)/K),A[i][1])]
    if sgn>0:ids=ids[::-1];g=g[::-1]
    if len({tuple(round(c,4) for c in v[j]) for j in ids})>2:_face(ids,'Case',[q.case_skin(*c) for c in g])
  tag('Side')
  vents=[]
  if mid and sgn>0:
   vents=[('P',a) for a in q.VENTS]
  def place(u,d,z):
   (x,y),_,k=q.plan.at(u)
   if not d:TRUE.append(((sgn*x,y,z),(sgn*k[0],k[1],0)))
   return (sgn*(x-k[0]*d),y-k[1]*d,z)
  with bent(place,lambda mt,u,z,c:q.case_side(u,z,sgn>0),side_lines(),flip=sgn<0):
   out=B[::-1];rim=[point((u,0,z)) for u,z in out];cut('Case',0,out,rim,vents,3.,.3 if hi else 0,{i:(3.,[],'Ink',1) for i in range(len(vents))})
def cuts_world():
 """The foot windows seen from below, as steps in the outline: (x right, x left, depth)."""
 return [(x+w/2,x-w/2) for x,w,z in q.NOTCH] if mid else []
def top_parts():
 """Tray door, lid and sheet feeder frame fill the opening, with a real gap round each."""
 E=samples();lines=[(2,q.edge(s)[0][1]) for s in E[1:-1]];S=q.SEAM-q.GAP;lip=.7 if hi else 0;s0=q.sf(q.DOOR[0])-3.4;s1=q.doortop();s3=q.sy(14.2);s4=q.sr(q.BACK)-q.GAP;g=.8
 tag('Dark backing')
 deep=lambda x,d,s:on_skin(x,d+7.4*max(0,min(1,(q.sf(52)-s)/8)),s)   # further back at the tray's foot, where its lower edge swings in
 with bent(deep if near else on_skin,skin_uv,lines+([(2,q.sf(52)),(2,q.sf(52)-8)] if near else [])):
  if near:cut('Ink',3.6,[(-S-3,s0-3),(S+3,s0-3),(S+3,s4+3),(-S-3,s4+3)],[point((x,3.6,s)) for x,s in((-S-3,s0-3),(S+3,s0-3),(S+3,s4+3),(-S-3,s4+3))],[rect(-119.4,119.4,q.sy(q.SLOT[0])-.4,q.sy(q.SLOT[1])+.4)],.4,0)
 tag('Output tray door')
 N=[10,6,4,3][lod];bite=[(27*cos(pi*i/N),s1-4.6*sin(pi*i/N)**.8) for i in range(N+1)] if N else []
 out=('P',q.door(0,*((10,4) if hi else (6,2) if lod<2 else (4,1)))[1:]+(q.latches(s1)[0] if lod<2 else [])+bite+(q.latches(s1)[1] if lod<2 else [])+[(-S,s1)])
 with bent(on_skin,skin_uv,lines):
  sheet('Case',0,out,[],3.,lip,{})
 if mid:
  tag('Tray hinge')
  z,d=q.TURN;(y,_),_,_=q.top.at(q.sf(z))
  for x in(-1,1):pin('Case',(x*(q.SEAM-3.6),y+d,z),1.1,5.,'X',[6,4,3,3][lod])
 tag('Lid')
 bs=q.sy(q.BADGE[1]);w,h=q.BADGE[2:]
 with bent(on_skin,skin_uv,lines):
  sheet('Case',0,rect(-S,S,s1+g,s3),[(0,bs,w,h,1.6)] if lod<2 else [],3.,lip,{0:(.45,[],'Detail',1)} if lod<2 else {})
  if lod>1:face([point((i*w/2,-.15,bs+j*h/2)) for i,j in((-1,-1),(1,-1),(1,1),(-1,1))],'Detail')
 tag('Sheet feeder frame')
 with bent(on_skin,skin_uv,lines):
  sheet('Case',0,rect(-S,S,s3+g,s4),[rr(-119.,119.,q.sy(q.SLOT[0])-.4,q.sy(q.SLOT[1])+.4,.8)] if near else [],7. if near else 3.,lip)
def slot():
 """Inside of the feeder: dark well, sloped rest, shaft with two rubber pick-up rollers."""
 a,b=q.SLOT;X=119.6;z0=30;z=lambda y:q.top.at(q.sy(y))[0][1]-6.8
 yb=lambda h:q.py(h)+5.6
 tag('Feeder well')
 P=[(a-.8,z(a)),(a-.8,z0),(yb(z0),z0),(yb(z(b)-3),z(b)-3),(b+.8,z(b)-3),(b+.8,z(b))]
 L=[[point((sx*X,y,h)) for y,h in P] for sx in(-1,1)]
 for i in range(len(P)-1):face([L[0][i+1],L[0][i],L[1][i],L[1][i+1]],'Carbon')
 for k in(0,1):face(L[k][::-1] if k else L[k],'Carbon')
 if near:
  tag('Rollers');h=80;y=q.py(h)-2.6-9.2;lathe('Nickel',(0,y,h),[(-119,2.6),(-107,2.6),(107,2.6),(119,2.6)],[8,6,3,3][lod],'X')
  for x in(-58,58):lathe('Carbon',(x,y,h),[(-9,9),(9,9)],[14,8,4,4][lod],'X');lod<3 and pin('Case',(x,y,h),5,24,'X',[8,6,3,3][lod])
def guides():
 """Left and right edge guides on the paper shaft (photo ref43): a cheek with a rounded lobe against the paper, open and ribbed on the far side. All gaps are real: see form.py SHAFT."""
 zl=q.top.at(q.sy(q.SLOT[1]))[0][1]-9.8;ys,zs,rs,bore,tube,reach=q.SHAFT;n=[10,6,4,4][lod];k_=[4,2,1,1][lod]
 q2=lambda a,b,c:[tuple(a[j]*(1-t)**2+b[j]*2*t*(1-t)+c[j]*t*t for j in(0,1)) for t in[(i+1)/k_ for i in range(k_)]]
 A,T_,E_=(40.,118.5),(55.5,124.8),(67.4,114.);z0=zl+.6;rb=bore+.3/cos(pi/n);ring=[(ys+rb*cos(2*pi*i/n),zs+rb*sin(2*pi*i/n)) for i in range(n)]
 P=[(18.4,z0),(18.4,101.5),A]+q2(A,(48.,124.8),T_)+q2(T_,(65.6,124.8),E_)+[(65.5,101.),(65.5,z0)]
 if near:
  tag('Paper shaft')
  L_=119.9 if hi else 109.2   # from wall to wall; far off it only shows between the guides
  k_n=4 if hi else 1;[lathe('Case',(0,ys,zs),[(-L_+2*L_/k_n*i,rs),(-L_+2*L_/k_n*(i+1),rs)],n,'X',caps=False) for i in range(k_n)]
 for k,sg in enumerate((1,-1)):
  down=q.BLUE if sg<0 else 0;tag('Edge guide')   # the left one is navy, photos ref41 and ref43
  side_=boxed(sg*108,40,100,1,down)
  for inner in(1,0):
   # cheek looks towards the paper, pockets look outwards
   yaw=(90 if sg<0 else -90) if inner else (-90 if sg<0 else 90)
   with at(pos=(sg*(109.4 if inner else 118.0),0,0),yaw=yaw):
    e=(frame.to_3x3()@V((1,0,0))).y;ccw=lambda l:l if sum(p[0]*r[1]-p[1]*r[0] for p,r in zip(l,l[1:]+l[:1]))>0 else l[::-1];o=ccw([(y*e,z) for y,z in P])
    with mapped(lambda ps,i=inner:side_(ps) if max(p.x for p in ps)-min(p.x for p in ps)>.8*max(max(p[a_] for p in ps)-min(p[a_] for p in ps) for a_ in(1,2)) or max(p.x for p in ps)-min(p.x for p in ps)>2 else [q.case_guide(p.y-16,p.z-60,0 if i else 1,sg<0) for p in ps]):
     h=[];fl={}
     if lod<2:h=[('P',ccw([(e*a_,b_) for a_,b_ in ring]))]
     if lod<2 and not inner:
      for c in([(20.9,z0+2.5),(36.,z0+2.5),(36.,112.2),(20.9,100.3)],[(38.5,z0+2.5),(56.8,z0+2.5),(56.8,101.2),(64.,102.6),(65.,113.4),(60.6,120.6),(54.,122.2),(47.,120.2),(38.5,114.2)]):fl[len(h)]=(3.4,[],'Case',.985);h.append(('P',ccw([(e*a_,b_) for a_,b_ in c])))
     sheet('Case',0,('P',o),h,4.3,.3 if hi else 0,fl)
  if mid:   # sleeve that keeps the guide square on the shaft
   l0,l1=sg*(109.4 if lod<2 else 109.05),sg*(109.4-reach);pr=[(l0+sg*.3,bore),(l1,bore),(l1,tube),(l0+sg*.3,tube)]
   with mapped(side_):lathe('Case',(0,ys,zs),pr if sg>0 else pr[::-1],n,'X',caps=False)
def support():
 """Paper rest behind the sheets, photo ref41 and drawing item 102: tall, drawn in at the waist, rounded top corners, domed top with a finger notch and a shallow scoop below it."""
 n=[9,5,2,1][lod];L=188.;z0=52.;hw=lambda t:85+11*t**1.5-4*sin(pi*t);dome=lambda x:L-8*(x/95)**2
 side=[(hw(i/n),i/n*(L-20)) for i in range(n+1)];top_=[(x,dome(x)) for x in[88-176*i/n for i in range(n+1)]];r=[4,2,1,0][lod]
 cor=[(hw((L-20)/(L-20))*(1-t)**2+95.6*2*t*(1-t)+88*t*t,(L-20)*(1-t)**2+(L-9)*2*t*(1-t)+dome(88)*t*t) for t in[(i+1)/(r+1) for i in range(r)]]
 if mid:c=[8,5,2,2][lod];top_=[p for p in top_ if p[0]>16]+[(15*cos(pi*j/c),dome(15*cos(pi*j/c))-6.*sin(pi*j/c)) for j in range(c+1)]+[p for p in top_ if p[0]<-16]
 o=side+cor+top_+[(-x,z) for x,z in cor[::-1]]+[(-x,z) for x,z in side[::-1]];tag('Paper support')
 with at(pos=(0,q.py(z0)+2.3,z0),tilt=-q.LEANP):
  own=lambda ps,I=frame.inverted():small(ps) if abs((I.to_3x3()@tilt_(ps)).y)<.5 else [q.case_plate((I@p).x,(I@p).z) for p in ps]
  scoop=[('P',[(38*cos(pi+pi*i/9),L-24+60*sin(pi+pi*i/9)) for i in range(10)])] if hi else []
  with mapped(own):sheet('Case',0,('P',o),scoop,1.5,.4 if hi else 0,{0:(.7,[],'Case',.97)} if scoop else {})
  back=[(-x,z) for x,z in o][::-1];h=[('P',inset(back,3.4))] if mid else []
  with at(pos=(0,3,0),yaw=180):
   I2=frame.inverted()
   with mapped(lambda ps:small(ps) if abs((I2.to_3x3()@tilt_(ps)).y)<.5 else [q.case_plate(-(I2@p).x,(I2@p).z) for p in ps]):sheet('Case',0,('P',back),h,1.5,.4 if hi else 0,{0:(1.2,[],'Case',1)} if h else {})
def paper():
 """Letter sheets leaning in the feeder: a short stack, with two that slid and curled away from it."""
 H=219.;W=107.95
 def sheet_(off,yaw,up,bow,twist,thick,n,tuv,back=0.):
  m_=[7,4,2,1][lod];g=[]
  for i in range(m_+1):
   t=i/m_;row=[]
   for j in range(n+1):
    x=-W+2*W*j/n;fwd=bow*max(0,t-.45)**2*4+twist*(x/W)*max(0,t-.5)**2*4+.5*sin(3*t+x*.02)*t;row.append((x+yaw*t*H,-fwd-off,t*H+up))
   g.append(row)
  F_=[[point(p) for p in r] for r in g];K_=[[point((p[0],p[1]+thick+back*max(0,p[2]/H-.45)**2*4,p[2])) for p in r] for r in g]
  uvf=lambda r,c,s:(((c/n) if not s else 1-c/n)*.49+(0 if not s else .505)+.002,(r/m_)*.93+.002)
  for i in range(m_):
   for j in range(n):
    face([F_[i][j],F_[i][j+1],F_[i+1][j+1],F_[i+1][j]],'Paper',[uvf(i,j,0),uvf(i,j+1,0),uvf(i+1,j+1,0),uvf(i+1,j,0)]);face([K_[i][j],K_[i+1][j],K_[i+1][j+1],K_[i][j+1]],'Paper',[uvf(i,j,1),uvf(i+1,j,1),uvf(i+1,j+1,1),uvf(i,j+1,1)])
   if thick>.5:
    a,b=i/m_,(i+1)/m_
    face([F_[i][0],F_[i+1][0],K_[i+1][0],K_[i][0]],'Paper',[(a,.945),(b,.945),(b,.995),(a,.995)]);face([F_[i][n],K_[i][n],K_[i+1][n],F_[i+1][n]],'Paper',[(a,.945),(a,.995),(b,.995),(b,.945)])
  if thick>.5:
   for j in range(n):face([F_[m_][j],F_[m_][j+1],K_[m_][j+1],K_[m_][j]],'Paper',[(j/n,.945),((j+1)/n,.945),((j+1)/n,.995),(j/n,.995)]);face([F_[0][j],K_[0][j],K_[0][j+1],F_[0][j+1]],'Paper',[(j/n,.945),(j/n,.995),((j+1)/n,.995),((j+1)/n,.945)])
 with at(pos=(0,q.py(35),35),tilt=-q.LEANP):
  tag('Paper stack');sheet_(1.6 if mid else 2.4,0,0,2. if mid else 8.,0,3.4 if mid else 4.2,[4,3,2,1][lod],0,0 if mid else 6.)
  if mid:tag('Loose sheets');sheet_(2.1,.0022,1.2,5.5,1.6,.12,[4,3,2,2][lod],0);sheet_(2.6,-.0035,-.8,9.5,-3.,.12,[4,3,2,2][lod],0)
def controls():
 a,b,c,d=q.PANEL;y=-99.7;g=.3
 k_=lambda x,z,r:(x,z,2*r,2*r,r)
 for sg in(1,-1):
  tag('Control panel' if sg>0 else 'Lamp panel');h=[];fl={}
  if sg>0:
   h.append(k_(*q.POWER,10.6));fl[0]=(3.,[],'Carbon',.97)
   for x,z in q.OVAL:fl[len(h)]=(2.4,[],'Ink',1);h.append((x,z,12.4,5.8,2.9))
   for x,z in q.LEDS:fl[len(h)]=(1.2,[],'Ink',1);h.append(k_(x,z,1.35))
  else:
   for x,z in q.LAMP:fl[len(h)]=(1.7,[],'Ink',.98);h.append((x,z,9.6,5.8,1.))
  with bent(on_skin,skin_uv,[]):sheet('Detail',0,rr(sg*a+g if sg>0 else -b+g,b-g if sg>0 else -a-g,q.sf(c)+g,q.sf(d)-g,2.2),[(o[0],q.sf(o[1]),*o[2:]) for o in h] if lod<2 else [],2.6,.3 if hi else 0,fl if lod<2 else {})
 x,z=q.POWER
 tag('Power button');n=[16,12,8,8][lod]
 lathe('Carbon',(x,y,z),[(-2.9,10.),(-.2,10.),(.35,9.5),(.35,8.6),(-.3,8.2),(-2.9,8.2)] if hi else [(-2.9,10.),(.3,9.7),(.3,8.3),(-2.9,8.2)] if lod<2 else [(-.2,10.),(.3,9.4)],n,'F',caps=lod>1)
 with mapped(cap(x,z)):lathe('Detail',(x,y,z),[(-2.8,7.7),(1.1,7.7),(1.7,7.2),(1.95,5.),(1.75,2.5),(1.6,.6)] if hi else [(-2.8,7.7),(1.2,7.7),(1.8,6.),(1.6,1.)] if lod<2 else [(.2,7.7),(1.8,6.4)],n,'F')
 for i,(x,z) in enumerate(q.OVAL):
  tag('Button');P=[(-2.2,0),(.75,0),(1.2,.4),(1.45,1.3)] if hi else [(-2.2,0),(1.2,0)]
  with mapped(cap(x,z)):rings([[(x+u,y-l,z+t) for u,t in loop(11.2-2*i_,4.6-2*i_,2.3-i_,[4,2,1,1][lod])] for l,i_ in P],'Detail')
 for i,(x,z) in enumerate(q.LEDS):
  tag('Lamp')
  with mapped(lambda ps,i=i:[q.detail('green' if i==0 else 'red',.5+((p.x*3)%1),.5+((p.z*3)%1)) for p in ps]):lathe('Detail',(x,y,z),[(-1.1,1.2),(-.1,1.2),(.25,.8),(.35,.2)] if lod<2 else [(-.2,1.4),(.35,.9)],[8,5,3,3][lod],'F')
 for x,z in q.LAMP:
  tag('Lamp')
  with mapped(lambda ps:[q.detail('red',.5+((p.x*3)%1),.5+((p.z*3)%1)) for p in ps]):rings([[(x+u,y-l,z+t) for u,t in loop(8.6-2*i_,4.8-2*i_,1.-i_*.5,[2,1,0,0][lod])] for l,i_ in([(-1.6,0),(-.5,0),(-.1,.5),(.05,1.4)] if hi else [(-1.6,0),(-.1,.2)] if lod<2 else [(-.2,0),(.35,.2)])],'Detail')
def switch():
 """Rocker switch in its snap-in frame, from photo rocker-switch. The top half is pressed in."""
 x,z,w,h=q.SWITCH;tag('Mains switch')
 with rear(x,z):
  sheet('Carbon',-1.5,(0,0,w,h,1.2),[(0,0,11.8,22.4,.5)],1.6,.45 if hi else 0,{0:(7.5,None,'Carbon',1)})
  prof=[(-10.4,6.5),(-10.4,-3.),(-9.8,-3.4),(-.6,.4),(.6,.4),(10.,1.6),(10.4,2.),(10.4,6.5)];L=[[point((s*5.15,b,a)) for a,b in prof] for s in(-1,1)];I=frame.inverted()
  with mapped(lambda ps:[q.detail('rocker',max(-5.5,min(5.5,(I@p).x)),max(-11,min(11,(I@p).z))) for p in ps]):
   for i in range(len(prof)-1):face([L[0][i],L[1][i],L[1][i+1],L[0][i+1]],'Detail' if 0<i<len(prof)-2 else 'Carbon')
   face(L[0][::-1],'Carbon');face(L[1],'Carbon')
def dee(W,H,r,n):
 """Outline of the printer port's shell: a long D with its short side down."""
 return q.bend([(W/2,H/2),(-W/2,H/2),(-W/2+2.2,-H/2),(W/2-2.2,-H/2)],r,n)
def foot_plate(w,top,holes=()):
 """Galvanised frame plate behind a foot window, down to the floor line."""
 low=-(V((0,0,frame.translation.z)).z-q.ZB-.12)/cos(radians(q.LEAN));sheet('Nickel',0,rect(-w/2-1.5,w/2+1.5,low,top),list(holes),1.,0)
def port():
 """36 way Centronics receptacle in its foot window, photo ref43. Sizes from photo centronics-36f, scaled on the 2.159 mm contact pitch, and from the
 maker's drawing centronics-36-drawing: flange 62.1 x 15.7, shell 48.1 x 12.1 standing 8.5 out, slot 43 x 6.2, contacts on both long walls."""
 x,z,w,h=q.PORT;n=[4,2,0,0][lod];lip=.3 if hi else 0;O=dee(48.1,12.1,3.,n);I_=dee(47.1,11.1,2.5,n)
 with rear(x,z,-q.PORTSINK):
  tag('Printer port plate');foot_plate(w,h/2+1.5)
  tag('Printer port shell');sheet('Nickel',-1.4,('P',q.bend([(30.9,7.85),(-30.9,7.85),(-30.9,-7.85),(30.9,-7.85)],1.5,n)),[('P',I_)],1.4,lip,{0:(1.,None,'Nickel',1)})
  R_=[(-1.4,O),(-9.5,O),(-9.8,dee(47.6,11.6,2.7,n)),(-9.5,I_),(-8.9,I_)] if hi else [(-1.4,O),(-9.8,O),(-9.8,I_),(-8.9,I_)];prev=None
  for y,L in R_:
   now=[point((a,y,b)) for a,b in L]
   if prev:
    for j in range(len(now)):k=(j+1)%len(now);face([prev[j],prev[k],now[k],now[j]],'Nickel')
   prev=now
  tag('Printer port insulator');cut('Carbon',-8.9,I_,[point((a,-8.9,b)) for a,b in I_],[(0,0,43.,6.2,.4)],8.4,0,{0:(8.4,[],'Carbon',1)})
  tag('Port contacts')
  if hi:
   for k in range(18):
    c=(k-8.5)*2.159
    for s in(1,-1):
     p=[point((c+a*.55,y,s*b)) for y,b in((-.7,2.68),(-6.9,2.68),(-7.7,3.12)) for a in(-1,1)]
     for j in(0,1):F_=[p[2*j],p[2*j+1],p[2*j+3],p[2*j+2]];face(F_ if s>0 else F_[::-1],'Brass')
     for a in(0,1):
      p2=[p[a],p[2+a],p[4+a],point((c+(2*a-1)*.55,-.7,s*3.12))];face(p2 if (a==0)==(s>0) else p2[::-1],'Brass')
  else: # far off the row of contacts is one bright bar on each long wall
   for s in(1,-1):
    F_=[point((a*18.9,y,s*2.68)) for a,y in((-1,-.7),(1,-.7),(1,-6.9),(-1,-6.9))];face(F_ if s>0 else F_[::-1],'Brass')
  for s in(-1,1):
   tag('Port end block');front('Nickel',(s*27.6,-2.5,0),(5.4,2.4,13.4),.8,.3 if hi else 0)
   screw(s*27.6,-3.7,0,2.35,'Nickel')
   tag('Bail latch');wire(s)
def q_(P):
 "One extra point on each side of a bend, so a wire turns in two steps."
 o=[P[0]]
 for a,b,c in zip(P,P[1:],P[2:]):o+=[tuple(b[i]+(a[i]-b[i])*.22 for i in range(3)),tuple(b[i]+(c[i]-b[i])*.22 for i in range(3))]
 return o+[P[-1]]
def wire(s):
 """Spring wire latch: two ends hooked in the block, a waist, then a wide bow with a rounded tip."""
 e=lambda u,b:(s*(26.9+u*.62),-2.9-u*.785,b);P=[e(0,4.6),e(2.2,4.4),e(8.5,7.6),e(11.,7.4),e(17.3,2.),e(18.6,0)];P+=[(a,b,-c) for a,b,c in P[-2::-1]]
 if hi:sweep('Nickel',q_(P),.62,5)
 elif lod<2:sweep('Nickel',P,.7,4)
 else:sweep('Nickel',P[::2],.8,3)
def strip():
 """Lower foot window with the frame strip and its two screws, photo ref43."""
 x,w,z=q.NOTCH[0];tag('Frame strip')
 with rear(x,7.,-q.PORTSINK):
  foot_plate(w,z-7+1.5)
  if mid:
   for s in(-1,1):screw(s*16.5,0,1.2,3.1,'Nickel')
def inlet():
 """IEC 60320 C14 inlet in its recessed block, photos qcpsu2 and ref43: raised frame, two rounded ears lower than it, cut corners and earth pin at the top, 40 mm between screws."""
 x,z=q.INLET;tag('Power inlet');lip=.35 if hi else 0
 c14=lambda w,h,c,r=0,n=3:q.bend([(w,h-c),(w-c,h),(-w+c,h),(-w,h-c),(-w,-h),(w,-h)],r,n)
 with rear(x,z,-q.INSINK):
  I_=c14(12.2,8.2,4.1,.8 if hi else 0,[2,1,0,0][lod]);F_=q.bend([(14.8,11.2),(-14.8,11.2),(-14.8,-11.2),(14.8,-11.2)],1.6,[3,1,0,0][lod])
  sheet('Carbon',-q.LIFT,('P',q.ear([5,3,1,1][lod])),[('P',F_)],q.LIFT,lip,{0:(.6,None,'Carbon',1)})
  tag('Inlet frame');sheet('Carbon',-q.LIFT-1.2,('P',F_),[('P',I_)],1.9,lip,{0:(14.4,[],'Carbon',.985)})
  if mid:
   for s in(-1,1):screw(s*20.,-q.LIFT,0,2.9,'Carbon')
  if hi:
   tag('Moulded rating');lettering('10A250VAC',(0,11.8,-7.3),2.1,.3,'Carbon');lettering('10',(-3.2,11.8,4.4),1.9,.3,'Carbon')
   for s in(-1,1):sheet('Carbon',11.65,(s*6.6,3.9,3.4,3.4,1.7),[],.2,0)   # ejector marks
  tag('Inlet pins')
  for a,b in((-7,-2),(7,-2),(0,2)):
   L_=[[point((a+i*(1-e),y,b+j*(2-e))) for i,j in((-1,-1),(1,-1),(1,1),(-1,1))] for y,e in(((11.6,0),(-.3,0),(-.8,.35)) if hi else ((11.6,0),(-.8,0)))]
   for c,d_ in zip(L_,L_[1:]):
    for k in range(4):face([c[k],c[k-3],d_[k-3],d_[k]],'Nickel')
   face(L_[-1],'Nickel')
def lettering(text,pos,size,deep,mat):
 """Raised moulded letters facing out of the wall, middle of the line at pos."""
 cu=bpy.data.curves.new('t','FONT');cu.body=text;cu.size=size*1.4;cu.align_x='CENTER';cu.resolution_u=1;cu.font=bpy.data.fonts.load('C:/Windows/Fonts/arial.ttf',check_existing=True);ob=bpy.data.objects.new('t',cu)
 me=ob.to_mesh();me.calc_loop_triangles();x,y,z=pos;P=[k.co.copy() for k in me.vertices];ids=[point((x+k.x,y-deep,z+k.y)) for k in P];low=[point((x+k.x,y+.05,z+k.y)) for k in P];ct={}
 for tr in me.loop_triangles:
  a,b,c=tr.vertices;T_=(a,b,c) if (P[b].x-P[a].x)*(P[c].y-P[a].y)-(P[b].y-P[a].y)*(P[c].x-P[a].x)>0 else (a,c,b)
  face([ids[k] for k in T_],mat)
  for i in range(3):ct.setdefault(frozenset((T_[i],T_[i-1])),[]).append((T_[i-1],T_[i]))
 for e in ct.values():
  if len(e)==1:
   a,b=e[0];face([ids[a],low[a],low[b],ids[b]],mat);d=P[b]-P[a]
   if d.length>.25:m=(P[a]+P[b])/2;o=V((d.y,-d.x,0)).normalized()*.07;SEAT.append([[c/1000 for c in frame@V((x+k.x,y-deep,z+k.y))-V((0,0,121.02))] for k in(m-o,m+o)])
 ob.to_mesh_clear();bpy.data.objects.remove(ob)
def base():
 """Underside: a flat foot rim that follows the housing, the floor plate a step above it, four rubber feet, screw wells and air slots."""
 tag('Underside');w5=5.;fr,bk=FOOT['front'],FOOT['back'];u0,u1=FOOT['side'];us=sorted({u0,u1,*[b for _,b in side_lines() if u0+1e-4<b<u1-1e-4]})
 side=[V((*q.plan.at(u)[0],q.ZB)) for u in us];d=q.PORTSINK;yb=bk[0].y;dy=d/q.REAR[0]
 half=[p for p in fr]+side[1:-1]+[p for p in bk[::-1]]                                # right half, front to back
 steps=[]
 for a,b in FOOT['cuts']:steps+=[V((a,yb,0)),V((a,yb-dy,0)),V((b,yb-dy,0)),V((b,yb,0))]
 loop_=half+steps+[V((-p.x,p.y,0)) for p in half[::-1]];outer=[(p.x,-p.y) for p in loop_][::-1]
 yf=fr[0].y+w5;in_=[];last=None
 for i in range([23,13,6,0][lod]):
  (x,y),_,k=q.plan.at(q.plan.length*i/([22,12,5,1][lod])*.6);c=(x-k[0]*w5,y-k[1]*w5)
  if c[1]>yf:
   if last and last[1]<=yf:t_=(yf-last[1])/(c[1]-last[1]);in_.append((last[0]+(c[0]-last[0])*t_,yf))
   if not in_ or c[0]-in_[-1][0]>.15:in_.append(c)
  last=c
 def mapping(ps):n=tilt_(ps);k=0 if abs(n.z)>.5 else 1;return [q.case_base(p.x+k*n.x*(p.z-1),p.y+k*n.y*(p.z-1)) for p in ps]
 wells=[(a,-b,8,8,4) for a in(-150,150) for b in(-52,60)] if mid else [];air=[('P',[(a+17+s*(15.6+1.4*cos(t)),-b+s*1.4*sin(t)) for s in(1,-1) for t in[radians(-90+180*i/1) for i in range(1+1)]]) for a in(-96,-52,-8) for b in(20,27,34,41,48)] if hi else []
 fl={i:(9.,[],'Case',.96) for i in range(len(wells))};fl.update({len(wells)+i:(2.4,[],'Ink',1) for i in range(len(air))})
 with at(pos=(0,0,2.4),tilt=90):
  with mapped(mapping):
   if mid:
    half=in_+[(in_[-1][0],yb-w5-1.5)];o=[(x,-y) for x,y in half+[(-x,y) for x,y in half[::-1]]][::-1]
    cut('Case',q.ZB-2.4,outer,[point((x,q.ZB-2.4,z)) for x,z in outer],[('P',o)],1.2,0,{0:(2.4-q.ZB,None,'Case',1)});cut('Case',0,o,[point((x,0,z)) for x,z in o],wells+air,2.4,.3 if hi else 0,fl)
   else:cut('Case',q.ZB-2.4,outer,[point((x,q.ZB-2.4,z)) for x,z in outer],[],1,0)
  if lod in(1,2):
   for a in(-96,-52,-8):
    for b in(20,27,34,41,48):face([point((a+17+i*17,-.12,-b+j*1.4)) for i,j in((-1,-1),(1,-1),(1,1),(-1,1))],'Ink')
  for i,(a,b,*_) in enumerate(wells):
   if mid:lathe('Nickel',(a,8.8,b),[(0,3.1),(1.3,2.6)] if lod<2 else [(0,3.1)]*1+[(.1,3.)],[10,6,4,4][lod],'F') # seen only when the printer is turned over
  if near:
   for a in(-158,158):
    for b in(-74,76):tag('Rubber foot');lathe('Carbon',(a,0,-b),[(0,8.2),(1.7,8.),(2.4,7.2)] if mid else [(q.ZB-2.4,8),(2.4,8)],[10,7,4,4][lod],'F')
def well_screws():
 if not mid:return
 for x,y in q.WELLS:
  s=q.sy(y);(a,b),_,n=q.top.at(s);tag('Case screw')
  with at(pos=(x,a-n[0]*14.6,b-n[1]*14.6),tilt=-degrees(atan2(n[1],-n[0]))):screw(0,0,0,3.6,'Nickel')
def Printer():
 global STEP
 global mid,near;mid=lod<3;near=True # every piece stays down to LOD2, only simpler
 STEP=[3,2,1,1][lod];PIECES[lod]=set()
 body()
 if near:top_parts();slot()
 guides()
 support();paper();base()
 if mid:controls();switch();port();strip();inlet();well_screws()

