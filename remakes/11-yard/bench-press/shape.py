"""Prison yard bench press. Millimetres, foot end toward -y, uprights at +y, ground at z 0. All positions are the old model's."""
PIECE=1900
CX=4.;UX=588.;UY=768.;PZ=546.;STRIPS=[830.,420.,150.,-230.,-610.]
def sec(w,h,r=5.):
 q=[(-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)];return square(q) if lod>1 else np.asarray(rounded(q,[r]*4,3 if lod<1 else 1),float)
def bead(w,h,fr,r=5.,corner=5.):
 "Weld bead in the corner round a tube w by h that meets the face fr."
 L=np.asarray(rounded([(-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)],[corner]*4,3 if lod<1 else 1),float);O=inset(L,-r);rows=[fr(O[:,0],O[:,1],-.6)]+([fr((O[:,0]+L[:,0])/2,(O[:,1]+L[:,1])/2,r*.62)] if lod<1 else [])+[fr(L[:,0],L[:,1],r)];sheet('w','weld',np.array(rows),grain='u',tol=.6,even=True,dens=1.1)
def crown(hollows,y0,y1):
 "Foam dome, worn hollows, and shallow folds across the pad where the tired skin has stretched."
 ym,yl=(y0+y1)/2,(y1-y0)/2
 def f(x,y,g):
  u,v=(x-CX)/260,(y-ym)/yl;z=15.*(1-u*u)*(1-.6*v*v)-sum(d*np.exp(-((x-a)/rx)**2-((y-b)/ry)**2) for a,b,rx,ry,d in hollows)
  return z if lod>1 else z+1.4*np.clip(g/130,0,1)**1.5*np.sin(y/48+.9*np.sin(x/95)+.8*np.sin(y/140))
 return f
def pad(nm,y0,y1,hollows):
 if 0:
  with part(nm+'_top'):plate('p','vinyl',square([(CX-259,y0),(CX+259,y0),(CX+259,y1),(CX-259,y1)]),64.,Fr((0,0,PZ)),under='board')
  return
 q=[(CX-260,y0),(CX+260,y0),(CX+260,y1),(CX-260,y1)];L=np.asarray(rounded(q,[24.]*4,(6,2)[lod]),float) if lod<2 else square(q);R=[(22.,PZ+1.5),(20.,PZ),(5.,PZ),(0.,PZ+5),(0.,PZ+35)] if lod<2 else [(3.,PZ),(0.,PZ+35)]
 I=[inset(L,a) if a else L for a,_ in R]
 with part(nm+'_band'):_,c=sheet('band','band',np.array([np.stack([i[:,0],i[:,1],np.full(len(i),z)],1) for i,(_,z) in zip(I,R)]),M0,1.2,'u',1.,(len(R),4),split=corners(L),even=False);w=I[0][c[:-1]];poly('board','board',np.stack([w[:,0],w[:,1],np.full(len(w),R[0][1])],1),w,dens=.6)
 cushion(nm+'_top',L,lambda a,b,z:np.stack(np.broadcast_arrays(a,b,z),-1),PZ+35,15.,30.,crown(hollows,y0,y1),(16,14,12,12)[lod],((44,32) if y1-y0<800 else (44,42))[min(lod,1)] if lod<2 else (18,18)[lod-2],(1.25,.8,2.,1.2)[lod],1.15,'vinyl',M0,back=False)
 if lod<3:
  Q=np.stack([L[:,0],L[:,1],np.full(len(L),PZ+35.4)],1);n=L-inset(L,1);
  with part(nm+'_welt',1):along('p','welt',ring(6.,6.,2.99,(2,1,1,1)[lod]),Q,[A(*v,0) for v in n],caps=False,tol=.8,least=(8,5),dens=1.)
def model():
 for s,k in((-1,'l'),(1,'r')):
  x=s*UX
  with part('upright'+k,share='upright'):along('t','tube',sec(90,62),[(x,UY,6.),(x,UY,995.)],(1,0,0),tol=.8)
  with part('footplate'+k,1,share='footplate'):plate('p','tube',rounded([(-47,-33),(47,-33),(47,33),(-47,33)],[6.]*4,2 if lod<1 else 1),8.,Fr((x,UY,0),(1,0,0),(0,1,0)),b=1.)
  H=[(33,993.6),(33,1003),(54,1098),(52.5,1099),(41,1099),(39.6,1098),(20.5,1010),(16,1005),(-19,1005),(-55,1035),(-64,1026),(-33,1000),(-33,993.6)] if lod<2 else [(33,993.6),(54,1099),(40,1099),(19,1005),(-19,1005),(-55,1035),(-64,1026),(-33,993.6)]
  with part('hook'+k,share='hook'):plate('h','hook',np.array(H+H[:1],float),94.,Fr((x-47,UY,0),(0,1,0),(0,0,1)),b=1.2,tol=.8)
  with part('cross'+k):along('t','tube',sec(54,22,4),[(s*(UX-44),UY,535.),(CX+s*27.,UY,535.)][::-s],(0,1,0),caps=False,tol=.8)
  if lod<3:
   with part('weldup'+k,0):bead(54,22,Fr((s*(UX-45),UY,535.),(0,-s,0),(0,0,1)),4.5,4.)
   with part('weldmid'+k,0):bead(54,22,Fr((CX+s*28,UY,535.),(0,s,0),(0,0,1)),4.,4.)
   with part('weldfoot'+k,0,share='weldfoot'):bead(90,62,Fr((x,UY,8.),(1,0,0),(0,1,0)),3.2)
 with part('center'):along('t','tube',sec(56,53),[(CX,808.,519.5),(CX,-880.,519.5)],(1,0,0),tol=.8)
 with part('leg'):along('t','tube',sec(68,65),[(CX,-910.5,75.),(CX,-910.5,570.)],(1,0,0),tol=.8)
 with part('foot'):along('t','tube',sec(65,66 if lod<3 else 77),[(CX-274,-910.5,44. if lod<3 else 38.5),(CX+274,-910.5,44. if lod<3 else 38.5)],(0,-1,0),caps=lod>1,tol=.8)
 if lod<3:
  with part('capend',1):plate('c','plastic',rounded([(-27,-25.5),(27,-25.5),(27,25.5),(-27,25.5)],[5.]*4,2 if lod<1 else 1),4.,Fr((CX,807.,519.5),(-1,0,0),(0,0,1)),b=1.2)
  for s in(-1,1):
   with part(f'cap{s}',1):plate('c','plastic',rounded([(-32.5,-33),(32.5,-33),(32.5,33),(-32.5,33)],[5.]*4,2 if lod<1 else 1),4.,Fr((CX+s*273,-910.5,44.),(0,s,0),(0,0,1)),b=1.4)
  with part('weldleg',1):bead(68,65,Fr((CX,-910.5,77.),(1,0,0),(0,1,0)),5.)
  with part('weldtop',0):bead(56,53,Fr((CX,-878,519.5),(-1,0,0),(0,0,1)),5.)
 for s in(-1,1) if lod<3 else ():
  with part(f'rubber{s}',share='rubber'):turn('r','plastic',[(0,0),(20.,0),(22.,2.),(22.,12.)] if lod<1 else [(0,0),(22.,0),(22.,12.)],Fr((CX+s*225,-910.5,0.)),24,tol=.8)
 pad('head',270.,943.,[(0,560,120,130,4.5),(-90,800,90,70,1.5)]);pad('body',-722.,248.,[(0,60,150,190,3.5),(10,-430,160,170,5.)])
 if lod<3:
  for i,y in enumerate(STRIPS):
   with part(f'strip{i}',1,share='strip'):plate('s','tube',rounded([(-110,-20),(110,-20),(110,20),(-110,20)],[4.]*4,2 if lod<1 else 1),6.,Fr((CX,y,541.6),(1,0,0),(0,1,0)),b=.7)
   for s in(-1,1):bolt(f'padbolt{i}{s}',Fr((CX+s*80,y,541.6),(1,0,0),(0,-1,0)),af=13.,h=5.5,washer=lod<1,kind='bolt',upto=1)
