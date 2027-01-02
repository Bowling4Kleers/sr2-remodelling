"""Tall precast road barrier with safety profile. Millimetres, long way along x, standing on z 0. Length, width, height and drain holes are the old model's, the section is the New Jersey shape of Ohio RM-4.7; worn edges, chips, the soft bend and the key slot in the ends follow the photos.
The block is the same turned half round, so both long sides share one texture."""
CH=[(0,-2010,70,24),(0,-1330,48,13),(0,-520,90,24),(0,330,44,12),(0,980,120,27),(0,2120,60,18),(1,-1905,52,15),(1,-900,90,26),(1,-300,40,10),(1,420,64,20),(1,1160,46,13),(1,2230,120,36)] # edge (0 foot, 1 top), place, half length, depth
TH=np.arange(16)*pi/8;TE=np.arange(20)*pi/10;RD=[(16*(1-cos(a)),1-sin(a)) for a in np.arange(5)*pi/8];HX=(-1609.,0.,1609.);HZ=904.;L_=2413.;EY,EZ,ER=-286.,134.,30. # hole at the foot of an end face, as on the photo of a real one
def worn(e,x):
 g=np.random.default_rng(70+e);d=np.interp(x,np.linspace(-2500,2500,70),np.abs(g.normal(0,2.4,70)))
 for k,c,w,h in CH:
  if k==e:d=np.maximum(d,h*np.clip(1-np.abs((x-c)/w),0,1)**.6)
 return d
def profile():
 "Half of the section, foot to the middle of the top: (y, z, edge number or -1, last level that keeps it). Lines beside every worn edge hold its chips away from the flat faces."
 K=[(-511.,0.),(-511.,125.),(-214.,544.),(-119.,1339.),(0.,1339.)];q=[(-511.,0.,-1,3)]
 for i,r,m,e,g0,g1 in((1,30.,3,0,75.,80.),(2,92.,5,-1,0,0),(3,20.,5,1,85.,62.)):
  a,b,c=[np.array(k,float) for k in K[i-1:i+2]];u,v=unit(a-b),unit(c-b)
  if i==3:
   for z in(HZ-75,HZ+75):q.append((-214+95*(z-544)/795,z,-1,0))
  if g0:q.append((*(b+g0*u),-1,1))
  for t in range(m):f=t/(m-1);p=b+(1-f)**2*r*u+f*f*r*v;q.append((p[0],p[1],e,3 if f==.5 else 1 if f in(0,1) else 0))
  if g1:q.append((*(b+g1*v),-1,1))
 return q+[(0.,1339.,-1,3)]
SEC=profile();Y=np.array([s[:2] for s in SEC],float);EDGE=[s[2] for s in SEC];NS=len(SEC);CUT=[j for j in range(NS) if abs(Y[j,1]-(HZ-75))<.1][0]
X=np.array(sorted({t*(L_-d) for t in(-1,1) for d,_ in RD}|{h+s for h in HX for s in(-75.,75.)}|{float(c+s*w) for _,c,w,_ in CH for s in(-1,0,1) if abs(c+s*w)<L_-20}),float)
X=np.array([x for i,x in enumerate(X) if abs(x)>L_-17 or min(abs(x-h-s) for h in HX for s in(-75,75))<.1 or not any(abs(x-h)<75 for h in HX)])
def along_wall(x):
 "Place on the paint sheet: true length round the end edges, so the rounding is not smeared."
 a=[0.];[a.append(a[-1]+np.hypot(p[0]-q[0],13*(p[1]-q[1]))) for q,p in zip(RD,RD[1:])];d=L_-abs(x);return L_+8+np.sign(x)*(L_-16+a[-1]-np.interp(d,[q[0] for q in RD],a) if d<16 else abs(x))
def points():
 G=np.zeros((len(X),NS,3))
 for j,((y,z),e) in enumerate(zip(Y,EDGE)):
  d=worn(e,X) if e>=0 else 0*X;n=np.array([y,z-500.]);n=n/np.linalg.norm(n) if e>=0 else n*0;G[:,j]=np.stack([X,y-d*n[0],z-d*n[1]],1)
 t=np.gradient(Y,axis=0);t[0],t[-1]=(0,1),(1,0);n=np.stack([-t[:,1],t[:,0]],1);n/=np.linalg.norm(n,axis=1)[:,None]
 for i,x in enumerate(X): # rounded end edges, straight into the surface so the paint is not sheared
  f=np.interp(L_-abs(x),[a for a,_ in RD],[b for _,b in RD])
  if f and lod<2:G[i,:,1:]-=n*13*f;G[i,0,2]=0.;G[i,-1,1]=0.
 return G
def side(turned):
 s=-1. if turned else 1.;put=lambda P:np.asarray(P,float)*A(s,s,1)
 C=[j for j in range(NS) if SEC[j][3]>=lod]
 deep=[c for _,c,_,h in CH if h>19];R=(range(len(X)),[i for i,x in enumerate(X) if L_-17<abs(x)<L_-15 or L_-5<abs(x)<L_-4 or abs(x)>L_-1 or any(abs(x-c)<130 for c in deep) and abs(x)<L_-17],[i for i,x in enumerate(X) if abs(x)>L_-1 or any(abs(x-c)<1 for c in deep if abs(c)>1000)],(0,len(X)-1))[lod];R=list(R)
 G=points();v=np.concatenate([[0],np.linalg.norm(np.diff(Y,axis=0),axis=1).cumsum()]);w=len(C);k=(1,1,1.0,1.0)[lod]
 with part(f'half{int(turned)}',share='half'):
  key=island('wall',2*L_+16,v[-1],'concrete','u',1,M0);from mathutils import Vector
  from mathutils.geometry import delaunay_2d_cdt
  keep=[]
  for j in C: # every long line keeps the points it needs, and lines beside a worn edge get one at both ends of each chip
   e=EDGE[j];near=[EDGE[k] for k in(j-1,j+1) if 0<=k<NS and EDGE[k]>=0] if e<0 else [];K={R[i] for i in thin(G[R][:,[j]],.6)}|{i for i in R if any(q[0] in near and min(abs(X[i]-q[1]-t*q[2]) for t in(-1,0,1))<1 for q in CH)}|({i for i in R if lod==1 and j==C[-1] and min(abs(X[i]-k) for k in(-1905,420,2110))<1})
   if j in(CUT,CUT+1):K={i for i in K if abs(X[i])<L_-17} # these two rows only frame the drain holes: neither the rounded strip nor the end face has them
   if j==NS-2:K={i for i in K if not L_-17<abs(X[i])<L_-1}
   keep.append(sorted(K))
  U=[];P=[];E_=[]
  for j,q in zip(C,keep):n=len(U);U+=[(along_wall(X[i]),v[j]) for i in q];P+=[G[i,j] for i in q];E_+=[(n+k,n+k+1) for k in range(len(q)-1)]
  if not lod:
   up=unit(A(0,95,795));vm=v[CUT]+75*np.hypot(95,795)/795
   for hx in HX:n=len(U);U+=[(hx+L_+8+21*cos(x),vm+21*sin(x)) for x in TH];P+=[A(hx+21*cos(x),Y[CUT,0]+75*95/795,HZ)+up*21*sin(x) for x in TH];E_+=[(n+k,n+(k+1)%16) for k in range(16)]
  q=delaunay_2d_cdt([Vector(u) for u in U],E_,[],0,1e-4);o=[k[0] for k in q[3]];T=[tuple(o[i] for i in t) for t in q[2]];mid=lambda t:np.mean([U[i] for i in t],0)
  if not lod:T=[t for t in T if all(np.hypot(*(mid(t)-(hx+L_+8,vm)))>20.4 for hx in HX)]
  add(put(P),T,U,key)
  if not lod:
   f=lambda hx:Fr((hx,Y[CUT,0]+75*95/795,HZ),(1,0,0),(0,95,795))
   for i,hx in enumerate(HX):
    t=np.arange(17)*pi/8;key=island(f'hole{i}',134,72,'concrete','u',1,M0);fr=f(hx);z=[(21.,0.),(19.,-70.)];sg=-1 if fr.z[1]>0 else 1
    add(put([fr(r*cos(x),r*sin(x),sg*h) for r,h in z for x in t]),[(b,b+1,b+18,b+17) for b in range(16)],[((x-t[0])*21,-h) for r,h in z for x in t],key)
    key=island(f'pit{i}',40,40,'concrete','u',.6,M0);add(put([fr(19*cos(x),19*sin(x),sg*-70.) for x in t[:-1]]),[tuple(range(16))],[(20+19*cos(x),20+19*sin(x)) for x in t[:-1]],key)
  for e,i in((0,0),(1,len(X)-1)): # end face with its half of the key slot
   key=island(f'end{e}',560,1345,'concrete','u',.8,M0);p=G[i][[j for j in C if j not in(CUT,CUT+1)]][:-1];x0=X[i];xi=x0-np.sign(x0)*34;zt=830.;lip=0 if lod else 6.;zr=G[i][-1][2]
   if lod<3:
    q=[(a[1],a[2]) for a in p]+[(0.,zr),(0.,zt+lip),(-34.-lip*.8,zt-12+lip*.8),(-46.-lip,0.)];poly_=np.array(q);from mathutils import Vector
    ring=[(EY+ER*cos(t),EZ+ER*sin(t)) for t in TE] if not lod else []
    T=tessellate_polygon([[Vector((*a,0)) for a in q]]+([[Vector((*a,0)) for a in ring]] if ring else []));add(put([(x0,a,b) for a,b in q+ring]),[tuple(t) for t in T],np.array(q+ring)+A(515,0),key)
    if ring: # straight hole, 90 mm deep, black inside
     sx=np.sign(x0);t=np.arange(21)*pi/10;kh=island(f'endhole{e}',192,92,'concrete','u',.8,M0);add(put([(x0-sx*d,EY+(ER-d/45)*cos(a),EZ+(ER-d/45)*sin(a)) for d in(0,90) for a in t]),[(b,b+1,b+22,b+21) for b in range(20)],[(a*ER,d) for d in(0,90) for a in t],kh)
     kh=island(f'endpit{e}',60,60,'concrete','u',.5,M0);add(put([(x0-sx*90,EY+(ER-2)*cos(a),EZ+(ER-2)*sin(a)) for a in t[:-1]]),[tuple(range(20))],[(30+28*cos(a),30+28*sin(a)) for a in t[:-1]],kh)
    n=[(-46.,0.),(-34.,zt-12),(0.,zt)];m=[(-40.,0.),(-28.,zt-22),(0.,zt-12)];key=island(f'slot{e}',90,870,'concrete','v',.8,M0)
    W=[(x0,n,0)]+([(x0-np.sign(x0)*lip,n,8)] if lip else [])+[(xi,m,36)] # the lip round the slot is soft, as on the photo of a real one
    if lip:W[0]=(x0,[(-46.-lip,0.),(-34.-lip*.8,zt-12+lip*.8),(0.,zt+lip)],0)
    add(put([(h,a,b) for h,o,_ in W for a,b in o]),[(3*c+k,3*c+k+1,3*c+k+4,3*c+k+3) for c in range(len(W)-1) for k in(0,1)],[(u,z) for *_,u in W for z in(0,820,856)],key)
    add(put([(xi,a,b) for a,b in m]+[(xi,0.,0.)]),[(0,1,2,3)],[(45,0),(57,810),(85,820),(85,0)],key)
   else:
    q=[(a[1],a[2]) for a in p]+[(0.,zr),(0.,0.)];T=tessellate_polygon([[Vector((*a,0)) for a in q]]) if 0 else [tuple(range(len(q)))];add(put([(x0,a,b) for a,b in q]),T,np.array(q)+A(515,0),key)
  key=island('foot',2*L_,511,'concrete','u',.45,M0);f0=[G[i,0] for i in keep[0]];e=lambda i:([] if lod else [(X[i],-52.,0.)])+[(X[i]-np.sign(X[i])*(0 if lod else 6.),-46.,0.),(X[i]-np.sign(X[i])*34,-40.,0.),(X[i]-np.sign(X[i])*34,0.,0.)] if lod<3 else [(X[i],0.,0.)];f0+=e(-1)+e(0)[::-1];T=tessellate_polygon([[Vector((a[0],a[1],0)) for a in f0]]);add(put(f0),T,[(a[0]+L_,a[1]+511) for a in f0],key)
def model():side(False);side(True)
