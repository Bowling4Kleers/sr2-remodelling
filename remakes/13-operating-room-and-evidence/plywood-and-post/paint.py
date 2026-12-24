"""Plywood: pinkish brown (123,111,101) from the old picture, wide veneer figure, three knots, two torn spots, layered edges. Post: as in wood-post-and-cinder-block. No stamps or lettering. See guide/paint.md."""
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
def finish(p,o,k):
 c,r,m,h,s=o;q=soil(p);q.dust=.35*q.dust;return lift(dirt(p,q,c,sat(np.clip(r,.4,.97)),m,h,s,grime=(40,34,27),dust=(128,118,98)),k)
LEN,W,H=2937.,110.,90.;SX,SY=1312.4,807.3
KN=[(640,140,17),(1560,205,14),(2120,60,13),(2480,160,18),(1180,330,15),(300,250,11),(1890,300,12)]
NAIL=[(380.,H+47),(905.,H+77),(2300.,H+43)]
def wood(p,w):
 a=p.x+LEN/2;y=p.y-975;X,Y,Z=[p.N[...,i] for i in range(3)];P_=2*(H+W)
 e=np.interp(p.x,(1381.5,1468.5),(0,13));bow=5*np.sin(np.clip(a/LEN,0,1)*np.pi)-2.5 # the face is chosen by place, not by slope: clean lines on the worn edges
 dy=np.minimum(y-.6*e-bow,W-e+bow-y);side=(y-.6*e-bow)<(W-e+bow-y);dz=np.minimum(p.z,H-.9*e-p.z);up=p.z>H/2
 b=np.where(dz<dy,np.where(up,H+y,2*H+W+W-y),np.where(side,p.z,H+W+H-p.z)).astype('f')
 tone=(np.maximum(Z,0)[...,None]*np.array((122,109,89),'f')+np.maximum(-Z,0)[...,None]*np.array((99,88,70),'f')+np.maximum(-Y,0)[...,None]*np.array((102,91,73),'f')+np.maximum(Y,0)[...,None]*np.array((94,83,66),'f'))/np.maximum(np.abs(Z)+np.abs(Y),.2)[...,None]
 c,h_,g2=timber(p,a,b,300,KN,(116,102,83));c=c*(tone/np.array([110,97,80],'f'));r=.84-.02*g2;mt=np.zeros(p.shape,'f')
 big=np.zeros(p.shape,'f') # long drying checks, wandering a little: place across, from, to, width
 for q,a0,a1,wd in((H+61,250,1900,2.7),(48,1500,2700,2.3),(H+W+40,500,1350,2.1),(H+28,2050,2760,2.2),(H+90,1980,2420,1.8)):
  d=np.abs(b-q-7*soft(int(q),a/420,0*a)-1.6*soft(int(q)+1,a/70,0*a));t=np.clip((a-a0)/(a1-a0),0,1);u=wd*np.sqrt(np.maximum(4*t*(1-t),0))*(.8+.3*soft(int(q)+2,a/160,0*a));big=np.maximum(big,step(u-d,-.6,.8)*(u>.25))
 c=c*(1-.82*big)[...,None]+np.array([30,25,20],'f')*(.82*big)[...,None];s=folds(p,.95*h_-2.4*big)+p.slope('Plastic004',3.,9.,3);h=.5+.04*h_-.2*big
 rot=step(a-2790+22*soft(41,b/40,a/90),-60,110)+.5*step(60-a+12*soft(42,b/30,0*a),-20,60);c=mix(c,.62*sat(rot),(56,46,36));s=s+folds(p,1.1*sat(rot)*soft(43,a/40,b/4.))
 if not w:return c,r,mt,h,s
 p.ao=np.maximum(p.ao,.5);c,G1,G2,G3=age(p,c,h_,a,b,.75);c=c*(1-.9*big)[...,None]+np.array([22,18,14],'f')*(.9*big)[...,None];st=np.zeros(p.shape,'f')
 for x,q in NAIL:st=np.maximum(st,(ga(np.hypot((a-x)/2.3,b-q),12)+.5*ga(b-q,5)*np.exp(-np.abs(a-x)/70))*(.75+.3*G3))
 c=mix(c,.62*sat(st),(66,42,28));q=np.maximum(p.crest-.25,0);c=mix(c,.30*step(q+.3*G3,.3,.9),(160,143,116));k=step(24-p.z+12*G2,0,28);c=mix(c,.25*k,(62,56,44));k=step(soft(81,a/330,b/75)+.5*soft(82,a/110,b/22)+.2*g2,.25,1.7);c=mix(c,.48*k,(68,53,37));k=step(-soft(81,a/330,b/75)+.4*soft(83,a/150,b/14),.7,1.9);c=mix(c,.30*k,(146,130,108));r=r-.06+.07*G1+.05*G2-.09*step(-G1+.5*G2,.6,1.8)
 return finish(p,(c,r,mt,h,s),1.18)
def endwood(p,w):
 "Sawn ends: rings round a heart outside the post, star of cracks, grey."
 y,z=p.y-1030,p.z-45;d=np.hypot(y+38,z+62)+3*soft(61,y/30,z/30);g=np.sin(d*2*np.pi/5.2+.6*soft(62,y/14,z/14));an=np.arctan2(z+62,y+38);cr=step(soft(63,an*9,0*an+(p.x>0)*3)+.2*soft(64,d/9,an*3),1.15,1.6)*step(np.hypot(y,z),8,30)
 c=full(p,(96,84,67))*(1+.13*g+.04*grain(p,65,6))[...,None];c=mix(c,.8*cr,(32,26,21));rt=1.*(p.x>0);c=mix(c,.45*rt,(58,48,38));m=np.zeros(p.shape,'f');r=.88+.02*g;s=folds(p,.35*g-1.8*cr+.5*rt*soft(66,y/7,z/7))
 if not w:return c,r,m,m+.5,s
 p.ao=np.maximum(p.ao,.5);return finish(p,(c,r+.05*grain(p,67,30),m,m+.5,s),1.12)
def wide(p,a,b,seed,tone):
 "Peeled veneer: wide wavy figure with pointed loops, pale and dark lines, as on the old picture."
 q=b+44*soft(seed,a/640,b/230)+11*soft(seed+1,a/260,b/80)+1.5*soft(seed+2,a/90,b/30);v=np.sin(2*np.pi*q/27+1.1*soft(seed+3,a/400,b/90));f1=soft(seed+4,a/900,q/8.);f2=soft(seed+5,a/300,q/3.);f3=soft(seed+9,a/150,b/1.5+q/9);po=step(soft(seed+6,a/38,b/1.3+q/11),.8,2.);line=step(v,.35,.98)*step(soft(seed+7,a/300,b/120),-1.1,.8)
 c=np.array(tone,'f')*(1+.05*v+.05*f1+.05*f2+.055*f3+.03*soft(seed+8,a/420,b/130))[...,None];c=mix(c,.42*line,(88,68,54));c=mix(c,.42*po,(76,60,49));c=mix(c,.22*step(-v+.4*f1,.5,1.3),(158,146,133));return c,.10*v+.10*f1+.10*f2+.12*f3-.30*po-.18*line,q
PIN=[(-1180.,-772.),(-180.,-778.),(610.,770.),(1270.,-300.)]
PLYKN=[(-560,-310,15),(330,240,12),(840,-520,17)]
PEEL=[(-760.,470.,210.,58.),(470.,-215.,150.,42.)]
def face(p,w):
 x,y=p.x,p.y;up=p.z>21;s0=400 if up.mean()>.5 else 500;c,H,q=wide(p,x,y,int(s0),(122,107,95));r=.80+.02*H;mt=np.zeros(p.shape,'f')
 for a0,b0,R in PLYKN: # closed knots
  d=np.hypot((x-a0)/1.25,y-b0)+1.3*soft(431,x/7,y/7);k=step(R*.75-d,-1.5,1.5);g=ga(d-R*.9,R*.22);an=np.arctan2(y-b0,x-a0);c=mix(c,.75*k,(84,62,47));c=mix(c,.6*g,(62,48,38));c=c*(1-.10*k*np.sin(d*1.9))[...,None];H=H-.25*g-.7*k*step(np.cos(3*an+a0),.93,.99)
 pe=np.zeros(p.shape,'f')
 for a0,b0,la,lb in PEEL: # face layer torn off along the grain
  e=1-np.abs((y-b0)/lb)-np.abs((x-a0)/la)**2.2+.20*soft(441,x/120,y/3.2)+.10*soft(442,x/34,y/9);pe=np.maximum(pe,step(e,0,.05)*up)
 ck=step(soft(445,x/420,q/2.6),2.15,2.6);c2=full(p,(134,113,92))*(1+.08*soft(443,x/3.4,y/420)+.06*soft(444,x/11,y/300)+.04*soft(446,x/60,y/60))[...,None];c=c*(1-pe)[...,None]+c2*pe[...,None];H=H*(1-pe)+pe*.30*soft(443,x/3.4,y/420);c=mix(c,.6*ck*(1-pe),(52,43,36));H=H-.7*ck*(1-pe)
 hole=np.zeros(p.shape,'f') # nail holes along both long edges and the middle
 for yy in(-775.,0.,775.):
  n=np.round(x/205)*205;j=9*soft(451,n/50,0*n+yy);hole=np.maximum(hole,step(2.3-np.hypot(x-n,y-yy-j),-.5,.5)*(np.abs(n)<1260))
 c=mix(c,.85*hole,(38,31,26));H=H-1.2*hole;s=folds(p,H-1.7*pe)+p.slope('Plastic004',3.,8.,3);h=.5-.2*pe
 if not w:return c,r,mt,h,s
 p.ao=np.maximum(p.ao,.5);G0,G1,G2,G3=[grain(p,i,g) for i,g in((3,520),(5,170),(7,48),(9,12))];c=c*(1+.05*G0+.03*G1)[...,None];k=step(soft(461,x/420,y/80)+.45*soft(462,x/110,y/20)+.35*G1,.6,1.9)*(1-.6*pe);c=mix(c,.20*k,(116,110,102))
 k=step(-soft(461,x/420,y/80)+.4*G2,.8,2.1);c=mix(c,.32*k,(88,69,55));ed=np.minimum(SX-np.abs(x),SY-np.abs(y));k=step(70-ed+26*G2+20*G1,0,90);c=mix(c,.30*k,(80,68,57));q0=np.abs(np.hypot((x-690)/1.12,(y-420))-235-16*soft(463,x/140,y/140));k=(.8*ga(q0,7)+.35*ga(np.minimum(q0,99),30))*up*step(G1,-1.3,.3);c=mix(c,.13*k,(82,66,53)) # a tide mark of old rain water
 st=np.zeros(p.shape,'f')
 for a0,b0 in PIN:st=np.maximum(st,up*(ga(np.hypot((x-a0)/2.2,y-b0),11)+.4*ga(y-b0,5)*np.exp(-np.abs(x-a0)/55))*(.8+.3*G3))
 c=mix(c,.6*sat(st),(68,43,29));r=r-.05+.06*G1+.05*G2;o=finish(p,(c,r,mt,h,s),1.18);return o
def edge(p,w):
 "Seven layers of 6 mm: long grain and end grain in turn, dark glue lines, some gaps where a layer is missing."
 X=np.abs(p.N[...,0])>np.abs(p.N[...,1]);l=np.where(X,p.y,p.x);zz=p.z+.35*soft(471,l/90,0*l);n=np.clip(np.floor(zz/6.),0,6);f=zz/6.-n;alt=(n%2>0)^X;L_=soft(472,l/260,n*3.7+.2);fi=soft(473,l/2.4,p.z/2.2);lo=soft(474,l/160,p.z/.8)
 c=np.where(alt[...,None],np.array((101,84,69),'f'),np.array((142,126,109),'f'))*(1+.05*L_+np.where(alt,.10*fi,.07*lo))[...,None];glue=ga(np.minimum(f,1-f)*6,.55)*(zz>1)*(zz<41);c=mix(c,.55*glue,(58,45,36));gap=step(soft(475,l/75,n*5.3+.4),1.75,1.9)*((n>0)&(n<6));c=mix(c,.85*gap,(36,29,24))
 H=np.where(alt,.22*fi,.12*lo)-.35*glue-1.6*gap;r=np.where(alt,.88,.80).astype('f');m=np.zeros(p.shape,'f');s=folds(p,H)
 if not w:return c,r,m,m+.5,s
 p.ao=np.maximum(p.ao,.5);G1,G2=grain(p,5,170),grain(p,7,48);c=mix(c,.30*step(G1+.5*G2,.3,1.8),(88,76,65));return finish(p,(c,r-.03+.05*G1+.04*G2,m,m+.5,s),1.15)
def torn(p,w):
 "Broken layers at the corner: splinters along the grain."
 f=soft(481,p.x/50,p.y/2.2);g=soft(482,p.x/18,p.y/5);c=full(p,(140,119,97))*(1+.12*f+.06*g)[...,None];m=np.zeros(p.shape,'f');s=folds(p,.5*f+.3*g)
 if not w:return c,m+.88,m,m+.5,s
 p.ao=np.maximum(p.ao,.5);return finish(p,(c,m+.87+.03*g,m,m+.5,s),1.12)
def nail(p,w):
 G3,G4=grain(p,71,5),grain(p,72,2);c=mix(full(p,(84,54,38)),.5*step(G3+.5*G4,.1,1.2),(118,72,44));m=np.full(p.shape,.25,'f');r=.78+.04*G3;s=folds(p,.12*G4)
 if not w:return c,r,m,m+.3,s
 z=step(p.crest+.4*G4,.6,1.2);return dirt(p,soil(p),mix(c,.4*z,(124,108,96)),sat(r-.15*z),m+.3*z,m+.3,s,grime=(38,30,25),dust=(110,96,80))
if __name__=='__main__':run(globals())
