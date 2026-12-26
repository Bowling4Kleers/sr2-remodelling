"""Accordion partition of the ward (SR2 accordion_divider_A03..A08). Millimetres in the frame of its track (PartitionTrack): x along the track, end post of the track at the wall side (+x), y across from the middle, z up from the floor.
Every fold stands where the game mesh has it (measured on accordion_divider_A04, side by side for both skins). The game mesh runs on through the end post and into the wall; this one ends at its wall post.
SHIFT puts the fold places into the track frame for each bay."""
exec(compile((K/'steel_file.py').read_text(encoding='utf8'),'steel_file.py','exec'))
PIECE=1250. # longest strip of texture, mm
SHIFT=globals().get('SHIFT',-759.)
FA=[(-1103, -40.5), (-1051, -11.5), (-1006, -40.5), (-918, -11.5), (-829, -40.5), (-741, -11.5), (-652, -40.5), (-563, -11.5), (-517, -40.5), (-415, -11.5), (-361, -40.5), (-272, -11.5), (-225, -40.5), (-173, -11.5), (-84, -40.5), (4, -11.5), (93, -40.5), (182, -11.5), (270, -40.5), (318, -11.5), (407, -40.5), (454, -11.5), (529, -40.5), (598, -11.5), (655, -40.5), (743, -11.5), (832, -40.5), (920, -11.5), (965, -40.5), (1017, -11.5), (1106, -40.5), (1194, -11.5), (1283, -40.5), (1371, -11.5), (1460, -40.5), (1508, -11.5), (1596, -40.5), (1644, -11.5), (1718, -40.5), (1787, -11.5), (1844, -40.5)]
FB=[(-1103, 40.5), (-1051, 11.5), (-1006, 40.5), (-918, 11.5), (-829, 40.5), (-741, 11.5), (-652, 40.5), (-563, 11.5), (-491, 40.5), (-415, 11.5), (-361, 40.5), (-272, 11.5), (-225, 40.5), (-173, 11.5), (-84, 40.5), (4, 11.5), (93, 40.5), (182, 11.5), (270, 40.5), (318, 11.5), (407, 40.5), (454, 11.5), (489, 40.5), (598, 11.5), (655, 40.5), (743, 11.5), (832, 40.5), (920, 11.5), (965, 40.5), (1017, 11.5), (1106, 40.5), (1194, 11.5), (1283, 40.5), (1371, 11.5), (1460, 40.5), (1508, 11.5), (1596, 40.5), (1644, 11.5), (1679, 40.5), (1787, 11.5), (1844, 40.5)]
@contextmanager
def onto(m):
 "These parts go on this texture sheet."
 global M0
 a,M0=M0,m;yield;M0=a
def _on(f):
 "Builders use the sheet that is current when they are called."
 def g(*a,**k):k.setdefault('mat',M0);return f(*a,**k)
 return g
along,plate=_on(along),_on(plate)
VI='vinyl';AL='alu';CH='chrome';ZN='zinc';SW='sweep';SE='seal'
XW=931.;X0=-1217.+SHIFT;XS=X0+27.4;Z0,Z1=12.,2392.
def soften(P,r,n):
 "Round the folds of an open zigzag."
 P=np.array(P,float);o=[P[0]]
 for a,b,c in zip(P,P[1:],P[2:]):
  la,lc=np.linalg.norm(a-b),np.linalg.norm(c-b);k=min(r,.42*la,.42*lc);p,q=b+(a-b)/la*k,b+(c-b)/lc*k
  if n<1:o.append(b);continue
  for t in np.linspace(0,1,n+1):o.append((1-t)**2*p+2*t*(1-t)*b+t*t*q)
 return np.array(o+[P[-1]])
def flats(Q):
 "Each fold is a flat strip with a bend on both sides (cutaway page 7 of the maker's data, ward photo), not a single ridge."
 o=[Q[0],Q[1]]
 for a,b,c in zip(Q[1:],Q[2:],Q[3:]):
  la,lc=np.linalg.norm(a-b),np.linalg.norm(c-b);w=17.;o+=[b+(a-b)/la*min(w,.2*la)*[1,.0],b+(c-b)/lc*min(w,.2*lc)*[1,.0]]
 return np.array(o+[Q[-1]])
def fold(side):
 s=-1 if side<1 else 1;F=[(x+SHIFT,y) for x,y in (FA if side<1 else FB)];F=[q for q in F if q[0]<XW-32];return np.array([(XS,s*39.2),(X0+114,s*40.2)]+F[1:]+[(XW+2,s*37.5)])
def skin(side,bend=2):
 s=-1 if side<1 else 1;F=fold(side);g=np.random.default_rng(int(abs(SHIFT))+side);Z=np.array([Z0,Z0+34,1150,2300,Z1]);L=[]
 jx=g.normal(0,2.2,(len(Z),len(F)));jy=g.normal(0,1.5,(len(Z),len(F)));jx[-1]=jx[-2];jy[-1]=jy[-2];jx[1]=jx[0]*.8;jy[1]=jy[0]*.8
 for i,z in enumerate(Z):
  Q=F.copy();k=np.ones(len(F));k[[0,1,-1]]=0;Q[:,0]+=jx[i]*k;Q[:,1]+=jy[i]*k-s*1.2*k
  L.append(soften(flats(Q),5.5 if bend<3 else 7.,bend))
 return np.array([np.c_[q,np.full(len(q),z)] for q,z in zip(L,Z)]),s
def cover():
 T=(.36,.6,1.25,1.)[lod]
 for side in(0,1):
  G,s=skin(side)
  with part(f'skin{side}',face=(0,s,0)):sheet('s',VI,G,M0,T,'v',1.,(4 if lod<1 else 3 if lod<2 else 2,4))
  if lod<3: # dark sweep strip round the top of the folds, brushing the track housing
   G,s=skin(side,4);q=G[-2];t=np.gradient(q[:,:2],axis=0);t/=np.linalg.norm(t,axis=1)[:,None];n=np.c_[t[:,1],-t[:,0]];n*=np.where(n[:,1]*s<0,-1,1)[:,None];n[0]=n[1];n/=np.maximum(np.r_[1,np.abs((t[1:-1]*np.diff(q[:,:2],axis=0)[1:]).sum(1)/np.linalg.norm(np.diff(q[:,:2],axis=0)[1:],axis=1)),1],.7)[:,None]
   w=np.sin(q[:,0]*.0073+side)*1.1;P=[]
   for z,o in((2352.,1.6),(2378,1.9),(2401.,2.2)):g_=G[-2]+(G[-1]-G[-2])*(z-2300)/92;P.append(np.c_[g_[:,:2]+n*(o+(1.8 if lod>1 else 0)),np.full(len(q),z)+(w-2.4 if z>2395 else 0)])
   P.append(np.c_[g_[:,:2]-n*1.,np.full(len(q),Z1+.5)]) # the brush has a back, seen from above
   P=np.array(P)[:,:]
   with part(f'sweep{side}',2,face=(0,s,0)):sheet('s',SW,P,M0,T*(1.3,1.3,1.3,1.)[lod],'v',.7,(3 if lod<1 else 2,4))
 if 1: # closed below and above, a hand's breadth in: hinge rows and dark
  G=[skin(k)[0] for k in(0,1)]
  for nm,r,zz in(('low',0,-1),('high',-1,1)):
   a,b=[thin_row(q[r]) for q in G];e=np.linspace(a[0,0],a[-1,0],max(1,round((a[-1,0]-a[0,0])/420.))+1);cut=lambda q:[0]+[1+int(np.abs(q[1:-1,0]-x).argmin()) for x in e[1:-1]]+[len(q)-1];ia,ib=cut(a),cut(b)
   with part(nm,3,face=(0,0,zz)):
    for j in range(len(e)-1): # short fields, so no corner gathers a fan of triangles
     L=np.vstack([a[ia[j]:ia[j+1]+1],b[ib[j]:ib[j+1]+1][::-1]]);poly(f'p{j}','inside',L,L[:,:2],dens=.8)
def thin_row(P):
 "The same places along a skin that its own edge keeps, near enough to leave no slit."
 k=[0]
 for i in range(1,len(P)-1):
  j=k[-1];e=P[i+1]-P[j];e=e/np.linalg.norm(e);d=P[j+1:i+1]-P[j]
  if np.abs(d[:,0]*e[1]-d[:,1]*e[0]).max()>(.5,1.2,4.5,7.)[lod]:k.append(i)
 return P[k+[len(P)-1]]
def post():
 h=[(62,0),(62,36.8),(60,38.2),(27.4,38.2),(27.4,39.9),(26.4,40.9),(24.6,40.9),(23.6,39.),(3.5,39.),(0,35.5),(0,28),(3,26.5),(3,16),(0,14.6),(-4,13.6),(-4,8),(8,7),(8,0)]
 L=np.array(h[1:-1]+[(a,-b) for a,b in h[1:-1]][::-1]);L=np.vstack([L,L[:1]])
 L=L+[X0,0]
 with part('lead'):run('p',AL,L[::-1],8.,Z1+2,(.3,.3,.35,.9)[lod])
 if lod<3:
  for k,(a,b) in enumerate(((12,1126),(1204,2388))): # grey nose seal, open for the latch
   with part(f'seal{k}',1):run('s',SE,ring(20.4,12,5.99,2)+[X0-1.9,0],a,b,.6)
 W_=[(31,39),(31,-39),(0,-39),(0,-30),(4,-28),(4,28),(0,30),(0,39)];M=rounded(W_,[1.2]*8,1)
 with part('wallpost',3):run('w',AL,M+[XW,0],8.,Z1,(.3,.3,.3,.9)[lod])
 if lod>2 and SHIFT<0:return # far away the skin wears their colour: see under() in paint.py; the longest bay has no triangles to spare
 if lod>2:return
 for s in(-1,1):
  g=Fr((XW+15,s*39.,0),(1,0,0),(0,0,1)) if s<0 else Fr((XW+15,s*39.,0),(-1,0,0),(0,0,1))
  if s<0:
   for i,z in enumerate((200,900,1600,2250)):screw(f'wall_screw{i}',g.at(0,z,0,g_turn(i)),4.4,1.6)
def g_side(f,g,b,c):q=np.array(f(0,b,c))-np.array(g(0,0,0));return float(q@g.x),float(q@g.y)
def g_turn(i):return (i*47)%90
def run(name,kind,sec,a,b,tol=.3):
 n_=max(1,int((b-a)//300));P=np.array([(0,0,a+(b-a)*i/n_) for i in range(n_+1)],float);along(name,kind,sec,P,(1,0,0),caps=True,tol=tol,least=(2,4),dens=1.)
def pulls():
 for s in(-1,1):
  f=Fr((X0+47,s*39.7,1209),(1,0,0),(0,0,1)) if s<0 else Fr((X0+47,s*39.7,1209),(-1,0,0),(0,0,1))
  # one die cast body (cutaways pages 5 and 7, photo page 4): back as wide as the grip, sloped top with the release bar, half-round foot with the lock
  with part(f'pull_base{s}',2):plate('b',CH,rounded([(-13,-101),(13,-101),(13,103),(-13,103)],[3]*4,2),10.,f,1.6,tol=.6)
  P=[f(0,96,3),f(0,92.5,15),f(0,84,26),f(0,69,34.5),f(0,44,41.5),f(0,14,44),f(0,-15,42.5),f(0,-36,37),f(0,-49,27.5),f(0,-54.5,15),f(0,-55.5,3)]
  wd=(1.,1.,1.,.97,.88,.82,.82,.88,.97,1.,1.);m=3;ww=np.interp(np.arange((len(P)-1)*m+1)/m,range(len(P)),wd)
  with part(f'pull_grip{s}',3):along('g',CH,rr(25,14,4.4,3),smooth(P,m),f.x,scale=lambda i,q:np.array(q)*[ww[min(i,len(ww)-1)],1.],tol=.7,least=(5,6),caps=False)
  with part(f'pull_release{s}',0): # bright bar lying in the slope
   o=np.array(f(0,80.5,35.6));u=np.array(f(0,69,41.4))-np.array(f(0,84,32.9));u/=np.linalg.norm(u);plate('t',CH,rr(21,6.5,2.6,2),2.4,Fr(tuple(o),f.x,tuple(-u)),.8)
  g=Fr(f(-12.3,0,0),-f.z if 0 else f.y,f.z);web=[(44,3),(47,36.5),(69,31),(86,20),(95,3)];foot=[(-101,3),(-98,14),(-88,22),(-52,22),(-52,3)]
  with part(f'pull_web{s}',1):plate('w',CH,rounded([g_side(f,g,*q) for q in web],[1,3,8,8,1],2),24.6,g,2.,tol=.6) # solid above the finger opening
  with part(f'pull_foot{s}',1):plate('l',CH,rounded([g_side(f,g,*q) for q in foot],[1,9,9,1.5,1],3),24.6,g,1.6,tol=.6) # rounds back to the wall
  h=f.at(0,-76,22)
  with part(f'lock_ring{s}',0):turn('r',CH,[(8.4,-.2),(8.4,1.1),(7.8,1.8),(6.9,1.8),(6.9,.1)],h,tol=.6)
  with part(f'lock_well{s}',0):plate('w','inside',circle(7.,0,0,12)[:-1],.4,h,0)
  with part(f'lock_plug{s}',0):plate('p',CH,circle(6.4,0,0,16)[:-1],1.5,h.at(0,0,.4),.5,holes=[rr(1.5,6.6,.5,1)],tol=.6)
  for i,a in enumerate((-5.,5.)):screw(f'pull_screw{s}{i}',Fr(f(a,103,6.),f.z,f.x),2.6,.9)
 if lod<3:
  f=Fr((X0+8,0,1165),(0,-1,0),(0,0,1))
  with part('latch_plate',0):plate('p',ZN,rr(12.6,76,3,2),2.,f,.3)
  with part('latch_hook',0):plate('h',ZN,rounded([(-3,-12),(3,-12),(3,12),(-3,12)],[1]*4,1),7,f.at(0,5,1.),.7)
  for i,y in enumerate((-30,30)):screw(f'latch_screw{i}',f.at(0,y,2.,g_turn(i+3)),3.4,1.8)
  # brand mark of the game's maker, not on the real one
  with part('foil',0):plate('m','foil',rr(16,40,1,1),.3,Fr((X0+13.4,-39.1,1650),(1,0,0),(0,0,1)),0)
def trolley():
 if lod>2:return
 with part('truck',0):plate('t',ZN,rr(34,24,2,1),2.5,Fr((X0+21,0,Z1+2),(1,0,0),(0,1,0)),.4)
 with part('truck_body',0):plate('b',ZN,rounded([(3,Z1+3),(39,Z1+3),(39,2423),(3,2423)],[1,1,5,5],2)+[X0,0],9.,Fr((0,4.5,0),(1,0,0),(0,0,1)),.6)
 for i,x in enumerate((9,33)):
  with part(f'roller_pin{i}',0):turn('p',ZN,[(0,-13.4),(2.6,-13.4),(2.6,13.4),(0,13.4)],Fr((X0+x,0,2419.4-6),(1,0,0),(0,0,1)),tol=.6)
  for s in(-1,1):
   with part(f'roller{i}{s}',0):turn('r','nylon',[(0,-3),(9,-3),(10,-1.8),(10,1.8),(9,3),(0,3)],Fr((X0+x,s*8.6,2413.4),(1,0,0),(0,0,1)),tol=.6)
def smooth(P,n=3):
 P=np.array(P,float);Q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]);o=[]
 for i in range(1,len(Q)-2):
  for t in np.arange(n)/n:a,b,c,d=Q[i-1:i+3];o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
 return np.array(o+[P[-1]])
def model():
 cover()
 with onto('Metal'):post();pulls();trolley()
