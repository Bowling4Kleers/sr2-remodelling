"""Precast concrete wheel stop. Millimetres, long way along x. Length, height and the bevels are the old model's; edges, holes and pins follow the makers' sheets and photos: edges crisp from the steel form (4 to 5 mm) and chipped with age, 1 1/8 in holes 9 in from the ends with a soft lip, pins of no. 5 rebar (5/8 in) driven level with the top."""
CH=[(0,-1040,60,20),(0,-420,42,11),(0,310,75,16),(0,760,36,12),(1,-770,48,10),(1,90,38,8),(1,1010,70,17),(2,-930,52,11),(2,-160,40,8),(2,560,64,13),(3,-600,70,15),(3,200,44,11),(3,1105,95,44),(3,-1090,46,15)] # edge, place, half length, depth
def worn(e,x):
 g=np.random.default_rng(40+e);t=np.linspace(-1200,1200,60);d=np.interp(x,t,np.abs(g.normal(0,1.7,60)))
 for k,c,w,h in CH:
  if k==e:d=np.maximum(d,h*np.clip(1-np.abs((x-c)/w),0,1)**.6)
 return d
HX=(-932.,932.);RAW=[(-148.5,146.),(-98.,226.),(98.,226.),(148.5,146.)]
def section():
 "Section from the front foot over the top to the rear foot: (y, z, edge number or -1)."
 q=[(-144.5,0.,-1),(-148.5,4.,-1)];L=[(-148.5,0.)]+RAW+[(148.5,0.)]
 for e in range(4):
  a,b,c=[np.array(k,float) for k in L[e:e+3]];u,v=(a-b)/np.linalg.norm(a-b),(c-b)/np.linalg.norm(c-b)
  if e==2:q+=[(-34.,226.,-1),(34.,226.,-1)]
  w=2.8 if e in(1,2) else 1.4
  for t in(0,1/3,2/3,1):p=b+(1-t)**2*w*u+t*t*w*v;q.append((p[0],p[1],e))
 return q+[(148.5,4.,-1),(144.5,0.,-1)]
SEC=section();Y=np.array([s[:2] for s in SEC],float);EDGE=[s[2] for s in SEC]
X=np.array(sorted([-1161,-1156,1156,1161,-972,-892,892,972]+[-1115,-1080,-1040,-990,-740,-640,-560,-440,-300,-160,0,90,300,400,560,680,760,1000,1055,1105]),float)
def points():
 G=np.zeros((len(X),22,3))
 for j,((y,z),e) in enumerate(zip(Y,EDGE)):
  d=worn(e,X) if e>=0 else 0*X;n=np.array([y,z-90.]);n=n/np.linalg.norm(n) if e>=0 else n*0;G[:,j]=np.stack([X,y-d*n[0],z-d*n[1]],1)
 g=np.random.default_rng(3);k=g.uniform(0,7,(2,len(X)));G[:,:2,1]+=k[0][:,None];G[:,20:,1]-=k[1][:,None] # the foot was never cast straight
 for i,s in((0,1),(len(X)-1,-1)):
  c=np.array([0,113.]);k=G[i,:,1:]-c;G[i,:,1:]=c+k*np.array([.972,.965]);G[i,[0,21],2]=0.;G[i,[1,20],2]=4.;G[i,[0,1,20,21],1]=[-140,-144,144,140]
 return G
def model():
 COLS=([j for j in range(22) if j not in(10,11)],(0,2,5,6,9,12,15,16,19,21),(0,3,9,12,18,21),(0,3,8,13,18,21))[lod]
 ROWS=(range(len(X)),[i for i,x in enumerate(X) if abs(x)>1151 or abs(x) in(892,972) or x in(-1040,-740,-440,-160,0,300,560,760,1000,1105)],[i for i,x in enumerate(X) if abs(x)>1160 or abs(x) in(892,972) or x in(-440,0,300,1055)],[i for i,x in enumerate(X) if abs(x)>1160 or x==0])[lod]
 G=points()
 if lod:G[:,0,1]-=4;G[:,21,1]+=4 # far levels stand on one plain edge
 v=np.concatenate([[0],np.linalg.norm(np.diff(Y,axis=0),axis=1).cumsum()]);mid=list(X).index(0.);C=list(COLS);far=lod>2
 with part('bar'):
  for h,(lo,hi) in enumerate(((0,mid),(mid,len(X)-1))):
   R=[i for i in ROWS if lo<=i<=hi];key=island(f'half{h}',X[hi]-X[lo],v[-1],'paint','u',1,M0);P=[];U=[];F=[];w=len(C)
   for i in R:
    for j in C:P.append(G[i,j]);U.append((X[i]-X[lo],v[j]))
   hx=HX[h]
   for a in range(len(R)-1):
    for b in range(w-1):
     q=(a*w+b,a*w+b+1,a*w+w+b+1,a*w+w+b)
     if far or not(X[R[a]]==hx-40 and C[b]==9):F.append(q);continue
     t=np.arange(12)*pi/6-3*pi/4;n0=len(P) # corners at -135, -45, 45, 135 degrees
     for s in t:P.append((hx+20*cos(s),20*sin(s),226.));U.append((hx+20*cos(s)-X[lo],(v[9]+v[12])/2+20*sin(s)))
     K4=(q[0],q[3],q[2],q[1])
     for k in range(4):
      m=3*k;o=lambda i:n0+(m+i)%12
      F+=[(K4[k],o(-1),o(0)),(K4[k],o(0),o(1)),(K4[k],o(1),o(2)),(K4[k],o(2),K4[(k+1)%4])]
   add(P,F,U,key)
   if not far:
    t=np.arange(13)*pi/6-3*pi/4;rr=[(20.,226.),(16.,224.4),(14.3,220.4)];key=island(f'mouth{h}',42,42,'paint','u',1,M0);P=[(hx+r*cos(s),r*sin(s),z) for r,z in rr for s in t]
    add(P,[(a*13+b,a*13+b+1,a*13+b+14,a*13+b+13) for a in range(2) for b in range(12)],[(21+k*cos(s),21+k*sin(s)) for k in(21,16.4,12) for s in t],key)
    key=island(f'hole{h}',90,34,'paint','u',1,M0);add([(hx+14.3*cos(a),14.3*sin(a),z) for z in(220.4,203.) for a in t],[(b,b+1,b+14,b+13) for b in range(12)],[(b*7.4,k) for k in(0,17.4) for b in range(13)],key)
    key=island(f'floor{h}',30,30,'paint','u',1,M0);add([(hx+14.3*cos(a),14.3*sin(a),203.) for a in t[:12]]+[(hx,0,201.)],[(b,(b+1)%12,12) for b in range(12)],[(15+14.3*cos(a),15+14.3*sin(a)) for a in t[:12]]+[(15,15)],key)
  for e,i in((0,0),(1,len(X)-1)):
   key=island(f'end{e}',300,226,'paint','u',1,M0);p=G[i][C];q=[(a[1]+150,a[2]) for a in p];n=len(p);F=[]
   a,b=0,n-1
   while b-a>1:
    F.append((a,a+1,b-1,b) if b-a>2 else (a,a+1,b));a+=1;b-=1
   add(p,F,q,key)
  key=island('foot',2322,297,'paint','u',.35,M0);f=[G[i,0] for i in ROWS];g=[G[i,21] for i in ROWS];n=len(f)
  add(f+g,[(i,i+1,n+i+1,n+i) for i in range(n-1)],[(a[0]+1161,a[1]+148.5) for a in f+g],key)
 for h,hx in enumerate(HX if lod<3 else ()): # at the farthest level the 29 mm hole is only paint
  with part(f'pin{h}',0):turn('head','rust',[(7.94,199),(7.94,224.7),(7.3,225.4),(0.,225.5)],Fr((hx+2.5,-1.5,0)),n=10,dens=2.9)
