"""Wall sharps container of the ward's exam corner. Not in the original game: an earlier addition kept in place and look (red bin, pale hood, lock at the right). Millimetres, z 0 at the bin's foot, wall at y 84, front -y.
After the photographed Kendall Sharps-A-Gator 31353603, 5 quarts: red tub, frosted lid frame, hood with two rounded cheeks, drop tray with print, folded-up closing flap, wire wall holder with slotted strip and lock box."""
exec(compile((K/'steel_file.py').read_text(encoding='utf8'),'steel_file.py','exec'))
M0='Body';RED='red';FR_='frost';WR='wire';ST='strip'
PIECE=1100. # each wire is one strip of texture, so every level carries the same paint
nn=lambda *v:v[min(lod,len(v)-1)]
WY=84.;ZF,ZH=176.,292. # wall, top of the lid frame, top of the hood
def flat(name,kind,fr,L,z=0,dens=1.,mat=M0,holes=()):q=np.asarray(L,float);poly(name,kind,fr(q[:,0],q[:,1],z),q,[(fr(np.asarray(h)[:,0],np.asarray(h)[:,1],z),np.asarray(h)) for h in holes],mat=mat,dens=dens)
def soft(P,R):
 "Path through corner points with round bends."
 P=np.asarray(P,float);o=[P[0]];n=(4,4,3,1)[lod]
 for a,b,c in zip(P,P[1:],P[2:]):
  if n<1:o.append(b);continue
  u,v=unit(a-b),unit(c-b);w=np.arccos(np.clip(u@v,-1,1));t=min(R/np.tan(w/2),.48*np.linalg.norm(a-b),.48*np.linalg.norm(c-b));o+=[b+u*t*(1-s)**2+v*t*s**2 for s in np.linspace(0,1,n+1)]
 return np.array(o+[P[-1]])
def frames(P,x0):
 P=np.asarray(P,float);T=[unit(P[min(i+1,len(P)-1)]-P[max(i-1,0)]) for i in range(len(P))];o=[unit(np.array(x0,float)-T[0]*(np.array(x0,float)@T[0]))]
 for t in T[1:]:o.append(unit(o[-1]-t*(o[-1]@t)))
 return np.array(o)
def wire(name,P,x0,r=2.6,caps=True):
 P=soft(P,(13.,13.,13.,6.6)[lod]);r=r*(1.,1.,1.,1.2)[lod];along(name,WR,circle(r,0,0,8),P,frames(P,x0),tol=(.7,.5,.5,.4)[lod],least=(2,nn(9,9,5,5)),caps=caps)
def band(name,kind,L,t,x0,x1,mat,dens=1.):
 "Moulded sheet of thickness t, closed all round: line L (y, z) runs along x; left of the line is the outer face."
 L=np.asarray(L,float);d=np.gradient(L,axis=0);m=np.stack([-d[:,1],d[:,0]],1);m/=np.linalg.norm(m,axis=1)[:,None]
 S=np.concatenate([L,(L-m*t)[::-1],L[:1]]);area=(S[:-1,0]*S[1:,1]-S[1:,0]*S[:-1,1]).sum();S=S if area>0 else S[::-1]
 along(name,kind,S,[(x0,0,0),(x1,0,0)],(0,1,0),tol=(.05,.5,.6,.6)[lod],least=(2,5),caps=True,mat=mat,dens=dens)
def tub():
 P=lambda z:rr(285+33*z/160,118+22*z/160,20+3*z/160,5)
 with part('tub',orient=False):
  R=[(inset(P(0),11),0),(inset(P(1),5.2),1.6),(inset(P(5),1.4),5.6),(P(11),11),(P(160),160)] if lod<1 else [(inset(P(0),11),0),(inset(P(5),1.4),5.6),(P(11),11),(P(160),160)] if lod<2 else [(inset(P(0),11),0),(P(9),9),(P(160),160)] if lod<3 else [(inset(P(0),11),0),(P(8),8),(P(160),160)]
  R+=[(inset(P(160),2),160),(inset(P(112),2),112)][lod>2:] # inside of the wall down to what lies in the bin
  c=loops('wall',RED,R,W,tol=(.4,.4,.5,.6)[lod],least=(len(R),(9,9,7,5)[lod]));q=R[0][0][c[:-1]];flat('floor','redfloor',Fr((0,0,0),(-1,0,0),(0,1,0)),(q*[-1,1])[::-1],0,dens=.5)
 if True: # what lies inside, seen through the opening
  with part('fill',3,face=(0,0,1)):flat('fill_top','fill',W,inset(P(112),2)[c[:-1]],112,dens=1.)
def lid():
 F=lambda d,h=0:rr(330-2*d,152-2*d,max(26-d,2),6);H=None
 with part('frame',orient=False):
  R=[(F(7),154),(F(1.6),154),(F(0),155.4),(F(0),168.4),(F(.8),170.6),(F(2.8),172.),(F(8.4),173.6)] if lod<1 else [(F(7),154),(F(0),154),(F(0),169),(F(2.8),172),(F(8.4),173.6)] if lod<2 else [(F(7),154),(F(0),154),(F(0),170),(F(8.4),173.6)]
  c=loops('skirt',FR_,R,W,mat='Clear',tol=(.4,.4,.4,1.)[lod],least=(len(R),5));q=R[-1][0];hole=box(246,124)
  flat('deck',FR_,W,q[c[:-1]],173.6,mat='Clear',holes=[hole[:-1]])
def clips():
 "Snap clips of the lid frame, two at the front and two behind: a tongue below the skirt that grips the bin's rim."
 if lod>2:return
 for i,(x,s) in enumerate(((-118,-1),(118,-1),(-118,1),(118,1))):
  with part(f'clip{i}',2):plate('c',FR_,rr(30,13,3,nn(3,2,1)),2.4,Fr((x,s*74.9,152.6),(-s,0,0),(0,0,1)),.5 if lod<1 else 0,mat='Clear')
PF=[(63,173.6),(62.4,200),(60,262),(56.4,277),(48,287.4),(36,291.6),(8,292),(-14,287.6),(-33,276),(-48,258),(-58,234),(-64,205),(-66,173.6)]
def fine(P,k=2):
 "The same line with softly placed points in between."
 P=np.asarray(P,float);Q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]);o=[]
 for a,b,c,d in zip(Q,Q[1:],Q[2:],Q[3:]):o+=[.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3) for t in np.arange(k)/k]
 return np.array(o+[P[-1]])
def dome(n):
 "Outline of a cheek seen from the side."
 P=np.array(PF,float)
 return fine(P) if lod<3 else P
def hood():
 P=dome(lod);mid=np.array([0,173.6])
 for i,s in enumerate((-1,1)):
  with part(f'cheek{i}',orient=False):
   f=Fr((0,0,0),(0,s,0),(0,0,1)) # c runs outward
   L=lambda k,up=0:np.concatenate([(P-mid)*[k,k]+mid,((P-mid)*[k,k]+mid)[:1]])*[s,1]
   R=[(L(1.),123.),(L(1.),143.),(L(.985),148.),(L(.955),150.4)] if lod<1 else [(L(1.),123.),(L(1.),145),(L(.955),150.4)] if lod<2 else [(L(1.),123.),(L(.955),150.4)]
   if s>0:R=[(q[::-1],c) for q,c in R]
   R=[(q[::-1],c) for q,c in R];loops('c','cheek',R,f,mat='Clear',tol=(.4,.4,.4,.45)[lod],corners=False,least=(len(R),4));q=R[-1][0][:-1];flat('side','cheek',f,q,R[-1][1],mat='Clear')
   q=R[0][0][:-1];flat('inner','cheek',Fr((s*123.,0,0),(0,-s,0),(0,0,1)),(q*[-1,1])[::-1],0,mat='Clear',dens=.6)
 with part('back',orient=False):band('b',FR_,(fine(PF) if lod<3 else np.array(PF,float))[:(13,13,13,7)[lod]][::-1],1.8,-123,123,'Clear')
 with part('sill',3,orient=False):band('s',FR_,[(-61.5,196),(-65.2,196),(-66,173.6)] if lod<2 else [(-65.2,196),(-66,173.6)],1.8,-123,123,'Clear')
 if lod<3:
  for i in range(4):
   with part(f'rib{i}',2):plate('r',FR_,box(1.8,26),5.,Fr((-84+i*56,-60.6,186.6),(1,0,0),(0,0,1)).at(0,0,-3.),.3 if lod<1 else 0,mat='Clear')
def drop():
 "Drop tray: printed lip, drum below it, side walls, pins and two finger tabs."
 L=[(-31,267),(-34.6,268),(-53.4,238.4),(-52.6,235.8),(-57.6,222),(-57.4,208),(-50.6,194),(-37.6,184.4),(-20,180.4),(2,182.2),(22,190.6),(36,204.6),(42,222)]
 with part('tray',orient=False):
  w=(120,120,120,123.1)[lod]
  if True:band('lip','lip',L[1:3],1.8,-w,w,'Clear',1.6);band('drum','drum',fine(L[2:]),1.8,-w,w,'Clear')
 if lod<3:
  q=fine(L[2:],1+(lod<1))
  for i,s in enumerate((-1,1)):
   for j in(-1,1):
    with part(f'end{i}{j+1}',2,face=(j,0,0)):e=q*[1,1];flat('e',FR_,Fr((s*120.+j*.9,0,0),(0,j,0),(0,0,1)),(e*[j,1])[::-1 if j>0 else 1],0,mat='Clear',dens=.7)
   if lod<3:
    with part(f'pin{i}',2):plate('p',FR_,circle(5,0,0,nn(14,8,6)),3.4,Fr((s*119.6,-8,228),(0,s,0),(0,0,1)),.5 if lod<1 else 0,mat='Clear')
  d=unit(np.array(L[2],float)-np.array(L[1],float))
  for i,x in enumerate((-72,72)): # finger tabs under the lip
   with part(f'tab{i}',2):f=Fr((x,-53.2+d[0]*3.2,238.+d[1]*3.2),(1,0,0),(0,-d[0],-d[1]));plate('t',FR_,rr(58,8.6,2.4,nn(3,1)),2.,f.at(0,0,-1.4),.5 if lod<1 else 0,mat='Clear')
def flap():
 "Closing flap, folded up and leaning back; three hooked tabs along its free edge, a live hinge at its foot."
 n=7;t=np.linspace(0,1,n);L=np.stack([57.2-.8*(lod>2)+(14+.8*(lod>2))*t+4*np.sin(pi*t),(278.4,278.4,277.4,274.5)[lod]+(77.4,77.4,78.4,81.3)[lod]*t],1)
 with part('flap',orient=False):band('f','flap',L[::-1],1.6,-118,118,'Clear')
 if lod<3:
  for i,x in enumerate((-96,0,96)):
   with part(f'snap{i}',2):f=Fr((x,71.,351.),(1,0,0),(0,.1,.995));plate('s',FR_,rr(17,9.4,2,nn(2,1)),5.,f.at(0,0,(-.8,-.2,-.2)[lod]),.6 if lod<1 else 0,mat='Clear')
def holder():
 a=nn(1,1,0,0)
 with part('upper'):wire('w',[(-154,78.2,104),(-154,78.2,240),(-152,54,300.4),(160,54,300.4),(162,72,240),(172,70,166)],(1,0,0))
 with part('lower'):wire('w',[(-136,78.2,108),(-161,72,92),(-161,56,28),(-161,-84,28),(-146,-84,64),(146,-84,64),(161,-84,28),(161,56,28),(161,72,92),(136,78.2,108)],(0,0,1))
 if lod<3:
  for i,x in enumerate((-139,139)):
   with part(f'weld{i}',2):turn('d','weld',[(4.4,-.4),(4.2,1.2),(2.8,2.6),(.9,3.2)],Fr((x,79.6,107),(1,0,0),(0,0,1)),nn(12,8,5))
 fr=Fr((0,WY,116),(1,0,0),(0,0,1))
 if True:
  hs=[np.array([(s*90+(16 if cos(t)>0 else -16)+3.1*cos(t),3.1*sin(t)) for t in np.linspace(0,2*pi,17)[:-1]+.01]) for s in(-1,1)] if lod<1 else [] # two slots for the wall screws
  with part('strip',3):plate('p',ST,rr(330,28,14,6),3.6,fr,.5 if lod<1 else 0,holes=[h[::-1] for h in hs] if lod<1 else [])
 if lod<3:
  for i,x in enumerate((-88.9,88.9)): # two no. 10 screws with washers, 7 in apart as in the mounting sheet of such holders
   with part(f'wall_washer{i}',2,share='wall_washer'):turn('w','zinc',[(6.35,-.1),(6.35,1.),(6.1,1.2),(4.2,1.2)] if lod<1 else [(6.35,-.1),(6.2,1.2),(4.2,1.2)],fr.at(x,0,3.6),nn(16,10,8));lod<1 and flat('back','zinc',Fr((x,WY-3.5,116),(-1,0,0),(0,0,1)),circle(6.2,0,0,16)[:-1])
   screw(f'wall_screw{i}',fr.at(x,0,4.8,35),5.,2.8)
 # hinge plate and lock box on the right
 with part('hinge'):plate('h',ST,box(72,84) if lod>0 else rr(72,84,5,3),2.4,Fr((171,76.8,136),(1,0,0),(0,0,1)),.4 if lod<1 else 0)
 B=Fr((198,74.8,148),(1,0,0),(0,0,1))
 with part('box'):plate('b',ST,rr(46,40,2.4,nn(3,1)) if lod<2 else box(46,40),30.,B,1.2 if lod<1 else 0)
 if True:
  with part('lock_rim',3):turn('r','chrome',[(9.8,-.2),(9.8,4.4),(9.,5.4),(7.4,5.4)] if lod<1 else [(9.8,-.2),(9.2,5.4),(7.4,5.4)],B.at(1,5,30),nn(24,16,7,6))
  with part('lock_face',3,face=(0,-1,0)):flat('k','lockface',B.at(1,5,30.,10),circle(7.6,0,0,nn(24,12,7,6))[:-1],5.2 if lod<1 else 5.4,dens=2.4)
 if lod<3:
  for i,(x,z) in enumerate(((161,170),(161,104))):rivet(f'lock_rivet{i}',Fr((x,74.4,z),(1,0,0),(0,0,1)),3.6,1.6,ST,2)
def labels():
 z=lambda v:-(59+11*v/160.);t=unit(np.array([0,z(160)-z(0),160.]));f=Fr((-14,z(80)-.16,80),(1,0,0),t)
 with part('label',3,face=f.z):flat('label_top','label',f,rr(126,80,2,1)[:-1] if lod<1 else box(126,80)[:-1],0,dens=2.2)
def model():tub();lid();clips();hood();drop();flap();holder();labels()
