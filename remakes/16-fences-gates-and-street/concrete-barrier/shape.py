"""Tall precast road barrier with safety profile. Millimetres, long way along x, standing on z 0. Profile, length and drain holes are the old model's; worn edges, chips, the soft bend and the key slot in the ends follow the photos.
The block is the same turned half round, so both long sides share one texture."""
CH=[(0,-2010,70,26),(0,-1330,48,13),(0,-520,90,24),(0,330,44,12),(0,980,120,34),(0,2120,60,18),(1,-1905,52,15),(1,-900,90,26),(1,-300,40,10),(1,420,64,20),(1,1160,46,13),(1,2230,120,36)] # edge (0 foot, 1 top), place, half length, depth
TH=np.arange(16)*pi/8;HX=(-1609.,0.,1609.);HZ=904.;L_=2413.
def worn(e,x):
 g=np.random.default_rng(70+e);d=np.interp(x,np.linspace(-2500,2500,70),np.abs(g.normal(0,2.4,70)))
 for k,c,w,h in CH:
  if k==e:d=np.maximum(d,h*np.clip(1-np.abs((x-c)/w),0,1)**.6)
 return d
def profile():
 "Half of the section, foot to the middle of the top: (y, z, edge number or -1, last level that keeps it). Lines beside every worn edge hold its chips away from the flat faces."
 K=[(-511.,0.),(-511.,150.),(-214.,729.),(-119.,1339.),(0.,1339.)];q=[(-511.,0.,-1,3)]
 for i,r,m,e,g0,g1 in((1,30.,3,0,75.,80.),(2,92.,5,-1,0,0),(3,20.,3,1,85.,62.)):
  a,b,c=[np.array(k,float) for k in K[i-1:i+2]];u,v=unit(a-b),unit(c-b)
  if i==3:
   for z in(HZ-75,HZ+75):q.append((-214+95*(z-729)/610,z,-1,0))
  if g0:q.append((*(b+g0*u),-1,1))
  for t in range(m):f=t/(m-1);p=b+(1-f)**2*r*u+f*f*r*v;q.append((p[0],p[1],e,3 if f==.5 else 1 if f in(0,1) else 0))
  if g1:q.append((*(b+g1*v),-1,1))
 return q+[(0.,1339.,-1,3)]
SEC=profile();Y=np.array([s[:2] for s in SEC],float);EDGE=[s[2] for s in SEC];NS=len(SEC);CUT=[j for j in range(NS) if abs(Y[j,1]-(HZ-75))<.1][0]
X=np.array(sorted({-L_,-L_+12,L_-12,L_}|{h+s for h in HX for s in(-75.,75.)}|{float(c+s*w) for _,c,w,_ in CH for s in(-1,0,1) if abs(c+s*w)<L_-20}),float)
X=np.array([x for i,x in enumerate(X) if i in(0,len(X)-1) or min(abs(x-h-s) for h in HX for s in(-75,75))<.1 or not any(abs(x-h)<75 for h in HX)])
def points():
 G=np.zeros((len(X),NS,3))
 for j,((y,z),e) in enumerate(zip(Y,EDGE)):
  d=worn(e,X) if e>=0 else 0*X;n=np.array([y,z-500.]);n=n/np.linalg.norm(n) if e>=0 else n*0;G[:,j]=np.stack([X,y-d*n[0],z-d*n[1]],1)
 for i in(0,len(X)-1):c=np.array([0,600.]);G[i,:,1:]=c+(G[i,:,1:]-c)*np.array([.975,.985]);G[i,0,2]=0.
 return G
def side(turned):
 s=-1. if turned else 1.;put=lambda P:np.asarray(P,float)*A(s,s,1)
 C=[j for j in range(NS) if SEC[j][3]>=lod]
 deep=[c for _,c,_,h in CH if h>19];R=(range(len(X)),[i for i,x in enumerate(X) if abs(x)>L_-13 or any(abs(x-c)<130 for c in deep)],[i for i,x in enumerate(X) if abs(x)>L_-1 or any(abs(x-c)<1 for c in deep if abs(c)>1000)],(0,len(X)-1))[lod];R=list(R)
 G=points();v=np.concatenate([[0],np.linalg.norm(np.diff(Y,axis=0),axis=1).cumsum()]);w=len(C);k=(1,1,1.0,1.0)[lod]
 with part(f'half{int(turned)}',share='half'):
  key=island('wall',2*L_,v[-1],'concrete','u',1,M0);from mathutils import Vector
  from mathutils.geometry import delaunay_2d_cdt
  keep=[]
  for j in C: # every long line keeps the points it needs, and lines beside a worn edge get one at both ends of each chip
   e=EDGE[j];near=[EDGE[k] for k in(j-1,j+1) if 0<=k<NS and EDGE[k]>=0] if e<0 else [];K={R[i] for i in thin(G[R][:,[j]],.6)}|{i for i in R if any(q[0] in near and min(abs(X[i]-q[1]-t*q[2]) for t in(-1,0,1))<1 for q in CH)}|({i for i in R if lod==1 and j==C[-1] and min(abs(X[i]-k) for k in(-1905,420,2110))<1});keep.append(sorted(K))
  U=[];P=[];E_=[]
  for j,q in zip(C,keep):n=len(U);U+=[(X[i]+L_,v[j]) for i in q];P+=[G[i,j] for i in q];E_+=[(n+k,n+k+1) for k in range(len(q)-1)]
  if not lod:
   up=unit(A(0,95,610));vm=v[CUT]+75*np.hypot(95,610)/610
   for hx in HX:n=len(U);U+=[(hx+L_+21*cos(x),vm+21*sin(x)) for x in TH];P+=[A(hx+21*cos(x),Y[CUT,0]+75*95/610,HZ)+up*21*sin(x) for x in TH];E_+=[(n+k,n+(k+1)%16) for k in range(16)]
  q=delaunay_2d_cdt([Vector(u) for u in U],E_,[],0,1e-4);o=[k[0] for k in q[3]];T=[tuple(o[i] for i in t) for t in q[2]];mid=lambda t:np.mean([U[i] for i in t],0)
  if not lod:T=[t for t in T if all(np.hypot(*(mid(t)-(hx+L_,vm)))>20.4 for hx in HX)]
  add(put(P),T,U,key)
  if not lod:
   f=lambda hx:Fr((hx,Y[CUT,0]+75*95/610,HZ),(1,0,0),(0,95,610))
   for i,hx in enumerate(HX):
    t=np.arange(17)*pi/8;key=island(f'hole{i}',134,72,'concrete','u',1,M0);fr=f(hx);z=[(21.,0.),(19.,-70.)];sg=-1 if fr.z[1]>0 else 1
    add(put([fr(r*cos(x),r*sin(x),sg*h) for r,h in z for x in t]),[(b,b+1,b+18,b+17) for b in range(16)],[((x-t[0])*21,-h) for r,h in z for x in t],key)
    key=island(f'pit{i}',40,40,'concrete','u',.6,M0);add(put([fr(19*cos(x),19*sin(x),sg*-70.) for x in t[:-1]]),[tuple(range(16))],[(20+19*cos(x),20+19*sin(x)) for x in t[:-1]],key)
  for e,i in((0,0),(1,len(X)-1)): # end face with its half of the key slot
   key=island(f'end{e}',560,1345,'concrete','u',.8,M0);p=G[i][C][:-1];x0=X[i];xi=x0-np.sign(x0)*34;zt=1010.;zr=G[i][-1][2]
   if lod<3:
    q=[(a[1],a[2]) for a in p]+[(0.,zr),(0.,zt),(-34.,zt-12),(-46.,0.)];poly_=np.array(q);from mathutils import Vector
    T=tessellate_polygon([[Vector((*a,0)) for a in q]]);add(put([(x0,a,b) for a,b in q]),[tuple(t) for t in T],poly_+A(515,0),key)
    n=[(-46.,0.),(-34.,zt-12),(0.,zt)];m=[(-40.,0.),(-28.,zt-22),(0.,zt-12)];key=island(f'slot{e}',90,1050,'concrete','v',.8,M0)
    add(put([(x0,a,b) for a,b in n]+[(xi,a,b) for a,b in m]),[(0,1,4,3),(1,2,5,4)],[(0,0),(0,1000),(0,1036),(36,0),(36,1000),(36,1036)],key)
    add(put([(xi,a,b) for a,b in m]+[(xi,0.,0.)]),[(0,1,2,3)],[(45,0),(57,990),(85,1000),(85,0)],key)
   else:
    q=[(a[1],a[2]) for a in p]+[(0.,zr),(0.,0.)];T=tessellate_polygon([[Vector((*a,0)) for a in q]]) if 0 else [tuple(range(len(q)))];add(put([(x0,a,b) for a,b in q]),T,np.array(q)+A(515,0),key)
  key=island('foot',2*L_,511,'concrete','u',.45,M0);f0=[G[i,0] for i in keep[0]];e=lambda i:[(X[i],-46.,0.),(X[i]-np.sign(X[i])*34,-40.,0.),(X[i]-np.sign(X[i])*34,0.,0.)] if lod<3 else [(X[i],0.,0.)];f0+=e(-1)+e(0)[::-1];T=tessellate_polygon([[Vector((a[0],a[1],0)) for a in f0]]);add(put(f0),T,[(a[0]+L_,a[1]+511) for a in f0],key)
def model():side(False);side(True)
