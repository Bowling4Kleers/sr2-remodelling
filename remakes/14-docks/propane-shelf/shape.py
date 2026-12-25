"""Workshop rack of bolted steel bars with plywood decks and eight old propane bottles. Millimetres, front to -y, feet on z 0.
Post, deck and divider places, bottle size, places and which ones lie are the old model's; foot ring, girth weld, round shoulders and cut down valve follow the photos of the 20 pound type. New: small wedges, so the lying ones do not roll."""
PIECE=2600
LEV=(164.,703.,1349.) # middle of the steel frames, 44 high
M=46;Q=np.linspace(0,2*pi,M+1)
def lay(name,kind,P,uv,r,c,dens=1.):
 "Grid of points with given flat places; keeps rows r and columns c."
 r,c=list(r),list(c);uv=uv[r[0]:r[-1]+1,c[0]:c[-1]+1];P=P[r[0]:r[-1]+1,c[0]:c[-1]+1];r=[i-r[0] for i in r];c=[i-c[0] for i in c]
 uv=uv-uv.reshape(-1,2).min(0);w=len(c);key=island(name,*uv.reshape(-1,2).max(0),kind,'u',dens,M0);i=np.ix_(r,c)
 add(P[i].reshape(-1,3),[(a*w+b,a*w+b+1,a*w+w+b+1,a*w+w+b) for a in range(len(r)-1) for b in range(w-1)],uv[i].reshape(-1,2),key)
#      radius, height, levels that keep it
LOW=[(135,13,1),(135,0,1),(139,0,3),(139,15.5,0),(169.5,24.8,0),(179,30.7,1),(186.7,38.7,0),(192.2,48.4,0),(195,59.2,3)] # shoulders are arcs of 44
SIDE=[(195,59.2,3),(195,199,0),(198.5,206,2),(195,213,0),(195,343,1),(192.2,353.8,3)]
TOP=[(192.2,353.8,3),(186.7,363.5,0),(179,371.5,1),(169.5,377.4,0),(34,409,3)]
def cols():return list((range(M+1),range(0,M+1,2),[*range(0,M,3),M],(0,7,13,20,26,33,39,46))[lod])
def tank(name,f,share):
 k=(1,1.004,1.011,1.03)[lod];C=cols();keep=lambda L:[i for i,s in enumerate(L) if s[2]>=lod]
 with part(name,orient=False,share=share):
  for n_,L in(('low',LOW),('side',SIDE),('top',TOP)):
   q=np.array([(r,z) for r,z,_ in L],float);R,Z=q[:,:1]*k*np.ones(M+1),q[:,1:]*np.ones(M+1);X,Y=R*np.cos(Q),R*np.sin(Q);P=f(X.ravel(),Y.ravel(),Z.ravel()).reshape(*X.shape,3)
   if n_=='side':v=np.concatenate([[0],np.linalg.norm(np.diff(q,axis=0),axis=1).cumsum()]);uv=np.stack(np.meshgrid(Q*195,v),-1)
   else:
    a=np.concatenate([[0],np.linalg.norm(np.diff(q[::-1] if n_=='low' else q,axis=0),axis=1).cumsum()]);a=(a[::-1] if n_=='low' else a);rr=(210-a)[:,None];uv=np.stack([rr*np.cos(Q),rr*np.sin(Q)*(-1 if n_=='low' else 1)],-1)
   lay('b'+n_,'tank',P,uv,keep(L),C,1.25)
  c=C[:-1];z=13. if lod<2 else 0.;r=135*k if lod<2 else 139*k;x,y=r*np.cos(Q)[c],r*np.sin(Q)[c];poly('cap','tank',f(x,y,z)[::-1],np.column_stack([x,-y])[::-1],dens=.7)
def valve(name,f):
 "Sawn off brass valve on its welded boss."
 g=lambda z:f.at(0,0,z)
 with part(name,share='valve'):
  turn('w','boss',[(41,403.),(37,413.),(0,413.)],f.at(0,0,0),(14,8,6,6)[lod],dens=1.4)
  turn('n','brass',[(14.,410.),(14.,434.),(0,434.)],f.at(0,0,0),(12,8,5,4)[lod],dens=1.4)
  plate('b','brass',ring(36.,32.,3.,1) if lod<1 else square([(-18,-16),(18,-16),(18,16),(-18,16)]),26.,g(429.),0.,dens=1.4)
  if lod>2:return
  o=Fr(f(np.array([15.]),np.array([0.]),np.array([442.]))[0],f(np.array([0.]),np.array([1.]),np.array([0.]))[0]-f(np.array([0.]),np.array([0.]),np.array([0.]))[0],f(np.array([0.]),np.array([0.]),np.array([1.]))[0]-f(np.array([0.]),np.array([0.]),np.array([0.]))[0])
  turn('o','brass',[(11.,0.),(11.,15.5),(7.,15.5),(6.5,6.),(0,6.)] if lod<1 else [(11.,0.),(11.,15.5),(0,15.5)],o,(12,8,5)[lod],dens=1.4)
  turn('s','brass',[(9.,453.),(8.4,472.),(0,472.)] if lod<1 else [(9.,453.),(9.,472.),(0,472.)],f.at(0,0,0),(10,6,4)[lod],dens=1.4)
def bar(n,a,b,kind='steel',dens=.8):
 "Steel bar between two corners, long way along x or y; softly rounded on its outer edges."
 a,b=np.array(a,float),np.array(b,float);d=b-a;x=0 if d[0]>d[1] else 1;L,w,h=d[x],d[1-x],d[2];ctr=(a+b)/2
 o=ctr.copy();o[x]=a[x];X=(0.,1.,0.) if x==0 else (0.,0.,1.);Y=(0.,0.,1.) if x==0 else (1.,0.,0.) # frame z runs along the bar
 W=(w,h) if x==0 else (h,w);plate(n,kind,ring(*W,2.5,1) if lod<1 else square([(-W[0]/2,-W[1]/2),(W[0]/2,-W[1]/2),(W[0]/2,W[1]/2),(-W[0]/2,W[1]/2)]),L,Fr(tuple(o),X,Y),0.,dens=dens)
def rack():
 for s,sx in(('l',-1),('r',1)):
  for t,sy in(('f',-1),('b',1)):
   with part('post'+s+t):
    f=Fr((sx*1114.5,sy*298.5,0.),(1,0,0),(0,1,0));O=ring(51.,49.,5.,(2,1,1)[lod]) if lod<3 else square([(-25.5,-24.5),(25.5,-24.5),(25.5,24.5),(-25.5,24.5)]);plate('p','steel',O,1370.-(2. if lod<3 else 0.),f.at(0,0,2. if lod<3 else 0.),1. if lod<1 else 0.)
    if lod<3:plate('f','steel',ring(64.,48.8,4.,1),6.,f,.8 if lod<1 else 0.)
   for j,z in enumerate(LEV):
    with part(f'bolt{s}{t}{j}',2,share='bolt'):
     g=Fr((sx*1139.6,sy*298.5,z),(0,1,0),(0,0,sx*1.));plate('h','bolt',square([(-11,-11),(11,-11),(11,11),(-11,11)]),7.4,g,1. if lod<1 else 0.,dens=1.5)
 for i,z in enumerate(LEV):
  h=22. if i<2 else 19.;top=(186.,725.,1368.)[i];bot=(142.,681.,1326.)[i]
  with part(f'frame{i}'):
   for n,y0,y1 in(('f',-318.,-293.),('b',293.,318.)):bar(n,(-1090.,y0,bot),(1090.,y1,top))
   for n,x0,x1 in(('l',-1090.,-1066.),('r',1066.,1090.)):bar(n,(x0,-293.3,bot+.4),(x1,293.3,top-.4))
  with part(f'ply{i}',orient=False):
   q=np.array([(-1066.6,-293.6),(1066.6,-293.6),(1066.6,293.6),(-1066.6,293.6)]);poly('t','ply',np.column_stack([q,0*q[:,0]+top-2.]),q,dens=.72 if i else .6);poly('u','plyu',np.column_stack([q,0*q[:,0]+top-20.])[::-1],(q*A(-1,1))[::-1],dens=.42)
 for i,x in enumerate((-544.,11.,546.)):
  for j,(z0,z1) in enumerate(((183.5,705.5),(722.5,1348.5))):
   with part(f'div{i}{j}',orient=False,share=f'div{j}'):box5(x,z0,z1)
def ring_n(r,n):a=np.linspace(0,2*pi,n+1);return np.column_stack([r*np.cos(a),r*np.sin(a)])
def box5(x,z0,z1):
 y0,y1=-195.,198.;h=z1-z0;w=y1-y0;x0,x1=x-20,x+20
 for n,P,u,k in(('r',[(x1,y0,z0),(x1,y1,z0),(x1,y1,z1),(x1,y0,z1)],w,'plyv'),('l',[(x0,y1,z0),(x0,y0,z0),(x0,y0,z1),(x0,y1,z1)],w,'plyv'),('f',[(x0,y0,z0),(x1,y0,z0),(x1,y0,z1),(x0,y0,z1)],40.,'edge'),('b',[(x1,y1,z0),(x0,y1,z0),(x0,y1,z1),(x1,y1,z1)],40.,'edge')):poly(n,k,np.array(P,float),np.array([(0,0),(u,0),(u,h),(0,h)],float),dens=.7)
#        x, y of the foot, deck, stands (0) or lies with the valve to the front (-1) or rear (1), turn in degrees, paint
BOT=[(-827.,5.,0,0,75,'a'),(803.,0.,0,0,108,'b'),(274.,-9.,1,0,122,'a'),(-831.,-25.,1,0,64,'b'),(-287.,233.,0,-1,215,'a'),(799.,233.,1,-1,150,'a'),(-216.,256.,1,-1,62,'b'),(289.,-187.,0,1,20,'b')]
def bottles():
 for i,(x,y,d,way,a,s) in enumerate(BOT):
  z=(184.,723.)[d];a=np.radians(a);c,n=cos(a),sin(a)
  if way==0:f=Fr((x,y,z),(c,n,0),(-n,c,0))
  else:
   Z=A(0.,way,0.);X=A(c,0.,n);f=Fr((x,y,z+198.3),tuple(X),tuple(np.cross(Z,X)))
   for t,sx in(('l',-1),('r',1)):
    with part(f'wedge{i}{t}',2,orient=True,share='wedge'):
     yc=y+way*206.;q=np.array([(x+sx*50.,0.),(x+sx*134.,0.),(x+sx*134.,48.5)]);w=32.;L=np.array([(q[k][0],yc+e,z-.3+q[k][1]) for e in(-w,w) for k in range(3)])
     for n_,F,u in(('s',(0,2,5,3),(97.,64.)),('b',(1,4,5,2),(64.,48.5)),('u',(0,3,4,1),(64.,84.))):
      uv=np.array([(0,0),(u[0],0),(u[0],u[1]),(0,u[1])],float);poly(n_,'wedge',L[list(F)],uv,dens=1.1)
     for n_,F in(('e',(0,1,2)),('g',(3,5,4))):poly(n_,'wedge',L[list(F)],np.array([(0,0),(84,0),(84,48.5)]) if n_=='e' else np.array([(0,0),(84,48.5),(84,0.)])*A(1,1),dens=1.1)
  tank(f'tank{i}',f,'tank'+s);valve(f'valve{i}',f)
def model():rack();bottles()
