"""Ward: oblong quart bottle of rubbing alcohol, white HDPE, 33 mm screw cap. Millimetres, origin in the middle of the foot, label toward -y as in the game.
Outer size and shoulder from the game mesh; foot, neck and cap from the maker's drawing 61-0011 and the photographed bottles, label wording from NDC 83324-172-32."""
exec(compile((K/"steel_file.py").read_text(encoding="utf8"),"steel_file.py","exec"))
exec(compile((K/"vessel.py").read_text(encoding="utf8"),"vessel.py","exec"))
PIECE=700
NA=3
def outline(w,h,r,bow=0.,rec=0.):
 "Rounded box with softly bowed faces and a flat label field let into the two wide ones. Same number of points for every size."
 q=[(w/2+bow*.6,0.)]
 for k,(i,j) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
  q+=[(i*(w/2-r)+r*cos(t),j*(h/2-r)+r*sin(t)) for t in np.linspace(k*pi/2,(k+1)*pi/2,NA+1)]
  if k==0:q+=[(0.,j*(h/2+bow))]
  if k==2:
   m=min(42.6,w/2-r);q+=[(i*x,j*(h/2+bow*(1-(x/max(m,1e-6))**2 if m>1 else 0)-rec*(abs(x)<m-.1))) for x in(m-.05,m-.7,0.,-m+.7,-m+.05)] if m>1 else [(0.,j*h/2+0*x) for x in range(5)]
 return np.array(q+q[:1])
O=outline
ROWS=[(O(94,54,8),2.8,0),(O(100,60,10),0,3),(O(107.8,67.8,11.6),2.1,1),(O(110,70,12),8.4,3),(O(110,70,12,.7),20.6,1),(O(110,70,12,.8,.75),21.6,0),(O(110,70,12,1.4,.75),92,0),(O(110,70,12,.8,.75),162,0),(O(110,70,12,.7),163,1),(O(109.2,69.2,12.2),189,3),(O(104.4,65.6,13),194.6,1),(O(52,42,15.6),217.4,2),(O(36,34.4,16.6),224.6,0),(O(32.3,32.2,16.1),228.2,0),(O(35,35,17.5),229,2),(O(34.7,34.7,17.35),230.1,3)]
def model():
 n=len(ROWS[0][0]);P=np.array([np.c_[l,np.full(n,z)] for l,z,_ in ROWS]);keep=[i for i,q in enumerate(ROWS) if q[2]>=lod and i];m=NA+1
 # order: right, corner, rear middle, corner, corner, five on the label face, corner, right
 a=[1,2+m,2+2*m,7+3*m];drop=set();c=list(range(n))
 if lod:
  for k in a:drop|=({k+1},{k+1,k+2},{k+1,k+2})[lod-1]
  f=a[2]+m;drop|={f,f+1,f+3,f+4}|({f+2,1+m} if lod>1 else set())
  c=[i for i in c if i not in drop]
 with part('bottle'):
  # flat faces need no points in between, only the label field does
  mv=[(P[i,x],P[i,y]) for i,q in enumerate(ROWS) if q[1]<20 or q[1]>170 for x,y in((14,13),(15,13),(17,19),(18,19),(1+m,m),(16,13))]
  z=[q[1] for q in ROWS];lo,hi=z.index(8.4),z.index(189);mv+=[(P[i,x],P[lo if z[i]<100 else hi,x]) for i in range(lo+1,hi) for x in(1,2,3,4,6,7,8,9,10,11,12,13,19,20,21,22)] # the corners run straight from foot to shoulder
  n0=len(cur['f']);sheet('wall','hdpe',P[:hi+1],even=True,rows=[k for k in keep if k<=hi],cols=c,dens=1.1)
  R=[k-hi for k in keep if k>=hi] # shoulder: eight fields, each laid out by its own true width
  for w,(j,k) in enumerate(((22,24),(1,4),(4,6),(6,9),(9,10),(10,13),(13,19),(19,22))):x=[i for i in range(j,k+1) if i%23 in c];sheet(f'neck{w}','hdpe',P[hi:][:,[i%23 for i in x]],rows=R,cols=range(len(x)),dens=1.1)
  weld(n0,mv)
  u=[k for k in c[:-1] if k not in(1+m,14,15,16,17,18)];poly('under','hdpe',P[1][u],P[1][u,:2])
 ribbed('cap',17.45,230,248,90,.7)
 y=lambda x,b:-(35+b*(1-(x/42.6)**2)-.75+.14+(0,1.,1.2,1.6)[lod]);X_=(-39.,0.,39.) if lod<2 else (-39.,39.);Z_=((161,.81),(92,1.4),(23.,.81)) if lod<1 else ((161,.81),(23.,.81))
 with part('label',face=(0,-1,0)):sheet('l','alcohol',np.array([[(x,y(x,b),z) for x in X_] for z,b in Z_]),rows=range(len(Z_)),cols=range(len(X_)),dens=1.7)
