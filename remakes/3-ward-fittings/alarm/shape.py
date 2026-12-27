"""Double alarm horn of the ward, the cell block and the meat plant (SR2 AlarmSpeaker02/05/06, one object). Millimetres, wall at y 0, front toward -y, z 0 at the game mesh's own middle.
Two square flares 45 degrees left and right of a stepped box, flat lip, plug in each mouth and all sizes stand as in the game; flange, slotted throat plate, wall box with ears, middle cap and rating label follow the photographed
Edwards 872DPO and Federal Signal 350 with PR2 double projector and WB box."""
exec(compile((K/'steel_file.py').read_text(encoding='utf8'),'steel_file.py','exec'))
M0='Body';PIECE=1500;RD='red';DK='dark';IN='inner'
nn=lambda *v:v[min(lod,len(v)-1)]
def pol(name,kind,P,q,holes=(),dens=1.):poly(name,kind,P,q,holes,mat=M0,dens=dens)
def flat(name,kind,fr,L,z=0,holes=(),dens=1.):q=np.asarray(L,float);pol(name,kind,fr(q[:,0],q[:,1],z),q,[(fr(np.asarray(h)[:,0],np.asarray(h)[:,1],z),np.asarray(h)) for h in holes],dens)
ZM=7.5
HD=np.array([150.,156.,217.,278.,340.,347.,401.]);HW=np.array([84.,86.,114.,150.,205.,212.,295.]);HH=np.array([78.,80.,109.,145.,199.,206.,289.])
_w=np.polyfit((HD-270)/130,np.log(HW),4);_h=np.polyfit((HD-270)/130,np.log(HH),4)
OW=lambda d:np.exp(np.polyval(_w,(d-270)/130));OH=lambda d:np.exp(np.polyval(_h,(d-270)/130)) # game's stepped flare drawn as one curve through its own rings
FL=146.5;GR=208. # box face, throat plate
def flare(name,kind,rows,fr,tol,least=(2,5)):
 "Like loops, but every ring keeps its own width on the sheet, so the paint does not stretch as the horn opens."
 n=len(rows[0][0])-1;m=(n-1)//4;o=(m-1)//2 if m>1 else 0;rows=[(np.vstack([np.roll(l[:-1],-o,0),l[o:o+1]]),c) for l,c in rows];k=[k*m for k in(1,2,3)] if m>1 else [1,2,3]
 P=np.array([fr(l[:,0],l[:,1],c) for l,c in rows]);c=thin(P.transpose(1,0,2),TOL[lod]*tol);c=np.unique(np.concatenate([c,k,[0,n]]).astype(int))
 for i,(a,b) in enumerate(zip([0]+k,k+[n])):sheet(f'{name}{i}',kind,P[:,a:b+1],M0,tol,least=(least[0],2))
 return (c+o)%n
def lip(d):return 4.+16.*np.clip((d-352)/45,0,1)**2 # wall thickness: 4 mm casting that swells into the flat lip
def hframe(s):
 "Along one horn: a across, b up, c away from the box."
 o=np.array([-s,-1.,0])*18/np.sqrt(2);return Fr((o[0],o[1],ZM),(1,s,0),(0,0,1))
def horn(s):
 t='R' if s>0 else 'L';H=hframe(s)
 if (H.z@np.array([s,-1.,0]))<0:H=Fr(H.o,-H.x,H.y)
 R=lambda d:7+7*np.clip((d-150)/250,0,1)
 n=nn(4,2,1,0);sq=lambda w,h,r:rr(w,h,r,n) if n else box(w,h)
 with part(f'horn{t}',orient=False):
  d=np.linspace(FL+4,398,23);rows=[(sq(OW(q),OH(q),R(q)),q) for q in d]
  rows+=[(sq(OW(398.)-6*(1-cos(a))+1.6*sin(a),OH(398.)-6*(1-cos(a))+1.6*sin(a),14),398+3*sin(a)) for a in (np.linspace(0,pi/2,4)[1:] if lod<1 else [pi/2])]
  flare('out',RD,rows,H,nn(1.,1.,.55,1.))
  o=rows[-1][0];wi,hi=254.,247.
  lp=[(o,401.),(sq(wi+4,hi+4,11),401.),(sq(wi,hi,9.5),399.)] if lod<1 else [(o,401.),(sq(wi,hi,9.5),401.)]
  loops('lip',RD,lp,H,tol=.3 if lod<1 else 1.,dens=1.)
  e=np.linspace(GR,lp[-1][1],19);iw=lambda q:np.where(q<350,OW(q)-8,OW(q)-2*lip(q));ih=lambda q:np.where(q<350,OH(q)-8,OH(q)-2*lip(q))
  gr=lambda q:np.clip((q-352)/(e[-1]-352),0,1)**2;jw=lambda q:iw(q)+(wi-iw(e[-1]))*gr(q);jh=lambda q:ih(q)+(hi-ih(e[-1]))*gr(q)
  rows=[(sq(float(jw(q)),float(jh(q)),R(q)-1.5+(9.5-R(399)+1.5)*float(gr(q))),q) for q in e[::-1]];flare('in',IN,rows,H,1.)
  gw,gh=float(jw(GR)),float(jh(GR));G=sq(gw,gh,R(GR)-1.5)
  # pressed throat plate: rings of slots with round ends, as in the photographed single horn
  hs=[]
  if lod<1:
   for a in(28.5,39.):
    for x,y,w,h in((0,a,2*a-14,5.),(0,-a,2*a-14,5.),(a,0,5.,2*a-14),(-a,0,5.,2*a-14)):
     if abs(x)+w/2<gw/2-4 and abs(y)+h/2<gh/2-4:hs.append(rr(w,h,2.49,3)+[x,y])
  flat('plate','plate',H,G[:-1],GR,[h[:-1] for h in hs])
  for i,h in enumerate(hs):loops(f'slot{i}','plate',[(h,GR),(h,GR-2.)],H,tol=.05,corners=False,dens=.8)
  if hs:flat('behind',DK,H,G[:-1],GR-9);loops('hollow',DK,[(G,GR),(G,GR-9)],H,tol=1.)
 with part(f'plug{t}',orient=False):
  p=[(42,38,5,GR),(43.2,39.2,5.4,224),(46.4,42.4,6,240),(51.4,47.4,6.5,256),(57.6,53.4,7,272),(63.6,59.2,7.6,287),(69.4,64.8,8.3,302),(75,70,9,317),(76,71,9,321),(75.2,70.2,8.6,325.6),(72.8,67.8,7.7,329.5),(69.2,64.2,6.4,332.1),(65,60,5,333),(46,41,3.4,333),(44.6,39.6,3,331.6),(43,38,2.6,318)]
  cut=next(i for i,v in enumerate(p) if v[3]==333)+1;m=nn(3,1);q=lambda w,h,r:rr(w,h,r,m) if lod<2 else box(w,h);
  loops('body',RD,[(q(w,h,r),z) for w,h,r,z in p[:cut]],H,tol=.35 if lod<1 else 1.)
  if lod<3:loops('face',RD,[(q(w,h,r),z) for w,h,r,z in p[cut-1:]],H,tol=.1);flat('floor',RD,H,q(*p[-1][:3])[:-1],318)
  else:flat('floor',RD,H,q(65,60,0)[:-1],333)
 if lod<3:
  for i,(x,y) in enumerate(((1,0),(-1,0),(0,1),(0,-1))): # four cast webs that carry the plug
   with part(f'web{t}{i}',2):
    a0,a1=[(j/2-2.) if x else (k/2-2.) for j,k in((46,42),)][0],0;D=(222.,262.);pts=[]
    for z in D:pts.append((float(np.interp(z,[208,240,272],[21,23,28.5] if x else [19,21,26.5]))-1.5,z,float(jw(z) if x else jh(z))/2+.8))
    L=np.array([(pts[0][0],D[0]),(pts[0][2],D[0]),(pts[1][2],D[1]),(pts[1][0],D[1])]);L=np.vstack([L,L[:1]])
    F_=Fr(H(0,0,0),H.x*x+H.y*y,H.z);plate('w',RD,L,4.4,F_.at(0,0,-2.2),1. if lod<1 else 0)
  bolt(f'plug_nut{t}',H.at(0,0,318,17),12.7,6.8,True,'zinc',1)
 with part(f'flange{t}',3,face=H.z if lod>2 else None):
  L=rr(126,116,9,nn(4,1)) if lod<2 else box(126,116)
  if lod>2:flat('f_top',RD,H,L[:-1],FL+2.4)
  else:plate('f',RD,L,5.,H.at(0,0,FL-.6),1.4 if lod<1 else 0)
 for i,(x,y) in enumerate(((-54,-49),(54,-49),(54,49),(-54,49))):screw(f'flange_screw{t}{i}',H.at(x,y,FL+4.4,17+41*i),4.6,3.1,'zinc')
def box_loop():
 "Outline of the driver housing seen from above, game's corner places, x and distance from the wall."
 p=[(-120,26),(120,26),(151,57),(30,177),(0,147),(-30,177),(-151,57)]
 return rounded(p,[10,10,11,8.5,4,8.5,11],nn(4,2,1)) if lod<2 else square(p)
def model():
 P=Fr((0,0,0),(-1,0,0),(0,-1,0)) # a -x, b out of the wall, c up
 L=box_loop()*[1,1]
 horn(1);horn(-1)
 with part('housing',orient=False):
  Z0,Z1=-75.,90.;b=8.;a=np.linspace(0,pi/2,4) if lod<1 else [0,pi/2] if lod<2 else [pi/2]
  up=[(inset(L,b-b*sin(q)) if b-b*sin(q)>1e-3 else L,Z1-b+b*cos(q)) for q in a] if lod<2 else [(L,Z1)]
  dn=[(l,Z0+(Z1-z)) for l,z in up[::-1]]
  r=up+dn;c=sheet('wall',RD,np.array([P(l[::-1,0],l[::-1,1],z) for l,z in r]),M0,.35 if lod<1 else 1.,'u',1.,(2,7),rows=list(range(len(r))),split=[int(np.argmin(np.hypot(*(L[::-1]-q).T))) for q in((0,147),)],even=True)[1]
  T=up[0][0][::-1][c[:-1]][::-1];B=dn[-1][0][::-1][c[:-1]][::-1]
  flat('top',RD,P,T,Z1);D_=Fr(P(0,0,Z0),-P.x,P.y);hs=[]
  if lod<1:hs=[circle(3.4,-62,96,10)[:-1]] # volume screw hole in the underside
  flat('low',RD,D_,(B*[-1,1])[::-1],0,hs)
  for h in hs:q=np.vstack([h,h[:1]]);loops('vol',RD,[(q,0),(q,-9.)],D_,tol=.05,corners=False);flat('vol_in',DK,D_,h,-9.)
 if lod<3:
  with part('volume_screw',2):q=Fr(P(62,96,-75),-P.x,P.y);turn('v','zinc',[(2.41,-9.),(2.41,-5.),(2.,-4.5),(1.37,-4.5)],q,12,tol=1.);turn('hex','dark',[(1.37,-4.5),(1.37,-7.),(0,-7.)],q,6,tol=1.,least=6)
 # cap that closes the joint of the two horns, set back so the game's notch still shows
 C=Fr((0,-166,ZM),(1,0,0),(0,0,1))
 with part('cap',3,face=(0,-1,0) if lod>2 else None):
  q=lambda d,r:rr(37-2*d,104-2*d,r,nn(3,1,1))
  if lod<1:c=loops('c',RD,[(q(0,6),-22),(q(0,6),-1.8),(q(.55,5.4),-.5),(q(1.8,4.4),0),(q(3.2,3.6),0),(q(3.9,3.2),-.9)],C,tol=.1);flat('f',RD,C,q(3.9,3.2)[:-1],-.9)
  else:
   if lod<3:loops('c',RD,[(q(0,6),-22),(q(0,6),-1.4),(q(3.9,3.2),-.9)],C,tol=.2)
   flat('f',RD,C,q(3.9,3.2)[:-1],-.9)
 # surface box on the wall: drawn cast box, rolled rim, black gasket under the housing
 Bx=Fr((0,0,ZM),(1,0,0),(0,0,1)) # c out of the wall is -y
 with part('gasket',2,orient=False):l=rr(212,150,10,nn(3,1));loops('g','rubber',[(l,20.),(l,27.)],Bx,tol=1.)
 with part('wallbox',orient=False):
  q=lambda w,h,r:rr(w,h,r,nn(4,1,1)) if lod<2 else box(w,h)
  R_=[(q(200,148,12),0),(q(202,150,13),13.5),(q(210,158,14),15.5),(q(212,160,15),17.),(q(212,160,15),21.6),(q(210,158,14),22.8),(q(206,154,12),22.8)]
  if lod>2:R_=[R_[0],(q(212,160,15),18.),(q(206,154,12),27.)]
  loops('w','grey',R_,Bx,tol=.3 if lod<1 else 1.,least=(2,9 if lod<2 else 5));flat('w_back','grey',Fr(Bx(0,0,0),-Bx.x,Bx.y),R_[0][0][:-1],0,dens=.45)
 if lod<3:
  for s in(-1,1): # screw ears at the wall, above and below the box as on Federal Signal's WB, clear of the housing
   with part(f'ear{s}',2):
    e=np.array([(0,-15)]+[(25+13*cos(t),13*sin(t)) for t in np.linspace(-pi/2,pi/2,nn(9,4,3))]+[(0,15)]);e=np.vstack([e,e[:1]]);h=[circle(4.2,25,0,10)] if lod<1 else []
    plate('e','grey',e*[1,1],6.,Fr((0,-.1,ZM+s*(73.5 if lod<2 else 72.)),(0,0,s),(-s,0,0)),1. if lod<1 else 0)
   screw(f'ear_screw{s}',Fr((0,-5.9,ZM+s*98.5),(1,0,0),(0,0,1)).at(0,0,0,33*s+20),6.2,3.8,'zinc')
  U=Fr((-46,-9.4,-65.9),(1,0,0),(0,-1,0)) # screwed plug in the spare cable entry below
  with part('hub',2):turn('h','grey',[(8.8,-2.),(8.8,3.),(7.6,4.),(0,4.)],U,16,tol=1.)
  if lod<3:
   with part('hub_slot',2):plate('s','zinc',rr(11,2.6,.8,1),2.,U.at(0,0,3.6,24),.5)
 with part('label',3,face=(0,0,-1)):Q=Fr((26,-92,-75.25 if lod<3 else -76.5),(1,0,0),(0,-1,0));l=rr(76,38,2.4,nn(3,1));flat('l','label',Q,l[:-1],0,dens=1.6)
