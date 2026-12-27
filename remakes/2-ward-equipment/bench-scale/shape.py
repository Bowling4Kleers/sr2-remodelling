"""Bench scale of the ward lab (SR2 ScaleA04). Millimetres, on its feet at z 0, front toward +x (game mesh frame, z + 23).
Case outline, sloped front, long window, thin set-in platform, four round feet and the lug on the side stand as in the game; seam, rear bay, sockets, screw feet, key bar, level and seal follow the photographed Mettler PM30."""
exec(compile((K/'steel_file.py').read_text(encoding='utf8'),'steel_file.py','exec'))
from contextlib import contextmanager
@contextmanager
def onto(m):
 global M0
 a,M0=M0,m;yield;M0=a
def _on(f):
 "Builders use the sheet that is current when they are called."
 import inspect
 i=list(inspect.signature(f).parameters).index('mat')
 def g(*a,**k):
  if len(a)<=i:k.setdefault('mat',M0)
  return f(*a,**k)
 return g
along,sheet,plate=_on(along),_on(sheet),_on(plate)
CA='case';PN='panel';BK='black';SS='stainless';RB='rubber';ZN='zinc'
XR,XF,XK=-175.,175.,110.;HY=155.;Z0,Z1,ZS,ZD=23.,53.,51.4,104. # rear, front, ridge; half width; bottom, start of the slope, seam, deck
SL=np.hypot(XF-XK,ZD-Z1);FS=Fr(((XF+XK)/2,0,(Z1+ZD)/2),(0,1,0),((XK-XF)/SL,0,(ZD-Z1)/SL));B0=Fr((XR,0,38.),(0,-1,0),(0,0,1));FF=Fr((XF,0,38.),(0,1,0),(0,0,1))
def pol(name,kind,P,q,holes=(),dens=1.):poly(name,kind,P,q,holes,mat=M0,dens=dens)
def flat(name,kind,fr,L,z=0,holes=(),dens=1.):q=np.asarray(L,float);pol(name,kind,fr(q[:,0],q[:,1],z),q,[(fr(np.asarray(h)[:,0],np.asarray(h)[:,1],z),np.asarray(h)) for h in holes],dens)
def ringed(name,kind,L,z,w,h,fr,dens=1.6):
 "Small frame round a window: outer wall, flat rim, inner wall."
 i=inset(L,w) if 0 else L;loops(name,kind,[(L,z),(L,z+h),(inset(L,.35),z+h+.35),(inset(L,w),z+h+.35),(inset(L,w),z)],fr,tol=FT(),corners=False,dens=dens)

def FT():return (.3,1.,1.,1.)[lod]
def xf(z):return XF-max(0,z-Z1)*(XF-XK)/(ZD-Z1)
def CU(d,z):x1=xf(z)-d;x0=XR+d;return rr(x1-x0,2*(HY-d),max(8-d,.3),4)+[(x0+x1)/2,0]
step_=lambda y:(y>HY-12)*1.
def case():
 with part('case',orient=False):
  if True:
   R=[(1,ZS-1.2),(1,ZS+1.),(0,ZS+1.),(0,Z1+.2),(0,Z1+3),(0,ZD-2.6),(.6,ZD-.8),(2.2,ZD)]
   T_=CU(0,Z1);s0=np.r_[0,np.cumsum(np.linalg.norm(np.diff(T_,axis=0),axis=1))];e_=np.diff(T_,axis=0);e_=e_/np.linalg.norm(e_,axis=1)[:,None];tx=np.clip((np.vstack([e_,e_[:1]])+np.vstack([e_[-1:],e_]))[:,0]/1.4,-1,1) # sides keep true shape although the front leans back
   P_=np.array([np.c_[CU(d,z),np.full(len(T_),z)] for d,z in R]);FL=np.stack([s0+tx*(P_[...,0]-T_[:,0])*step_(np.abs(P_[...,1])),np.broadcast_to(np.r_[0,np.cumsum([1.25*(b[1]-a[1])+abs(b[0]-a[0]) for a,b in zip(R,R[1:])])][:,None],P_.shape[:2])],-1);_,c=sheet('up',CA,P_,tol=(.5,1.,1.,.12)[lod],grain='u',least=(3,5),flat=FL,even=True,rows=None if lod<2 else (0,3,5,7) if lod<3 else (0,3,7));q=CU(R[-1][0],ZD)[c[:-1]];flat('deck',CA,W,q,ZD,dens=.8)
   # lower tray: open strip that leaves the middle of the rear wall for the bay
   g=lambda d:CU(d,30.);L=g(0);k=[i for i in range(len(L)-1) if L[i,0]<XR+.01 and L[i+1,0]<XR+.01][0]
   def strip(d):q=g(d)[:-1];q=np.roll(q,-(k+1),0);return np.vstack([[XR+d,130.*np.sign(L[k,1])*0-130.*np.sign(-1 if L[k,1]>0 else 1)*0-130. if 0 else -130.*np.sign(L[k+1,1])*-1.],q,[XR+d,130.*np.sign(L[k,1])]])
   R=[(3.4,Z0),(1.,Z0+.8),(0,Z0+2.6),(0,ZS-1.2),(1,ZS-1.2)]
   _,cc=sheet('low',CA,np.array([np.c_[strip(d),np.full(len(strip(d)),z)] for d,z in R]),tol=(.5,1.,1.,.3)[lod],grain='u',even=True,least=(2,8))
   L_=rr(250,24,4,3) if lod<3 else box(250,24);c=loops('bay',CA,[(L_,0),(L_-np.sign(L_)*.6,-6)],B0,tol=(.3,1.,1.,.5)[lod],corners=False,least=(2,5));zt=ZS-1.2;q=np.array([(-130,Z0+2.6-38),(130,Z0+2.6-38),(130,zt-38),(-130,zt-38)]);flat('rear',CA,B0,q,0,[L_[c[:-1]][::-1]])
   for nm,rr_ in(('rear_lip',R[:3]),('rear_seam',R[3:])):sheet(nm,CA,np.array([[(XR+d,130,z),(XR+d,-130,z)] for d,z in rr_]),tol=FT(),grain='u')
   q=(L_-np.sign(L_)*.6)[c[:-1]];i_=np.array([(-12.1,-8.3),(12.1,-8.3),(12.1,3.7),(7.5,8.3),(-7.5,8.3),(-12.1,3.7)])+[103,0];flat('bay_floor',CA,B0,q,-6,[i_[::-1]] if lod<3 else [])
   q=strip(R[0][0]);q=q[cc];Q=[(circle(6,x,y,18)[:-1]) for x,y in WELL] if lod<1 else [];g_=Fr((0,0,Z0),(1,0,0),(0,-1,0));p=(q*[1,-1])[::-1];a=(p[:,0]*np.roll(p[:,1],-1)-np.roll(p[:,0],-1)*p[:,1]).sum();p=p if a>0 else p[::-1];flat('under','under',g_,p,0,[c_[::-1]*[1,-1] for c_ in Q] if 0 else [np.array(c_*[1,-1]) for c_ in Q],dens=.8)
   for i,(x,y) in enumerate(WELL if lod<1 else ()):h=circle(6,0,0,18);loops(f'well{i}','under',[(h,0),(h,-6)],Fr((x,y,Z0),(1,0,0),(0,-1,0)),tol=.001,corners=False);flat(f'wellf{i}','dark',Fr((x,y,Z0),(1,0,0),(0,-1,0)),h[:-1],-6,dens=.4)
 if lod<3:
  for i,(x,y) in enumerate(WELL):screw(f'case_screw{i}',Fr((x,y,Z0+(5.9 if lod<1 else 1.)),(1,0,0),(0,-1,0)).at(turn=37*i),4,2.4,ZN)
  with part('hanger_plug',2):turn('h',RB,[(15,-.4),(15,.7),(14,1.),(6,.6),(1.6,.5),(1.4,1.1),(0,1.2)],Fr((-20,6,Z0),(1,0,.012),(0,-1,0)),24,tol=.7)
WELL=((-150,-60),(-150,60),(0,-132),(0,132),(150,-60),(150,60))
def platform():
 x0,x1,hy=-160.,97.,137.;zb=ZD+(2.2 if lod<3 else -.3);zt=ZD+10.
 with part('platform',orient=False):
  if True:
   e=((3.,0.),(.9,.9),(0.,3.))
   pr=lambda d:[(x0+d,zb),(x0+d,zt-2.2),(x0+d+.7,zt-.7-d*.7),(x0+d+2.2,zt-d),(-20,zt-d),(-17,zt-.5-d),(-13.5,zt-1.6-d),(x1-d-2.4,zt-1.6-d),(x1-d-.7,zt-2.4-d*.8),(x1-d,zt-4),(x1-d-3.2,zb)]
   R=[(d,-(hy-k)) for d,k in e]+[(d,hy-k) for d,k in e[::-1]];S=np.array([[(x,y,z) for x,z in pr(d)] for d,y in R]);_,c=sheet('top',SS,S,tol=(.3,1.,.8,.5)[lod],grain='u',least=(2,6),even=True)
   for s in(-1,1):
    f=Fr((0,s*hy,0),(1,0,0),(0,0,1)) if s<0 else Fr((0,s*hy,0),(-1,0,0),(0,0,1));q=np.array(pr(e[0][0]))[c]
    if s>0:q=q[::-1]*[-1,1]
    q=q[::-1] if (q[:,0]*np.roll(q[:,1],-1)-np.roll(q[:,0],-1)*q[:,1]).sum()<0 else q;flat(f'skirt{s}',SS,f,q)
   b=pr(0);q=np.array([(b[0][0],-hy),(b[-1][0],-hy),(b[-1][0],hy),(b[0][0],hy)]);flat('low','pandark',Fr((0,0,zb),(1,0,0),(0,-1,0)),q,0,dens=1.)
 if lod<3:
  with part('carrier',2):
   q=np.array([(1040,50),(1060,50),(1068,57),(1198,57),(1206,50),(1226,50),(1243,66),(1243,88),(1234,100),(1234,250),(1243,262),(1243,285),(1228,298),(1208,298),(1200,292),(1065,292),(1057,298),(1036,298),(1022,283),(1022,262),(1031,250),(1031,100),(1022,90),(1022,66)],float) # traced off the photo of the support
   q=(q-[1132.5,174])*[.928,-.928];q=np.c_[-q[:,1],q[:,0]];q=q if (q[:,0]*np.roll(q[:,1],-1)-np.roll(q[:,0],-1)*q[:,1]).sum()>0 else q[::-1]
   q=q if lod<1 else q[[0,5,6,11,12,17,18,23]] if lod<2 else q[[0,6,12,18]];plate('c','alu',np.vstack([q,q[:1]]),2.4,W.at(-32,0,ZD-.1),.3,holes=[circle(9.2,-.9,y,16)[::-1] for y in(-67.8,67.8)] if lod<1 else (),tol=1.,dens=.4)
def feet():
 for i,(x,y) in enumerate(((-134.5,-114.5),(-134.5,114.5),(122.5,-112),(122.5,112))):
  f=W.at(x,y,0,20*i)
  if i<2: # screw feet behind, after the seller photo of the PM30: coarse teeth, smooth pale disc below
   n=64;a=np.linspace(0,2*pi,2*n+1);rm=lambda r,g:np.stack([(r-g*(np.arange(2*n+1)%2))*np.cos(a),(r-g*(np.arange(2*n+1)%2))*np.sin(a)],1);z=(0,.8)[i]
   with part(f'foot_wheel{i}',3,orient=False):
    c=loops('rim','footgrey',[(rm(15.2,0),z+2.9),(rm(17.4,0),z+3.),(rm(18.,.8),z+3.8),(rm(18.,.8),z+12.6),(rm(17.4,0),z+13.4)],f,tol=(.03,1.9,1.,.8)[lod],corners=False,dens=1.2);q=rm(17.4,0)[c[:-1]];flat('up','footgrey',f,q,z+13.4,dens=.7)
   with part(f'foot_disc{i}',3):turn('d','footpale',[(0,z),(14.6,z),(15.2,z+.7),(15.2,z+3.)],f,32,tol=(.35,1.,.9,.8)[lod])
   with part(f'foot_stem{i}',3):turn('t',ZN,[(8.,z+13.2),(8.,z+16.2),(7.4,z+16.8),(4.,z+16.8),(4.,Z0+.3)],f,16,tol=(.5,.8,1.,1.)[lod]) # lock nut and screw, turned out as far as the game body stands
  else: # plain round foot in front
   with part(f'foot{i}',3):turn('f','footgrey',[(0,0),(10.6,0),(11.6,.5),(12,1.6),(12,Z0+.3)],f,32,tol=(.35,1.,.9,.8)[lod])
def front():
 WY,WV=4.,5.
 with part('panel',3):
  H=[((rr(207.4,33.4,3.,3)+[WY,WV])[::-1],2.3,None),((circle(7.4,-131,14,28))[::-1],1.6,None)] if lod<1 else []
  slab('p',PN,300,74,7,.9,2.6,FS,front=2.6,holes=H,dens=2.)
 with part('window_frame',3):ringed('r',PN,rr(218,44,6,4)+[WY,WV],2.4,5.,1.7,FS,2.)
 with onto('Lamp'):
  with part('window',3,face=FS.z):flat('window_top','window',FS.at(WY,WV,.4 if lod<1 else 2.7),box(207,33)[:-1],0,dens=1.)
 if True:
  LZ=1.5*(lod>0)
  with part('level',3):turn('l','level',[(7.5,1.),(5.4,1.5),(2.6,1.75),(0,1.8)],FS.at(-131,14,LZ),28,tol=(.6,1.,1.,1.)[lod],dens=2.4)
  with part('level_ring',2):turn('r',PN,[(7.4,1.2),(7.6,2.3),(8.2,2.75),(9.8,2.6)][::-1],FS.at(-131,14,0),32,tol=(.6,1.,1.,1.)[lod],dens=2.)
 # long key bar under the slope
 S=np.array([(1.4,-5.2),(6.5,-6.4),(8.6,-6.2),(9.4,-4.8),(8.8,1.2),(7.6,2.6),(1.4,4.),(1.4,-5.2)])
 with part('key_bar',3):along('b',PN,S,[FF(y,-1.6,0) for y in(-139,-137.5,137.5,139)],FF.z,scale=lambda i,q:np.array(q)*((.9,.8) if i in(0,3) else (1,1)),tol=(.3,.8,.6,.4)[lod],least=(2,5),dens=2.)
 for i,y in enumerate((-78.,78.)): # two arms carry the bar, a dark gap stays between it and the case
  with part(f'key_arm{i}',3):plate('a',PN,box(26,5.6),2.6,FF.at(y,-2.2,-.6),.0,dens=1.)
def side():
 "Approval plate with a lead seal between two slotted screws, where the game has its lug."
 f=Fr((-85,HY,46+23.),(-1,0,0),(0,0,1))
 with part('approval_plate',3):plate('p','approval',rr(112,30,2.4,2),1.,f.at(0,0,-.1),.2,dens=2.4)
 with part('seal',3):plate('s','lead',rr(21,12.6,2.6,2),6.,f.at(0,0,.8),1.1,tol=.7,dens=2.4)
 for j,x in enumerate((-15.,15.)):
  if lod<3:
   k=f.at(x,0,.9,18+50*j)
   with part(f'seal_screw{j}',2,orient=False):
    a=np.linspace(0,2*pi,25)[:-1];o=np.c_[4.4*np.cos(a),4.4*np.sin(a)];q=np.vstack([o,o[:1]]);c=loops('s','nickel',[(q*1.06,-.3),(q*1.06,1.2),(q,4.4),(q*.86,5.6)],k,tol=(1.,1.,.7)[lod],corners=False,least=(2,7));t=q[c[:-1]]*.86;sl=np.array([(-3.4,-.55),(3.4,-.55),(3.4,.55),(-3.4,.55)]);flat('t','nickel',k,t,5.6,[sl[::-1]] if lod<2 else [],dens=1.6)
    if lod>1:continue
    z=np.vstack([sl,sl[:1]]);loops('w','dark',[(z,4.2),(z,5.6)][::1] if 0 else [(z[::-1],5.6),(z[::-1],4.2)][::-1],k,tol=.01,corners=False);flat('b','dark',k,sl,4.2)
def rear():
 b=B0.at(0,0,-6);n=lambda w,h,c:np.array([(-w/2,-h/2),(w/2,-h/2),(w/2,h/2-c),(w/2-c,h/2),(-w/2+c,h/2),(-w/2,h/2-c),(-w/2,-h/2)],float)
 if lod>2: # far away the bay keeps its fittings as flat pieces of the same color
  for nm,q_,kd,L_,x_,y_,z_ in(('ports','f',BK,box(42,15.6),-24,-1.3,1.),('blank_cover','p',CA,box(42,15),35,0,1.)):
   with part(nm,3,face=b.z):flat(q_+('_top' if q_=='p' else ''),kd,b.at(x_,y_,z_),L_[:-1],0)
  return
 # one black housing with two bays, straight on the case: block of 15 staggered holes and two gold pins in each
 k=b.at(-24,-1.3,-.2);o=rr(42,15.6,1.,2 if lod<1 else 1);wi=[np.array([(-9.1,-6.7),(9.1,-6.7),(9.1,6.7),(-9.1,6.7),(-9.1,-6.7)])+[x,0] for x in(-10.2,10.2)]
 with part('ports',2,orient=False):
  c=loops('o',BK,[(o,0),(o,6.),(rr(41.2,14.8,.8,2 if lod<1 else 1),6.4)],k,tol=FT(),corners=False,least=(2,5));t=rr(41.2,14.8,.8,2 if lod<1 else 1)[c];flat('f',BK,k,t[:-1],6.4,[q[::-1][:-1] for q in wi],1.8)
  for m,q in enumerate(wi):loops(f'w{m}',BK,[(q[::-1],1.6),(q[::-1],6.4)],k,tol=.01,corners=False,dens=.9);flat(f'b{m}',BK,k,q[:-1],1.6,dens=.9)
 for j,x in enumerate((-10.2,10.2)):
  if lod<2:
   with part(f'port_strip{j}',1):plate('p','strip',box(16.6,1.1),2.6,k.at(x,6.05,1.5),0,dens=1.4) # light strip under the upper rim
  with part(f'port_block{j}',2,orient=False):
   q=box(15.2,8.6)+[x,1.2];H=[circle(1.02,x+(u-2)*2.75+(.69 if v==1 else -.69),1.2+(v-1)*2.7,8)[::-1] for v in range(3) for u in range(5)] if lod<1 else []
   loops('o',BK,[(q,1.6),(q,4.6)],k,tol=.01,corners=False);flat('f',BK,k,q[:-1],4.6,[h[:-1] for h in H],2.)
   for m,h in enumerate(H):loops(f'h{m}','dark',[(h,4.6),(h,2.2)],k,tol=.01,corners=False,dens=2.4);flat(f'e{m}','dark',k,h[::-1][:-1],2.2,dens=2.4)
  if lod<2:
   for m,u in enumerate((-.5,5.4)):
    with part(f'port_pin{j}{m}',1):turn('p','gold',[(.6,1.5),(.6,4.8),(.3,5.1),(0,5.1)],k.at(x+u,-4.9,0),6,tol=1.,least=(6,3)[lod])
 for j,x in enumerate((-48.6,.6)):screw(f'port_screw{j}',b.at(x,-1.3,-.1,25+40*j),2.7,1.8,ZN)
 with part('blank_cover',2):plate('p',CA,rr(42,15,1.5,2),1.2,b.at(35,0,-.2),.4,dens=1.2)
 with part('fuse_plate',2,face=b.z):q=box(19.4,22.4)[:-1];flat('p_top',BK,b.at(70,-.4,.3),q,0,dens=1.6)
 k=b.at(70,1.6,.3) # bayonet fuse cap with its slot
 with part('fuse_ring',2):turn('r',BK,[(8.9,-.2),(8.9,1.6),(8.5,2.2),(7.9,2.2),(7.9,.4)],k,24,tol=.7)
 with part('fuse',2,orient=False):
  c=circle(7.4,0,0,24);ci=loops('s',BK,[(c,.2),(c,6.6),(c*.93,7.4)],k,tol=(.8,1.,1.)[lod],corners=False,least=(2,7));c=c[ci];sl=np.array([(-4.5,-.75),(4.5,-.75),(4.5,.75),(-4.5,.75)]);flat('t',BK,k,c[:-1]*.93,7.4,[sl[::-1]] if lod<2 else []);z=np.vstack([sl,sl[:1]])
  if lod<2:loops('w',BK,[(z[::-1],5.6),(z[::-1],7.4)],k,tol=.01,corners=False);flat('b','dark',k,sl,5.6)
 p=b.at(103,0,0,180) # earth blade and cut corners below, as on the photographed back
 if lod<3: # raised frame round the well
  with part('inlet_rim',2,orient=False):
   o_=np.array([(-14.3,-8),(-12,-10.4),(12,-10.4),(14.3,-8),(14.3,5.4),(9.2,10.4),(-9.2,10.4),(-14.3,5.4),(-14.3,-8)]);u_=np.array([(-12.3,-7.),(-10.9,-8.5),(10.9,-8.5),(12.3,-7.),(12.3,4.),(7.9,8.5),(-7.9,8.5),(-12.3,4.),(-12.3,-7.)]);loops('r',BK,[(o_,1.9),(o_,4.8),(o_*.98,5.4),(u_*1.02,5.4),(u_,4.8),(u_,1.9)],p,tol=.01,corners=False,least=(2,9))
 with part('inlet',2,orient=False):
  fl=rounded([(-20.5,-4.4),(-12.8,-11),(12.8,-11),(20.5,-4.4),(20.5,4.4),(12.8,11),(-12.8,11),(-20.5,4.4)],[4.2,2.5,2.5,4.2,4.2,2.5,2.5,4.2],2 if lod<1 else 1);fl=np.vstack([fl,fl[:1]]) if np.linalg.norm(np.asarray(fl)[0]-np.asarray(fl)[-1])>.01 else np.asarray(fl);i=n(24.2,16.6,4.6);ci=loops('rim',BK,[(fl,-.2),(fl,2.)],p,tol=FT(),corners=False,least=(2,5));a=fl[ci[:-1]];c=i[::-1][:-1];flat('front',BK,p,a,2.,[c],1.4);loops('well',BK,[(i,2.),(i,-13)],p,tol=.01,corners=False);flat('floor',BK,p,i[:-1],-13,dens=.6)
 for j,(x,y) in enumerate(((-7,-2),(7,-2),(0,2.4))):
  with part(f'blade{j}',2,share='blade0' if j else None):plate('b',ZN,rr(2,4,.3,1),11.5,p.at(x,y,-13),.3,dens=1.2)
 for j,x in enumerate((-16.6,16.6)):screw(f'inlet_screw{j}',p.at(x,0,1.9,70*j+12),2.6,1.,ZN)
def model():
 case();platform();feet();front();side();rear()
