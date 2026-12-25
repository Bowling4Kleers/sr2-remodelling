"""Old grey brown planks, one much paler and one with a pink cast, exactly where the old model has them, in a dark mitred frame; dull black iron. Grain, knots and the worn pale streaks follow the old picture. See guide/paint.md."""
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
# along (y up the old picture), across from the plank's middle, size; read from the old texture
KNOTS=[[(341,-10,13),(-440,-66,12),(575,4,9)],[(26,-44,16)],[(290,-27,11),(-170,-28,14),(505,2,9)],[(312,18,24),(-78,14,22),(-308,28,13)],[(500,-15,20),(150,-10,14)],[(96,5,14),(-318,-46,9)],[(-240,50,11)],[(370,-45,10),(-250,40,9)]]
TONE=[(118,107,88),(121,107,87),(182,165,137),(116,101,82),(111,97,80),(113,99,80),(128,113,95),(114,102,84)]
CUT=[-692,-542,-378,-213,-45,133,336,498,692]
def age(p,c,H,a,b,light=1.):
 "Greying, worn pale streaks along the grain, grime clouds."
 G0,G1,G2,G3=[grain(p,i,g) for i,g in((3,360),(5,120),(7,38),(9,12))];c=c*(1+.05*G0+.03*G1)[...,None]
 k=step(soft(11,a/230,b/34)+.5*soft(12,a/70,b/11)+.35*G1,1.0,2.2);c=mix(c,.34*light*k,(168,152,126));k=step(-G1+.5*G2+.4*G0,.4,2.);c=mix(c,.36*k,(64,56,44));k=step(G1-.4*G0+.4*G3,.9,2.1);return mix(c,.16*k,(96,102,80)),G1,G2,G3
def lift(o,k):
 "Brings the finished color back to the tone measured on the old picture; the grime layers take about a third of it."
 c=o[0]*(k if np.isscalar(k) else k[...,None]);return (np.minimum(c,235).astype('f'),*o[1:])
def plank(p,w):
 i=int(np.clip(np.searchsorted(CUT,np.median(p.x))-1,0,7));m=(CUT[i]+CUT[i+1])/2;h2=(CUT[i+1]-CUT[i])/2;a,b=-p.y,p.x-m;far='_far' in p.key
 c,H,g2=timber(p,a,b,100+20*i,KNOTS[i],TONE[i])
 if i==2:c=mix(c,.55*step(-a+70*soft(5,b/40,a/200),-60,360),(118,102,82)) # pale at one end only
 if i==6:c=mix(c,.6*step(-a+60*soft(6,b/40,a/200),-60,420),(170,148,126))
 r=.84-.02*g2;mt=np.zeros(p.shape,'f');h=.5+.04*H;s=folds(p,.9*H)+p.slope('Plastic004',3.,9.,3);e=h2-np.abs(b);c=mix(c,.75*ga(np.maximum(e-1.5,0),5.)+.25*ga(np.maximum(e,0),22),(38,32,26)) if w or far else c
 if not w:return c,r,mt,h,s
 p.ao=np.full(p.shape,.95,'f') if far else np.maximum(p.ao,.5);c,G1,G2,G3=age(p,c,H,a,b)
 # iron stains the wood black round nails and straps
 st=np.zeros(p.shape,'f')
 for j,(sg,y) in enumerate([(sg,y) for y in(-330,330) for sg in(-1,1)]):
  x=m+sg*2*h2*.27+((i*37+j*13)%9-4);yy=y+((i*29+j*17)%23-11);d=np.hypot(p.x-x,(p.y-yy)/1.9);st=np.maximum(st,ga(d,13)*(.75+.3*G3));dot=step(6.8-np.hypot(p.x-x,p.y-yy),-.6,.8) if far else None
  if far:c=mix(c,dot,(62,54,47))
 for y in(-385,385):d=np.hypot(np.maximum(np.abs(p.y-y)-28,0),np.maximum(p.x-170,0));st=np.maximum(st,ga(d,9)*(.55+.3*G2))
 c=mix(c,.62*sat(st),(44,37,31));k=ga(np.hypot((p.x-596)/70,p.y/150),1.)*step(G2+.6*G3+.5,-.4,1.2);c=mix(c,.34*k,(66,54,42));r=r-.12*k # hands
 k=step(soft(17,p.x/90,p.y/90)+.5*G2,1.5,1.75)*ga(np.maximum(np.minimum(646-np.abs(p.y),692-np.abs(p.x)),0),190);c=mix(c,.20*k,(128,128,116)) # old damp
 q=soil(p);q.dust=.35*q.dust;return lift(dirt(p,q,c,sat(np.clip(r,.4,.97)),mt,h,s,grime=(40,34,27),dust=(128,118,98)),1.6)
def frame(p,w):
 "Long grain on every side, laid out by which side of the frame it is."
 side=np.abs(p.x)/767.-np.abs(p.y)/721.>0;sd=int(np.median(np.where(side,np.sign(p.x)+1,np.sign(p.y)+6)));a=np.where(side,p.y,p.x);b=np.where(side,767-np.abs(p.x),721-np.abs(p.y))+np.maximum(p.z-19,0)*(np.abs(p.N[...,2])<.4);far='_far' in p.key
 KN={0:[(-520,30,12),(200,60,14)],2:[(330,28,13),(-430,70,12)],5:[(-250,30,15),(420,62,12)],7:[(-30,24,17),(520,70,12)]}.get(sd,[]);c,H,g2=timber(p,a,b,300+20*sd,KN,(110,98,79));r=.84-.02*g2;m=np.zeros(p.shape,'f');h=.5+.04*H;s=folds(p,.9*H)+p.slope('Plastic004',3.,9.,3)
 d=np.where(side,767-np.abs(p.x),721-np.abs(p.y));low=p.z<30;c=mix(c,.42*ga(d-65,2.2)*low,(30,25,20));mit=ga(np.abs((767-np.abs(p.x))-(721-np.abs(p.y)))/1.414,1.3)*(p.z<19);c=mix(c,.8*mit,(28,23,18))
 if not w:return c,r,m,h,s
 p.ao=np.full(p.shape,.95,'f') if far else np.maximum(p.ao,.5);c,G1,G2,G3=age(p,c,H,a,b,.8);e=np.maximum(ga(d-1.5,4)*(p.z<24),.9*p.crest);k=step(e+.35*G2+.3*G3,.75,1.5);c=mix(c,.38*k,(160,143,116))
 k=step(np.maximum(p.z-40,0)/95.+.2*G2,.2,1.1);c=mix(c,.45*k,(62,54,43)) # damp from the masonry
 for sx in(-1,1): # pegs through the corner joints
  for sy in(-1,1):
   for ex,ey in((34,22),(20,38)):q=np.hypot(p.x-sx*(767-ex),p.y-sy*(721-ey));pg=step(6.5-q,-.6,.8)*(p.z<19);c=mix(c,.7*pg,(84,70,54));c=mix(c,.7*ga(q-7,1.1)*(p.z<19),(28,23,18))
 q=soil(p);q.dust=.35*q.dust;return lift(dirt(p,q,c,sat(np.clip(r,.4,.97)),m,h,s,grime=(40,34,27),dust=(128,118,98)),1.28+.36*step(p.z,60,14))
def back(p,w):
 al=np.where((np.abs(p.y)>640)&(p.z>71.5),1,0);bat=(p.z>72)&(np.abs(p.x)<641)&(np.abs(np.abs(p.y)-330)<61);xy=bat|(np.abs(p.y)>643);a=np.where(xy,p.x,p.y);b=np.where(xy,p.y+p.z,p.x+p.z)
 c,H,g2=timber(p,a,b,501 if bat.mean()>.5 else 541,[],(114,103,86));r=.86-.02*g2;m=np.zeros(p.shape,'f');h=.5+.03*H;s=folds(p,.8*H)+p.slope('Plastic004',3.,9.,3)
 if p.key.split('/')[-1].startswith('top') or (not bat.any() and np.ptp(p.y)>1200 and np.ptp(p.x)>1200):
  j=np.min([np.abs(p.x-q) for q in CUT[1:-1]],0);c=mix(c,.9*ga(j,2.4),(24,20,16));c=mix(c,.25*ga(j,12),(50,42,34));t=np.searchsorted(CUT,p.x.ravel()).reshape(p.shape);c=c*np.choose(np.clip(t-1,0,7),[1.,1.04,1.16,.98,.94,.97,1.08,.98])[...,None]
 if '_far' in p.key:p.ao=np.full(p.shape,.9,'f')
 if not w:return c,r,m,h,s
 p.ao=np.maximum(p.ao,.45);c,G1,G2,G3=age(p,c,H,a,b,.6);return lift(dirt(p,soil(p),c,sat(np.clip(r,.4,.97)),m,h,s,grime=(44,38,30),dust=(132,122,102)),1.2)
def gap(p,w):
 z=np.zeros(p.shape,'f');return full(p,(20,17,14)),z+.95,z,z+.5,p.slope('Plastic004',3.,6.,3)
def iron(p,w):
 a=n(p.S('Plastic012A','Roughness',3.,7));G1,G2,G3,G4=[grain(p,i,g) for i,g in((71,70),(73,24),(74,9),(75,3.6))];H=.35*G2+.22*G3;c=full(p,(66,60,55))*(1+.02*a+.05*G2)[...,None];r=.52+.03*a+.03*G3;m=np.full(p.shape,.6,'f');h=.5+.01*a+.05*G2;s=p.slope('Plastic004',3.,9.,7)+folds(p,H)
 if '_far' in p.key:p.ao=np.full(p.shape,.95,'f')
 if not w:return c,r,m,h,s
 p.ao=np.maximum(p.ao,.5);k=step(.5*G1+.55*G2+.45*G3+.25*G4+.4*p.crease,.35,1.25);b=n(p.S('Metal049B','Roughness',2.,31));rc=full(p,(84,60,48))*(1+.05*b+.06*G3)[...,None];rc=mix(rc,.5*step(-G2+.5*G4,.2,1.6),(56,44,38));c=mix(c,.7*k,rc) if False else c*(1-.7*k)[...,None]+rc*(.7*k)[...,None];r=r+.26*k;m=m*(1-.85*k)
 e=step(1.*p.crest+.3*G3+.2*G4,.6,1.5);c=mix(c,.35*e,(118,110,102));r=r-.10*e
 if 'pull/h' in p.key:c=mix(c,.4*step(G3+.5,-.6,1.),(104,97,90));r=r-.12
 return dirt(p,soil(p),c,sat(np.clip(r,.28,.95)),sat(m),h,s,grime=(36,31,26),dust=(120,111,94))
if __name__=='__main__':run(globals())
