"""Carbon dioxide extinguisher of the ward (SR2 object 1475). Millimetres, foot at z 0, bottle on the z axis, label toward -y, levers to +x, horn at -x, as in the game.
Bottle with dome and neck, chromed valve, blackened lever, ring pin, crimped hose, steel clip and label follow the photographed Amerex 330 (g3-ext-front, g3-ext-used); the flared horn on its left side is the game's."""
exec(compile((K/'steel_file.py').read_text(encoding='utf8'),'steel_file.py','exec'))
M0='Body';PIECE=1200;CH='chrome';RC=110.
nn=lambda *v:v[min(lod,len(v)-1)]
def rev(name,kind,prof,n,steps,fr=W,tol=1.,cols=None,dens=1.,start=0.,oval=None,must=(),m0=0):
 """Turned part with a fixed number of sides. Every level keeps every steps[lod]-th of them, so print and seams stay where they are. cols limits it to some of the sides."""
 q0=np.array(prof,float);k=steps[lod];a,b=cols or (0,n);keep=np.arange(a,b+1,k);th=np.arange(a,b+1)*2*pi/n+start;d=np.diff(q0,axis=0);disc=np.abs(d[:,0])>np.abs(d[:,1])*1.2;i=0;m=m0
 while i<len(d):
  j=i
  while j<len(d) and disc[j]==disc[i]:j+=1
  q=q0[i:j+1];s=np.array([oval(z) if oval else (1.,1.,0.) for _,z in q]);x=q[:,:1]*np.cos(th)*s[:,:1]+s[:,2:];y=q[:,:1]*np.sin(th)*s[:,1:2];P=fr(x,y,q[:,1:2]);r=thin(P,TOL[lod]*tol);r=np.unique(np.r_[r,[v-i for v in must if i<=v<=j]]).astype(int)
  if disc[i]:X,Y=x-x.min(),y-y.min()
  else:X=np.repeat(((th-th[0])*(q[:,0]*s[:,:2].mean(1)).mean())[None],len(q),0);Y=np.repeat(np.concatenate([[0],np.hypot(*np.diff(q,axis=0).T).cumsum()])[:,None],len(th),1)
  key=island(f'{name}{m}',X.max(),Y.max(),kind,'round' if disc[i] else 'u',dens,M0);g=np.ix_(r,keep-a);T=np.stack([X[g],Y[g]],-1).reshape(-1,2);w=len(keep)
  add(P[g].reshape(-1,3),[(u*w+v,u*w+v+1,u*w+w+v+1,u*w+w+v) for u in range(len(r)-1) for v in range(w-1)],T,key);i=j;m+=1
 return th[keep-a]
def lid_(name,kind,r,z,n,steps,fr=W,start=0.,dens=1.,oval=None):
 "Flat end of a turned part."
 t=(np.arange(0,n,steps[lod])*2*pi/n+start);s=oval(z) if oval else (1.,1.,0.);x,y=r*np.cos(t)*s[0]+s[2],r*np.sin(t)*s[1];poly(name,kind,fr(x,y,z),np.stack([x,y],1),dens=dens)
def tube(name,kind,r,path,right,n,steps,caps=True,tol=1.,dens=1.):
 "Round section along a path that is thinned for the level."
 P=np.asarray(path,float);P=P[thin(P[:,None],TOL[lod]*tol)] if len(P)>2 else P;t=np.arange(0,n+1,steps[lod])*2*pi/n;s=np.stack([r*np.cos(t),r*np.sin(t)],1);along(name,kind,s,P,right,caps=caps,tol=.001,least=(len(P),len(s)),dens=dens)
def smooth(P,n):
 P=np.array(P,float);out=[]
 for i in range(len(P)-1):
  a,b,c,d=P[max(i-1,0)],P[i],P[i+1],P[min(i+2,len(P)-1)]
  for t in np.linspace(0,1,n+1)[:-1]:out.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3))
 return np.array(out+[P[-1]])
def bend(P,r,m):
 a,c,b=(np.array(p,float) for p in P);u,v=unit(a-c),unit(b-c);o=c+(u+v)*r;return np.array([a]+[o-v*r*cos(t)-u*r*sin(t) for t in np.linspace(0,pi/2,m+1)]+[b])
S48=(1,2,3,6);S16=(1,2,2,4);S12=(1,2,2,3) # sides left out per level
TOP=362.;DOME=[(RC*cos(a),TOP+104*sin(a)) for a in np.linspace(0,radians(69),8)]
def bottle():
 with part('bottle'):
  F_=[(62,12),(74,2),(82,0)]+[(82+28*sin(a),28-28*cos(a)) for a in np.linspace(0,pi/2,6)[1:]]+[(RC,32)];lid_('under','red',*nn((62,12),(62,12),(62,12),(82,0)),48,S48,dens=.5);rev('foot','red',[F_[2],F_[5],F_[-1]],48,S48,tol=1.2,dens=.8,m0=1) if lod>2 else rev('foot','red',F_,48,S48,tol=nn(1.2,1.2,1.2,2.),dens=.8,must=(2,) if lod<3 else ())
  rev('front','red',[(RC,32),(RC,TOP)],48,S48,cols=(30,42),dens=1.5);rev('wall','red',[(RC,32),(RC,TOP)],48,S48,cols=(42,78)) # label and maker's mark are stuck on 'front'
  D_=DOME+[(33.5,462.6),(25.4,467.2),(21.4,476),(21.4,485.2),(18.8,485.9)];rev('dome','red',D_,48,S48,tol=nn(1.2,1.2,1.9,2.))
 with part('band',2):
  B_=[(RC-.3,327.2),(RC+1.4,327.2),(RC+1.4,363.2),(RC-.3,363.2)]
  for i,q in enumerate((B_[:2],B_[1:3],B_[2:])):rev(f'b{i}','redband',q,48,S48,tol=.1) if lod<3 or i==1 else None
 z=345.2;r=20.7;y0=r*sin(radians(48));x0=-168+r*cos(radians(48));a=np.radians(np.linspace(-48,-312,17));C=[(-107.5,-y0),(x0+3,-y0)]+[(-168+r*cos(t),r*sin(t)) for t in a]+[(x0+3,y0),(-107.5,y0)];C=np.array(C)
 if lod<2:C=C[thin(C[:,None],TOL[lod]*nn(.7,.9))]
 else:g=np.radians([45,0,-45,-90,-135,-180,-225,-270,-315])[::-1];rr_=21.1/cos(radians(0));C=np.array([(-107.5,-y0),(x0+3,-y0)]+[(-168+rr_*cos(t),rr_*sin(t)) for t in np.radians([-45,-90,-135,-180,-225,-270,-315])]+[(x0+3,y0),(-107.5,y0)]) # the grip has eight sides here, corners at every 45 degrees
 n=len(C);R_=np.array([unit(np.append(C[min(i+1,n-1)]-C[max(i-1,0)],0)) for i in range(n)]);P=np.c_[C,np.full(n,z)]
 with part('clip',orient=True):
  along('c','redband',np.array([(-.75,-18),(.75,-18),(.75,18),(-.75,18),(-.75,-18)]),P,np.cross(R_,(0,0,1)),tol=.001,least=(n,5))
  if lod>2:cur['f']=[q for q in cur['f'] if any(np.hypot(cur['v'][i][0]+168,cur['v'][i][1])>21.4 and True for i in q[0]) and (max(cur['v'][i][0] for i in q[0])>x0+2 or np.ptp([cur['v'][i][2] for i in q[0]])>10)] # nobody sees the inside and the thin edges of the band round the grip
 screw('clip_screw',Fr((-133,-y0-.7,z),(1,0,0),(0,0,1)),4.1,2.9,'zinc');bolt('clip_nut',Fr((-133,y0+.7,z),(-1,0,0),(0,0,1)),8.73,3.3,False)
def channel(name,kind,Q,keep,t=1.6,r=4.,back=False):
 "Folded sheet steel, open below: rows of Q are x, top, bottom (above the flange) and width. keep picks the rows of each level."
 Q=np.array(Q,float)[list(nn(*keep))];S=[]
 for x,a,b,w in Q:
  h=w/2;c=min(r,(a-b)*.6,h*.6);o=[(-h,b),(-h,a-c),(-h+.3*c,a-.3*c),(-h+c,a)] if lod<1 else [(-h,b),(-h,a-c*.6),(-h+c*.6,a)] if lod<2 else [(-h,b),(-h,a)];o=o+[(-y,z) for y,z in o[::-1]]
  if lod<2:o+=[(h-t,b),(h-t,max(a-t,b+.02)),(-h+t,max(a-t,b+.02)),(-h+t,b)]
  S.append([(x,y,ZF+z) for y,z in o+o[:1]])
 S=np.array(S)
 with part(name):
  def strip(n,C):
   V=np.concatenate([0*C[:,:1,0],np.hypot(*np.moveaxis(np.diff(C,axis=1)[...,1:],2,0)).cumsum(1)],1);V=V-V[:,-1:]/2;U=np.r_[0,np.hypot(np.diff(C[:,C.shape[1]//2,0]),np.diff(C[:,C.shape[1]//2,2])).cumsum()] # true lengths, measured from the middle of the top
   sheet(n,kind,C,tol=.001,least=C.shape[:2],grain='u',flat=np.stack([np.repeat(U[:,None],V.shape[1],1),V],-1))
  if lod>1:strip('l',S[:,:-1]);strip('n',S[:,-2:])
  else:m=len(S[0])-4;strip('l',S[:,:m]);strip('n',S[:,m-1:])
  for e,k in((0,0),(1,-1)):pol(f'e{e}',kind,S[k][:-1],S[k][:-1][:,1:],dens=.8)
  if back and lod<2:x,a,b,w=Q[0];plate('back',kind,box(a-b-t,w-2*t+.2),1.4,Fr((x+.02,0,ZF+(a+b-t)/2),(0,0,1),(0,-1,0)),0)
def hexa(kind,F,af,z0,z1,end=0.,holes=0.,dens=1.2):
 "Six flats with a turned chamfer; end is the radius of what fills its middle, holes the drilled vents in every flat."
 R=af/2/cos(pi/6);H_=nn(z1-.13*af,z1-.13*af,z1-.13*af if end<1 else z1,z1)
 for i in range(6):
  a,b=i*pi/3,(i+1)*pi/3;P0,P1=[np.array([R*cos(q),R*sin(q)]) for q in(a,b)];m=(P0+P1)/2;x=unit(P1-P0);G=Fr(F(m[0],m[1],(z0+H_)/2),F.x*x[0]+F.y*x[1],F.z);L=box(R,H_-z0)
  if holes and lod<1:
   c=circle(holes,n=10);pol(f's{i}',kind,G(L[:-1,0],L[:-1,1],0),L[:-1],[(G(c[:-1][::-1,0],c[:-1][::-1,1],0),c[:-1][::-1])],dens);sheet(f'o{i}','dark',np.array([G(c[:,0],c[:,1],z) for z in(0,-2.4)])[:,::-1],tol=.001,least=(2,11));pol(f'd{i}','dark',G(c[:-1,0],c[:-1,1],-2.3),c[:-1])
  else:pol(f's{i}',kind,G(L[:-1,0],L[:-1,1],0),L[:-1],dens=dens)
 if lod<2:
  t=np.linspace(0,2*pi,13);rr_=[R*cos(pi/6)/np.cos(t%(pi/3)-pi/6),np.full(13,af*.46)];sheet('cham',kind,np.array([F(a*np.cos(t),a*np.sin(t),z) for a,z in zip(rr_,(H_,z1))]),grain='u',tol=.01,even=True)
  c=af*.46*np.stack([np.cos(t[:-1]),np.sin(t[:-1])],1);e=circle(end,n=12)[:-1][::-1];pol('crown',kind,F(c[:,0],c[:,1],z1),c,[(F(e[:,0],e[:,1],z1),e)] if end and lod<1 else (),dens=1.5 if end<1 else 1.)
 elif lod<3 and end<1:
  t=np.linspace(0,2*pi,7);sheet('cham',kind,np.array([F(a*np.cos(t),a*np.sin(t),z) for a,z in((R,z1-.13*af),(.46*af,z1))]),grain='u',tol=.001,even=True);c=af*.46*np.stack([np.cos(t[:-1]),np.sin(t[:-1])],1);pol('crown',kind,F(c[:,0],c[:,1],z1),c,dens=1.5) # keeps the stamped words in place
 else:c=R*np.stack([np.cos(np.arange(6)*pi/3),np.sin(np.arange(6)*pi/3)],1);pol('crown',kind,F(c[:,0],c[:,1],z1),c,dens=1.5 if end<1 else 1.)
def pol(name,kind,P,q,holes=(),dens=1.):poly(name,kind,P,q,holes,mat=M0,dens=dens)
ZF=486.4;ZP=ZF+18.5;EX=-35.8 # underside of the valve flange, height of both ports, middle of the elbow
FY=lambda x,z:Fr((x,0,z),(1,0,0),(0,0,1)) # looks to the front
FX=Fr((0,0,ZP),(0,0,1),(0,1,0)) # looks to the left, toward the hose
def valve():
 "Amerex 3090 valve, 1-1/8 inch thread, after the photo in the parts catalogue: that thread gives its scale."
 with part('collar_oring',1):turn('o','rubber',[(20.,485.2),(22.2,486.4),(20.,487.6)],tol=nn(1.4,1.4,2.2,2.2))
 with part('valve'):turn('v',CH,[(21.8,ZF-1),(21.8,ZF+13),(0,ZF+13)] if lod>2 else [(18.,ZF+.8),(21.8,ZF+.8),(21.8,ZF+8.2),(20.9,ZF+9.2),(16.6,ZF+9.8),(16.6,ZF+16)],tol=nn(1.,1.,1.,1.))
 with part('block'):plate('h',CH,rounded([(-16,-19),(16,-19),(16,19),(-16,19)],[3.5]*4,nn(3,1,1,1)),22.8,Fr((1,11.4,ZF+31),(1,0,0),(0,0,1)),nn(1.,.8,0,0),tol=.4)
 with part('port_front',2):turn('p',CH,[(11.2,10),(11.2,17),(10.4,17.8),(7.,17.8)],FY(1,ZP),tol=nn(1.,1.,1.,.5))
 with part('port_left',2):turn('p',CH,[(11.2,12),(11.2,19.4),(10.4,20.2),(7.,20.2)],FX,tol=1.7)
 with part('disc'):
  F_=FY(1,ZP)
  hexa(CH,F_,19.6,nn(17.6,17.6,17.6,10.),27.,holes=1.6)
 # elbow: white spacer, collar, square forged corner with a raised frame, collar of the hose end
 with part('spacer',1):turn('s','nylon',[(8.,20.1),(9.8,20.1),(9.8,22.5),(8.,22.5)],FX,tol=1.7)
 with part('elbow'):
  if lod<3:turn('a',CH,[(8.,22.4),(10.6,22.4),(10.6,25.6),(9.4,26.7)],FX,tol=nn(1.7,1.,1.,.6));L=rounded([(-9.8,-9.5),(9.8,-9.5),(9.8,9.5),(-9.8,9.5)],[7.5,2.,2.,2.],nn(3,2,1,1));L=L if lod<3 else square([(-9.8,-9.5),(22,-9.5),(22,9.5),(9.8,28),(-9.8,28)]);plate('b',CH,L,17.,Fr((EX,8.5,ZP),(1,0,0),(0,0,1)),nn(1.2,.8,0,0),tol=.3)
  if lod<1:
   o,h=rr(14.4,13.6,2.2,2),rr(11.4,10.6,1.2,2)[::-1]
   for s_ in(-1,1):plate(f'f{s_}',CH,o,.9,Fr((EX+.2,s_*8.4,ZP),(-s_,0,0),(0,0,1)),.35,[h])
  if lod<3:turn('c',CH,[(9.4,ZP+9.2),(9.4,ZP+12.6)],Fr((EX,0,0),(1,0,0),(0,1,0)),tol=1.7)
 HA=[(-33,60,48.5,26.),(-24,59.4,45.6,26.4),(-12,57,39.6,26.4),(2,54.8,35.4,26.4),(13,52.6,31.4,26.4),(18.5,51,30.6,26.2),(24,48.6,29.4,24.6),(33,44.8,26.,22.6),(39.5,42.2,22.,22.),(46,39.4,21.4,21.6),(53,36.8,19.8,21.2),(61,33.8,18.4,20.8),(67,31.6,14.2,20.5),(74,28.8,12.8,20.2),(82,25.2,12.,19.6),(89,21.4,10.,19.),(96,17.,8.2,18.),(103,12.,5.6,16.6),(109,6.4,1.,14.),(113.4,-.6,-3.2,9.)]
 channel('handle','oxide',HA,((0,1,2,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19),(0,2,4,5,7,9,11,13,15,17,19),(0,3,7,11,15,19),(0,11,16,19)))
 LE=[(-36.4,55.,49.,29.),(-34.6,63.,47.6,30.),(-31.5,68.4,46.8,30.2),(-25.5,72.4,47.,30.2),(-16,73.6,47.6,30.2),(-4,74.,46.8,30.2),(8,73.8,46.4,30.2),(14.5,73.2,48.2,30.),(19.5,72.6,52.8,29.),(26,72.2,57.4,26.6),(34,72.,60.2,24.2),(44,72.2,61.2,22.8),(60,72.8,61.4,21.8),(78,73.4,61.4,21.),(92,73.8,61.8,20.),(101,74.,64.6,18.),(107,74.1,69.,14.6),(110.4,74.1,72.2,10.4)]
 channel('lever',CH,LE,((0,1,2,3,5,7,8,9,10,11,12,13,14,15,16,17),(0,1,3,5,7,9,11,13,15,17),(0,2,7,10,15,17),(0,3,8,13,17)),back=True)
 for s in(-1,1):
  rivet(f'lever_rivet{s}',Fr((-29.,s*nn(15.,15.,14.6),ZF+56.4),(1,0,0),(0,0,-s)),3.4,2.2,CH)
  for i,(x,z) in enumerate(((-12,43.6),(12,37.4))):rivet(f'handle_rivet{i}{s}',Fr((x,s*nn(13.1,13.1,12.6),ZF+z),(1,0,0),(0,0,-s)),3.2,2.,CH)
 # ring pin: one steel wire, its straight leg goes through lever and handle, the rest is wound into the ring
 PX,PZ,CY,RR=6.,ZF+50.4,-34.5,17.6;t=np.linspace(0,2*pi*1.12,nn(25,15,9,6));C_=np.array([(PX+3.1*a/(2*pi),CY-RR*sin(a),PZ+RR-RR*cos(a)) for a in t]);L_=np.vstack([[(PX,22,PZ)],[(PX,-10,PZ)] if lod<2 else np.zeros((0,3)),C_])
 with part('pin'):q=np.linspace(0,2*pi,nn(6,5,4,4));along('p','wire',np.stack([1.45*np.cos(q),1.45*np.sin(q)],1),L_,(1,0,0),tol=.001,least=(len(L_),len(q)))
 # nylon chain that keeps the pin: an eye on the ring, a cord, a button pushed through the slot of the handle
 e=A(33.,-11.2,ZF+36.4);a_=.95;o=A(PX+3.1*a_/(2*pi),CY-RR*sin(a_),PZ+RR-RR*cos(a_));v=A(0,sin(a_),cos(a_));K=smooth([o-v*2.4,(8,-51.5,PZ-1),(15,-45,PZ-14),(27,-33,PZ-19),(33,-19,ZF+36.4)],nn(4,3,2,2))
 with part('chain',1):q=np.linspace(0,2*pi,4);along('c','nylonblack',np.stack([.75*np.cos(q),.75*np.sin(q)],1),K,(1,0,0),tol=nn(.3,.6,1.,1.),least=(4,len(q)))
 with part('chain_eye',1): # goes round the wire of the ring
  q=np.linspace(0,2*pi,nn(5,5,4));t=np.linspace(0,2*pi,nn(11,9,6,7));u=A(1.,0,0);sheet('r','nylonblack',np.array([[o+(2.4+.75*cos(b))*(cos(a)*u+sin(a)*v)+.75*sin(b)*np.cross(u,v) for a in t] for b in q]),tol=.001,least=(len(q),len(t)),grain='u')
 with part('chain_plug',1):turn('b','nylonblack',[(5.1,-.2),(5.1,.6),(1.3,1.2),(1.1,8),(0,8)],Fr(e,(1,0,0),(0,0,1)),tol=nn(1.6,1.,.4,.4))
 # pull seal: yellow cord through the ring and round the handle, pulled tight through its flag
 M_=np.array([(-6.3,-22,PZ+11.2),(7,-25,PZ+7.6),(15,-20,ZF+45),(25,-14.6,ZF+31),(29,-8,ZF+25.6),(29,8,ZF+25.6),(28,14,ZF+32),(27.6,13.6,ZF+47),(27,4,ZF+50.6),(24,-12,ZF+50.8),(15,-21.5,ZF+55.6),(7,-26.6,PZ+9.3)]);M_=M_ if lod<2 else M_[[0,1,3,4,5,7,9,11]];M_=smooth(np.vstack([M_,M_[:1]]),nn(2,1,1,1))
 with part('seal',2,orient=True):q=np.linspace(0,2*pi,4);along('s','seal',np.stack([.85*np.cos(q),.85*np.sin(q)],1),M_,(.2,.3,.93),caps=True,tol=nn(.001,.001,.5,.5),least=(nn(len(M_),len(M_),6,6),len(q)))
 with part('flag',3): # one end tapers to the cord and carries the round lock
  F_=Fr((-14,-21.4 if lod<3 else -15.2,PZ+26),(.89,0,.46),(-.46,0,.89));plate('f','seal',np.array([(-1.6,-17),(1.6,-17),(8.5,-8.5),(8.5,15.4),(7,17),(-7,17),(-8.5,15.4),(-8.5,-8.5),(-1.6,-17)]) if lod<2 else np.array([(-1.6,-17),(1.6,-17),(8.5,-8.5),(8.5,17),(-8.5,17),(-8.5,-8.5),(-1.6,-17)]) if lod<3 else box(17,27,0,3.5),1.2 if lod<3 else 7.4,F_,nn(.25,0,0,0),dens=1.6)
  if lod<1:turn('n','seal',[(3.1,1.),(3.1,1.9),(2.2,1.9),(1.5,1.3),(0,1.3)],Fr(F_(0,-8.2,0),F_.x,F_.y),tol=.8)
HOSE=smooth([(EX,0,552),(EX,0,575),(-43,0,594),(-58,0,607),(-80,0,611.8),(-108,0,602),(-132,0,574),(-150,0,528),(-162,0,480),(-167.2,0,440),(-168,0,410)],4)
def hose():
 with part('hose'):HP=np.vstack([(EX,0,nn(552,552,552,524)),(EX,0,571.5),HOSE[6:-3],(-168,0,428),(-168,0,395)]);tube('h','hose',nn(8.6,8.7,8.9,9.6),HP if lod<3 else [(EX,0,560),(EX-1.4,0,592),(-72,0,614),(-116,0,603),(-157,0,520),(-168,0,395)],(0,1,0),12,(1,2,2,3),tol=nn(1.7,1.2,1.4,.1))
 E_=Fr((EX,0,0),(1,0,0),(0,1,0))
 with part('nut',2):hexa(CH,E_,22.,ZP+12.4,ZP+26.6,end=11.)
 with part('crimp_a',3):rev('f','steel',[(10.,ZP+26.4),(11.7,ZP+26.4),(11.7,ZP+30),(11.,ZP+31),(11.7,ZP+32),(11.7,565),(11.,566.8),(8.4,566.8)] if lod<3 else [(12.4,524),(12.4,566.8)],16,(1,2,2,4),E_,tol=nn(.6,.6,.6,.1),m0=nn(0,0,0,1));lid_('u','steel',12.4,524,16,(1,2,2,4),E_) if lod>2 else None
def horn():
 "Open rubber sleeve as grip (used Amerex 330) and the game's flared oval horn, built like the photographed Boyce: riveted collar, plain taper, thick band round the mouth."
 k=lambda z:float(np.clip((322-z)/283,0,1));ov=lambda z:(1.,1.+.60*k(z)**.8,-168-1.*k(z)) # r is the half width in x
 G=Fr((-168,0,0),(1,0,0),(0,1,0))
 with part('grip',orient=False):
  rev('g','grip',[(19.5,319),(19.5,410),(18.5,411),(15.6,411)] if lod<3 else [(19.5,319),(19.5,411)],24,(1,2,3,4),G,tol=nn(1.,.8,1.2,.1));rev('i','horn_in',[(15.6,411),(15.6,396),(6.,396)],24,(1,2,3,4),G,tol=.2) if lod<3 else lid_('t','horn_in',19.5,411,24,(1,2,3,4),G)
 O=[(18.9,322.6),(22.1,322.6),(22.9,321.4),(23.2,270.),(21.4,269.4),(21.8,262),(36.4,62.8),(37.8,61.8),(38.9,34),(39.5,30),(37.8,27.8)];I_=[(35.2,28.6),(34.2,42),(20.2,262)]
 with part('horn'):
  s=(1,2,4,4);rev('o','horn',O,32,s,oval=ov,tol=nn(1.,.8,1.1)) if lod<3 else [rev('o','horn',q,32,s,oval=ov,tol=.1,m0=m) for m,q in((0,O[:2]),(1,[O[1],O[4]]),(3,[O[4],O[6]]),(5,[O[6],O[10]]))];rev('lip','horn',[O[-1],I_[0]],32,s,oval=ov) if lod<3 else None;rev('in','horn_in',I_ if lod<3 else [O[10],I_[-1]],32,s,oval=ov,tol=nn(1.2,1.2,1.2,4.));lid_('deep','horn_in',20.2,262,32,s,oval=ov)
 rivet('horn_rivet',Fr((-168.1,-23.2*ov(298)[1]*.985,298),(1,0,0),(0,0,1)),3.6,1.3,'steel')
TAG=[(41,464.6),(58,461.6),(80,447),(100,419),(110,389),(112.5,358)]
def tag():
 "Inspection card on a wire: lies over the shoulder at the right front, its foot on the band."
 az=radians(-38);d=A(cos(az),sin(az),0);s=A(-sin(az),cos(az),0);P=smooth([d*r+A(0,0,z) for r,z in TAG],3);P=P[thin(P[:,None],TOL[lod]*nn(1.6,1.2,1.9,1.6))]
 if lod>2:P[-1]=P[-1]-d*4.3 # reaches the flat of the thinned bottle
 # a stock tag: 2-5/8 by 5-1/4 in, its two upper corners cut off beside the eyelet
 l=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))])
 if lod<3:
  j=int(np.searchsorted(l,12.));P=np.insert(P,j,[np.array([np.interp(12.,l,P[:,k]) for k in range(3)])],0);l=np.insert(l,j,12.)
 w=np.interp(l,[0,12.],[21.5,33.5]);T_=np.gradient(P,axis=0);T_/=np.linalg.norm(T_,axis=1)[:,None];n=np.cross(s,T_);n*=np.sign(n[:,2:]+1e-9);S_=lambda u,h:P+u[:,None]*s+h*n
 with part('tag'):sheet('card','tag',np.stack([S_(-w,0),S_(w,0),S_(w,.6),S_(-w,.6),S_(-w,0)],1),tol=.001,least=(len(P),5),dens=1.2);[poly(nm,'tag',np.array([S_(-w,0)[i],S_(w,0)[i],S_(w,.6)[i],S_(-w,.6)[i]])[::o],np.array([(-w[i],0),(w[i],0),(w[i],.6),(-w[i],.6)])[::o]) for nm,i,o in(('top',0,-1),('foot',-1,1))]
 t=np.linspace(0,2*pi,13)[::nn(1,1,2,4)];q=np.linspace(0,2*pi,4)
 with part('tie',2):kt=nn(22.4,23.4,23.4);P_=np.array([[A((kt+.8*cos(b))*cos(a),(kt+.8*cos(b))*sin(a),479.6+.8*sin(b)) for a in t] for b in q]);sheet('w','wire',P_,tol=.001,least=(4,len(t)),grain='u')
 with part('tie_link',2):tube('l','wire',.8,[d*nn(22.4,23.4,23.4)+A(0,0,479.6),d*34+A(0,0,476.6),d*46+A(0,0,469.4),d*49.4+A(0,0,463.8)],s,3,(1,1,1,1),tol=.6)
def model():bottle();valve();hose();horn();tag()
