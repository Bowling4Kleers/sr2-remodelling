"""Pine coat rack: bevelled plank, five cast hooks, two bent steel straps. Millimetres, lower edge on z 0, hooks point to -y. Sizes and places are the old model's."""
HOOKS=(-323.,-163.5,1.5,163.,314.5);STRAPS=(-311.5,323.)
def loop(w,h,r,n):return ring(w,h,r,n)+A(0,61.5) if n else np.array([(w/2,0),(w/2,h),(-w/2,h),(-w/2,0),(w/2,0)],float)+A(0,61.5-h/2)
def board():
 n=(4,2,0,0)[lod]
 rows=[(776,82,2,-6),(782,88,3,-5.1),(817,117,5,2.6),(823,123,5,5.4),(823,123,5,41.8),(820.6,120.6,4,43)] if lod==0 else [(780,86,2,-6),(821,121,5,3.6),(823,123,5,43)] if lod==1 else [(780,86,0,-6),(823,123,0,4),(823,123,0,43)]
 with part('board'):
  L=[loop(w,h,r,n) for w,h,r,_ in rows];Y=[q[3] for q in rows]
  P=[np.stack([l[:,0],l[:,1]*0+y,l[:,1]],1) for l,y in zip(L,Y)]
  FL=loop(776,82,2,4);FB=loop(823,123,5,4)
  key=island('front',823,123,'pine','u',1.,M0);w=len(L[0])
  # front, bevel: flat from the front; sides: strips; rear: flat from behind
  k=3 if lod==0 else 2;o=A(411.5,0)
  tri=lambda m:[tuple(range(m-1))]
  add(P[0][:-1],tri(w),L[0][:-1]+o,key)
  add(np.concatenate(P[:k]),[(i*w+j,i*w+j+1,i*w+w+j+1,i*w+w+j) for i in range(k-1) for j in range(w-1)],np.concatenate(L[:k])+o,key)
  e=np.linalg.norm(np.diff(L[-1] if lod else L[4],axis=0),axis=1);ends=(e.sum())
  # each side of the plank wears its own strip
  a=L[k-1]; # corner loop where the sides begin
  tail=list(range(k-1,len(P)));v=np.array([Y[i] for i in tail])-(2.6 if lod==0 else 3.6);full=46.
  side=lambda p,q:0 if abs(p[0]-q[0])>abs(p[1]-q[1]) and p[1]>61 else 1 if abs(p[0]-q[0])>abs(p[1]-q[1]) else 2 if p[0]<0 else 3
  for s,(nm,W0) in enumerate((('up',823),('low',823),('left',123),('right',123))):
   J=[j for j in range(w-1) if side(a[j],a[j+1])==s];key2=island(nm,W0,full,'pine','u',1.,M0);pos=lambda q:q[0]+411.5 if s<2 else q[1]
   for j in J:
    for m in range(len(tail)-1):
     i0,i1=tail[m],tail[m+1];q=[P[i0][j],P[i0][j+1],P[i1][j+1],P[i1][j]];u=[(pos(L[t][x]),min(full,max(0,v[z]))) for t,x,z in((i0,j,m),(i0,j+1,m),(i1,j+1,m+1),(i1,j,m+1))];add(q,[(0,1,2,3)],u,key2)
  key3=island('rear',823,123,'pine','u',.7,M0);add(P[-1][:-1],tri(w),L[-1][:-1]+o,key3)
ARM=[(-7,56.5),(-14,57.5),(-21,60),(-28,64.5),(-36,71),(-43,78.5),(-48.3,85.2),(-50.6,88.6)];RAD=[9.6,7.9,7.2,6.8,6.4,6.,5.2,2.8]
def hook(i,x):
 n=(12,8,6,4)[lod];t=np.linspace(0,2*pi,n+1)+(pi/4 if n==4 else 0);keep=(range(8),(0,1,3,5,7),(0,4,7),(0,3,7))[lod]
 with part(f'hook{i}',3,share='hook'):
  pt=np.array([(x,a,b) for a,b in ARM]);R=[];uv=[];s=0.;last=None
  for k in range(8):
   a=unit(pt[min(k+1,7)]-pt[max(k-1,0)]);s+=0 if last is None else float(np.linalg.norm(pt[k]-last));last=pt[k];up=unit(np.cross(A(1,0,0),a))
   if k in keep:r=RAD[k]*(1,1.02,1.1,1.3)[lod]*(1 if k<7 or lod<1 else 1.5);R.append(pt[k]+r*1.08*np.cos(t)[:,None]*A(1,0,0)+r*.94*np.sin(t)[:,None]*up);uv+=[((q-t[0])*7,s) for q in t]
  m=n+1;key=island('arm',44,62,'steel','v',1.7,M0);add(np.concatenate(R),[(a*m+b,a*m+b+1,a*m+m+b+1,a*m+m+b) for a in range(len(R)-1) for b in range(n)],uv,key)
  key=island('tip',6.4,6.4,'steel','u',1.7,M0);add(R[-1][:-1],[tuple(range(n))],np.stack([3.2+3*np.cos(t),3.2+3*np.sin(t)],1)[:-1],key)
 if 1:
  f=Fr((x,-5.4,62),(1,0,0),(0,0,1))
  with part(f'foot{i}',3,share='foot'):
   q=ring(20,46,9.8,(6,2,1,1)[lod]);b=.9;rows=[(q,0.),(q,2.4),(inset(q,b),3.2)] if lod==0 else [(q,0.),(q,3.)];m=len(q);key=island('p',20,46,'steel','v',1.7,M0);off=A(10,23)
   add(f(rows[-1][0][:-1,0],rows[-1][0][:-1,1],rows[-1][1]),[tuple(range(m-1))],rows[-1][0][:-1]+off,key)
   L2=np.concatenate([[0],np.linalg.norm(np.diff(q,axis=0),axis=1).cumsum()]);key=island('e',118,4,'steel','u',1.4,M0);add(np.concatenate([f(r[:,0],r[:,1],c) for r,c in rows]),[(a*m+b,a*m+b+1,a*m+m+b+1,a*m+m+b) for a in range(len(rows)-1) for b in range(m-1)],[(a/L2[-1]*118,min(4,c*1.25)) for r,c in rows for a in L2],key)
  for j,z in enumerate((17.,-18.)):screw(f'screw{i}{j}',f.at(0,z,3.1,25+40*j+31*i),3.9,2.4,'steel')
def strap(i,x):
 y=44.7;b=.6 if lod==0 else 0;H=54/2;T=1.5
 sec=[(-H+b,-T),(H-b,-T),(H,-T+b),(H,T-b),(H-b,T),(-H+b,T),(-H,T-b),(-H,-T+b),(-H+b,-T)] if lod==0 else [(-H,-T),(H,-T),(H,T),(-H,T),(-H,-T)]
 z0=(34,34,112,112)[lod];c=3.4;arc=[(y+c-c*np.cos(a),210.5-c+c*np.sin(a)) for a in np.linspace(0,pi,(9,4,3,2)[lod])]
 path=[(y,z0)]+arc+[(y+2*c,186)] if lod<3 else [(y+1.4,z0),(y+1.4,212)]
 if lod==3:sec=[(-H,-3.2),(H,-3.2),(H,6.8),(-H,6.8),(-H,-3.2)]
 pt=[(x,a,z) for a,z in path];q=np.array(sec);s=[0.];[s.append(s[-1]+float(np.linalg.norm(A(*pt[k+1])-A(*pt[k])))) for k in range(len(pt)-1)];s=np.array(s)
 with part(f'strap{i}',3,share='strap'):
  R=[]
  for k in range(len(pt)):
   a=unit(A(*pt[min(k+1,len(pt)-1)])-A(*pt[max(k-1,0)]));o=np.cross(A(1,0,0),a);R.append(A(*pt[k])+q[:,:1]*A(1,0,0)+q[:,1:]*(-o))
  m=len(q);top=212.-34 # texture runs by height on the way up and by length after the bend
  sv=np.where(np.arange(len(pt))==0,z0-34,s+z0-34);wd=np.concatenate([[0],np.linalg.norm(np.diff(q,axis=0),axis=1).cumsum()]);wd=wd/wd[-1]*114
  key=island('s',114,212,'steel','v',.9,M0);add(np.concatenate(R),[(a*m+b,a*m+b+1,a*m+m+b+1,a*m+m+b) for a in range(len(R)-1) for b in range(m-1)],[(w,min(212.,v)) for v in sv for w in wd],key)
  for nm,r in(('ea',R[0]),('eb',R[-1])):key=island(nm,54,3 if lod<3 else 10,'steel','u',.9,M0) ;add(r[:-1],[tuple(range(m-1))],np.clip(q[:-1]+A(H,T),0,(54,3)),key)
 if 1:
  for j,(dx,z) in enumerate(((-14,48),(14,96))):screw(f'back{i}{j}',Fr((x+dx,y+T-.1,z),(-1,0,0),(0,0,1)),4.4,2.6,'steel')
def model():
 board()
 for i,x in enumerate(HOOKS):hook(i,x)
 for i,x in enumerate(STRAPS):strap(i,x)
