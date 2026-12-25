"""Dark blue cabinet enamel, rusty along the rims and pale where it is rubbed; conduits in old light grey paint with rust at joints and floor; the old model's caution plate set anew; dull dark hardware. See guide/paint.md."""
from painter import *
from math import pi
ga=lambda a,b:np.exp(-(a/b)**2)
def full(p,c):return np.broadcast_to(np.array(c,'f'),(*p.shape,3)).copy()
def soft(seed,u,v):
 "Soft random field, u and v already divided by the size wanted."
 t=np.random.default_rng(seed).standard_normal((512,512),dtype='f');t=cv.GaussianBlur(np.pad(t,8,'wrap'),(0,0),1.1)[8:-8,8:-8];t=np.pad(t/t.std(),(0,1),'wrap');return cv.remap(t,np.float32((u*2+256)%512),np.float32((v*2+256)%512),cv.INTER_LINEAR)
def grain(p,seed,mm):
 "Laid out by real position so it runs on from piece to piece."
 o=np.zeros(p.shape,'f')
 for ax in range(3):a,b=[(p.y,p.z),(p.x,p.z),(p.x,p.y)][ax];o+=np.abs(p.N[...,ax])*soft(seed,a/mm,b/mm)
 return o
def runs(p,seed,wide,tall):
 "Streaks that hang down, by real position."
 return soft(seed,np.where(np.abs(p.N[...,0])>.6,p.y+700,p.x)/wide,p.z/tall)*(np.abs(p.N[...,2])<.6)
def folds(p,H):
 "Relief of a height field in millimetres."
 gy,gx=np.gradient(cv.GaussianBlur(H.astype('f'),(0,0),.6));return np.stack([-gx,gy],-1)*p.s
def rusty(p,G):
 "Bare rust: round patches and pits."
 F=grain(p,91,1.3);b=full(p,(84,58,42))*(1+.12*G[4]+.06*G[3]+.10*F)[...,None];b=mix(b,.42*step(G[3]+.6*G[4]+.4*F,.4,2.),(124,80,50));b=mix(b,.6*step(-G[2]+.6*G[4]+.5*F,.2,1.7),(48,36,31));return mix(b,.6*step(-F-.5*G[4],1.0,2.),(32,25,22))
X0,X1,Z0,Z1,FY,WY=-61.,382.,1290.,2023.,-126.,111. # box
DOOR=(9.,273.,1533.,1951.)
def enamel(p,w):
 G=[grain(p,i,g) for i,g in((3,260),(5,90),(7,30),(9,10),(11,3.4))];front=step(-p.N[...,1],.6,.85);k_=p.key
 c=full(p,(50,63,82))*(1+.03*G[2]+.018*G[3]+.02*G[4])[...,None];r=.46+.025*G[3]+.02*G[4]+.03*G[1];m=np.zeros(p.shape,'f');H=.035*G[4]+.03*G[3];h=np.full(p.shape,.55,'f')+.02*H;s=folds(p,H)+p.slope('PaintedMetal009',2.4,11.,4)+.6*p.slope('Plastic010',4,6.,64)
 if 'body_b' in k_:c=full(p,(172,171,167))*(1+.03*G[2]+.03*G[4])[...,None] # wall side: only primer
 if not w:return c,r,m,h,s
 p.ao=np.maximum(p.ao,.35);q=soil(p);a1,a2=runs(p,21,26,230),runs(p,23,8,140);body='body' in k_;door='door' in k_ or 'frame' in k_
 c=mix(c,.24*step(G[0]+.5*G[1],-.2,1.9),(62,75,92));c=mix(c,.24*step(-G[0]+.5*G[1],.1,1.9),(38,47,62)) # sun and old wipes
 if body and 'body_b' not in k_:
  ex=np.minimum(p.x-X0,X1-p.x);ey=np.minimum(p.y-FY,WY-p.y);ez=np.minimum(p.z-Z0,Z1-p.z);d=np.sort(np.stack([np.maximum(ex,0),np.maximum(ey,0),np.maximum(ez,0)]),0)[1] # distance to the nearest edge
  top=np.exp(-np.maximum(Z1-p.z,0)/36);low=np.exp(-np.maximum(p.z-Z0,0)/42);e=1.30*np.exp(-d/6.)+.45*np.exp(-d/26.)+.50*top+.45*low+.40*G[2]+.42*G[3]+.20*G[4]+.28*G[1]
  j=np.hypot(p.y-11.5,p.z-1872)*(p.N[...,0]<-.6)+1e3*(p.N[...,0]>=-.6);j=np.minimum(j,np.hypot(p.x-38,p.y-24)+1e3*(p.N[...,2]>=-.6));e=e+.8*np.exp(-np.maximum(j-60,0)/9.) # round the hubs
  lim=1.72
 elif door:
  x0,x1,z0,z1=DOOR;d=np.maximum(np.minimum(np.minimum(p.x-x0,x1-p.x),np.minimum(p.z-z0,z1-p.z)),0);e=.95*np.exp(-d/4.)+.35*np.exp(-np.maximum(z1-p.z,0)/40)+.42*G[2]+.42*G[3]+.2*G[4]+.2*G[1];lim=2.1
 else:e=.5*G[2]+.45*G[3]+.2*G[4]+.7*p.crest;lim=1.7
 if 'body_b' in k_:gone=step(.5*G[2]+.5*G[3]+.3*G[4],1.5,1.7);soft_=gone
 else:e=e+.16*grain(p,92,1.6);gone=step(e,lim,lim+.07);soft_=step(e,lim-.75,lim)
 c=mix(c,.30*soft_,(84,72,66)) # stain round the rust
 lip=step(e,lim-.16,lim-.04)*(1-gone) if 'body_b' not in k_ else 0*gone;c=mix(c,.55*lip,(120,126,130)) # pale primer line round each chip
 b=rusty(p,G);c=c*(1-gone)[...,None]+b*gone[...,None];r=r*(1-gone)+(.82+.03*G[4])*gone;Hc=-.13*gone+(.07*G[4]+.07*grain(p,91,1.3))*gone+.05*lip;s=s+folds(p,Hc);h=h-.05*gone
 dz=np.maximum(Z1-p.z,0) if body else np.maximum(DOOR[3]-p.z,0);k=step(a2+.6*a1+1.1*np.exp(-dz/70.),1.1,2.3)*(1-gone);c=mix(c,.38*k,(112,74,50));r=r+.08*k # runs from the upper rim
 if door:
  rub=sat(1.3*np.maximum(p.crest,np.exp(-((d-1.5)/2.6)**2)*front*('door' in k_)))*step(G[2]+.5*G[3],-1.5,.1)*(1-gone);c=mix(c,.72*rub,(142,146,146));m=m+.35*rub;r=r-.05*rub # pale line round the door, as in the old picture
  a=np.hypot((p.x-238)/52,(p.z-1752)/62);k=np.exp(-a**4)*step(G[2]+.6*G[1]+.6,-.6,1.4)*front;c=mix(c,.32*k,(34,38,46));r=r-.08*k # hands at the handle
 t=step(p.S('Scratches003',i=5,k=2.4),.45,.92)*step(G[1]+.4*G[2],.0,1.4);c=mix(c,.28*t*(1-gone),(112,124,140));r=r+.06*t
 k=step(p.N[...,2],.6,.95)*step(G[2]+.5*G[1]+1.,-.4,1.4);c=mix(c,.13*k,(104,102,98));r=r+.24*k # dust on top
 q.dust=.25*q.dust;return dirt(p,q,c,sat(np.clip(r,.25,.95)),sat(m),h,s,grime=(32,32,36),dust=(126,122,114))
JOINT=((38.,-26.5,410.),(38.,-26.5,490.),(38.,24.,1250.),(38.,24.,1201.),(38.,24.,1169.)) # round the lower pipe: coupling, hub, strap
def conduit(p,w):
 G=[grain(p,30+i,g) for i,g in enumerate((300,95,28,9,3.2))];side=p.x<-61.5
 c=full(p,(176,175,171))*(1+.022*G[2]+.016*G[3]+.016*G[4]+.02*G[1])[...,None];r=.52+.03*G[3]+.02*G[4];m=np.zeros(p.shape,'f');H=.04*G[4]+.045*G[3];h=.55+.02*H;s=folds(p,H)+p.slope('PaintedMetal009',2.4,11.,4)+.6*p.slope('Plastic010',4,6.,64)
 if not w:return c,r,m,h,s
 p.ao=np.maximum(p.ao,.35);q=soil(p)
 if side.mean()>.5:
  d=np.minimum(np.minimum(np.abs(p.x+90),np.abs(p.x+121)),np.abs(p.x+179));d=np.where(p.x<-215,np.minimum(d,np.abs(p.y-98)),d);floor=np.full(p.shape,1e3,'f')
 else:
  d=np.min([np.abs(p.z-z) for _,_,z in JOINT],0);floor=np.maximum(p.z,0)
 e=.95*np.exp(-d/5.)+.35*np.exp(-d/18.)+1.25*np.exp(-floor/38.)+.45*np.exp(-floor/120.)+.42*G[2]+.45*G[3]+.2*G[4]+.22*G[1]+.55*p.crest
 e=e+.16*grain(p,92,1.6);gone=step(e,1.95,2.02);st=step(e,1.05,1.95);c=mix(c,.42*st,(142,118,94));lip=step(e,1.80,1.93)*(1-gone);c=mix(c,.4*lip,(120,96,76))
 b=rusty(p,G);c=c*(1-gone)[...,None]+b*gone[...,None];r=r*(1-gone)+.82*gone;s=s+folds(p,-.12*gone+(.07*G[4]+.07*grain(p,91,1.3))*gone);h=h-.05*gone
 a=np.arctan2(p.y-np.where(p.z>1020,24,-26.5),p.x-38)*48;k=soft(41,a/10,p.z/260)+.4*soft(42,a/30,p.z/400);k=step(k,1.0,2.2)*(~side)*step(p.z,20,80);c=mix(c,.34*k*(1-gone),(132,102,76)) # thin runs down the pipe
 k=step(G[1]+.5*G[2],.3,1.9);c=mix(c,.22*k,(150,148,141));k=step(-G[1]+.5*G[3],.6,2.);c=mix(c,.2*k,(198,197,192))
 k=np.exp(-floor/150.)*step(G[2]+.5*G[3],-.4,1.3);c=mix(c,.34*k*(1-gone),(96,86,75));r=r+.1*k # mop and shoe dirt
 q.dust=.6*q.dust;return dirt(p,q,c,sat(np.clip(r,.3,.95)),m,h,s,grime=(74,66,56),dust=(134,128,117))
def steel(p,w):
 G=[grain(p,50+i,g) for i,g in enumerate((90,30,12,5,2.2))];c=full(p,(118,117,112))*(1+.05*G[2]+.04*G[3]+.03*G[4])[...,None];r=.52+.04*G[3];m=np.full(p.shape,.25,'f');H=.03*G[3]+.03*G[4];s=folds(p,H)+1.3*p.slope('Plastic010',4,9.,64);h=.5+.02*H
 if not w:return c,r,m,h,s
 p.ao=np.maximum(p.ao,.4);k=step(G[2]+.6*G[3]+.5*p.crest+.4*G[1],.7,1.8);c=mix(c,.75*k,(108,74,50));m=m*(1-k);r=r+.22*k;q=soil(p);q.dust=.5*q.dust;return dirt(p,q,c,sat(r),sat(m),h,s,grime=(48,42,36),dust=(128,122,112))
def handle(p,w):
 "Dark cast hardware: hinge barrels, handle, lock."
 G=[grain(p,60+i,g) for i,g in enumerate((60,20,8,3.4,1.6))];c=full(p,(74,77,76))*(1+.05*G[2]+.05*G[3]+.04*G[4])[...,None];r=.47+.04*G[3];m=np.full(p.shape,.3,'f');H=.03*G[3]+.035*G[4];s=folds(p,H)+1.3*p.slope('Plastic010',4,9.,64);h=np.full(p.shape,.5,'f')
 if 'grip' in p.key:c=mix(c,.55*step(-(p.z-1733),-4,8)*(p.N[...,1]<-.5),(34,35,36)) # shade under the pull
 if 'lock' in p.key:
  x,z=p.x-232,p.z-1798;f=p.N[...,1]<-.8;k=f*np.maximum(step(-np.maximum(np.abs(x)-1.5,np.abs(z)-5.5),-.3,.3),step(-np.hypot(x,z-3),-3.1,-2.5));c=mix(c,.93*k,(12,12,13));rg=f*ga(np.hypot(x,z)-7.6,.6);c=mix(c,.6*rg,(30,31,32));s=s+folds(p,-1.0*k-.25*rg);h=h-.25*k
 if 'barrel' in p.key:
  v=np.abs(p.v-p.v.mean()) if p.N[...,2].max()<.7 or True else p.v;L=(p.z-1637.) if np.median(p.z)<1745 else (p.z-1853.);g=np.maximum(ga(L-17,.8),ga(L+17,.8))*(np.abs(p.N[...,2])<.7);c=mix(c,.8*g,(20,20,21));s=s+folds(p,-.5*g)
 if not w:return c,r,m,h,s
 p.ao=np.maximum(p.ao,.4);k=sat(p.crest)*step(G[1]+.5*G[2],-1.,.8);c=mix(c,.6*k,(158,158,152));r=r-.1*k;m=m+.2*k;k=step(G[2]+.7*G[3]+.4*G[1],.9,2.);c=mix(c,.7*k,(104,70,48));m=m*(1-k);r=r+.25*k;q=soil(p);q.dust=.5*q.dust;return dirt(p,q,c,sat(r),sat(m),h,s,grime=(34,31,28),dust=(120,114,104))
SW,SH,Q=255,185,8 # caution plate in mm, pixels per mm
def words(t,x0,x1,z0,cap,im,name='arialbd.ttf'):
 "One line fitted between x0 and x1, capitals cap high, baseline z0 from the top; all in mm."
 f=font(name,600);b=f.getbbox('H');a=f.getbbox(t);g=Image.new('L',(a[2]-a[0],b[3]-b[1]+80),0);ImageDraw.Draw(g).text((-a[0],40-b[1]),t,fill=255,font=f);k=cap*Q/(b[3]-b[1]);g=g.resize((int((x1-x0)*Q),int(g.height*k)),Image.LANCZOS);im.paste(255,(int(x0*Q),int((z0-cap)*Q-40*k)),g)
@lru_cache(1)
def plate_():
 "Masks: black field, yellow field, white words, dark words."
 M=[Image.new('L',(SW*Q,SH*Q),0) for _ in range(4)];d=ImageDraw.Draw(M[0]);d.rectangle([5*Q,5*Q,(SW-5)*Q,63*Q],fill=255);d=ImageDraw.Draw(M[1]);e=14;d.polygon([(x*Q,z*Q) for x,z in((5,65),(SW-5,65),(SW-5,SH-5-e),(SW-5-e,SH-5),(5+e,SH-5),(5,SH-5-e))],fill=255)
 words('CAUTION',22,SW-22,54,40,M[2])
 for i,(t,a) in enumerate((('EAR PROTECTION',30),('MUST BE WORN',36),('WHEN OPERATING',27),('THIS EQUIPMENT',34))):words(t,a,SW-a,92+i*26.5,17,M[3])
 return [np.asarray(m).astype('f')/255 for m in M]
def sign(p,w):
 G=[grain(p,70+i,g) for i,g in enumerate((130,45,16,6,2.4))];u,v=p.x-(148-SW/2),(1413+SH/2)-p.z;c=full(p,(150,150,146))*(1+.03*G[2]+.03*G[4])[...,None];r=.42+.03*G[3];m=np.full(p.shape,.35,'f');H=.03*G[4]+.03*G[3];face=(p.N[...,1]<-.9).astype('f')
 F=[face*cv.remap(cv.GaussianBlur(a,(0,0),max(.6,Q/max(p.s,.5)*.35)),np.float32(u*Q-.5),np.float32(v*Q-.5),cv.INTER_LINEAR) for a in plate_()];paint_=np.maximum(F[0],F[1])
 ink=full(p,(34,34,35))*(1+.05*G[3])[...,None];yel=full(p,(212,170,44))*(1+.025*G[2]+.015*G[3])[...,None];L=ink*(1-F[1])[...,None]+yel*F[1][...,None]
 if w:L=mix(L,.30*step(G[1]+.4*G[2],-.2,1.8)*F[1],(222,192,104));L=mix(L,.24*step(-G[1]+.5*G[2],.2,1.8)*F[1],(178,134,42))
 L=mix(L,.95*F[2],(212,210,202));L=mix(L,.93*F[3],(66,40,28));c=c*(1-paint_)[...,None]+L*paint_[...,None];m=m*(1-paint_);r=r+.06*paint_;H=H+.05*paint_+.03*(F[2]+F[3]);s=folds(p,H)+.7*p.slope('PaintedMetal009',2.4,9.,4);h=.5+.02*paint_
 if not w:return c,r,m,h,s
 p.ao=np.maximum(p.ao,.4);q=soil(p);ed=np.minimum(np.minimum(u,SW-u),np.minimum(v,SH-v));word=cv.GaussianBlur(np.maximum(F[2],F[3]),(0,0),1.5*p.s)
 e=1.1*np.exp(-np.maximum(ed-5,0)/5.)+.5*G[2]+.45*G[3]+.2*G[4]-1.2*word;gone=step(e,1.45,1.55)*paint_;c=mix(c,.9*gone,(140,136,128));r=r+.08*gone;s=s+folds(p,-.05*gone) # paint flaked to the bare plate
 dr=np.min([np.hypot(u-SW/2-a*121.5,v-SH/2-b*86.5) for a in(-1,1) for b in(-1,1)],0);k=np.exp(-dr/9.)*step(G[3]+.5*G[2]+.8,-.5,1.);c=mix(c,.7*k,(116,78,50));r=r+.2*k # rust from the rivets
 k=step(runs(p,75,9,120)+.5*G[1]+.6*np.exp(-v/30.),1.0,2.3);c=mix(c,.26*k,(120,88,58))
 q.dust=.5*q.dust;q.grime=.6*q.grime;return dirt(p,q,c,sat(r),sat(m),h,s,grime=(70,58,46),dust=(136,128,114))
if __name__=='__main__':run(globals())
