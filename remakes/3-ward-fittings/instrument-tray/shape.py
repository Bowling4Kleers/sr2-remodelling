"""Ward: large white enameled steel instrument tray with a blue-green fired border. Millimetres, origin on the table under the middle, long side along y.
Size and the slight turn and bend of one long side from the game; form after the Vollrath tray with rolled edge (vintage photos) and the Clinton and Sklar trays."""
exec(compile((K/"steel_file.py").read_text(encoding="utf8"),"steel_file.py","exec"))
PIECE=1000.
WX,WY,TURN=578.,830.,radians(-1.27) # outline before it is turned a little, as it lies in the game
def ring(d,z,k):
 "Rounded rectangle d inside the outer edge, k steps in each corner, clockwise; one cut long side is knocked in a little. Gives the points and where each side with its corner begins."
 r=max(60-.36*d,20.);a,b=WX/2-d,WY/2-d;q=[];cut=[]
 for sx,sy,t0 in((-1,1,180),(1,1,90),(1,-1,0),(-1,-1,-90)):
  cut.append(len(q));q+=[(sx*(a-r)+r*cos(radians(t0-90*i/k)),sy*(b-r)+r*sin(radians(t0-90*i/k))) for i in range(k+1)]
  if sx>0 and sy>0:q.append((a,95.))
 q.append(q[0]);cut.append(len(q)-1);x,y=np.array(q).T;x=x-7.*np.clip(x/a,0,1)*np.clip(1-np.abs((y-95)/np.where(y>95,b-95,b+95)),0,1)*(x>a-r-1)
 return np.stack([x*cos(TURN)-y*sin(TURN),x*sin(TURN)+y*cos(TURN),np.full(len(x),z)],1),cut
# (inward from the outer edge, height, last level that keeps this ring): underside from the floor out to the rolled edge, then over the border and down to the floor
UND=[(103,7.9,2),(91,1.8,1),(84,0,3),(66,0,2),(59,1.4,1),(38.5,14.9,1),(22,19.9,2),(9,19.4,2)]
TOP=[(9,19.4,2),(5.7,15.9,0),(3.3,14.9,1),(1.,15.9,0),(0,18.2,2),(1.,20.5,0),(3.3,21.2,1),(12,21.5,2),(24,21.3,3),(33,20.2,0),(41,16.1,2),(57,5.2,1),(63,2.4,0),(69,1.6,2),(83,1.6,2),(90,2.8,1),(96,7.2,1),(103,9.5,2)]
FAR={('u',0):(103,.6),('u',7):(0,18.2),('t',11):(57,7.6),('t',14):(80,2.4)} # rings the last level moves: one edge, one slope, the gutter and the floor
def model():
 step=(1,2,3,6)[lod];q0=[]
 with part('tray'):
  for n,q in(('under',UND),('top',TOP)):
   keep=[i for i,v in enumerate(q) if v[2]>=lod] if lod<3 else [0,3,7] if n=='under' else [4,8,11,14,17];at=[FAR.get((n[0],i),v[:2]) if lod>2 else v[:2] for i,v in enumerate(q)]
   R=[ring(d,z,6) for d,z in at];P=np.array([r for r,_ in R]);cut=R[0][1]
   if lod>2: # floor and base are plain four-sided there: the bent side runs straight along them
    for r in(0 if n=='under' else -1,):
     for a,b in zip(cut,cut[1:]):
      if b-a>7:t=(P[r,a+7,1]-P[r,a+6,1])/(P[r,b,1]-P[r,a+6,1]);P[r,a+7]=P[r,a+6]+(P[r,b]-P[r,a+6])*t
   for i,(a,b) in enumerate(zip(cut,cut[1:])):sheet(f'{n}{i}','white',P[:,a:b+1],rows=keep,cols=[c for c in range(b+1-a) if c>6 or c%step==0],even=True,dens=1.)
   q0.append(np.array([p for i,(a,b) in enumerate(zip(cut,cut[1:])) for c,p in enumerate(P[keep[0] if n=='under' else keep[-1],a:b]) if (c>6 and lod<3) or c<7 and c%step==0]))
  q=q0[1];poly('floor','white',q,q[:,:2],dens=1.);q=q0[0][::-1];poly('base','white',q,q[:,:2]*[-1,1],dens=.8)
