"""Roof water tank: corrugated steel shell of three overlapping courses, dished white ends, ribbed belt, four leaning square tube legs with brackets and foot plates, funnel outlet down to the floor.
Millimetres, middle of the tank at 0,0, floor at z 0. All heights, radii, the lean and places of the legs are the old model's. New: round instead of eight sided, dished ends, laps, belt ribs, brackets, foot plates, outlet flange, bolts."""
SK=2064.;ZT,ZB=6470.,2925.;HD=443. # skirt radius, where the dished ends begin, their height
def dish(n=6.):
 "Outline of a dished end from the skirt (r, 0) to the middle, one point every 7 degrees of turn."
 r=SK*(1-np.linspace(0,1,4000)**2);z=HD*np.sqrt(np.maximum(0,1-(r/SK)**n));a=np.unwrap(np.arctan2(np.gradient(z),np.gradient(r)));k=[0];
 for i in range(1,len(r)):
  if abs(a[i]-a[k[-1]])>radians(7.) and r[i]>1150:k.append(i)
 return [(float(r[i]),float(z[i])) for i in k]
def lathe(name,kind,prof,tol,dens=1.):
 "Upright wall of revolution. Its four quarters are alike and share one place on the sheet; the paint repeats every 90 degrees."
 P=np.array(prof,float);n=64;L=np.r_[0,np.hypot(*np.diff(P,axis=0).T).cumsum()];R=P[:,0].max();r=thin(P[:,None]*A(1,1),TOL[lod]*tol) if lod else np.arange(len(P));c=np.arange(0,17,(1,2,2,4)[lod]);key=island(name,R*pi/2,L[-1],kind,'v',dens,M0);w=len(c);T=np.stack([np.repeat((c*R*pi/32)[None],len(r),0),np.repeat(L[r][:,None],w,1)],-1).reshape(-1,2)
 for q in range(4):
  a=q*pi/2+c*pi/32;G=np.stack([P[r,:1]*np.cos(a),P[r,:1]*np.sin(a),np.repeat(P[r,1:],w,1)],-1).reshape(-1,3);add(G,[(i*w+j,i*w+j+1,i*w+w+j+1,i*w+w+j) for i in range(len(r)-1) for j in range(w-1)],T,key)
def cap(name,kind,R,z,fr,dens,n):
 "Flat round end in long triangles, on the last ring of a turned part."
 n=n[lod];a=np.linspace(0,2*pi,n+1)[:-1];q=R*np.stack([np.cos(a),np.sin(a)],1);poly(name,kind,fr(q[:,0],q[:,1],z),q,dens=dens)
UP=Fr((0,0,0),(1,0,0),(0,1,0));DOWN=Fr((0,0,0),(1,0,0),(0,-1,0))
def head(name,fr,w,h,share,upto=1):
 with part(name,upto,share=share):
  a=np.linspace(0,2*pi,5)+pi/4;R=w/2/cos(pi/4);plate('n','bolt',np.stack([R*np.cos(a),R*np.sin(a)],1),h,fr,0)
def tank():
 with part('shell'):lathe('s','zinc',[(2026,3050),(2026,3087),(2026,3657),(2034,3657),(2034,5668),(2042,5668),(2042,6349)],.7)
 d=dish()
 with part('top'):turn('t','white',[(2042,6347),(2060,6347),(SK,6351)]+[(r,ZT+z) for r,z in d[:-1]]+[(d[-1][0],ZT+HD)],UP,64,dens=.5);cap('m','white',d[-1][0],ZT+HD,UP,.5,(64,32,32,16))
 with part('low'):turn('t','white',[(2026,-3087),(2060,-3087),(SK,-3083)]+[(r,-ZB+z) for r,z in d if r>1000]+[(753,-ZB+HD)],DOWN,64,dens=.5)
 b=[(2012,4188),(2205,4247)]
 for i in range(5):
  z=4247+84.8*i;b+=[(2205,z+14),(2219,z+32),(2219,z+54),(2205,z+72)]
 with part('belt'):lathe('b','band',b+[(2205,4671),(2012,4730)],.7)
def funnel():
 q=[A(600,-2277),A(468,-2098),A(451,-1920)];e=[tuple((1-t)**2*q[0]+2*t*(1-t)*q[1]+t*t*q[2]) for t in np.linspace(0,1,6)]
 with part('funnel'):turn('f','white',[(924,-2716),(753,-2482)]+e+[(275,-44),(286,-28),(330,-28),(330,0)],DOWN,64,dens=.7);cap('m','white',330.,0.,DOWN,.5,(64,32,16,16))
 for i in range(12):a=2*pi*(i+.5)/12;head(f'fbolt{i}_sq',Fr((308*cos(a),308*sin(a),27.5),(cos(a),sin(a),0),(-sin(a),cos(a),0)),24.,16.,'fbolt',0)
def leg(i,f,t):
 f,t=A(*f,25.),A(*t,4466.);a=np.arctan2(t[1],t[0]);r=A(cos(a),sin(a),0);s=A(-sin(a),cos(a),0);sec=ring(200,200,20,6)
 with part(f'leg{i}',share='leg'):along('l','leg',sec,np.array([f,t]),s,tol=.25)
 with part(f'foot{i}',share='foot'):plate('p','leg',square([(-190,-190),(190,-190),(190,190),(-190,190)]),25.,Fr((f[0],f[1],0.),r,s),3.,tol=.5)
 for j,(u,v) in enumerate(((-1,-1),(1,-1),(1,1),(-1,1))):head(f'anchor{i}{j}_sq',Fr((*(f+r*150*u+s*150*v)[:2],24.5),r,s),36.,24.,'anchor')
 c=lambda z:float((f+(t-f)*(z-25)/4441)@r);k=[(2150,4300),(c(4230)-70,4230),(c(4040)-108,4040),(c(4040)+112,4040),(2268,4600),(2240,4640),(2150,4640)]
 for j,o in enumerate((112.,-98.)):
  F=Fr(tuple(s*o),tuple(r),(0,0,1))
  with part(f'cheek{i}{j}',share=f'cheek{j}'):plate('p','leg',rounded(k,[6]*7,3) if lod<1 else square(k),14.,F,2.,tol=.5)
  for m,(u,v) in enumerate(((c(4090),4090),(c(4200),4200),(2238,4590))):
   G=Fr(tuple(s*(o-(0. if j<1 else 14.))*1.+r*u+A(0,0,v)),tuple(r),(0,0,1)) if j else Fr(tuple(s*o+r*u+A(0,0,v)),(0,0,1),tuple(r))
   head(f'cbolt{i}{j}{m}_sq',G,34.,20.,'cbolt')
def model():
 tank();funnel()
 for i,(f,t) in enumerate((((-2000,-1991),(-1520,-1511)),((-2000,2004),(-1520,1523)),((1980,-1991),(1500,-1511)),((1980,2004),(1500,1523)))):leg(i,f,t)
