"""Double hotplate of the ward's drug kitchen (SR2 burnerDrugA02, object 717, nine copies). Millimetres, z 0 on the counter, x along the long side, controls toward -y.
Slab size, two plates that fill the top and four feet in the corners are the game's. Pressed shell with a bead round the top, black pan below its rim, chrome spill rings, cast plates,
knobs with a numbered skirt, red lamp windows and block feet follow the Cadco DKR-S2 on the maker's sheet of April 2005; louvres, nuts and rating label below follow photographs of its single-plate sister KR-S2."""
exec(compile((K/'steel_file.py').read_text(encoding='utf8'),'steel_file.py','exec'))
M0='Body';PIECE=1300
exec(compile((Path.cwd().parents[1]/'mains.py').read_text(encoding='utf8'),'mains.py','exec'))
nn=lambda *v:v[min(lod,len(v)-1)]
CX=(-143.,143.);ZF,ZR,ZT=19.,33.,61.;KN=(-46.,212.);KZ=35.;PX,PY=554.,276.
BELOW=Fr((0,0,ZF),(1,0,0),(0,-1,0));FRONT=Fr((0,-149,0),(1,0,0),(0,0,1))
def flat(name,kind,fr,L,z=0,dens=1.,holes=()):q=np.asarray(L,float);poly(name,kind,fr(q[:,0],q[:,1],z),q,holes,mat=M0,dens=dens)
def housing():
 "Sheet drawn into an upside-down tray: hollow lower edge, soft upper edge, raised bead all round, two pressed rings."
 S=lambda d:rr(576-2*d,298-2*d,max(22-d,2.),nn(6,3,2,1))
 a=np.linspace(0,pi/2,nn(5,3,3,2));bend=[(S(9*(1-cos(t))),52+9*sin(t)) for t in a]
 bead=[(S(13.4),61.),(S(14.6),62.5),(S(16),63.),(S(17.4),62.5),(S(18.6),61.)] if lod<1 else [(S(13.4),61.),(S(16),63.),(S(18.6),61.)] if lod<2 else [(S(18.6),61.)] # the flat top keeps its outline at every level, or its paint shifts
 R=([(S(5.2),35.),(S(1.),33.)] if lod<2 else [])+[(S(0),ZR)]+bend+bead
 with part('housing'):
  c=loops('s','shell',R,W,tol=(.03,.1,.2,.4)[lod],corners=False,least=(len(R),5));flat('top','shell',W,R[-1][0][c[:-1]],R[-1][1])
 for i,x in enumerate(CX):
  with part(f'press{i}',2,orient=False):turn('p','shell',nn([(127.4,60.8),(125.2,62.2),(122.8,63.8),(116.,63.7)],[(127.4,60.8),(125.2,62.2),(122.8,63.8),(116.,63.7)],[(127.4,60.8),(122.8,63.8),(116.,63.7)]),Fr((x,0,0),(1,0,0),(0,1,0)),64,tol=(1.1,1.1,.9,1.)[lod])
def plates():
 for i,x in enumerate(CX):
  f=Fr((x,0,0),(1,0,0),(0,1,0))
  with part(f'ring{i}',3,orient=False):turn('r','skirt',[(118.7,63.2),(118.2,65.),(114.95,67.8),(113.1,75.),(112.3,75.7),(111.2,74.)],f,64,tol=(1.,1.,.9,.8)[lod])
  with part(f'plate{i}',3,orient=False):
   p=nn([(110.,72.4),(110.,77.2),(108.9,78.7),(107.2,79.),(31.,79.),(28.6,79.5),(25.,79.),(22.8,77.7)],[(111.4,73.6),(110.,77.2),(107.8,79.),(31.,79.),(28.6,79.5),(24.,77.8)],[(110.,72.),(110.,77.4),(107.6,79.),(24.,77.4)],[(113.,75.),(110.,78.4),(107.6,79.)])
   turn('p','iron',p,f,64,tol=.9);n_=SIDES(p[0][0]);flat('mid','iron',f,circle(p[-1][0],0,0,n_)[:-1],p[-1][1])
def SIDES(big):
 "Sides the turned plate has at this level, so the middle meets it corner to corner."
 if lod>2:return n_sides(112.)
 return n_sides(110.)
def n_sides(big):
 n=next(k_ for k_ in(12,16,24,32,48,64) if big*(1-cos(pi/k_))<=TOL[0]*.9 or k_==64);low=(10,8,6,5)[lod];s=max([k_ for k_ in range(1,n//low+1) if n%k_==0 and big*(1-cos(pi*k_/n))<=TOL[lod]*.9] or [1]);return n//s
def pan():
 P=lambda d:rr(PX-2*d,PY-2*d,max(17-d,2.),nn(6,3,2,1));E=lambda d:rr(500-2*d,222-2*d,max(24-d,2.),nn(6,3,1,1));g=BELOW;Q_=rr(573.6,295.6,20.8,nn(6,3,2,1)) # inner side of the housing: a channel runs round the pan, open from below as on the photo
 with part('housing_inner',2,orient=False):loops('inner','under',[(Q_,-14.4),(Q_,-37.),(P(-.3),-37.2)] if lod<2 else [(Q_,-17.5),(P(-.2),-17.6)],g,tol=(.03,.1,.2,.4)[lod],corners=False,least=(2,5))
 with part('pan',3):
  R=[(P(0),-37.),(P(0),-3.),(P(.9),-.9),(P(3.),0.)] if lod<1 else [(P(0),-37.),(P(0),-2.),(P(2.4),0.)] if lod<2 else [(P(0),-17.5),(P(0),1.6)] if lod<3 else [(Q_,-17.5),(P(0),-17.5),(P(0),1.6)]
  F_=[(E(0),0.),(E(1.),.4),(E(2.6),1.4),(E(4.),1.6)] if lod<1 else [(E(0),0.),(E(4.),1.6)]
  c=loops('w','under',R,g,tol=(.03,.1,.2,.4)[lod],corners=False,least=(len(R),5));q=R[-1][0][c[:-1]]
  if lod<2:
   k=loops('e','under',F_,g,tol=(.03,.1,.2,.4)[lod],corners=False,least=(len(F_),5));h=F_[0][0][k[:-1]];poly('rim','under',g(q[:,0],q[:,1],0.),q,[(g(h[:,0],h[:,1],0.),h)],mat=M0,dens=.8);flat('field','under',g,F_[-1][0][k[:-1]],1.6,dens=.8)
  else:flat('floor','under',g,q,1.6,dens=.8)
 for i,x in enumerate(CX):
  louvres(i,x)
  f=g.at(x,0,1.6,20+25*i)
  with part(f'dimple{i}',2,orient=False):turn('d','under',[(14.4,-.2),(12.2,.9),(10.8,.9),(9.6,.0)],f,24,tol=(.4,1.,1.,1.)[lod])
  bolt(f'nut{i}',f,af=13.,h=6.2,washer=False,kind='zinc')
  with part(f'stud{i}',2,orient=False):turn('s','nut',[(4.,6.),(4.,8.2),(3.3,8.9),(0,8.9)],f,12,tol=1.)
SLOT=[(a,b) for b in np.arange(-5,6)*17. for a in(-72.,-24.,24.,72.) if not(abs(a)<30 and abs(b)<30)]
def louvres(i,x):
 "Slits cut in the floor of the pan with one lip pushed out, as on the underside photo."
 for n_,(a,b) in enumerate(SLOT):slit(f'slit{i}_{n_}',BELOW.at(x+a,b,1.6),'under','slit0_0' if i+n_ else None)
def slit(name,g,kind,share):
 u=np.array([-15.5,-12.,12.,15.5]);k=np.array([0,1,1,0.])
 with part(name,2,orient=False,share=share):
  R=[g(u,-3.2+0*u,.05+0*u),g(u,.6+0*u,1.7*k),g(u,1.8+0*u,2.*k)] if lod<1 else [g(u,-3.2+0*u,.05+0*u),g(u,1.8+0*u,2.*k)] if lod<2 else [g(u[[0,3]]*.9,np.array([y_,y_]),.4 if name[:4]=='vent' else .3) for y_ in(-3.,2.)]
  sheet('l',kind,np.array(R),tol=.001,least=(len(R),len(R[0])),grain='u')
  if lod<1:h=Fr(g(0,1.7,0),g.x*-1,g.z);sheet('d','dark',np.array([h(np.array([-12.,12.]),np.full(2,.05),0),h(np.array([-12.,12.]),np.full(2,1.95),0)]),tol=.001,least=(2,2),grain='u',dens=.6)
def controls():
 for i,x in enumerate(KN):
  g=FRONT.at(x,KZ)
  with part(f'boss{i}',2,orient=False):turn('b','bezel',nn([(17.4,-6.),(17.,1.2),(9.,1.2)],[(17.4,-6.),(17.2,1.2),(9.,1.2)],[(17.4,-6.),(17.4,1.2),(9.,1.2)]),g,32,tol=.8)
  with part(f'knob{i}',3,orient=False):
   turn('s','knob',nn([(17.,2.4),(19.,2.6),(19.,4.2),(17.2,10.2)],[(17.,2.4),(19.,2.8),(17.4,10.2)],[(18.8,2.4),(17.,10.)],[(6.,.6),(18.8,1.2),(16.6,25.)]),g,32,tol=.8,dens=1.6)
  with part(f'knob_back{i}',2,orient=False):turn('b','knob',nn([(3.6,1.),(3.6,2.5),(17.05,2.4)],[(3.6,1.),(3.6,2.5),(17.05,2.4)],[(3.6,1.),(18.9,2.4)]),g,32,tol=.8) # back of the knob and the shaft it is pushed on
  with part(f'grip{i}',3,orient=False):
   if lod<1:
    t=np.linspace(0,2*pi,81);z_=np.array([0,1.]*40+[0]);G=lambda r,d:np.stack([(r-d*z_)*np.cos(t),(r-d*z_)*np.sin(t)],1)
    R=[(G(17.1,.9),10.),(G(16.4,.9),23.4),(G(14.8,.1),25.)];loops('g','knob',R,g,tol=.001,corners=False,least=(3,81),dens=1.6);q=R[-1][0][:-1:4];q2=R[-1][0][:-1];flat('face','knob',g,q2,25.,dens=1.8)
   elif lod<3:n_=nn(24,16,10);R=[(circle(16.8,0,0,n_),10.),(circle(16.2,0,0,n_),23.4),(circle(14.4,0,0,n_),25.)][:: nn(1,1,2)];loops('g','knob',R,g,tol=.001,corners=False,least=(len(R),n_+1),dens=1.6);flat('face','knob',g,R[-1][0][:-1],25.,dens=1.8)
   else:flat('face','knob',g,circle(16.6,0,0,8)[:-1],25.)
  with part(f'lamp{i}',3,orient=False): # window snapped into the pan wall right under the rim
   h=Fr((x+40,-PY/2,26.4),(1,0,0),(0,0,1));B_=lambda d:rr(28-2*d,10.4-2*d,nn(1.6,1.6,0,0),nn(3,2,0,0));R=[(B_(0),-.7),(B_(0),1.9),(B_(.7),2.6)] if lod<1 else [(B_(0),-.7),(B_(.2),2.6)];c=loops('l','lens',R,h,tol=.03,corners=False,least=(len(R),5),dens=1.6);flat('face','lens',h,R[-1][0][c[:-1]],2.6,dens=1.6)
 b=FRONT.at(-222,44.)
 with part('badge',3):
  t=np.linspace(0,2*pi,nn(33,33,17,17));e=lambda d:np.stack([(21-d)*np.cos(t),(8.2-d)*np.sin(t)],1);R=[(e(0),-.2),(e(0),.6),(e(.8),1.)] if lod<1 else [(e(0),-.2),(e(.4),1.)];c=loops('b','badge',R,b,tol=.02,corners=False,least=(len(R),5),dens=1.6);flat('face','badge',b,R[-1][0][c[:-1]],1.,dens=1.8)
 with part('hot_label',3,face=W.z):flat('t','hotlabel',W.at(0,-116,61.12),rr(50,11,5.4,nn(5,3,2,1))[:-1],0,dens=1.8)
 with part('rating',3,face=BELOW.z):flat('t','rating',BELOW.at(0,20,1.72),rr(66,46,nn(2.,2.,0,0),nn(3,1,0,0))[:-1],0,dens=1.6)
def feet():
 "Moulded blocks under the four corners, inner side slanted, a rubber disc let into the end."
 for i,(sx,sy) in enumerate(((-1,-1),(1,-1),(1,1),(-1,1))):
  f=Fr((sx*263.,sy*127.5,0),(-sx,0,0),(0,sy,0));f=Fr(f(0,0,0),f.x,f.y);L=lambda w,h,r:rr(w,h,r,nn(4,2,1,1))
  o=lambda w0,w1,h,r:L(w1-w0,h,r)+[(w0+w1)/2,0]
  up=1. if f(0,0,1)[2]>0 else -1.
  R=[(o(-17,21,28,3.5),34.*up),(o(-16.4,18.4,27,3.5),22.*up),(o(-15.2,13.6,25,3.5),2.4*up),(o(-14.2,12.6,23,2.8),1.2*up)] if lod<1 else [(o(-17,21,28,3.5),34.*up),(o(-15.2,13.6,25,3.5),1.2*up)]
  with part(f'foot{i}',3,share='foot0' if i else None):
   c=loops('f','rubber',R,f,tol=.05,corners=False,least=(len(R),5));flat('sole','rubber',f,R[-1][0][c[:-1]],1.2*up)
  if lod<3:
   with part(f'pad{i}',2,share='pad0' if i else None):turn('p','pad',nn([(9.,1.4),(8.8,0.),(3.,0.),(2.6,.8),(0,.8)],[(9.,1.4),(8.8,0.),(0,0.)]),f if up>0 else Fr(f(0,0,0),f.x,f.y*-1),12,tol=1.2)
def rear():
 "Back of the rim as on the KR-S2: three pairs of air slits, earth post, oval plate with the stepped cord clamp."
 b=Fr((0,149,0),(-1,0,0),(0,0,1))
 for n_,(x,z) in enumerate([(x,z) for x in(110.,40.,-10.) for z in(39.,47.)]):slit(f'vent{n_}',b.at(x,z,0.,180),'shell','vent0' if n_ else None)
 with part('post',2,orient=False):turn('p','zinc',[(3.4,-.2),(3.4,2.6),(2.2,3.2),(2.2,6.2),(1.6,6.8),(0,6.8)],b.at(75.,43.),12,tol=1.)
 g=b.at(214.,43.8)
 with part('clamp_plate',2):
  o=lambda d:rr(38-2*d,18.6-2*d,9.2-d,nn(6,4,2,1))+[-7.4,0];Q=[(o(0),-.3),(o(0),1.6),(o(1.),2.4)] if lod<1 else [(o(0),-.3),(o(.4),2.4)];c=loops('o','bushing',Q,g,tol=.03,corners=False,least=(len(Q),5));flat('face','bushing',g,Q[-1][0][c[:-1]],2.4)
 with part('relief',2,orient=False):turn('r','bushing',[(8.7,2.),(8.7,11.),(7.9,11.9),(4.6,11.9)],g.at(0,-2.,0),24,tol=.8)
 with part('clamp_key',2):plate('k','bushing',rr(6.4,8.8,.6 if lod<1 else 0,1 if lod<1 else 0),3.8,Fr(g(0,4.4,7.4),g.x,g.z*-1),.4 if lod<2 else 0)
 with part('clamp_slot',2):plate('k','bushing',rr(8.4,3.,.4 if lod<1 else 0,1 if lod<1 else 0),1.,g.at(0,1.,11.7),.3 if lod<1 else 0)
 y=149.;cord('cord',([(-214,148.,38.4)] if lod>2 else [])+[(-214,y+9,38.2),(-214,y+14,37.4),(-213,y+30,29.),(-206,y+41,11.),(-190,y+47,4.9),(-150,y+47,4.75),(-100,y+41,4.75),(-50,y+42,4.75),(-14,y+45,7.),(6,y+45.4,9.6)],r=4.75)
 plug(Fr((45,y+45.4,10.9),(0,1,0),(0,0,1)))
def model():housing();plates();pan();controls();feet();rear()
