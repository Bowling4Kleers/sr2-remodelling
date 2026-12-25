"""Weathered tan brown timber with the old picture's tones (pale post faces toward the rope, browner cap with two big ringed knots), pale three strand rope with dark grooves, dull brown black iron. See guide/paint.md."""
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
 gy,gx=np.gradient(cv.GaussianBlur(H.astype('f'),(0,0),.6));return np.stack([-gx,gy],-1)*p.s
def timber(p,a,b,seed,knots,tone):
 "Sawn softwood: a along the grain, b across, in mm. Lines bend round the knots. Returns color and relief height in mm."
 W=9*soft(seed,a/700,b/160)+3*soft(seed+1,a/210,b/70);q=b+W;kn=np.zeros(p.shape,'f');ring=kn.copy()
 for a0,b0,R in knots:
  da,db=(a-a0)/2.4,b-b0;d=np.hypot(da,db);k=np.exp(-(d/(2.6*R))**2);q=q*(1-k)+(b0+np.tanh(db/7)*d*1.25+W)*k;e=np.hypot((a-a0)/1.15,db);kn=np.maximum(kn,step(R*.62-e+1.2*soft(seed+9,a/5,b/5),-1.2,1.6));ring=np.maximum(ring,ga(e-R*.8,R*.20))
 g1=soft(seed+2,a/1500,q/15);g2=soft(seed+3,a/800,q/5.);g3=soft(seed+4,a/260,q/1.7);po=step(soft(seed+5,a/34,q/.95),1.1,2.2);cl=soft(seed+6,a/240,b/70)
 t=.5+.13*g1+.10*g2+.05*g3+.06*cl;c=np.array(tone,'f')*(.62+.76*np.clip(t,0,1))[...,None];c=mix(c,.34*po,(48,42,35));c=mix(c,.6*ring,(64,52,41));c=mix(c,.85*kn,(50,39,30));cr=step(soft(seed+7,a/300,q/3.4),2.05,2.6);c=mix(c,.7*cr,(30,25,20)) # drying cracks
 return c,.16*g1+.20*g2+.11*g3-.25*po-.9*cr+.5*kn-.2*ring,g2
def age(p,c,H,a,b,light=1.):
 "Greying, worn pale streaks along the grain, grime clouds."
 G0,G1,G2,G3=[grain(p,i,g) for i,g in((3,360),(5,120),(7,38),(9,12))];c=c*(1+.05*G0+.03*G1)[...,None]
 k=step(soft(11,a/230,b/34)+.5*soft(12,a/70,b/11)+.35*G1,1.0,2.2);c=mix(c,.34*light*k,(168,152,126));k=step(-G1+.5*G2+.4*G0,.4,2.);c=mix(c,.36*k,(64,56,44));k=step(G1-.4*G0+.4*G3,.9,2.1);return mix(c,.16*k,(96,102,80)),G1,G2,G3
def lift(o,k):
 "Brings the finished color back to the tone measured on the old picture; the grime layers take about a third of it."
 c=o[0]*(k if np.isscalar(k) else k[...,None]);return (np.minimum(c,235).astype('f'),*o[1:])
PX,HX,HY=2017.5,77.,82.5
def wood(p,w,a,b,seed,knots,tone,k,light=1.,streaks=()):
 "k brings the tone back after the grime."
 c,H,g2=timber(p,a,b,seed,knots,(116,102,83));c=c*tone;r=.84-.02*g2;mt=np.zeros(p.shape,'f');h=.5+.04*H;s=folds(p,.9*H)+p.slope('Plastic004',3.,9.,3)
 if not w:return c,r,mt,h,s
 p.ao=np.maximum(p.ao,.5);c,G1,G2,G3=age(p,c,H,a,b,light)
 for a0,b0,la,lb,f in streaks:q=ga((a-a0)/la,1)*ga((b-b0)/lb,1)*step(soft(seed+31,a/170,b/9)+.6*soft(seed+32,a/60,b/30),-.9,1.1);c=mix(c,f*q,(176,160,134))
 q=np.maximum(p.crest-.25,0);c=mix(c,.30*step(q+.3*G3,.3,.9),(160,143,116));return c,r,mt,h,s,G1,G2,G3
def finish(p,o,k):
 c,r,m,h,s=o;q=soil(p);q.dust=.35*q.dust;return lift(dirt(p,q,c,sat(np.clip(r,.4,.97)),m,h,s,grime=(40,34,27),dust=(128,118,98)),k)
def post(p,w):
 sg=np.sign(np.median(p.x));X,Y=p.x-sg*PX,p.y;ax,ay=np.abs(X)/HX,np.abs(Y)/HY;i=0 if sg<0 else 1
 b=np.where(ax>=ay,np.where(X>0,Y,2*HX+2*HY-Y),np.where(Y>0,HY+HX-X,3*HY+3*HX+X));f=np.where(ax>=ay,np.where(X>0,0,2),np.where(Y>0,1,3))
 T=np.array([(150,134,112),(106,95,78),(119,106,88),(98,87,71)],'f')/np.array([110,97,80],"f");t=T[f];t=np.stack([cv.GaussianBlur(t[...,q].astype('f'),(0,0),3) for q in range(3)],-1)
 KN=[[(330,14,13),(705,-38,10),(560,150,12),(210,310,14),(930,455,11),(420,480,12)],[(520,-22,14),(180,40,10),(760,165,12),(380,325,13),(640,470,12),(1000,150,9)]][i]
 o=wood(p,w,p.z,b,700+40*i,KN,t,1.6,1.,((560,10,260,45,.35),(300,300,240,40,.25)))
 if not w:return o
 c,r,m,h,s,G1,G2,G3=o
 k=step(230-p.z+45*G1+25*G2,0,230);c=mix(c,.30*k,(66,60,44));k=step(90-p.z+30*G1+14*G2,0,90);c=mix(c,.30*k,(70,76,50)) # wet foot
 d=np.maximum(np.maximum(810-p.z,p.z-901),0);c=mix(c,.55*ga(d,9)*(.6+.25*G2),(46,38,31))
 run=step(soft(41+i,b/13,p.z/900)+.35*G3,.7,1.7)*(p.z<812)*np.exp(-np.maximum(810-p.z,0)/150);c=mix(c,.38*run,(96,66,46)) # rust runs under the band
 c=mix(c,.45*ga(1093-p.z,16),(44,37,30));return finish(p,(c,r,m,h,s),1.10)
def cap(p,w):
 Y,Z=p.y,p.z-1120.5;ay,az=np.abs(Y)/115.5,np.abs(Z)/27.5;b=np.where(115.5-np.abs(Y)>=27.5-np.abs(Z),np.where(Z>0,Y,286.-Y),np.where(Y>0,143.-Z,-143.+Z))
 KN=[(-1016,8,30),(230,-10,32),(1480,-52,13),(1010,62,11),(-1720,60,12),(-420,128,9),(760,-131,9),(-1016,292,24),(230,270,26),(1300,330,12)]
 o=wood(p,w,p.x,b,801,KN,np.ones((*p.shape,1),'f'),1.6,1.1,((-330,-55,420,30,.5),(1250,40,330,28,.3),(-1500,-20,260,26,.3)))
 if not w:return o
 c,r,m,h,s,G1,G2,G3=o;up=step(p.N[...,2],.5,.9);c=mix(c,.14*up*step(G1+.6*G2,-.5,1.5),(146,138,124))
 for sg in(-1,1):
  for u,v in((-42,-52),(38,-47),(-37,50),(43,55)):d=np.hypot((p.x-sg*PX-u)/1.9,p.y-v);c=mix(c,.6*up*ga(d,12)*(.75+.3*G3),(46,38,31))
 e=2098-np.abs(p.x);c=mix(c,.30*ga(e,45)*(.7+.3*G2),(92,86,76));k=step(soft(77,p.x/260,b/2.6)-e/170.,.7,1.3);c=mix(c,.7*k,(32,27,21)) # drying cracks at the ends
 return finish(p,(c,r,m,h,s),.97)
def end(p,w):
 a=p.z-1000 if np.ptp(p.z)>10 else p.x-np.sign(np.median(p.x))*2050;R=np.hypot(p.y-35,a)+3*grain(p,91,40);g=np.sin(R/2.1);G2,G3=grain(p,92,30),grain(p,93,6);c=full(p,(104,92,75))*(1+.10*g+.05*G3)[...,None];ck=step(np.cos(np.arctan2(a,p.y-35)*9)+.5*G2,1.05,1.3)
 c=mix(c,.7*ck,(38,32,26));m=np.zeros(p.shape,'f');H=.25*g-.7*ck+.15*G3;o=(c,.9-.02*G3,m,.5+.04*H,folds(p,H)+p.slope('Plastic004',3.,9.,3));return finish(p,o,1.05) if w else o
_X=np.linspace(-1960,1960,2401);_Z=606+250*((_X-4)/1886)**2;_Y=2+9.*np.sin(np.pi*_X/1900);_S=np.concatenate([[0],np.sqrt(np.diff(_X)**2+np.diff(_Y)**2+np.diff(_Z)**2).cumsum()]);_S-=np.interp(-1912,_X,_S);FULL=np.interp(1912,_X,_S)
def rope(p,w):
 "Found from the place on the hanging curve, so strands fit the mesh: s along the rope, f round it, u from groove to groove."
 x=p.x.astype('f8')
 for _ in range(4):dz=500*(x-4)/1886**2;x=x+((p.x-x)+(p.z-(606+250*((x-4)/1886)**2))*dz)/(1+dz*dz)
 dz=500*(x-4)/1886**2;L=np.sqrt(1+dz*dz);f=np.arctan2((p.z-(606+250*((x-4)/1886)**2))/L-(p.x-x)*dz/L,p.y-(2+9.*np.sin(np.pi*x/1900)));s=np.interp(x,_X,_S);q=(f/(2*np.pi)-20*s/FULL)*3;no=np.floor(q).astype(int)%3;u=(2*(q-np.floor(q))-1).astype('f');s=s.astype('f');f=f.astype('f')
 y=36*f+3.2*u*np.abs(u)+.9*soft(61,s/60,f*31/25);yarn=np.cos(y);cr=1-np.abs(u);g=step(np.abs(u),.70,.97);fib=soft(62,s/26,(f*31+4*u)/1.1);G1,G2,G3=[grain(p,i,k) for i,k in((63,260),(64,45),(65,9))]
 T=np.array([(168,155,136),(172,152,126),(157,143,126)],'f');c=T[no]*(1+.075*yarn+.055*fib+.05*G2+.04*G1)[...,None];c=mix(c,.42*step(-yarn,.45,1.),(98,84,66));c=mix(c,.80*g,(58,49,39));r=.93-.02*fib;m=np.zeros(p.shape,'f');H=.55*yarn+.16*fib-1.6*g;h=.5+.05*H;sl=folds(p,H)
 if not w:return c,r,m,h,sl
 p.ao=np.maximum(p.ao,.6);c=mix(c,.26*step(-G1+.6*G2+.3*G3,.3,1.8),(116,100,79));low=sat(-p.N[...,2]);c=mix(c,.22*low,(92,82,66));k=step(G2+.5*fib,1.1,2.);c=mix(c,.3*k,(200,188,166));e=1890-np.abs(p.x);c=mix(c,.45*ga(np.maximum(e,0),26)*(.8+.2*G2),(92,68,50))
 return dirt(p,soil(p),c,sat(np.clip(r,.7,1.)),m,h,sl,grime=(66,56,44),dust=(150,140,120))
def iron(p,w):
 a=n(p.S('Plastic012A','Roughness',3.,7));G1,G2,G3,G4=[grain(p,i,g) for i,g in((71,70),(73,24),(74,9),(75,3.6))];H=.35*G2+.22*G3;c=full(p,(74,61,55))*(1+.02*a+.05*G2)[...,None];r=.52+.03*a+.03*G3;m=np.full(p.shape,.6,'f');h=.5+.01*a+.05*G2;s=p.slope('Plastic004',3.,9.,7)+folds(p,H)
 if '_far' in p.key:p.ao=np.full(p.shape,.95,'f')
 if not w:return c,r,m,h,s
 p.ao=np.maximum(p.ao,.5);k=step(.5*G1+.55*G2+.45*G3+.25*G4+.4*p.crease,.35,1.25);b=n(p.S('Metal049B','Roughness',2.,31));rc=full(p,(88,64,52))*(1+.05*b+.06*G3)[...,None];rc=mix(rc,.5*step(-G2+.5*G4,.2,1.6),(56,44,38));c=mix(c,.7*k,rc) if False else c*(1-.7*k)[...,None]+rc*(.7*k)[...,None];r=r+.26*k;m=m*(1-.85*k)
 e=step(1.*p.crest+.3*G3+.2*G4,.6,1.5);c=mix(c,.35*e,(118,110,102));r=r-.10*e
 if 'pull/h' in p.key:c=mix(c,.4*step(G3+.5,-.6,1.),(104,97,90));r=r-.12
 return dirt(p,soil(p),c,sat(np.clip(r,.28,.95)),sat(m),h,s,grime=(36,31,26),dust=(120,111,94))
if __name__=='__main__':run(globals())
