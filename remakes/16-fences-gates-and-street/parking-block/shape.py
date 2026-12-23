"""Precast concrete wheel stop. Millimetres, long way along x. Length, height and the bevels are the old model's; worn corners, chips and pin holes follow the photos."""
CH=[(0,-1040,60,20),(0,-420,42,11),(0,310,75,16),(0,760,36,12),(1,-770,48,10),(1,90,38,8),(1,1010,70,17),(2,-930,52,11),(2,-160,40,8),(2,560,64,13),(3,-600,70,15),(3,200,44,11),(3,1105,95,44),(3,-1090,46,15)] # edge, place, half length, depth
def worn(e,x):
 g=np.random.default_rng(40+e);t=np.linspace(-1200,1200,60);d=np.interp(x,t,np.abs(g.normal(0,1.7,60)))
 for k,c,w,h in CH:
  if k==e:d=np.maximum(d,h*np.clip(1-np.abs((x-c)/w),0,1)**.6)
 return d
HX=(-880.,880.);RAW=[(-148.5,146.),(-98.,226.),(98.,226.),(148.5,146.)]
def section():
 "Section from the front foot over the top to the rear foot: (y, z, edge number or -1)."
 q=[(-148.5,0.,-1)];L=[(-148.5,0.)]+RAW+[(148.5,0.)]
 for e in range(4):
  a,b,c=[np.array(k,float) for k in L[e:e+3]];u,v=(a-b)/np.linalg.norm(a-b),(c-b)/np.linalg.norm(c-b)
  if e==2:q+=[(-34.,226.,-1),(34.,226.,-1)]
  for t in(0,1/3,2/3,1):p=b+(1-t)**2*17*u+t*t*17*v;q.append((p[0],p[1],e))
 return q+[(148.5,0.,-1)]
SEC=section();Y=np.array([s[:2] for s in SEC],float);EDGE=[s[2] for s in SEC]
X=np.array(sorted([-1161,-1152,1152,1161,-880-62,-880+62,880-62,880+62]+[-1115,-1080,-1040,-990,-740,-640,-560,-440,-300,-160,-60,0,90,200,300,400,560,680,760,1000,1055,1105]),float)
def points():
 G=np.zeros((len(X),20,3))
 for j,((y,z),e) in enumerate(zip(Y,EDGE)):
  d=worn(e,X) if e>=0 else 0*X;n=np.array([y,z-90.]);n=n/np.linalg.norm(n) if e>=0 else n*0;G[:,j]=np.stack([X,y-d*n[0],z-d*n[1]],1)
 g=np.random.default_rng(3);k=g.uniform(0,7,(2,len(X)));G[:,0,1]+=k[0];G[:,19,1]-=k[1] # the foot was never cast straight
 for i,s in((0,1),(len(X)-1,-1)):
  c=np.array([0,113.]);k=G[i,:,1:]-c;G[i,:,1:]=c+k*np.array([.945,.925]);G[i,0,2]=G[i,19,2]=0.;G[i,[0,19],1]=[-140,140]
 return G
def model():
 COLS=([j for j in range(20) if j not in(9,10)],(0,1,4,5,8,11,14,15,18,19),(0,2,7,12,17,19),(0,2,7,12,17,19))[lod]
 ROWS=(range(len(X)),[i for i,x in enumerate(X) if abs(x)>1151 or x in(-1040,-740,-440,-160,0,300,560,760,1000,1105)],[i for i,x in enumerate(X) if abs(x)>1160 or x in(-440,0,300,1055)],[i for i,x in enumerate(X) if abs(x)>1160 or x==0])[lod]
 G=points();v=np.concatenate([[0],np.linalg.norm(np.diff(Y,axis=0),axis=1).cumsum()]);mid=list(X).index(0.);C=list(COLS);far=lod>0
 with part('bar'):
  for h,(lo,hi) in enumerate(((0,mid),(mid,len(X)-1))):
   R=[i for i in ROWS if lo<=i<=hi];key=island(f'half{h}',X[hi]-X[lo],v[-1],'paint','u',1,M0);P=[];U=[];F=[];w=len(C)
   for i in R:
    for j in C:P.append(G[i,j]);U.append((X[i]-X[lo],v[j]))
   hx=HX[h]
   for a in range(len(R)-1):
    for b in range(w-1):
     q=(a*w+b,a*w+b+1,a*w+w+b+1,a*w+w+b)
     if far or not(X[R[a]]==hx-62 and C[b]==8):F.append(q);continue
     t=np.arange(12)*pi/6-3*pi/4;n0=len(P) # corners at -135, -45, 45, 135 degrees
     for s in t:P.append((hx+30*cos(s),30*sin(s),226.));U.append((hx+30*cos(s)-X[lo],(v[8]+v[11])/2+30*sin(s)))
     K4=(q[0],q[3],q[2],q[1])
     for k in range(4):
      m=3*k;o=lambda i:n0+(m+i)%12
      F+=[(K4[k],o(-1),o(0)),(K4[k],o(0),o(1)),(K4[k],o(1),o(2)),(K4[k],o(2),K4[(k+1)%4])]
   add(P,F,U,key)
   if not far:
    t=np.arange(13)*pi/6-3*pi/4;rr=[(30.,226.),(17.,207.),(0.,206.)];key=island(f'mouth{h}',62,62,'paint','u',1,M0);P=[(hx+r*cos(s),r*sin(s),z) for r,z in rr for s in t]
    add(P,[(a*13+b,a*13+b+1,a*13+b+14,a*13+b+13) for a in range(2) for b in range(12)],[(31+k*cos(s),31+k*sin(s)) for k in(31,17,0) for s in t],key)
  for e,i in((0,0),(1,len(X)-1)):
   key=island(f'end{e}',300,226,'paint','u',1,M0);p=G[i][C];q=[(a[1]+150,a[2]) for a in p];n=len(p);F=[]
   a,b=0,n-1
   while b-a>1:
    F.append((a,a+1,b-1,b) if b-a>2 else (a,a+1,b));a+=1;b-=1
   add(p,F,q,key)
  key=island('foot',2322,297,'paint','u',.35,M0);f=[G[i,0] for i in ROWS];g=[G[i,19] for i in ROWS];n=len(f)
  add(f+g,[(i,i+1,n+i+1,n+i) for i in range(n-1)],[(a[0]+1161,a[1]+148.5) for a in f+g],key)
 for h,hx in enumerate(HX):
  with part(f'pin{h}',0):turn('head','rust',[(9.,200),(11.8,207.),(12.,211.5),(9.5,214.),(0.,214.6)],Fr((hx+1.5,-1,0)),n=14)
