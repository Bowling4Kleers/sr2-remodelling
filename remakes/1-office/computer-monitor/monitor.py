from mathutils.geometry import tessellate_polygon
import form as q
from math import hypot,tan
TILT=5.;PIVOT=(100.,-190.);DESK=224.
def world(p):
 a=radians(-TILT);y,z=p[1]-PIVOT[0],p[2]-PIVOT[1]
 return V((p[0],PIVOT[0]+y*cos(a)-z*sin(a),PIVOT[1]+y*sin(a)+z*cos(a)+DESK))
LED=14
PIECES={} # names of the pieces each level really builds
def piece(*n):PIECES.setdefault(lod,set()).update(n)
soft=[] # polylines whose edges get a moulded radius
def quad(ids,uvs,mat,flip):
 keep=[];e=[]
 for i,u in zip(ids,uvs):
  if all((v[i]-v[k]).length>1e-4 for k in keep):keep.append(i);e.append(u)
 if len(keep)<3:return
 if flip:keep=keep[::-1];e=e[::-1]
 face(keep,mat,e if e[0] is not None else None)
def grid(rows,mat,out,uvs=None,skip=()):
 """Rows of positions. out is a direction the finished face must look toward."""
 ids=[[point(p) for p in r] for r in rows];o=V(out);flip=None
 for i in range(len(rows)-1):
  for j in range(len(rows[0])-1):
   k=[ids[i][j],ids[i][j+1],ids[i+1][j+1],ids[i+1][j]];n=(v[k[2]]-v[k[0]]).cross(v[k[3]]-v[k[1]])
   if n.length<1e-6 or (i,j) in skip:continue
   quad(k,[uvs[i][j],uvs[i][j+1],uvs[i+1][j+1],uvs[i+1][j]] if uvs else [None]*4,mat,n.dot(o)<0)
def plate(outline,holes,pos,uv,mat,out):
 """Flat or gently bowed sheet with openings. Points are 2D, pos places them, uv maps them."""
 loops=[outline]+holes;pts=sum(loops,[]);ids=[point(pos(*p)) for p in pts];o=V(out)
 # Constrained Delaunay: a plain ear cut bridges bowed borders with slivers that catch the light as a false line
 from mathutils.geometry import delaunay_2d_cdt
 E=[];k=0
 for l in loops:E+=[(k+i,k+(i+1)%len(l)) for i in range(len(l))];k+=len(l)
 r=delaunay_2d_cdt([V(p).to_2d() if len(p)>2 else V((*p,0)).to_2d() for p in pts],E,[],2,1e-6)
 def inside(p,l):
  c=False
  for (a,b),(d,e) in zip(l,l[1:]+l[:1]):
   if (b>p[1])!=(e>p[1]) and p[0]<(d-a)*(p[1]-b)/(e-b)+a:c=not c
  return c
 bad=[(round(p[0],2),round(p[1],2)) for p,o_ in zip(r[0],r[3]) if len(o_)!=1]
 if bad:raise ValueError(f'Openings touch the panel edge or each other at {bad}; panel {[(round(x,1),round(z,1)) for x,z in outline]}')
 tr=[]
 for f in r[2]:
  c=sum((r[0][i] for i in f),V((0,0)))/3
  if inside(c,outline) and not any(inside(c,l) for l in holes):tr.append([r[3][i][0] for i in f])
 for t in tr:
  a,b,c=[v[ids[i]] for i in t];n=(b-a).cross(c-a)
  if n.length<1e-5:continue
  quad([ids[i] for i in t],[uv(*pts[i]) if uv else None for i in t],mat,n.dot(o)<0)
def bridge(a,b,mat,out,ua=None,ub=None,closed=False,mid_=None):
 """Joins two rows that hold a different number of points, so a fine edge can meet a coarse one with no crack.
 out is a direction, or a function of the face's middle for rounds."""
 A,B=[[point(p) for p in r] for r in (a,b)]
 if closed:A.append(A[0]);B.append(B[0]);ua=ua and ua+ua[:1];ub=ub and ub+ub[:1]
 def run(r):
  L=[0]
  for i,j in zip(r,r[1:]):L.append(L[-1]+(v[j]-v[i]).length)
  return [k/L[-1] for k in L]
 x,y=run(A),run(B);i=j=0
 while i<len(A)-1 or j<len(B)-1:
  if j==len(B)-1 or (i<len(A)-1 and x[i+1]<=y[j+1]+1e-9):t=[(A,ua,i),(A,ua,i+1),(B,ub,j)];i+=1
  else:t=[(A,ua,i),(B,ub,j+1),(B,ub,j)];j+=1
  k=[p[q_] for p,_,q_ in t];n=(v[k[1]]-v[k[0]]).cross(v[k[2]]-v[k[0]]);c=(v[k[0]]+v[k[1]]+v[k[2]])/3
  if n.length>1e-7:quad(k,[u[q_] if u else None for _,u,q_ in t],mat,n.dot(V(out(c) if callable(out) else out))<0)
def rect(a,b,c,d):return [(a,c),(b,c),(b,d),(a,d)]
def oval(x,z,a,b,n):return [(x+a*cos(2*pi*i/n),z+b*sin(2*pi*i/n)) for i in range(n)]
def bars(c,a,b,rows,half,surf,inn,uv,d=1.2,deep=4.6,g=None):
 """Cross bars of one vent column. They sit below the ribs, as moulded."""
 g=g or q.GW;cuts=[a]+[k for r in sorted(rows) for k in (r-half,r+half)]+[b]
 for s,t in zip(cuts[::2],cuts[1::2]):
  if t-s<.05:continue
  L=[surf(x,k) for k in (s,t) for x in (c-g,c+g)];I=V(inn)
  top=[V(p)+I*d for p in L];low=[V(p)+I*deep for p in L]
  grid([top[:2],top[2:]],'Cowl' if uv is q.uvT else 'Bezel',-I,[[uv(x,k) for x in (c-g,c+g)] for k in (s,t)])
  along=(V(L[2])-V(L[0])).normalized()
  if rows:grid([top[:2],low[:2]],P,-along);grid([top[2:],low[2:]],P,along)
def bezel():
 part('Front bezel');piece('front bezel','screen recess')
 # Folded recess: rectangles grow faster sideways than up, which leaves the crease that fades out from each screen corner
 k_=[0,.18,.36,.55,.76,1] if hi else [0,.3,.65,1] if mid else [0,.4,1] if near else [0,.5,1]
 fx=[-1,-.8,-.6,-.4,-.18,0,.18,.39,.56,.78,1] if mid else [-1,-.5,0,.5,1] if near else [-1,0,1]
 fz=[-1,-.7,-.35,0,.35,.7,1] if mid else [-1,0,1]
 def ring(k):
  w,h=q.A+30*k,q.B+14*(1-(1-k)**1.55);out=[]
  P_=[(f*w,q.ZC+h) for f in fx]+[(w,q.ZC-f*h) for f in fz[1:]]+[(-f*w,q.ZC-h) for f in fx[1:]]+[(-w,q.ZC+f*h) for f in fz[1:]]
  for x,z in P_:
   rx=max(-q.A,min(q.A,x));rz=max(q.ZC-q.B,min(q.ZC+q.B,z));f=q.front(x,z);g=q.glass(rx,rz)-1.6
   out.append((x,f+(g-f)*(1-k)**2,z))
  return out
 rows=[ring(k) for k in k_];grid(rows,'Bezel',(0,-1,0),[[q.uvF(p[0],p[2]) for p in r] for r in rows])
 inner=rows[-1]
 grid([[(x*.985,y+7,q.ZC+(z-q.ZC)*.98) for x,y,z in rows[0]],rows[0]],X,(0,-1,0))
 def zt(x):return 162+8*(1-(x/199)**2)
 def zb(x):return -162-14*(1-(x/199)**2)
 def rim(f):x=199*f;return x,zt(x),zb(x)
 fp=lambda x,z:(x,q.front(x,z),z)
 # top and side bands
 n=len(fx);t0=inner[:n]
 grid([[p for p in t0],[fp(rim(f)[0],rim(f)[1]) for f in fx]],'Bezel',(0,-1,0),[[q.uvF(p[0],p[2]) for p in t0],[q.uvF(rim(f)[0],rim(f)[1]) for f in fx]])
 for s in (-1,1):
  a=[p for p in inner if abs(p[0]-s*192.5)<.01];a=sorted(set(a),key=lambda p:p[2]);b=[]
  for p,f in zip(a,fz):z=162*f;b.append(fp(s*199,z))
  grid([a,b],'Bezel',(0,-1,0),[[q.uvF(p[0],p[2]) for p in a],[q.uvF(p[0],p[2]) for p in b]])
 # bottom band with the openings for the controls
 rs=[0,.4,.92,1] if mid else [0,1];rows=[]
 for r in rs:rows.append([(f*(192.5+6.5*r),(1-r)*(q.ZC-q.B-14)+r*zb(199*f)) for f in fx])
 skip=[]
 if mid:
  i=1;j0=fx.index(-.18);j1=fx.index(.18);k0=fx.index(.39);k1=fx.index(.56);skip=[(i,j) for j in range(j0,j1)]+[(i,j) for j in range(k0,k1)]
  N=[20,12,8,6][lod];K=q.BUTTONS
  round_=lambda name,g=.45:oval(*K[name][:2],K[name][2]+g,K[name][2]+g,N)
  for j,k,h in ((j0,j1,[round_('menu'),round_('enter'),oval(0,-163,11,4.9,N)]),(k0,k1,[round_('power'),oval(*K['led'][:2],1.2,1.2,LED)])):
   line=rows[1][j:k+1]+rows[2][j:k+1][::-1];plate(line,h,fp,q.uvF,'Bezel',(0,-1,0))
   for l in h:
    lamp_=len(l)==LED;d=1.1 if lamp_ else 7;c=l+[l[0]];cx=sum(p[0] for p in l)/len(l);cz=sum(p[1] for p in l)/len(l)
    a_=[point(fp(*p)) for p in c];b_=[point((p[0],q.front(*p)+d,p[1])) for p in c]
    for i_ in range(len(l)):
     m_=[a_[i_],a_[i_+1],b_[i_+1],b_[i_]];n_=(v[m_[2]]-v[m_[0]]).cross(v[m_[3]]-v[m_[1]]);quad(m_,[None]*4,X if lamp_ else P,n_.dot(V((cx-c[i_][0],0,cz-c[i_][1])))<0)
    o_=point((cx,q.front(cx,cz)+d,cz))
    for i_ in range(len(l)):quad([b_[i_],b_[i_+1],o_],[None]*3,'Pilot' if lamp_ else X,(v[b_[i_+1]]-v[b_[i_]]).cross(v[o_]-v[b_[i_]]).y>0)
 p3=[[fp(*p) for p in r] for r in rows];grid(p3,'Bezel',(0,-1,0),[[q.uvF(*p) for p in r] for r in rows],skip)
 # outer return to the seam
 def lap(y):
  k=1+y/58 if y<0 else 1;out=[]
  for part_ in range(4):
   for f in (fx if part_%2==0 else fz)[(0 if not part_ else 1):]:
    if part_==0:x,z=f*199,None
    elif part_==1:x,z=199,-162*f
    elif part_==2:x,z=-f*199,None
    else:x,z=-199,162*f
    out.append((part_,f,x,z))
  return out
 def at_(e,t):
  # t 0 at the front edge, 1 at the seam
  p_,f,x,z=e;up=p_==0;dn=p_==2
  if up or dn:
   z0=zt(x) if up else zb(x);y0=q.front(x,z0);xs=x/199*q.XH;z1=q.roof(xs,0) if up else -162-10*(1-(xs/q.XH)**2)
  else:y0=q.front(x,z);xs=x/199*q.XH;z0=z1=z
  y=y0+(-.6-y0)*t;return (x+(xs-x)*sqrt(t),y,z0+(z1-z0)*t)
 E=lap(0);ts=[0,.4,1] if mid else [0,1];nx=len(fx);nz=len(fz)-1
 segs=[(0,nx-1,(0,0,1),0),(nx-1,nx-1+nz,(1,0,0),1),(nx-1+nz,2*nx-2+nz,(0,0,-1),2),(2*nx-2+nz,2*nx-2+2*nz,(-1,0,0),3)]
 for a,b,o,kind in segs:
  R=[[at_(e,t) for e in E[a:b+1]] for t in ts]
  uv_=None if kind==2 else [[q.uvT(p[0],p[1]) if kind==0 else q.uvS(p[1],p[2]) for p in r] for r in R]
  grid(R,'Cowl' if uv_ else P,o,uv_)
 if hi:
  def under(x,y):
   xf=x*199/q.XH;y0=q.front(xf,zb(xf));t=(y-y0)/(-.6-y0);x=xf+(x-xf)*sqrt(t);return (x,y,zb(xf)+(-162-10*(1-(x/q.XH)**2)-zb(xf))*t-.3)
  cast(under,-34,-24,q.CAST[1])
 soft.append([at_(e,0) for e in E])
 for i in (0,nx-1,nx-1+nz,2*nx-2+nz):soft.append([at_(E[i],t) for t in ts])
 if near:
  lip=[at_(e,1) for e in E];inn=[(x*.984,y,z*.982) for x,y,z in lip];grid([lip,inn],P,(0,1,0))
  grid([inn,[(x,.8,z) for x,y,z in inn]],X,(0,0,1)) if False else rings([[ (x,-.7,z) for x,y,z in inn[:-1]],[(x,.7,z) for x,y,z in inn[:-1]]],X,False)
def thin_(l,tol=.09):
 "Closed outline without the points that change it by less than tol millimetres."
 def go(a):
  if len(a)<3:return a
  p,r=V(a[0]).to_2d(),V(a[-1]).to_2d();d=r-p;L=max(d.length,1e-9);w=[abs((V(b).to_2d()-p).cross(d))/L for b in a[1:-1]];k=max(range(len(w)),key=w.__getitem__)
  return [a[0],a[-1]] if w[k]<tol else go(a[:k+2])[:-1]+go(a[k+1:])
 k=max(range(len(l)),key=lambda i:(l[i][0]-l[0][0])**2+(l[i][1]-l[0][1])**2);return go(l[:k+1])[:-1]+go(l[k:]+l[:1])[:-1]
def controls():
 part('Front controls')
 K=q.BUTTONS;N=[20,12,8,6][lod]
 def key(line,cx,cz,h,mat=P):
  y=q.front(cx,cz);R=[]
  for l,s in ((5,1),(-h+1,1),(-h+.35,.95),(-h,.86)) if hi else ((5,1),(-h,.95)):R.append([(cx+(x-cx)*s,y+l,cz+(z-cz)*s) for x,z in line])
  rings([r for r in R],mat,False);l=R[-1];ids=[point(p) for p in l];quad(ids,[q.uvF(p[0],p[2]) for p in l],'Bezel',(v[ids[1]]-v[ids[0]]).cross(v[ids[2]]-v[ids[1]]).y>0)
 for n in ('menu','enter','power'):piece(n+' button')
 for n in ('menu','enter'):x,z,r=K[n];key(oval(x,z,r,r,N),x,z,2.2)
 x,z,r=K['power'];key(oval(x,z,r,r,N),x,z,3.)
 # Minus and plus share one oval, split by a thin fixed rib
 piece('minus button','plus button','sleep light')
 for s in (-1,1):
  m_=N//2;l=[(s*(.85+9.6*cos(pi/2-pi*i/m_)),-163+4.45*sin(pi/2-pi*i/m_)) for i in range(m_+1)]
  l=l[::-1] if s>0 else l;key(l,s*4.6,-163,2.2)
 if mid:box(P,(0,q.front(0,-163)+1.5,-163),(.8,6,8.6))
 else:x,z=q.BUTTONS['led'][:2];y=q.front(x,z)-.25;grid([[(x+a,y,z+b) for a in(-1.1,1.1)] for b in(-1.1,1.1)],'Pilot',(0,-1,0))
 # Embossed marks, raised off the plastic. Outlines are traced from photo crt-m780-09 (art/marks.json)
 if hi:
  # A mark on a button sits on that button's flat face; one on the case follows the case
  seat={'minus':(-4.6,-163),'plus':(4.6,-163),'power':K['power'][:2]}
  for m_ in marks:
   h=m_['lift'];c_=seat.get(m_['name']);base=(lambda x,z,y=q.front(*c_):y) if c_ else q.front
   loops=[thin_(l) for l in [m_['outer']]+m_['holes']];plate(loops[0],loops[1:],lambda x,z:(x,base(x,z)-.32-h,z),q.uvF,'Bezel',(0,-1,0))
   for l in loops:
    # sloped sides, as a moulded mark has; outer loops run anticlockwise and holes clockwise, so the foot always spreads away
    n=len(l);foot=[]
    for i in range(n):
     (a,b),(c,d),(e,f)=l[i-1],l[i],l[(i+1)%n];ux,uz=e-a,f-b;L=hypot(ux,uz) or 1;foot.append((c+uz/L*.13,d-ux/L*.13))
    top=[point((x,base(x,z)-.32-h,z)) for x,z in l];low=[point((x,base(x,z)-h+.05,z)) for x,z in foot]
    for i in range(n):
     j=(i+1)%n;f_=[top[i],low[i],low[j],top[j]];w=V((foot[i][0]-l[i][0]+foot[j][0]-l[j][0],0,foot[i][1]-l[i][1]+foot[j][1]-l[j][1]))
     quad(f_,[q.uvF(*l[i]),q.uvF(*foot[i]),q.uvF(*foot[j]),q.uvF(*l[j])],'Bezel',(v[f_[2]]-v[f_[0]]).cross(v[f_[3]]-v[f_[1]]).dot(w)<0)
def tube():
 part('Curved glass');piece('curved glass')
 a,b=[(12,9),(10,7),(6,4),(4,3)][lod];rows=[];uvs=[]
 for i in range(b+1):
  z=q.ZC+q.B*(2*i/b-1);rows.append([(q.A*(2*j/a-1),q.glass(q.A*(2*j/a-1),z),z) for j in range(a+1)]);uvs.append([(j/a,i/b) for j in range(a+1)])
 grid(rows,'Screen',(0,-1,0),uvs)
def shell():
 part('Shoulder and box top');piece('shoulder','box top')
 ez=[107.,92.] if mid else [];ex=sorted([q.edge_at(z) for z in ez]+([128,150,182,192,198] if hi else [150,182,192,198] if mid else [150,175,192] if near else [160,190]))
 if hi:mids=[k for c in q.GROOVES for k in (c-q.GW,c+q.GW)]
 elif mid:mids=[-128,-116,-95,-74,-52,-30,-10,10,30,52,74,95,116,128]
 else:mids=[-119,-90,-60,-30,0,30,60,90,119] if near else [-80,0,80]
 xs=sorted(mids+[-139.5,139.5]+ex+[-x for x in ex]+[-q.XH,q.XH])
 cap=sorted([x for x in xs if abs(x)>=125]+[-118.2,-80,-40,0,40,80,118.2]) if hi else xs;col={x:q.column(x) for x in xs+cap}
 def tap(x,y):
  if abs(x)<=119:return x
  k=(min(abs(x),139.5)-119)/20.5;return (1 if x>0 else -1)*(119+k*(q.Xb(max(116,y))-119))
 # row 'L' is the foot of the ledge where the smooth cap ends; the rows behind it lie lower and rise back to the joint (photos crt-m780-11, -12, -15)
 def pos(x,i):
  if i==10:return (tap(x,col[x][i][0]),col[x][i][0],col[x][i][1])
  if not mid or i not in ('L',5,6,7,8):return (x,col[x][i][0],col[x][i][1])
  return (x,*q.sunk(x,i,col[x]))
 wide=lambda x:x if abs(x)<=118.2 else (1 if x>0 else -1)*(118.2+(abs(x)-118.2)*1.9)
 uv=lambda x,i:q.uvT(wide(pos(x,i)[0]) if i==10 else x,col[x][4][2]+q.LEDGE if i=='L' else col[x][i][2]) # the narrow end of the edge strip falls steeply, so it needs its true width
 up=(0,.35,1);use=['L',5,6,7,8,9] if mid else [3,5,7,9] if near else [5,9]
 back_=[4,'L',5,6,7,8,9]
 if hi:
  grid([[pos(x,i) for x in cap] for i in range(4)],'Cowl',up,[[uv(x,i) for x in cap] for i in range(4)])
  bridge([pos(x,3) for x in cap],[pos(x,4) for x in xs],'Cowl',up,[uv(x,3) for x in cap],[uv(x,4) for x in xs])
 else:
  k=[0,1,2,3,4] if mid else [0,3] if near else [0,5];grid([[pos(x,i) for x in xs] for i in k],'Cowl',up,[[uv(x,i) for x in xs] for i in k])
 if mid:grid([[pos(x,4) for x in xs],[pos(x,'L') for x in xs]],'Cowl',(0,1,.2),[[uv(x,4) for x in xs],[uv(x,'L') for x in xs]])
 gx={c-q.GW:c+q.GW for c in q.GROOVES} if hi else {}
 for a,b in zip(xs,xs[1:]):
  g=a in gx
  if not g:grid([[pos(a,i),pos(b,i)] for i in use],'Cowl',up,[[uv(a,i),uv(b,i)] for i in use])
  if abs(a)>139.6 or abs(b)>139.6:continue
  if not g:
   if hi:
    # stop the rib where its neighbours' channels end, then one closing strip
    ya,yb=[329.5]*2;f=lambda x,y:(tap(x,y),y,q.boxtop(x,y));w=lambda x,y:q.uvT(wide(tap(x,y)),col[x][9][2]+hypot(y-col[x][9][0],q.boxtop(x,y)-col[x][9][1]))
    grid([[pos(a,9),pos(b,9)],[f(a,ya),f(b,yb)],[pos(a,10),pos(b,10)]],'Cowl',(0,0,1),[[uv(a,9),uv(b,9)],[w(a,ya),w(b,yb)],[uv(a,10),uv(b,10)]])
   else:grid([[pos(a,9),pos(b,9)],[pos(a,10),pos(b,10)]],'Cowl',(0,0,1),[[uv(a,9),uv(b,9)],[uv(a,10),uv(b,10)]])
   continue
  c=(a+b)/2;holed=False;w=lambda x,y:q.uvT(x,col[a][9][2]+hypot(y-col[a][9][0],q.boxtop(x,y)-col[a][9][1]));top=lambda x,y:(x,y,q.boxtop(x,y))
  # shoulder part of the channel
  inn=[]
  J_=['L',5,6,7,8,9]
  for i in range(6):
   p0,p1=[V(pos(a,J_[k])) for k in (max(0,i-1),min(5,i+1))];t=(p1-p0).normalized();inn.append(V((0,-t.z,t.y))*(-1 if t.y>0 else 1))
  A0=[pos(a,i) for i in J_];B0=[pos(b,i) for i in J_];A1=[V(p)+n*1.2 for p,n in zip(A0,inn)];B1=[V(p)+n*1.2 for p,n in zip(B0,inn)]
  grid([A0,A1],P,(1,0,0));grid([B0,B1],P,(-1,0,0));grid([A1,B1],'Cowl',(0,.4,1),[[uv(a,i) for i in J_],[uv(b,i) for i in J_]]);grid([[A0[0],B0[0]],[A1[0],B1[0]]],P,(0,1,0))
  J=V((0,-.126,-1)).normalized()*1.2;grid([[A1[-1],B1[-1]],[V(A0[-1])+J,V(B0[-1])+J]],'Cowl',(0,.5,1),[[uv(a,9),uv(b,9)]]*2)
  # box part, open slots between bars
  I=V((0,-.126,-1)).normalized();d=4.6 if holed else 1.2;e=[pos(a,9),top(a,329.5)];f=[pos(b,9),top(b,329.5)]
  grid([e,[V(p)+I*d for p in e]],P,(1,0,0));grid([f,[V(p)+I*d for p in f]],P,(-1,0,0));grid([[e[1],f[1]],[V(e[1])+I*d,V(f[1])+I*d]],P,(0,-1,0))
  j=col[a][9][0]
  bars(c,j,329.5,q.rowsY(c) if holed else [],q.HOLE,top,I,q.uvT) if False else top_bars(c,a,b,j,holed,I,w)
  grid([[top(a,329.5),top(b,329.5)],[pos(a,10),pos(b,10)]],'Cowl',(0,0,1),[[w(a,329.5),w(b,329.5)],[uv(a,10),uv(b,10)]])
 if 0:
  for s in (-1,1):grid([[(s*x,y,q.boxtop(x,y)-5.6) for x in (17,60,118.5)] for y in (118,200,331)],X,(0,0,1))
  grid([[(x,y,q.boxtop(x,y)-7) for x in (-118.5,0,118.5)] for y in (118,331)],X,(0,0,1))
 part('Side walls');piece('side walls')
 outer=[x for x in xs if x>=139.5][::-1];zs=[q.roof(x,q.edge(x)) for x in outer];zs[-1]=75.
 low=[40,0,-48,-104,-143] if hi else [30,-36,-100,-143] if mid else [-20,-104,-143]
 T=[0,.07,.2,.34,.47,.6,.72,.82,.91,1] if hi else [0,.09,.25,.42,.58,.74,.88,1] if mid else [0,.35,.7,1]
 for s in (-1,1):
  rows=[];uvs=[];skip=[]
  for i,z in enumerate(zs+low):
   ye=q.edge(outer[i]) if i<len(outer) else q.Ysep(z);ys=[ye*t for t in T]
   if hi and any(abs(z-k)<.01 for k in q.SLOT[2:]):ys=[ys[0],5,16,27,37,47,57,66,66+(ye-66)*.5,ye]
   ys=[max(.6,y) if j==0 else y for j,y in enumerate(ys)]
   if i<len(outer):ys=[min(y,ye) if j else min(.6,ye) for j,y in enumerate(ys)]
   rows.append([(s*(outer[i] if (j==len(T)-1 and i<len(outer)) else q.side(y,z)),y,z) for j,y in enumerate(ys)]);uvs.append([q.uvS(q.arc(y,z),z) for y in ys])
  ys=[max(.6,73*t) for t in T];rows.append([(s*q.side(y,-143),y,q.zbot(y)) for y in ys]);uvs.append([q.uvS(q.arc(y,-143),q.zbot(y)) for y in ys])
  if hi:
   i=[k for k,z in enumerate(zs) if abs(z-107)<.01][0];skip=[(i,j) for j in range(1,7)]
   slot(s,rows[i][1:8],rows[i+1][1:8])
  grid(rows,'Cowl',(s,.2,0),uvs,skip);soft.append([r[-1] for r in rows[:len(outer)]]);soft.append(rows[-1])
  # box side, fanned between its sloping top and bottom edges
  Z=[75]+low;R=[];U=[]
  for z in Z:
   f=(75-z)/218;ze=47-162*f;y0=q.Ysep(z);y1=q.rear(q.Xb(q.rear(q.Xb(320),ze)),ze);xe=q.Xb(y1);a0=q.arc(y0,z);R.append([(s*q.side(y0,z),y0,z),(s*xe,y1,ze)]);U.append([q.uvS(a0,z),q.uvS(a0+hypot(y1-y0,xe-q.Xb(y0)),ze)])
  R[0][1]=(s*q.Xb(col[139.5][10][0]),col[139.5][10][0],col[139.5][10][1])
  grid(R,'Cowl',(s,0,0),U);soft.append([r[1] for r in R]);soft.append(R[0]);corner[s]=[r[1] for r in R]
 back([x for x in xs if abs(x)<139],col);belly(T)
 if mid:
  # serial strip lies on the side wall itself, found by casting onto the faces just built
  from mathutils.bvhtree import BVHTree
  tree=BVHTree.FromPolygons([tuple(p) for p in v],[tuple(i) for i in globals()['f']])
  NQ=15 if hi else 13;Q=[(6+52*i/(NQ-1),z) for z in (-140,-130.8) for i in range(NQ)];pq=[]
  for y,z in Q:
   hit_=tree.ray_cast(V((-320,y,z)),V((1,0,0)))[0];pq.append((hit_.x-.34,y,z))
  grid([pq[:NQ],pq[NQ:]],'Bezel',(-1,0,0),[[(.5+(59*(58-y)/52-29.5-150)/440,.5+((z+135.4)*9.5/9.2+205)/440) for y,z in Q[k:k+NQ]] for k in (0,NQ)])
 if 1:
  # Front lip of the back shell, inside the seam
  lip=[(x,.6,q.roof(x,.6)) for x in cap];grid([lip,[(x*.984,.6,z*.982) for x,y,z in lip]],P,(0,-1,0))
  for s in (-1,1):e=[(s*q.XH,.6,z) for z in (162,60,-60,-162)];grid([e,[(x*.984,y,z*.982) for x,y,z in e]],P,(0,-1,0))
  e=[(x,.6,-162-10*(1-(x/q.XH)**2)) for x in (-q.XH,-100,0,100,q.XH)];grid([e,[(x*.984,y,z*.982) for x,y,z in e]],P,(0,-1,0))
def top_bars(c,a,b,j,holed,I,w):
 cuts=[j]+([k for y in sorted(q.rowsY(c)) for k in (y-q.HOLE,y+q.HOLE)] if holed else [])+[329.5]
 for s,t in zip(cuts[::2],cuts[1::2]):
  L=[V((x,y,q.boxtop(x,y))) for y in (s,t) for x in (a,b)];up=[p+I*1.2 for p in L];lo=[p+I*4.6 for p in L]
  grid([up[:2],up[2:]],'Cowl',(0,0,1),[[w(a,s),w(b,s)],[w(a,t),w(b,t)]])
  if holed:
   if s>j+.01:grid([up[:2],lo[:2]],P,(0,-1,0))
   if t<329.4:grid([up[2:],lo[2:]],P,(0,1,0))
def slot(s,hi_,lo_):
 """Finger slot that runs to the seam. Deep and square in front, where the case screw sits, fading out behind."""
 y0,y1,z0,z1=q.SLOT;zc=(z0+z1)/2;n=8;c0,rx=q.TIP
 # square at the seam end, a smooth fingertip at the other (photos crt-m780-11, -15)
 hole=[(8,zc-4.6),(27,zc-4.6)]+[(c0+rx*cos(a),zc+4.6*sin(a)) for a in [-pi/2+pi*i/n for i in range(n+1)]]+[(27,zc+4.6),(8,zc+4.6)]
 B_=[p[1] for p in lo_]
 def pos(y,z):
  i=max(0,min(5,sum(y>b for b in B_)-1));k=(y-B_[i])/(B_[i+1]-B_[i]);t=(z-z0)/(z1-z0)
  a=lo_[i][0]+(lo_[i+1][0]-lo_[i][0])*k;b=hi_[i][0]+(hi_[i+1][0]-hi_[i][0])*k;return (a+(b-a)*t,y,z)
 uv=lambda y,z:q.uvS(q.arc(y,z),z)
 plate([(p[1],p[2]) for p in lo_]+[(p[1],p[2]) for p in hi_[::-1]],[hole],pos,uv,'Cowl',(s,0,0))
 deep=lambda y:.4+13*max(0,(59-y)/51)**.8
 top=[pos(*p) for p in hole];bot=[(x-s*deep(p[0]),y,zc+(z-zc)*.86) for (x,y,z),p in zip(top,hole)];cx=V((s*190,30,zc))
 for i in range(len(hole)):
  j=(i+1)%len(hole);k=[point(p) for p in (top[i],top[j],bot[j],bot[i])];n_=(v[k[2]]-v[k[0]]).cross(v[k[3]]-v[k[1]]);quad(k,[None]*4,P,n_.dot(cx-V(top[i]))<0)
 plate([(p[1],p[2]) for p in bot],[],lambda y,z:(min(((abs(b[1]-y)+abs(b[2]-z),b[0]) for b in bot))[1],y,z),None,P,(s,0,0))
 with at((s*195.2,8.12,zc),yaw=180):lathe('Brass',(0,0,0),[(0,2.9),(.5,2.9),(1.1,2.3)],10,'F')
 with at((s*195.2,8.12,zc),yaw=180):
  for a,b in((1.5,.35),(.35,1.5)):grid([[(x,-1.16,z) for x in(-a,a)] for z in(-b,b)],X,(0,-1,0))
def back(xs,col):
 part('Rear panel');piece('rear panel')
 I=V((0,-1,37/162)).normalized();pos=q.rearpos;uv=q.uvR;t0,t1=q.RT;l0,l1,b0,b1=q.LABEL
 tz=lambda y,z:(z+115)*q.SLOPE
 top=[(x,tz(col[x][10][0],col[x][10][1])) for x in xs];C=corner[1];side_=[(p[0],(p[2]+115)*q.SLOPE) for p in C];bx=[-60,0,60] if mid else [0]
 xe=side_[-1][0];line=[(-a,b) for a,b in side_]+[(x,0) for x in bx]+side_[::-1]+top[::-1]
 holes=[]
 E_=2.4;R=rect(l0,l1,b0,b1);Ro=rect(l0-E_,l1+E_,b0-E_,b1+E_)
 if mid:holes.append(Ro if hi else R)
 if hi:
  gs=[c for c in q.GROOVES if abs(c)<112];end={c:(b0-4.4 if abs(c)<51 else t1) for c in gs};half={c:(q.GN if abs(c)<51 else q.GW) for c in gs}
  holes+=[rect(c-half[c],c+half[c],t0,end[c]) for c in gs]
 plate(line,holes,pos,uv,'Bezel',(0,1,0));soft.append([pos(*p) for p in line]+[pos(*line[0])])
 if mid:
  D_=2. if hi else 1.;ring_=[V(pos(*p)) for p in R+R[:1]];low=[p+I*D_ for p in ring_]
  if hi: # the pocket edge rolls over before it drops
   over=[V(pos(*p)) for p in Ro+Ro[:1]];ring_=[p+I*.9 for p in ring_]
   for i in range(4):grid([over[i:i+2],ring_[i:i+2]],'Bezel',(0,1,0),[[uv(*p) for p in (r_+r_[:1])[i:i+2]] for r_ in (Ro,R)])
  for i in range(4):grid([ring_[i:i+2],low[i:i+2]],P,(V(pos(0,86))-ring_[i]-(ring_[i+1]-ring_[i])*.5))
  L=[l0+(l1-l0)*i/3 for i in range(4)];grid([[V(pos(x,t))+I*D_ for x in L] for t in (b0,b1)],'Bezel',(0,1,0),[[uv(x,t) for x in L] for t in (b0,b1)])
 if hi:
  for c in gs:
   holed=False;d=1.2;e=end[c]
   for s in (-1,1):p=[V(pos(c+s*half[c],t)) for t in (t0,e)];grid([p,[k+I*d for k in p]],P,(-s,0,0))
   for t,o in ((t0,1),(e,-1)):p=[V(pos(c+s*half[c],t)) for s in (-1,1)];grid([p,[k+I*d for k in p]],P,(0,0,o))
   bars(c,t0,e,q.ROWST if holed else [],q.HOLE,pos,I,uv,g=half[c])
def c14(w,h,cut,r=0,n=2):
 """IEC 60320 C14 outline about the socket centre, half width and half height in mm. Both corners beside the earth pin
 are cut off, traced from photo qcpsu2. The earth pin is at the bottom, as on the Dell in photo crt-r9-m780."""
 P=[(w,h),(-w,h),(-w,-h+cut),(-w+cut,-h),(w-cut,-h),(w,-h+cut)]
 if r:
  out=[]
  for a,b,c in zip(P[-1:]+P[:-1],P,P[1:]+P[:1]):
   A,B=[V((q_[0]-b[0],q_[1]-b[1])).normalized()*r for q_ in (a,c)];b=V(b)
   out+=[tuple((b+A)*(1-t)**2+b*2*t*(1-t)+(b+B)*t*t) for t in [i/n for i in range(n+1)]]
  P=out
 return [(x+67.5,z-133.5) for x,z in P]
RIM,FLOOR=255.2,241.
def socket(wall,ry):
 """Rear wall of the tub with the power socket: case opening, black insert with a flat rim, cavity and three blades."""
 piece("power socket")
 case=c14(15.3,11.2,5.,1.2 if hi else 0) if near else None
 plate(wall,[case] if mid else [],lambda x,z:(x,ry(z),z),None,P,(0,1,0))
 if not mid:plate(case,[],lambda x,z:(x,ry(z)+.4,z),None,C,(0,1,0));return
 def tube(l0,y0,l1,y1,mat):
  for i in range(len(l0)):
   j=(i+1)%len(l0);a,b,c,d=l0[i],l0[j],l1[i],l1[j];m_=((a[0]+b[0])/2-67.5,(a[1]+b[1])/2+133.5)
   grid([[(a[0],y0(a[1]),a[1]),(b[0],y0(b[1]),b[1])],[(c[0],y1,c[1]),(d[0],y1,d[1])]],mat,(-m_[0],0,-m_[1]))
 r=.9 if hi else 0;lip,mouth=c14(12.75,8.75,4.3,r,1),c14(12.2,8.2,4.1,r,1)
 tube(case,ry,case,RIM,P);flat=lambda y:lambda x,z:(x,y,z)
 plate(case,[lip],flat(RIM),None,C,(0,1,0));tube(lip,lambda z:RIM,mouth,RIM-.6,C);tube(mouth,lambda z:RIM-.6,mouth,FLOOR,C)
 plate(mouth,[],flat(FLOOR),None,C,(0,1,0))
 # line and neutral above, earth below. Each blade is 2 x 4 mm with a tapered tip
 for x,z in ((-7,2.),(7,2.),(0,-2.)):
  w=lambda a,b,y:[(67.5+x+i*a,y,-133.5+z+j*b) for i,j in ((-1,-1),(-1,1),(1,1),(1,-1))]
  rings([w(1,2,FLOOR-.2),w(1,2,FLOOR+9.6),w(.55,1.5,FLOOR+11)],'Trim')
def cast(on,x0,y0,c):
 """Moulded number box, raised in the normal map of the bezel atlas (photo crt-m780-17)."""
 X4=(-14,0,14);Y4=(-4.6,4.6);grid([[on(x0+x,y0+y) for x in X4] for y in Y4],'Bezel',(0,0,-1),[[q.uvF(c[0]+x,c[1]+y) for x in X4] for y in Y4])
def vents(s):
 "Dark vent slots along both sides of the tub, crossed by thin bars. They lie on the wall: nobody can look into them."
 wall=lambda y,z,d:(s*(q.tubx(y)-d),y,z);gap_=.12 if lod<2 else .5;w,n=(1.6,33) if near else (3.2,16)
 for i in range(n):
  y=68+i*P_*33/n;z0,z1=q.tub(y)+3.6,min(q.boxbot(y)-1.,q.tub(y)+5.2+5*P_+1.6)
  if y<249 and z1-z0>3:grid([[wall(y+a,z,-gap_) for a in(-w,w)] for z in(z0,z1)],X,(s,0,0))
 for o,y in((8.05,64),(13.75,64),(19.45,82),(25.15,173)) if mid else ():grid([[wall(a,q.tub(a)+o+b,-gap_*2) for a in(y,251)] for b in(-1.25,1.25)],P,(s,0,0))
def belly(T):
 part('Underside and vent tub');piece('underside','vent tub')
 ys=[max(.6,73*t) for t in T];X_=lambda y,k:q.side(y,-143)*k
 ks=[-1,-.6,0,.6,1];grid([[(X_(y,k),y,q.zbot(y)-10*(1-k*k)*max(0,1-y/73)) for k in ks] for y in ys],P,(0,0,-1))
 e=[V(p) for p in (corner[-1][-1],corner[1][-1])];bx=[-60,0,60] if mid else [0]
 grid([[(k*q.side(73,-143),73,-143) for k in [-1]+[b/115 for b in bx]+[1]],[e[0]]+[q.rearpos(x,0) for x in bx]+[e[1]]],P,(0,0,-1))
 if not near:
  rings([[(x,y,q.tub(y)+u) for x,y in ((-112,6),(112,6),(100,255),(-100,255))] for u in (0,30)],P);vents(1);vents(-1)
  grid([[(67.5+a,255.6+(b-133.5+151)*.13,b-133.5) for a in(-14,14)] for b in(-10,10)],C,(0,1,0));return
 # side walls, square vents in up to five rows
 for s in (-1,1):
  y0,y1=6,255;wall=lambda y,z,d=0:(s*(q.tubx(y)-d),y,z)
  line=[(y0,q.tub(y0)),(y1,q.tub(y1)),(y1+5,q.boxbot(y1)+4),(73,-139),(y0,-150)];holes=[]
  if mid:
   vents(s)
  elif near:vents(s)
  plate(line,holes,wall,None,P,(s,0,0))
  for h in holes:
   c=(sum(p[0] for p in h)/4,sum(p[1] for p in h)/4)
   for i in range(4):
    a,b=h[i],h[(i+1)%4];grid([[wall(*a),wall(*b)],[wall(*a,2.4),wall(*b,2.4)]],P,(0,c[0]-(a[0]+b[0])/2,c[1]-(a[1]+b[1])/2))
  if holes:grid([[wall(y,q.tub(y)+1,3) for y in (62,250)],[wall(y,q.boxbot(y)+1,3) for y in (62,250)]],X,(s,0,0))
 # floor with moulded slot rows
 holes=[]
 if hi:
  for s in (-1,1):
   for r,x in enumerate((85,92,99,106)):
    for i in range(10):
     y=30+i*20
     if q.tubx(y+14)-x>3.4:holes.append(rect(*sorted((s*(x-1.3),s*(x+1.3))),y,y+13))
  holes+=[rect(s*x-1.2,s*x+1.2,232,244) for s in (-1,1) for x in range(16,82,6)]
  # steel shield plate set into the floor, with two stamped ribs and the hooks the base locks to (photo crt-m780-17)
  holes.append([(-76,16),(76,16),(71,224),(-71,224)])
  st=[(16,0),(44,0),(46.5,1.3),(54,1.3),(56.5,0),(84,0),(86.5,1.3),(94,1.3),(96.5,0),(224,0)];wide=lambda y:76-5*(y-16)/208
  grid([[(k*wide(y),y,q.tub(y)+2.2-d) for k in (-1,0,1)] for y,d in st],'Trim',(0,0,-1))
  for x,y in ((-58,30),(58,30),(-46,150),(46,150),(0,176)):
   rings([[(x+i*w,y+j*l,q.tub(y)+u) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))] for w,l,u in ((5.6,4,-2.6),(7.4,6,-1.4),(8,7,2.4))],'Trim')
 if hi:
  inlay=[h for h in holes if len(h)==4 and h[1][0]-h[0][0]<8];holes=[h for h in holes if h not in inlay]
  for h in inlay:grid([[(x,y,q.tub(y)-.12) for x in(h[0][0],h[1][0])] for y in(h[0][1],h[2][1])],X,(0,0,-1))
  def pill(h):
   (a,c),(b,_),(_,d)=h[:3]
   if b-a>8 or d-c<5:return h
   m_,r=(a+b)/2,(b-a)/2;return [(a,c+r),(a+r*.3,c+r*.3),(m_,c),(b-r*.3,c+r*.3),(b,c+r),(b,d-r),(b-r*.3,d-r*.3),(m_,d),(a+r*.3,d-r*.3),(a,d-r)]
  holes=[pill(h) if len(h)==4 and h[1][0]-h[0][0]<8 else h for h in holes]
  for s in (-1,1):
   # small hooks at the rear corners (photo crt-m780-17)
   x0,yh=s*90,238;z=q.tub(yh);box(P,(x0,yh,z-1.6),(6,3,4));box(P,(x0-s*1.5,yh-3.5,z-3),(3,4,1.4))
  cast(lambda x,y:(x,y,q.tub(y)-.25),92,17.5,q.CAST[0])
 low=lambda x,y,d=0:(x,y,q.tub(y)+d);plate([(-112,6),(112,6),(100,255),(-100,255)],holes,low,None,P,(0,0,-1))
 for h in holes:
  c=(sum(p[0] for p in h)/len(h),sum(p[1] for p in h)/len(h))
  for i in range(len(h)):a,b=h[i],h[(i+1)%len(h)];grid([[low(*a),low(*b)],[low(*a,2.4),low(*b,2.4)]],P,(c[0]-(a[0]+b[0])/2,c[1]-(a[1]+b[1])/2,0))
 if holes:grid([[low(x,y,3) for x in (-98,98)] for y in (8,253)],X,(0,0,-1))
 wallr=[(-100,q.tub(255)),(100,q.tub(255)),(100,-112),(-100,-112)];ry=lambda z:255+(z+151)*.13
 socket(wallr,ry)
 if mid:
  for x in (-82,82):lathe(P,(x,-24,-169.6),[(3,9.5),(-3.4,9.5),(-4.2,8.8),(-4.2,6.6),(0,6.2)],[12,8][lod]);lathe(X,(x,-24,-169.4),[(0,6.3),(.2,6.3)],[12,8][lod])
def leads():
 """Moulded exit boot of the captive video lead. The cords themselves are laid per desk in Leads/R1."""
 part('Leads');piece('cable boot')
 W=world;beige=P
 sweep(beige,[W((15,253,-134)),W((15,259,-134.4)),W((15,259.2,-134.4)),W((15,266,-135.4)),W((15,274,-137.4))],5.4,[10,8,5,4][lod])
 # moulded collar against the case and ribs that let the boot bend (photo crt-m780-17)
 if hi:
  for y0,y1,r in ((257.4,259.4,8.2),(262.6,264.4,6.5),(265.9,267.7,6.4),(269.2,271.,6.3)):
   c=lambda y:W((15,y,-134.4-max(0,y-259.2)*.2));sweep(beige,[c(y0),c(y1)],r,12)
def rib(path_,mat=P,t=.8,low=1.6,end=False):
 """Thin moulded wall standing on the inside of the base. Two sides and its lower edge; the root is buried in the shell."""
 p=[V((*a,0)) for a in path_];n=[]
 for i in range(len(p)):d=(p[min(i+1,len(p)-1)]-p[max(i-1,0)]).normalized();n.append(V((-d.y,d.x,0))*t)
 top=lambda a:FLOOR_(hypot(a.x,a.y-PIVOT[0]))+.6
 L,Q=[a+b for a,b in zip(p,n)],[a-b for a,b in zip(p,n)];o=lambda a,z:(a.x,a.y,z)
 l_=low if type(low)==list else [low]*len(p) # one height, or one per point
 for r,s in ((L,1),(Q,-1)):
  for i in range(len(p)-1):grid([[o(a,l_[i+k]) for k,a in enumerate(r[i:i+2])],[o(a,top(a)) for a in r[i:i+2]]],mat,n[i]*s)
 grid([[o(a,z) for a,z in zip(L,l_)],[o(a,z) for a,z in zip(Q,l_)]],mat,(0,0,-1))
 for i,s in ((0,-1),(-1,1)) if end else ():grid([[o(L[i],l_[i]),o(Q[i],l_[i])],[o(L[i],top(L[i])),o(Q[i],top(Q[i]))]],mat,(p[-1]-p[0])*s)
INNER=[(29,12),(28,50),(16,88),(8,116.2),(1.2,116.6),(1.2,118.2)] # inside of the base shell: height, radius
def FLOOR_(r):
 if 0 and r<50:return 28. # flat inside the hub ring, where the latch is cut in
 for (a,b),(c,d) in zip(INNER,INNER[1:]):
  if b<=r<=d:return a+(c-a)*(r-b)/(d-b)
 return INNER[0][0]
def under(th,r):
 "A place on the underside as photo crt-m780-19 shows it: degrees to the left of three o'clock and distance from the hub."
 a=pi/6+.12+5*pi/3-radians(th-52.5);return (r*cos(a),PIVOT[0]+r*sin(a))
def under_xy(x,z):return under(math.degrees(atan2(z,x)),hypot(x,z))
def latch():
 "Floor inside the hub ring with the stepped slots of the tilt latch, the ledges outside the ring and the moulded marks (photo crt-m780-19)."
 arc_=lambda r,a,b,n:[(a+(b-a)*k/n,r) for k in range(n+1)];pol=lambda l:[under(*p) for p in l];up=lambda x,z:(x,z,28.)
 keyhole=[under_xy(-12.9+7.6*cos(t),7.6*sin(t)) for t in [pi/2+pi*k/6 for k in range(7)]]+[under_xy(x,z) for x,z in ((22,-7.6),(25.2,-6),(26.5,-2.8),(26.5,2.8),(25.2,6),(22,7.6))]
 gate=pol(arc_(44.6,49.5,20,4)+arc_(39.4,17,1,3)+arc_(38.2,1,49.5,6));slit=pol(arc_(23.9,46,21,3)+arc_(22.3,21,46,3));nick=pol([(70,13.4),(84,14.2),(78,16.8)])
 rim=[(50*cos(2*pi*i/36),PIVOT[0]+50*sin(2*pi*i/36)) for i in range(36)];pits=((keyhole,2.3,P),(gate,2.4,P),(slit,2.2,X),(nick,2.2,X))
 plate(rim,[h for h,_,_ in pits],up,None,P,(0,0,-1))
 for h,d,mat in pits:
  c=sum((V(p) for p in h),V((0,0)))/len(h);w=sum(h[i-1][0]*h[i][1]-h[i][0]*h[i-1][1] for i in range(len(h)))
  for i in range(len(h)):
   a,b=h[i-1],h[i];e=V(b)-V(a);n_=V((-e.y,e.x,0))*(1 if w>0 else -1);grid([[(*a,28.),(*b,28.)],[(*a,28.+d),(*b,28.+d)]],P,n_)
  step=[[under_xy(x,z) for x,z in ((s*9.7,-6.4),(s*13.7,-6.4),(s*13.7,6.4),(s*9.7,6.4),(s*11.6,0))] for s in (-1,1)] if h is keyhole else []
  plate(h,step,lambda x,z,d=d:(x,z,28.+d),None,mat,(0,0,-1))
  for q_ in step:plate(q_,[],lambda x,z,d=d:(x,z,28.7+d),None,X,(0,0,-1))
 # the latch plate and the two curved springs beside it; the outer one runs out low
 rib([under(68,13.4),under(51.5,35.4),under(52.5,46.6)],low=7.,t=1.1,end=True)
 rib([under(48-43*k/5,25.) for k in range(6)],low=15.,t=.8,end=True)
 rib([under(48.5-57*k/6,34+3.4*k/6) for k in range(7)],low=[13+10*k/6 for k in range(7)],t=.8,end=True)
 # stepped ledges along the outside of the ring: one step all the way, a second one across the front bay
 for a0_,a1_,r0,r1,z,n in ((-12,-157.5,46.2,51.2,14.,15),(-67.5,-127.5,51.2,55.2,20.,6)):
  l=[a0_+(a1_-a0_)*k/n for k in range(n+1)];R=lambda r,z:[(*under(a,r),z) for a in l];top=[(*under(a,r1),FLOOR_(r1)+.4) for a in l]
  grid([R(r0,z),R(r1,z)],P,(0,0,-1))
  for i in range(n):m_=(l[i]+l[i+1])/2;a,b=under(m_,1),(0,PIVOT[0]);grid([R(r1,z)[i:i+2],top[i:i+2]],P,(a[0]-b[0],a[1]-b[1],0))
  for i,s in ((0,1),(n,-1)):
   a=V(under(l[i]+1,40))-V(under(l[i],40));grid([[(*under(l[i],r0),z),(*under(l[i],r1),z)],[(*under(l[i],r0),FLOOR_(51)),(*under(l[i],r1),FLOOR_(51))]],P,(a.x*s,a.y*s,0))
 # moulded marks, raised in the relief of the bezel atlas: part number, material mark with date insert, cavity letter, ejector pins
 lay=lambda pts,uvs:grid([[(*p,FLOOR_(hypot(p[0],p[1]-PIVOT[0]))-.12) for p in row] for row in pts],'Bezel',(0,0,-1),uvs)
 (ax,az),(bx,bz),(cx_,cz_),(dx,dz)=q.MOULD;T_=[1.+35*k/6 for k in range(7)]
 lay([[under(t,r) for t in T_] for r in (95.6,88,82.2)],[[q.uvF(ax-27.2+54.4*k/6,az+z_) for k in range(7)] for z_ in (-7.2,.2,6.2)])
 lay([[under(t,r) for r in (81.8,88,96.4)] for t in (142.2,147.2,152.2,157.2)],[[q.uvF(bx+r,bz+z_) for r in (-7.3,-1.1,7.3)] for z_ in (-11.6,-3.9,3.9,11.6)])
 lay([[under_xy(x,-34.8+z_) for x in (-9,9)] for z_ in (-4,4)],[[q.uvF(cx_+x,cz_+z_) for x in (-9,9)] for z_ in (-4,4)])
 for th,r in ((93,57),(225.6,89),(241.6,107.6),(222,38),(-76,42.),(-47,29.),(72.7,89)):
  x0,z0=r*cos(radians(th)),r*sin(radians(th));lay([[under_xy(x0+x,z0+z_) for x in (-3.2,3.2)] for z_ in (-3.2,3.2)],[[q.uvF(dx+x,dz+z_) for x in (-3.2,3.2)] for z_ in (-3.2,3.2)])
def turned(rows,mat,sign,flat=None):
 """Turned shell whose rings may hold different numbers of points: many on the rim that shows, few inside."""
 y=PIVOT[0];ring=lambda z,r,n:[(r*cos(2*pi*i/n),y+r*sin(2*pi*i/n),z) for i in range(n)]
 for (z0,r0,n0),(z1,r1,n1) in zip(rows,rows[1:]):
  a,b=ring(z0,r0,n0),ring(z1,r1,n1);u=lambda r:[(.5+p[0]/250,.5+(p[1]-y)/250) for p in r];wide_=flat and abs(r0-r1)>1.2
  o=lambda c:((z1-z0)*c.x*sign,(z1-z0)*(c.y-y)*sign,-(r1-r0)*hypot(c.x,c.y-y)*sign)
  bridge(a,b,flat if wide_ else mat,o,u(a) if wide_ else None,u(b) if wide_ else None,True)
def stand():
 part('Tilt base');piece('foot','cradle plate','ball')
 y=PIVOT[0]
 if lod==0:dome=[(1.2,118.9,46),(8,120,46),(11.2,118.4,46),(20,88,32),(31.5,52,28),(33.8,46.5,28),(33,42,20),(32.8,2,6)]
 elif mid:dome=[(1.2,118.9,32),(8,120,32),(11.2,118.4,32),(31.5,52,20),(33.8,46.5,20),(32.8,2,6)]
 elif near:dome=[(0,118.2,24),(8,120,24),(11.2,118.4,24),(33.5,46.5,12),(32.8,2,6)]
 else:dome=[(0,120,18),(11,118,18),(33,45,8)]
 hi=False # what follows stands on the desk
 turned(dome,P,1,'Stand') # planar top view keeps the wear map in one piece
 if not near:face([point((45*cos(2*pi*i/6),y+45*sin(2*pi*i/6),33)) for i in range(6)],P)
 if not mid:n=dome[0][2];face([point((dome[0][1]*cos(2*pi*i/n),y+dome[0][1]*sin(2*pi*i/n),0)) for i in range(n)][::-1],P)
 # Cradle rides with the head: rounded plate, then the ball that sits in the foot
 with at((0,0,0)):
  hi_=lod==0;L=[(80*a,b) for a,b in ((-1,205),(-1,38),(-.8,24),(-.45,14),(0,10),(.45,14),(.8,24),(1,38),(1,205))]
  R=[]
  for d,s in ((1,1),(7,1),(8.4,.985)):R.append([tuple(world((x*s,100+(b-100)*s,q.tub(b)-d))) for x,b in L])
  rings(R[::-1],P)
  m_=[34,16,12,8][lod];rows=[]
  for r,z in [(51+25*cos(radians(a)),-168-21.4*sin(radians(a))) for a in((0,18,36,54,72,90) if hi_ else (0,30,60,90))] if lod<2 else ((76,-168),(66,-180),(38,-191.5),(2,-192.6)):rows.append([tuple(world((r*cos(2*pi*i/m_),100+r*sin(2*pi*i/m_),z))) for i in range(m_)])
  top_=[tuple(world((76*cos(2*pi*i/m_),100+76*sin(2*pi*i/m_),max(q.tub(100+76*sin(2*pi*i/m_))-4,-167.4)))) for i in range(m_)]
  rings((rows[::-1]+[top_]),P,False)
  if mid:face([point(p) for p in rows[-1]][::-1],P)
 if mid:
  # Hollow underside, laid out from photo crt-m780-19: six open screw tubes on the spokes, three rubber feet between them on ribs of
  # their own, walls that stop at every tube, two curved ribs, the tilt latch in its slot and a paper batch sticker
  turned([(z,r,n) for (z,r),n in list(zip(INNER,(12,36,36,72,72,72) if hi else (8,16,16,24,24,24)))[1 if hi else 0:]],P,1) # listed from the hub outwards, so it faces down
  at_=lambda r,a:(r*cos(a),y+r*sin(a));step=pi/3;a0=pi/6+.12;N1,N2=(10,12) if lod==0 else (6,8);cup=10.
  for i in range(6):
   a=a0+i*step;sect=i in (0,2,4);nk=6 if hi else 3
   c=at_(98,a);lathe(P,(*c,0),[(1.2,4.4),(1.2,5.8),(FLOOR_(98)+.5,5.8)],N1,caps=False);face([point((c[0]+4.4*cos(2*pi*k/N1),c[1]+4.4*sin(2*pi*k/N1),1.25)) for k in range(N1)][::-1],X)
   if i not in ((0,3,5) if hi else (5,)):rib([at_(r,a) for r in (10.6,50,92.8)])
   else:rib([at_(46.5,a),at_(92.8,a)])
   rib([at_(103.2,a),at_(116.2,a)],end=True)
   g=5.4/98;rib([at_(98,a+g+(step-2*g)*k/nk) for k in range(nk+1)],t=.7)
   if sect: # foot between two spokes
    m_=a+step/2;c=at_(80,m_);lathe(P,(*c,0),[(5.4,8.7),(1.2,8.7),(1.2,cup),(FLOOR_(80)+1,cup)],N2,caps=False);lathe(F,(*c,0),[(6,8.6),(.5,8.6),(0,8.)],N2)
    rib([at_(46.6,m_),at_(80-cup+.2,m_)]);rib([at_(80+cup-.2,m_),at_(116.2,m_)],end=True)
    g=(cup-.3)/80;rib([at_(80,a+(step/2-g)*k/3) for k in range(4)],t=.7);rib([at_(80,m_+g+(step/2-g)*k/3) for k in range(4)],t=.7)
   else:
    rib([at_(80,a+step*k/nk) for k in range(nk+1)],t=.7)
    if hi and i!=1:s=1 if i==3 else -1;e=[k/8 for k in range(9)];rib([at_(79.3-33.*(3*k*k-2*k**3),(a if s>0 else a+step)+s*step*(.03+.9*k)) for k in e],t=.7)
   low_=hi and i==5;rib([at_(46,a+step*k/nk) for k in range(nk+1)],t=1.5 if low_ else .8,low=11. if low_ else 1.6) # lower and wider beside the latch
  lathe(P,(0,y,0),[(20,9.4),(1.6,9.4),(1.6,11.4),(29,11.4)],[14,10][lod],caps=False);lathe(P,(0,y,0),[(20.2,9.6),(20,9.6)],[14,10][lod])
  if hi:
   latch()
   u0,w0=q.STICK;K=[(-15.5,-6),(15.5,-6),(15.5,6),(-15.5,6)];c_,s_=cos(pi/6),sin(pi/6) # batch sticker, turned as in the photo
   k=[point((*under_xy(-27.5+i_*c_-j_*s_,8.4+i_*s_+j_*c_),27.7)) for i_,j_ in K];quad(k,[q.uvF(u0+i_,w0+j_) for i_,j_ in K],'Bezel',(v[k[1]]-v[k[0]]).cross(v[k[2]]-v[k[1]]).z>0)
P_=q.P
def Monitor():
 global corner,marks
 corner={};soft.clear();marks=json.loads((D/'art/outline.json').read_text())
 bezel()
 if near:controls()
 tube();shell();n=len(v)
 for i in range(n):v[i]=world(v[i])
 for l in soft:
  for i,p in enumerate(l):l[i]=world(p)
 leads();stand()
