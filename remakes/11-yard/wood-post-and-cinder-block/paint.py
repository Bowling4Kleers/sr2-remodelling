"""Block: open grey concrete, pebbles, pits and pale grains, tone (123,119,117) from the old picture. Post: grey brown old timber (102,91,73), lighter above, dark rotten end, rust below the nails. See guide/paint.md."""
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
LEN,W,H=2937.,110.,90.
KN=[(640,140,17),(1560,205,14),(2120,60,13),(2480,160,18),(1180,330,15),(300,250,11),(1890,300,12)]
NAIL=[(380.,H+47),(905.,H+77),(2300.,H+43)]
def wood(p,w):
 a=p.x+LEN/2;y=p.y-275;X,Y,Z=[p.N[...,i] for i in range(3)];P_=2*(H+W)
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
 y,z=p.y-330,p.z-45;d=np.hypot(y+38,z+62)+3*soft(61,y/30,z/30);g=np.sin(d*2*np.pi/5.2+.6*soft(62,y/14,z/14));an=np.arctan2(z+62,y+38);cr=step(soft(63,an*9,0*an+(p.x>0)*3)+.2*soft(64,d/9,an*3),1.15,1.6)*step(np.hypot(y,z),8,30)
 c=full(p,(96,84,67))*(1+.13*g+.04*grain(p,65,6))[...,None];c=mix(c,.8*cr,(32,26,21));rt=1.*(p.x>0);c=mix(c,.45*rt,(58,48,38));m=np.zeros(p.shape,'f');r=.88+.02*g;s=folds(p,.35*g-1.8*cr+.5*rt*soft(66,y/7,z/7))
 if not w:return c,r,m,m+.5,s
 p.ao=np.maximum(p.ao,.5);return finish(p,(c,r+.05*grain(p,67,30),m,m+.5,s),1.12)
def tri(p,seed,mm):
 "Like grain, but each place takes nearly all from one side, so nothing swirls round the bent corners."
 q=np.abs(p.N)**9;q=q/np.maximum(q.sum(-1,keepdims=True),1e-6);o=np.zeros(p.shape,'f')
 for ax in range(3):a,b=[(p.y,p.z),(p.x,p.z),(p.x,p.y)][ax];o+=q[...,ax].astype('f')*soft(seed,a/mm,b/mm)
 return o
def stone(p,w):
 "Pressed block concrete: sand and pebbles with open pits between, never smooth. The broken ear shows fresh coarse stone."
 G0,G1,G2,G3,G4,G5=[tri(p,i,g) for i,g in((21,260),(22,85),(23,24),(24,4.6),(25,2.4),(26,1.5))]
 G6=tri(p,27,8.5);pit=step(-G6-.5*G4,1.75,2.7);small=step(-G4-.4*G5,1.3,2.1);peb=step(G3+.4*G6,1.3,2.);H=.17*G3+.12*G4+.07*G5+.12*G6+.12*peb-.60*pit-.30*small
 X,Y,Z=[np.abs(p.N[...,i]) for i in range(3)];face=(Y>.8);c=full(p,(125,121,119))*(1+.040*G3+.030*G4+.025*G5+.035*G6+.03*G2+.02*G1)[...,None]*np.where(face,1.05,1.)[...,None].astype('f')
 c=mix(c,.30*peb,(152,147,142));c=mix(c,.24*step(G4-.6*G5+.4*G2,1.1,1.8),(128,108,92));c=mix(c,.22*step(-G4+.6*G5+.4*G2,1.1,1.8),(96,102,108));c=mix(c,.42*pit,(76,71,67));c=mix(c,.30*small,(84,79,75));c=c*(1+.05*G2+.035*G1)[...,None]
 br=step((.72*(p.x+331)+.69*(311-p.z)),58,46)*step(p.y,-66,-76)*(p.z>250)*(1-face*0.);H=H+br*(1.3*G2+.7*G6+.25*G3);c=mix(c,.30*br,(146,140,132))
 r=.88+.02*G3+.03*G2;m=np.zeros(p.shape,'f');h=.55+.05*H;s=folds(p,H)
 if not w:return c,sat(r),m,h,s
 p.ao=np.maximum(p.ao,.48);r=r-.06+.055*G1+.045*G0;c=c*(1+.035*G0+.03*G1)[...,None];c=mix(c,.26*step(G1+.5*G2,.5,1.9),(96,89,80));c=mix(c,.22*step(-G1+.5*G0,.6,1.9),(148,146,143));k=step(30-p.z+16*G2,0,40);c=mix(c,.26*k,(84,77,66));c=mix(c,.22*step(p.crest+.3*G3,.4,1.1),(152,147,142));c=mix(c,.14*step(G1-.6*G0,1.1,2.),(98,104,82))
 q=soil(p);q.dust=.5*q.dust;return lift(dirt(p,q,c,sat(np.clip(r,.5,.97)),m,h,s,grime=(56,51,46),dust=(138,131,121)),1.09)
def nail(p,w):
 G3,G4=grain(p,71,5),grain(p,72,2);c=mix(full(p,(84,54,38)),.5*step(G3+.5*G4,.1,1.2),(118,72,44));m=np.full(p.shape,.25,'f');r=.78+.04*G3;s=folds(p,.12*G4)
 if not w:return c,r,m,m+.3,s
 z=step(p.crest+.4*G4,.6,1.2);return dirt(p,soil(p),mix(c,.4*z,(124,108,96)),sat(r-.15*z),m+.3*z,m+.3,s,grime=(38,30,25),dust=(110,96,80))
if __name__=='__main__':run(globals())
