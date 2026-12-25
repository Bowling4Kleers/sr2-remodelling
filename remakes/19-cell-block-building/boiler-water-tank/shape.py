"""Boiler house water tank: a round riveted steel tank with ribbed sheet jackets round its foot and its middle, bare steel between them and above, straps over the jacket edges, and a domed zinc lid with an upright rim.
Millimetres, middle of the tank at 0,0, floor at z 0. Radii and heights of the jackets, the steel and the lid are the old model's. New: round instead of twelve sided, a domed lid with a rolled edge, a lap in the lower jacket, straps with clamps, rivets and plate laps."""
RJ,RS,NS=1136.,1118.,64;Z=(1503.,2238.,2983.,4477.);CLAMPS=((0,35),(1,160),(2,280),(0,215),(1,340),(2,100))
def lathe(name,kind,prof,tol,dens=1.,own=False):
 "Upright wall of revolution. Its four quarters are alike and share one place on the sheet; the paint repeats every 90 degrees. own: every quarter gets its own place, for shadows of parts that do not repeat."
 P=np.array(prof,float);L=np.r_[0,np.hypot(*np.diff(P,axis=0).T).cumsum()];R=P[:,0].max();r=thin(P[:,None]*A(1,1),TOL[lod]*tol) if lod else np.arange(len(P));c=np.arange(0,17,(1,2,2,4)[lod]);key=[island(name+(str(k) if own else ''),R*pi/2,L[-1],kind,'v',dens,M0) for k in range(4 if own else 1)];w=len(c);T=np.stack([np.repeat((c*R*pi/32)[None],len(r),0),np.repeat(L[r][:,None],w,1)],-1).reshape(-1,2)
 for q in range(4):
  a=q*pi/2+c*pi/32;G=np.stack([P[r,:1]*np.cos(a),P[r,:1]*np.sin(a),np.repeat(P[r,1:],w,1)],-1).reshape(-1,3);add(G,[(i*w+j,i*w+j+1,i*w+w+j+1,i*w+w+j) for i in range(len(r)-1) for j in range(w-1)],T,key[q%len(key)])
def cap(name,kind,R,z,fr,dens):
 "Flat round end in long triangles, on the last ring of a turned part."
 n=(64,32,32,16)[lod];a=np.linspace(0,2*pi,n+1)[:-1];q=R*np.stack([np.cos(a),np.sin(a)],1);poly(name,kind,fr(q[:,0],q[:,1],z),q,dens=dens)
UP=Fr((0,0,0),(1,0,0),(0,1,0));DOWN=Fr((0,0,0),(1,0,0),(0,-1,0))
def tank():
 with part('jacket0'):lathe('j','zinc',[(1128,0),(1128,985),(RJ,985),(RJ,Z[0]),(RS-1,Z[0])],.2);cap('f','under',1128.,0.,DOWN,.6)
 with part('jacket1'):lathe('j','zinc',[(RS-1,Z[1]),(RJ,Z[1]),(RJ,Z[2]),(RS-1,Z[2])],.2)
 with part('steel0'):turn('s','steel',[(RS,Z[0]-1),(RS,Z[1]+1)],UP,NS,dens=.9)
 with part('steel1'):turn('s','steel',[(RS,Z[2]-1),(RS,Z[3]+1)],UP,NS,dens=.9)
 for i in range(3):
  with part(f'strap{i}'):lathe('b','strap',([(RS-1,Z[i]-30),(RJ+7,Z[i]-30),(RJ+7,Z[i]+30),(RS-1,Z[i]+30)] if lod<2 else [(RJ+7,Z[i]-30),(RJ+7,Z[i]+30),(RS-1,Z[i]+30)] if i!=1 else [(RS-1,Z[i]-30),(RJ+7,Z[i]-30),(RJ+7,Z[i]+30)]),.05,own=True)
def lid():
 r=A(1162,1060,950,830,700,400);z=lambda r:5092-216*(np.clip(r-400,0,None)/762)**2.2
 with part('lid'):turn('l','lid',[(RS-1,4477),(1190,4477),(1203,4491),(1205,4800),(1217,4812),(1217,4841),(1209,4849),(1176,4849),(1162,4876)]+[(float(a),float(z(a))) for a in r[1:]],UP,NS,dens=.85);cap('m','lid',400.,5092.,UP,.85)
def clamp(k,i,deg):
 a=radians(deg);n=A(cos(a),sin(a),0);t=A(-sin(a),cos(a),0)
 with part(f'clamp{k}',3,share='clamp'):
  for j,s in enumerate((-1,1) if lod<3 else (0,)):
   f=Fr(tuple(n*(RJ+3)+t*(s*22-6)+A(0,0,Z[i])),tuple(n),(0,0,1));f=f if f.z@t>0 else Fr(tuple(n*(RJ+3)+t*(s*22+6)+A(0,0,Z[i])),(0,0,1),tuple(n))
   q=[(0,-28),(50,-28),(50,28),(0,28)] if f.x@n>.5 else [(-28,0),(28,0),(28,50),(-28,50)];plate(f'e{j}','strap',square(q),12. if lod<3 else 56.,f if lod<3 else Fr(tuple(f(0,0,-22)),tuple(f.x),tuple(f.y)),1. if lod<1 else 0,tol=.5)
  if lod<2:
   g=Fr(tuple(n*(RJ+29)+t*-44.+A(0,0,Z[i])),(0,0,1),tuple(n));g=g if g.z@t>0 else Fr(tuple(n*(RJ+29)+t*-44.+A(0,0,Z[i])),tuple(n),(0,0,1))
   plate('b','bolt',circle(7.,n=(12,6)[lod]),88.,g,0)
   for j,o in enumerate((-40.,28.)):plate(f'n{j}','bolt',square([(-12,-12),(12,-12),(12,12),(-12,12)]),12.,Fr(tuple(g(0,0,o+44.)),tuple(g.x),tuple(g.y)),0)
def model():
 tank();lid()
 for k,(i,d) in enumerate(CLAMPS):clamp(k,i,d)
