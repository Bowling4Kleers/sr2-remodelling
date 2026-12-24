"""Plain wooden chair: thick seat of three boards, tapered square legs, two posts, two bowed back slats, apron and a box of stretchers. Millimetres, front toward -x, floor z 0. Every place is measured on the old model."""
PIECE=1200
def stick(name,x0,x1,y,z0,z1,w0,w1,top):
 "Square stick that tapers from one end to the other, corners rounded, free ends softened."
 r=3. if lod<2 else 0.;sec=ring(1,1,r/50,2 if lod<1 else 1) if r else ring(1,1,0);L=z1-z0;e=[(0,.9),(3/L,1.)] if lod<2 else [(0,1.)];rows=e+[(1,1.)] if not top else [(0,1.)]+[(1-6/L,1.),(1-2/L,.95),(1,.80)] if lod<1 else [(0,1.),(1-4/L,1.),(1,.84)] if lod<2 else [(0,1.),(1,1.)]
 k=[(w0+(w1-w0)*t)*q for t,q in rows]
 with part(name):along('s','wood',sec,[(x0+(x1-x0)*t,y,z0+L*t) for t,_ in rows],(1,0,0),scale=lambda i,s:s*k[i],tol=.12 if lod<1 else .4,least=(len(rows),5),grain='v')
def seat():
 for i,(a,b) in enumerate(((-250.,-79.6),(-79.,86.4),(87.,250.))): # three boards, front edge rounded by use
  R=[(-232,452),(-230.5,450.5),(-229,450),(215,450),(217,452),(217,498),(215,500),(-222,500),(-228,498),(-232,493)] if lod<1 else [(-232,450),(217,450),(217,498.5),(215.5,500),(-225,500),(-232,494)] if lod<2 else [(-232,450),(217,450),(217,500),(-232,500)]
  L=np.array(R+R[:1],float);f=Fr((0,b,0),(1,0,0),(0,0,1)) # third direction runs toward -y
  with part(f'board{i}'):plate('b','wood',L,b-a,f,1.6 if lod<1 else 0,tol=.3)
def rails():
 for n,z,h in(('str',175.,46.),('apr',426.,50.)):
  for k,x in(('f',-197.),('r',182.)):
   with part(f'{n}y{k}'):plate('p','wood',ring(400,h,2.5,1) if lod<1 else ring(400,h,0),19.,Fr((x-9.5,0,z),(0,1,0),(0,0,1)),1.8)
  for k,y in(('a',-215.),('b',215.)):
   with part(f'{n}x{k}'):plate('p','wood',ring(350 if n=='str' else 364,h,2.5,1) if lod<1 else ring(350 if n=='str' else 364,h,0),19.,Fr((-8,y+9.5,z),(1,0,0),(0,0,1)),1.8)
def slats():
 n=(13,7,5,3)[lod]
 for i,(z,h) in enumerate(((725.,50.),(955.,70.))):
  y=np.linspace(-203,203,n);q=[(188+35.5*cos(v/203*pi/2)**1.15*1. if abs(v)<202.9 else 188.,v,z) for v in y]
  sec=ring(14.5,h,5,3) if lod<1 else ring(14.5,h,3,1) if lod<2 else ring(14.5,h,0)
  with part(f'slat{i}'):along('s','wood',sec,q,(1,0,0),tol=.25 if lod<2 else .1,least=(n,5),grain='v')
def model():
 for i,y in enumerate((-215.,215.)):
  stick(f'legf{i}',-198,-198,y,0,451,30,50,False);stick(f'legr{i}',182,182,y,0,451,30,50,False);stick(f'post{i}',182,193,y,499,1000,50,30,True)
 seat();rails();slats()
