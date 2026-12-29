"""Garden wall piece, repeated all round the warden's garden: concrete foot, rubble stone face on both sides, concrete cap leaning outward. Millimetres, z up.
Length, all heights, thicknesses and the slight turn are the old model's, so pieces and posts still meet. New: soft edges on cap and foot, a crowned cap top, big stones that really stand out, closed ends."""
L_,V_=3748.,3139. # the stone field: it repeats exactly every L_ along the wall, so pieces run on into each other
_r=np.random.default_rng(1532)
_W=[(int(k),float(m),float(f),float(a)) for k,m,f,a in zip(_r.integers(2,15,12),_r.uniform(-.006,.006,12),_r.uniform(0,6.283,12),_r.uniform(3,9,12))]
def bend(u,v):
 "The mason's uneven hand: courses wave and joints lean. Whole waves only along the wall."
 a=sum(q*np.sin(2*np.pi*k*u/L_+m*v+f) for k,m,f,q in _W[:6]);b=sum(q*np.sin(2*np.pi*k*u/L_+m*2.2*v+f) for k,m,f,q in _W[6:]);e=np.clip(np.minimum(v,V_-v)/160,0,1);return u+1.2*b,v+a*e
def stones():
 "Rows of stones: (left, right, low, high, corner radius, stands out mm, number)."
 r=np.random.default_rng(77);h=[]
 while sum(h)<V_-60:h.append(float(r.choice([95,125,160,200,240],p=[.14,.22,.28,.24,.12])*r.uniform(.92,1.08)))
 h=np.array(h)*V_/sum(h);z=np.concatenate([[0],h.cumsum()]);o=[]
 for i,t in enumerate(h):
  w=[];
  while sum(w)<L_-120:w.append(float(np.clip(t*r.choice([.75,1.15,1.7,2.4,3.1],p=[.16,.24,.27,.21,.12])*r.uniform(.9,1.1),90,620)))
  w=np.array(w)*L_/sum(w);x=np.concatenate([[0],w.cumsum()])+r.uniform(0,L_)
  for a,b in zip(x,x[1:]):
   if t>185 and b-a<330 and r.random()<.55:m=z[i]+t*r.uniform(.4,.62);o+=[(a,b,z[i],m),(a,b,m,z[i+1])]
   elif t>150 and r.random()<.16:m=a+(b-a)*r.uniform(.72,.84);q=z[i]+t*r.uniform(.4,.6);o+=[(a,m,z[i],z[i+1]),(m,b,z[i],q),(m,b,q,z[i+1])]
   else:o.append((a,b,z[i],z[i+1]))
 return [(a,b,c,d,float(min(b-a,d-c)*r.uniform(.08,.30)),float(r.uniform(4,24)),n) for n,(a,b,c,d) in enumerate(o)]
PIECE=1500;HL=1874.;TH=28/3748
def at(s,u,c,z):
 "u along the wall as seen from side s, c out of the wall's middle, z height."
 a=np.array([sin(TH),-cos(TH),0.]);b=np.array([cos(TH),sin(TH),0.]);return np.asarray(u,float)[...,None]*a*s*-1+np.asarray(c,float)[...,None]*b*s+np.asarray(z,float)[...,None]*np.array([0,0,1.])
def grid(s,u,prof):u=np.array(u,float);return np.array([at(s,u,np.full(len(u),c),np.full(len(u),z)) for c,z in prof])
arc=lambda cx,cz,r,a,b,n:[(cx+r*cos(t),cz+r*sin(t)) for t in np.linspace(a,b,n)]
FOOT=[(362,0),(362,500)]+[(362,509),(360.5,517),(356,524)]+[(290,600)]
CAP=[(290,3739),(359,4008)]+[(359.2,4012),(357,4016.5),(352,4018)]
TOP=[(-352,4018),(-180,4023.5),(0,4025),(180,4023.5),(352,4018)]
def pick():
 "The stones that stand out as real shape: big ones, spread over the wall, whole within this piece."
 o=[]
 for q in sorted(stones(),key=lambda q:-(q[1]-q[0])*(q[3]-q[2])*(.4+q[5]/24)):
  a,b,c,d=q[:4];u=((a+b)/2)%L_-HL
  if abs(u)+(b-a)/2>HL-70 or c<40 or b-a<190 or d-c<115 or d>V_-40 or any(abs(u-p[0])<(b-a+p[1])*.62 and abs((c+d)/2-p[2])<(d-c+p[3])*.75 for p in o):continue
  if any(abs(u-x)<(b-a)/2+20 and abs((c+d)/2+600-z)<(d-c)/2+20 for x,z in((377,2981),(761,869),(-956,855))):continue # joints kink too sharply here
  o.append((u,b-a,(c+d)/2,d-c,q))
  if len(o)>=30:break
 return o
def outline(q,g,n):
 "A stone's edge, g mm inside its joint lines, n steps in each corner, bent like the painted joints."
 u0,w,v0,h,s=q;w=w/2-g;h=h/2-g;r=max(8.,min(max(s[4],24.),w*.75,h*.75,46.));P=[]
 for i,j,a in((1,1,0),(-1,1,1),(-1,-1,2),(1,-1,3)):P+=[(i*(w-r)+r*cos(t),j*(h-r)+r*sin(t)) for t in(np.linspace(a*pi/2,(a+1)*pi/2,n+1) if n else [(a+.5)*pi/2])]
 P=np.array(P);x=u0+HL+P[:,0];y=v0+P[:,1];u,v=x.copy(),y.copy()
 for _ in range(12):a,b=bend(u,v);u,v=u+x-a,v+y-b
 return u-HL,v+600.
def model():
 E=[-HL,HL];F=np.array([[(HL+u,z) for u in E] for z in(600,3739)],float);X=lambda s:tuple(at(s,0.,1.,0.))
 for s in(1,-1): # two halves wear the same paint, turned by half a turn
  with part(f'half{s}',share='half',face=X(s)):
   a,_=sheet('foot','cast',grid(s,E,FOOT),'Cast',cols=[0,1],tol=.5);sheet('face','stone',grid(s,E,[(290,600),(290,3739)]),'Stone',flat=F,cols=[0,1],rows=[0,1]);b,_=sheet('cap','cast',grid(s,E,CAP),'Cast',cols=[0,1],tol=.5)
 with part('top',face=(0,0,1)):c,_=sheet('top','cast',grid(1,E,TOP[::-1]),'Cast',cols=[0,1],tol=.5)
 with part('under',face=(0,0,-1)):sheet('u','cast',grid(1,E,[(362,0),(-362,0)]),'Cast',cols=[0,1],dens=.42)
 H=[FOOT[k] for k in a]+[CAP[k] for k in b];q=np.array(H+[TOP[::-1][k] for k in c][1:-1]+[(-x,z) for x,z in H[::-1]],float)
 for e in(1,-1):
  with part(f'end{e}',share='end',face=tuple(at(e,1.,0.,0.))):poly('end','cast',at(e,np.full(len(q),HL),q[:,0],q[:,1]),q,mat='Cast',dens=.42)
 if lod<3:
  for i,q in enumerate(pick()):
   h=q[4][5];S=[((9.,286.),(22.,290.+h*.54),(39.,290.+h)),((9.,286.),(30.,290.+h)),((9.,286.),(30.,290.+h))][lod]
   for s in(1,-1):
    with part(f'stone{i}_{s}',2,share=f'stone{i}',face=X(s)): # rings and a top closed by a zigzag, mapped by real place: every level wears the same picture
     G=[(*outline(q,d,(5,1,0)[lod]),c) for d,c in S];G=[(np.append(u,u[0]),np.append(v,v[0]),c) for u,v,c in G];u,v,c=G[-1];n=len(u);k=np.minimum(np.arange(n),n-1-np.arange(n));G.append((u[k],v[k],c))
     sheet('r','stone',np.array([at(s,u,np.full(n,c),v) for u,v,c in G]),'Stone',flat=np.array([np.stack([u,v],1) for u,v,_ in G]),rows=range(len(G)),cols=range(n))
