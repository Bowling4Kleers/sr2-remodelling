"""Dull grey brown steel with the old picture's own shading: cool grey at the top, a brown rusty field under the bearing block, orange chips, a rust band at the foot. Thick dark wire rope with rust fields. See guide/paint.md."""
from painter import *
ga=lambda a,b:np.exp(-(a/b)**2)
def full(p,c):return np.broadcast_to(np.array(c,'f'),(*p.shape,3)).copy()
def soft(seed,u,v):
 "Soft random field, u and v already divided by the size wanted."
 t=cv.GaussianBlur(np.random.default_rng(seed).standard_normal((512,512),dtype='f'),(0,0),1.1);t/=t.std();return cv.remap(t,np.float32((u*2+256)%510),np.float32((v*2+256)%510),cv.INTER_LINEAR)
def grain(p,seed,mm):
 "Laid out by real position so it runs on from piece to piece."
 o=np.zeros(p.shape,'f')
 for ax in range(3):a,b=[(p.y,p.z),(p.x,p.z),(p.x,p.y)][ax];o+=np.abs(p.N[...,ax])*soft(seed,a/mm,b/mm)
 return o
def folds(p,H):
 "Relief of a height field in millimetres."
 gy,gx=np.gradient(cv.GaussianBlur(H.astype('f'),(0,0),.7));return np.stack([-gx,gy],-1)*p.s
def rust(p,G2,G3,G4):
 a=n(p.S('Metal049B','Roughness',2.,31));c=full(p,(88,64,52))*(1+.05*a+.06*G3+.04*G4)[...,None];c=mix(c,.5*step(G2+.5*G3,.2,1.5),(106,74,55));return mix(c,.5*step(-G2+.5*G4,.2,1.6),(66,48,42)),.80+.04*G3+.02*a
# tones of the plate face read from the old picture: rows from z 1150 down to 40, columns x -560 to 560
ZT=[1150,1000,850,700,550,400,250,120,40];XT=[-560,-380,-190,0,190,380,560]
TT=np.array([[(89,88,89),(95,92,93),(95,91,89),(92,90,89),(87,86,86),(88,84,83),(96,92,91)],[(86,83,83),(90,88,86),(98,91,86),(96,90,86),(98,93,90),(94,90,88),(100,95,93)],[(82,79,77),(94,87,82),(94,81,72),(90,79,70),(95,86,80),(97,90,87),(100,93,89)],[(88,82,78),(92,83,76),(94,81,71),(97,85,75),(87,74,65),(93,85,81),(90,85,82)],[(87,83,79),(89,81,75),(101,84,70),(98,80,66),(84,68,57),(90,82,76),(86,79,76)],[(86,83,79),(82,75,69),(90,68,49),(86,65,46),(87,66,48),(88,76,66),(84,79,76)],[(82,77,75),(75,70,66),(77,65,55),(81,66,53),(85,67,53),(85,75,68),(87,81,78)],[(94,80,73),(88,78,71),(88,77,67),(95,80,66),(89,76,66),(91,76,70),(100,85,81)],[(110,94,82),(108,89,77),(102,92,84),(118,102,86),(100,81,76),(101,90,83),(109,91,87)]],'f')
def tone(p):
 u=np.interp(p.x,XT,range(7)).astype('f');v=np.interp(-p.z,[-z for z in ZT],range(9)).astype('f');return np.dstack([cv.remap(TT[...,i].copy(),u,v,cv.INTER_LINEAR) for i in range(3)])
def metal(p,w,base,k=1.,rusty=0.,sd=0,lift=1.):
 "Old rolled steel: base may be a tone field. Fine mill grain, soft knocks, no stone like relief."
 a=n(p.S('Plastic012A','Roughness',3.,7));b=n(p.S('SurfaceImperfections008',k=1.6,i=5));c=(base if isinstance(base,np.ndarray) else full(p,base))*(1+.02*a+.015*b)[...,None];r=.50+.035*a+.035*b;m=np.full(p.shape,.55,'f');h=.5+.01*a;s=p.slope('Plastic004',3.,6.,7)+folds(p,1.3*grain(p,61+sd,170)+.3*grain(p,63+sd,50))
 if not w:return c,r,m,h,s
 p.ao=np.maximum(p.ao,.5);G0,G1,G2,G3,G4=[grain(p,i+sd,g) for i,g in((71,420),(72,130),(73,38),(74,12),(75,4.5))];c=c*(1+.045*G0+.05*G1+.03*G2)[...,None]
 st=soft(81+sd,(p.x+p.y)/34,p.z/520)+.5*soft(82+sd,(p.x+p.y)/11,p.z/300);up=np.abs(p.N[...,2])<.5;c=mix(c,.22*up*step(st,.5,1.9),(62,54,47));c=mix(c,.18*up*step(-st,.6,1.9),(118,112,106)) # runs down the plate
 foot=ga(np.maximum(p.z-20,0),70);e=.60*G1+.52*G2+.42*G3+.30*G4+.6*p.crease+.45*foot+rusty;q=step(e,1.62,1.95);halo=step(e,.85,1.7)*(1-q);c=mix(c,.30*halo,(98,72,54));rc,rr=rust(p,G2,G3,G4);c=c*(1-.85*q)[...,None]+rc*(.85*q)[...,None];r=r*(1-q)+rr*q;m=m*(1-.9*q);s=s+folds(p,-.35*cv.GaussianBlur(q,(0,0),1.2))+.5*q[...,None]*p.slope('Metal049B',2.,9.,31)
 ch=step(soft(91+sd,(p.x+.7*p.y)/9,p.z/12)+.5*G1,2.5,2.75);c=mix(c,.6*ch,(140,86,54));r=r+.15*ch;m=m*(1-ch) # bright orange chips as in the old picture
 z=step(.9*p.crest+.4*G2+.4*G3,.75,1.5);c=mix(c,.42*z*(1-q),(134,129,123));r=r-.10*z*(1-q)
 sc=step(p.S('Scratches003',i=5,k=1.6),.5,.95)*step(G1+.4*G2,.1,1.4);c=mix(c,.30*sc*(1-q),(136,131,125));o=dirt(p,soil(p),c*k,sat(np.clip(r,.28,.95)),sat(m),h,s,grime=(42,37,32),dust=(122,113,100));return (np.minimum(o[0]*lift,235).astype('f'),*o[1:])
def web(p,w):
 return metal(p,w,tone(p),rusty=.45*ga(np.hypot(p.x/300,(p.z-430)/190),1.),lift=1.12) if w else metal(p,w,tone(p))
def rim(p,w):return metal(p,w,(74,71,69),sd=100,lift=1.0)
def pad(p,w):return metal(p,w,(106,90,77),rusty=.10,sd=200,lift=1.12)
def angle(p,w):return metal(p,w,(98,90,85),sd=300,lift=1.12)
def wedge(p,w):return metal(p,w,(101,84,72),rusty=.15,sd=400,lift=1.12)
def rivet(p,w):return metal(p,w,(92,80,71),rusty=.25,sd=500,lift=1.1)
def grease(p,w):
 "Shaft end and holes: black old grease with dust on it."
 G2,G3,G4=grain(p,45,24),grain(p,46,9),grain(p,47,4);z=np.zeros(p.shape,'f');c=full(p,(50,44,39))*(1+.06*G3)[...,None];r=.46+.05*G3
 if not w:return c,r,z+.3,z+.5,folds(p,.25*G3)+p.slope('Plastic004',3.,8.,3)
 p.ao=np.maximum(p.ao,.4);c=mix(c,.45*step(G2+.6*G3,.1,1.4),(92,72,56));return c,sat(r+.2*step(G2,0,1.4)),z+.25,z+.5,folds(p,.25*G3+.2*G4)+p.slope('Plastic004',3.,8.,3)
def rope(p,w):
 "Six strands of wire, laid out from the place on the spiral: s runs along the rope, f round it."
 a=(np.arctan2(p.z-605,p.x)/(2*np.pi))%1.;T=(p.y+72.5*19/2)/72.5-a;i=np.round(T-.5+.0) if 'core' in p.key else np.float32(int(p.key.split('/t')[-1][:2]))
 q=T-i
 if 'core' not in p.key:q=(q+.5)%1.-.5 # the seam of the turn, where the angle jumps from 1 to 0
 else:i=np.floor(T+.5);q=T-i
 u=np.clip(2*q,-1,1).astype('f');far='core' in p.key;f=np.arcsin(np.clip(u*.97,-1,1));sa=((a+i)*5.).astype('f');g=6*f/(2*np.pi)*1.25-sa*6;w1=(2*(g-np.floor(g))-1).astype('f') # strand: -1 groove, 0 crest, 1 groove
 st=np.sqrt(np.maximum(1-w1*w1,0));wire=np.cos(26*f+3.4*w1+sa*2*np.pi*3);v=step(np.abs(u),.80,1.);G0,G1,G2,G3,G4=[grain(p,k_,g_) for k_,g_ in((21,420),(22,150),(23,42),(24,13),(25,5))]
 c=full(p,(74,70,63))*(.66+.42*st+.085*wire+.03*G4)[...,None];r=.60+.03*G3-.05*st;m=np.full(p.shape,.45,'f');H=3.4*st+.5*wire*st;h=.5+.04*st;s=folds(p,H)+p.slope('Plastic004',3.,6.,7)
 c=mix(c,.78*v,(38,35,31));c=mix(c,.55*step(-st,-.42,-.05),(44,40,35))
 if far:rd=np.sqrt(np.maximum(1-(.96*u)**2,0));c=c*(.42+.66*rd)[...,None];s=s+np.clip(folds(p,30*rd),-1.1,1.1) # the smooth far drum gets the turns painted: round relief and dark valleys
 if not w:return c,r,m,h,s
 p.ao=np.full(p.shape,.93,'f')*(1-.25*v) if far else np.maximum(p.ao,.55);band=ga(((p.y+290)%661-330)/150,1.);q=step(.55*band+.5*G1+.45*G2+.4*G3+.25*G4,.55,1.75);rc=full(p,(82,66,53))*(.72+.36*st+.05*wire+.05*G3)[...,None];c=mix(c*(1-.70*q)[...,None]+rc*(.70*q)[...,None],.5*v,(38,34,30));r=r+.20*q;m=m*(1-.8*q)
 k=step(st+.3*G2+.3*wire,1.05,1.6)*(1-q);c=mix(c,.35*k,(134,128,118));r=r-.10*k;c=mix(c,.35*step(G1+.5*G2,.7,1.9)*(1-st),(30,27,24))
 o=dirt(p,soil(p),c,sat(np.clip(r,.3,.95)),sat(m),h,s,grime=(38,34,30),dust=(118,108,94));return (np.minimum(o[0]*1.1,235).astype('f'),*o[1:])
core=rope
if __name__=='__main__':run(globals())
