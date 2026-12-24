"""Weathered creosote pole with long drying cracks, spur cuts and old staples, greyer crossarms, brown glazed insulators, dull rusty zinc on all steel, pale cast concrete and grey gravel in the old model's tones. No numbers or names, because the pole stands along every road. See guide/paint.md."""
from painter import *
ga=lambda a,b:np.exp(-(a/b)**2)
def full(p,c):return np.broadcast_to(np.array(c,'f'),(*p.shape,3)).copy()
def soft(seed,u,v):
 "Soft random field, u and v already divided by the size wanted."
 t=cv.GaussianBlur(np.random.default_rng(seed).standard_normal((512,512),dtype='f'),(0,0),1.1,borderType=cv.BORDER_WRAP) if False else cv.GaussianBlur(np.tile(np.random.default_rng(seed).standard_normal((512,512),dtype='f'),(2,2)),(0,0),1.1)[256:768,256:768];t=t/t.std();return cv.remap(t,np.float32((u*2+256)%511),np.float32((v*2+256)%511),cv.INTER_LINEAR)
def grain(p,seed,mm):
 o=np.zeros(p.shape,'f')
 for ax in range(3):a,b=[(p.y,p.z),(p.x,p.z),(p.x,p.y)][ax];o+=np.abs(p.N[...,ax])*soft(seed,a/mm,b/mm)
 return o
def folds(p,H):
 "Relief of a height field in millimetres."
 gy,gx=np.gradient(cv.GaussianBlur(H.astype('f'),(0,0),.6));return np.stack([-gx,gy],-1)*p.s
YC=80.;Z0,Z1=880.,17875.
def round_(p):
 "Height, way round the trunk in mm (its seam lies at the front, under the cable guard) and radius."
 t=np.clip((p.z-Z0)/(Z1-Z0),0,1);r=250-60*t;f=np.arctan2(p.x-9*np.sin(np.pi*t),p.y-YC);return p.z,f*220,r
def wood(p,a,b,seed,tone,cracks=1.):
 "Old round or sawn softwood: a along the grain, b across. Color, relief height in mm, crack mask."
 q=b+13*soft(seed,a/1500,b/260)+5*soft(seed+1,a/420,b/110);g1=soft(seed+2,a/2600,q/34);g2=soft(seed+3,a/1100,q/12.);g3=soft(seed+4,a/420,q/5.);cl=soft(seed+6,a/700,b/150)
 c=np.array(tone,'f')*(1+.09*g1+.10*g2+.11*g3+.07*cl)[...,None];w=q+9*soft(seed+8,a/900,b/300)
 f=soft(seed+7,a/900,w/26.);k=ga(f-1.1,.15)*step(soft(seed+9,a/1300,b/90),-.7,.2)*cracks;k2=ga(soft(seed+10,a/330,w/13.)-1.0,.2)*step(soft(seed+11,a/500,b/60),-.3,.6)*cracks # long drying cracks and fine checks
 c=mix(c,.88*k,(17,13,10));c=mix(c,.6*k2,(25,20,15));lip=np.clip(ga(f-1.1,.38)*(k>0)-k,0,1);c=mix(c,.25*lip*cracks,(112,102,88));return c,.42*g1+.5*g2+.36*g3-3.2*k-1.1*k2+.3*lip,k
RD=2*np.pi*220
def around(b,f):
 "Runs a pattern on across the trunk's seam: near it, both ends of the way round are mixed half and half."
 k=.5*step(150-(RD/2-np.abs(b)),0,150);A_,B_=f(b),f(b-np.sign(b)*RD);return [a_*(1-(k[...,None] if a_.ndim>2 else k))+b_*(k[...,None] if a_.ndim>2 else k) for a_,b_ in zip(A_,B_)]
def lift(o,k):return (np.minimum(o[0]*k,235).astype('f'),*o[1:])
def finish(p,c,r,m,h,s,k,grime=(30,25,20),dust=(112,103,88)):
 q=soil(p);q.dust=.3*q.dust;return lift(dirt(p,q,c,sat(np.clip(r,.3,.97)),m,h,s,grime=grime,dust=dust),k)
def pole(p,w):
 a,b,R=round_(p);c,H,k=around(b,lambda q:wood(p,a,q,300,(74,62,49)));m=np.zeros(p.shape,'f');r=.86-.03*k
 KN=[(1650,120,24),(2380,-330,20),(3300,420,26),(4700,-150,28),(5600,300,24),(7100,-420,30),(8200,60,26),(9100,380,22),(10700,-260,28),(12000,200,26),(13100,-90,24),(15100,340,26),(16700,-300,24)]
 for a0,b0,e in KN:d=np.hypot((a-a0)/1.35,b-b0)+3*soft(17,a/30,b/30);c=mix(c,.7*step(e-d,-3,4),(34,26,20));c=mix(c,.35*ga(d-e*1.35,e*.4),(96,82,64));H=H+1.6*ga(d,e*.9)-.8*ga(d-e,4)
 s=folds(p,H);h=.5+.02*H
 if not w:return c,r,m,h,s
 p.ao=np.maximum(p.ao,.55);G0,G1,G2,G3=around(b,lambda v:[soft(i,v/g,a/(g*l)) for i,g,l in((31,300,6),(32,110,7),(33,42,5),(34,14,3))])
 c=mix(c,.42*step(G1+.5*G2+.5*G0,.1,2.),(104,95,82));c=mix(c,.40*step(-G1+.5*G2-.4*G0,.2,1.9),(36,29,23)) # sun grey and tar
 t=step(3300-a+500*G1+160*G2,0,1700);c=mix(c,.42*t,(35,27,21));r=r-.16*t*step(G2+.4*G3,-.2,1.);k=step(1300-a+110*G1+50*G2,0,330);c=mix(c,.4*k,(60,58,42)) # tar rising from the foot, damp
 rn=np.random.default_rng(5);H2=np.zeros(p.shape,'f')
 for sd in(-1,1): # cuts left by climbing spurs, two rows
  for z in np.arange(2100,14000,410):
   u,v=b-sd*250-rn.uniform(-45,45),a-z-rn.uniform(-90,90);q=ga(u+.25*v,5)*ga(v,26);c=mix(c,.55*q,(122,104,80));H2-=1.8*q
 for _ in range(130): # old staples and nail heads at reading height
  z,u,q=rn.uniform(1900,3300),rn.uniform(-560,560),rn.uniform(0,1);v=(a-z,b-u);d=np.hypot(*v) if q<.6 else np.maximum(np.abs(v[1])-7,0)+np.abs(v[0])*1.4;k=step(5.2-d,0,2.2) if q<.6 else step(3.4-d,0,2);c=mix(c,.85*k,(96,84,74) if q<.4 else (92,58,38));r=r-.15*k;H2+=.8*k;c=mix(c,.35*ga(v[1],4)*step(-v[0],0,8)*np.exp(-np.maximum(-v[0],0)/45),(58,36,24))
 for z,u0 in((17330,0),(16330,0),(14345,345),(14345,-345),(14540,345),(14540,-345),(5915,0),(9915,0),(13915,0),(16860,620),(15860,620)): # rust washed down below the steel
  e=np.maximum(z-a,0);c=mix(c,.46*ga(b-u0,30+.03*e)*step(z-a,0,20)*np.exp(-e/420)*step(soft(int(z)%97,b/9,a/700)+.6,-.4,1.2),(78,45,28))
 e=17875-a;c=mix(c,.4*ga(e,170)*(.8+.3*G2),(112,106,96))
 return finish(p,c,r,m,h,s+folds(p,H2),.86)
def arm(p,w):
 if p.key.startswith('molding'):a,b=p.z,p.x*.6-p.y*.9;sd=440;L=1e4;T=(104,92,74)
 else:
  up=p.z.mean()>16800;an=0. if up else np.radians(4.804);x0,y0,z0=(0,-201,17312.5) if up else (23.5,-200,16312.5);a=(p.x-x0)*np.cos(an)+(p.y-y0)*np.sin(an);v=-(p.x-x0)*np.sin(an)+(p.y-y0)*np.cos(an);h_=p.z-z0
  b=np.where(93.5-np.abs(v)<187.5-np.abs(h_),np.where(v<0,h_,562-h_),np.where(h_>0,281+v,-281-v));L=2500. if up else 2000.;sd=400 if up else 420;T=(92,79,64) if up else (84,70,55)
 c,H,k=wood(p,a,b,sd,T,.9);m=np.zeros(p.shape,'f');r=.87-.03*k;s=folds(p,H);h=.5+.02*H
 if not w:return c,r,m,h,s
 p.ao=np.maximum(p.ao,.55);G1,G2,G3=[grain(p,i,g) for i,g in((51,260),(52,80),(53,22))];tp=step(p.N[...,2],.4,.9);c=mix(c,.34*step(G1+.5*G2,.0,1.8)+.22*tp,(128,120,106));c=mix(c,.3*step(-G1+.5*G2,.3,1.9),(42,35,28))
 k=tp*step(G2+.7*G3,.7,1.4);c=mix(c,.6*k,(112,116,92));r=r+.05*k # lichen on top
 if L<1e4:
  e=L-np.abs(a);k=step(soft(sd+31,a/700,b/9.)-e/330,.65,1.2);c=mix(c,.8*k,(20,16,12));s=s+folds(p,-2.4*k);c=mix(c,.2*ga(e,90),(120,112,98))
  for u in(-1750,-1000,1000,1750,0):
   e=np.maximum(60-h_,0);q=.5*ga(np.abs(a-u)-(0 if u==0 else 26),22)*(v<-85)*np.exp(-e/150)*step(soft(61,a/8,p.z/400)+.6,-.4,1.2);c=mix(c,q,(80,46,28));c=mix(c,.4*step(soft(int(u)%31+70,a/24,b/24)*ga(a-u,90)*tp,.95,1.3),(206,202,192)) # rust runs, bird marks
 return finish(p,c,r,m,h,s,.84)
def end(p,w):
 "Sawn end grain: year rings round the heart and splits that run out from it."
 if p.key.startswith('pole'):X,Y=p.x+14,p.y-YC-9
 else:up=p.z.max()>16700;X,Y=np.where(p.x>0,1,1)*(p.y-(-201. if up else -200+np.sign(np.median(p.x))*167.)),p.z-(17312.5 if up else 16312.5)+75
 G2,G3=grain(p,92,50),grain(p,93,9);R=np.hypot(X,Y)+3.*G2;t=np.arctan2(Y,X);g=np.sin(R/3.3);c=full(p,(92,80,64))*(1+.17*g+.05*G3)[...,None];ck=0
 for i,(q,l) in enumerate(((.35,200),(1.3,150),(2.05,190),(2.9,120),(3.7,185),(4.5,140),(5.3,200),(5.9,110))):d=np.abs(np.angle(np.exp(1j*(t-q-.05*G2)))).astype('f');ck=np.maximum(ck,step(.8+R/38-d*R,0,1.6)*step(l+25*G2-R,0,30)*(d<.8)*step(R,6,20))
 c=mix(c,.9*ck,(20,15,11));m=np.zeros(p.shape,'f');H=.7*g-2.8*ck+.2*G3;s=folds(p,H)
 if not w:return c,.9+0*m,m,.5+.02*H,s
 return finish(p,mix(c,.35*step(G2,.0,1.6),(118,112,100)),.9-.02*G3,m,.5+.02*H,s,.95)
def steel(p,w):
 a=n(p.S('Metal009','Roughness',3.,4));G1,G2,G3,G4,G5=[grain(p,i,g) for i,g in((71,420),(72,130),(73,42),(74,15),(75,5))];c=full(p,(82,79,81))*(1+.03*a+.05*G2+.05*G3)[...,None];r=.58+.03*a+.03*G3;m=np.full(p.shape,.15,'f');H=.10*G5+.05*G4;s=folds(p,H)+.9*p.slope('PaintedMetal009',4.,14.,4)
 if p.key.startswith('guard') and p.key[7:8]=='o':
  z=(p.z-1100)%600;k=0
  for x in(-66,66):d=np.hypot(p.x-x,z-300);c=mix(c,.7*step(7-d,-1,3),(46,42,42));s=s+folds(p,.9*step(8-d,0,3))
 if not w:return c,r,m,.5+.02*H,s
 p.ao=np.maximum(p.ao,.45);e=.55*G2+.55*G3+.42*G4+.25*G5+.3*G1+.35*p.crest+.25*p.crease;lo=1.35
 if p.key.startswith('guard'):e=e-.30+.9*np.exp(-np.maximum(p.z-940,0)/170);j=np.abs((p.z-Z0+1393)%2787-1393);e=e+.8*ga(j-35,40)
 st=step(e,lo-.95,lo);k=step(e,lo,lo+.16);rc=full(p,(82,50,34))*(1+.10*G4+.12*G5)[...,None];rc=mix(rc,.55*step(-G3+.6*G5,.1,1.4),(54,37,29));c=mix(c,.42*st,(88,66,52));c=c*(1-k)[...,None]+rc*k[...,None];r=r+.06*st+.22*k;m=m*(1-k);s=s+folds(p,.16*G5*k-.18*k)
 c=mix(c,.25*step(-G2+.5*G4,.8,1.8)*(1-k),(120,119,120));return finish(p,c,r,m,.5+.02*H,s,1.0,(34,29,26),(112,105,94))
def porcelain(p,w):
 R=np.hypot(p.u-p.u.mean(),0);G2,G3=soft(81,p.u/40,p.v/22),soft(82,p.u/9,p.v/6);c=full(p,(46,22,15))*(1+.08*G2+.05*G3)[...,None];r=.16+.02*G2+.02*G3;m=np.zeros(p.shape,'f');H=.05*G2+.04*G3;s=folds(p,H)
 if not w:return c,r,m,.5+.02*H,s
 k=step(G2+.5*G3+1.1*sat(p.N[...,2]),1.1,2.2);c=mix(c,.4*k,(120,106,88));r=r+.3*k;return finish(p,c,r,m,.5+.02*H,s,1.05,(30,20,15),(128,116,98))
def concrete(p,w):
 a=n(p.S('Concrete034','Roughness',2.2,4));G0,G1,G2,G3,G4=[grain(p,i,g) for i,g in((61,700),(62,240),(63,80),(64,24),(65,7))];c=full(p,(168,168,156))*(1+.03*a+.03*G1+.03*G3+.02*G4)[...,None];r=.9+.02*a;m=np.zeros(p.shape,'f');po=step(G4+.4*G3,1.7,2.3);H=.25*G4+.3*G3-1.3*po;c=mix(c,.5*po,(92,90,82));s=folds(p,H)+.7*p.slope('Concrete034',2.2,10.,4)
 if not w:return c,r,m,.5+.02*H,s
 p.ao=np.maximum(p.ao,.5);c=mix(c,.35*step(-G1+.6*G2,.2,1.9),(116,113,101));q=soft(66,(p.x+p.y)/60,p.z/700);c=mix(c,.26*step(q+.4*G2,.5,1.9)*(np.abs(p.N[...,2])<.5),(104,100,88));k=step(p.crest+.5*G3+.3*G4,.75,1.2);c=mix(c,.4*k,(192,190,178));s=s+folds(p,-.8*k)
 if p.key.startswith('collar'):k=step(p.z-885+20*G3,-12,12)*(np.abs(p.N[...,2])<.6);u=step(860-p.z+45*G2+18*G3,-20,40);c=mix(c,.26*u,(110,98,80));k=step(G2+.6*G3+.5*step(p.y,100,500),1.1,1.9)*step(p.z,880,960);c=mix(c,.5*k,(84,96,58))
 else:z=(p.z-5875)%4000;c=mix(c,.5*ga(z-40,26)*step(soft(67,p.x/16,p.z/90)+.5,-.3,1.)*(p.y>-180),(104,62,40))
 return finish(p,c,r,m,.5+.02*H,s,1.0,(66,60,50),(150,144,128))
def gravel(p,w):
 rn=np.random.default_rng(8);n_=2600;P=np.stack([rn.uniform(-400,400,n_),rn.uniform(-440,475,n_)],1);from scipy.spatial import cKDTree
 G2,G3=grain(p,95,60),grain(p,96,7);d,i=cKDTree(P).query(np.stack([p.x+2.5*G3,p.y+2.5*G3],-1).reshape(-1,2),k=2);d1=d[:,0].reshape(p.shape).astype('f');e=(d[:,1]-d[:,0]).reshape(p.shape).astype('f');i=i[:,0].reshape(p.shape);tn=rn.uniform(.7,1.25,n_)[i].astype('f');wm=rn.uniform(-1,1,n_)[i].astype('f')
 dome=np.sqrt(np.clip(e/9.,0,1));c=np.stack([(134+9*wm)*tn,(128+2*wm)*tn,(115-6*wm)*tn],-1)*(.45+.55*dome)[...,None]*(1+.05*G3)[...,None];m=np.zeros(p.shape,'f');H=5.*dome+.4*G3;s=np.clip(folds(p,H),-1.6,1.6);r=.93-.03*dome
 if not w:return c.astype('f'),r,m,.4+.03*H,s
 c=mix(c,.45*step(G2-.4,.2,1.2),(84,74,58));R=np.hypot(p.x,p.y-YC);c=mix(c,.6*ga(np.maximum(R-250,0),45)*step(G2+.8,-.4,1.),(38,31,25));return finish(p,c.astype('f'),r,m,.4+.03*H,s,1.05,(50,43,34),(140,130,112))
def copper(p,w):
 z=p.z;G2,G3=soft(83,z/90,p.u/30),soft(84,z/14,p.u/12);c=full(p,(70,92,78))*(1+.08*G2+.08*G3)[...,None];c=mix(c,.7*step(G2+.4*G3,.5,1.4),(62,46,36));m=np.full(p.shape,.15,'f');k=ga((z-3700+200)%400-200,9);c=mix(c,.8*k,(92,66,50));H=.1*G3+.5*k;s=folds(p,H);r=.66+.03*G3
 if not w:return c,r,m,.5+.02*H,s
 return finish(p,c,r,m,.5+.02*H,s,1.0)
if __name__=='__main__':run(globals())
