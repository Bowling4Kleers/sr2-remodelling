"""Dark grey locker paint, darker doors, worn steel pulls. No numbers or stickers: the locker stands in rows of the same model. See guide/paint.md."""
from painter import *
ga=lambda a,b:np.exp(-(a/b)**2)
def full(p,c):return np.broadcast_to(np.array(c,'f'),(*p.shape,3)).copy()
def grain(p,seed,mm):
 "Soft random patches of about mm size, laid out by real position so they run on from piece to piece."
 g=np.random.default_rng(seed);o=np.zeros(p.shape,'f')
 for ax in range(3):
  t=cv.GaussianBlur(g.standard_normal((256,256),dtype='f'),(0,0),1.1);t/=t.std();a,b=[(p.y,p.z),(p.x,p.z),(p.x,p.y)][ax];o+=np.abs(p.N[...,ax])*cv.remap(t,np.float32((a/mm*2+130)%255),np.float32((b/mm*2+130)%255),cv.INTER_LINEAR)
 return o
def runs(p,seed,wide,tall):
 "Streaks that hang down, by real position."
 t=cv.GaussianBlur(np.random.default_rng(seed).standard_normal((256,256),dtype='f'),(0,0),1.1);t/=t.std();a=np.where(np.abs(p.N[...,0])>.6,p.y+300,p.x);return cv.remap(t,np.float32((a/wide*2+130)%255),np.float32((p.z/tall*2+30)%255),cv.INTER_LINEAR)*(np.abs(p.N[...,2])<.6)
def paintwork(p,w,tone,kind):
 if '_far' in p.key:p.ao=np.full(p.shape,.96,'f') # only the far levels use it; the near model would shade it
 door=kind=='door';o=n(p.S('PaintedMetal009','Roughness',3,4));a=n(p.S('PaintedMetal009','Roughness',1,5))
 c=full(p,tone)*(1+.03*o+.02*a)[...,None];r=.47+.04*o;m=np.zeros(p.shape,'f');h=np.full(p.shape,.6,'f')+.012*o;s=p.slope('PaintedMetal009',3.,13.,4)+p.slope('Plastic004',4.,24.,6)
 front=step(-p.N[...,1],.5,.8)
 if not w:return c,r,m,h,s
 p.ao=np.maximum(p.ao,.4);q=soil(p);G0=grain(p,3,210);G1=grain(p,5,80);G2=grain(p,6,26);G3=grain(p,7,9);G4=grain(p,8,3.2);a1=runs(p,11,45,420);a2=runs(p,12,10,170)
 low=np.exp(-np.maximum(p.z,0)/90);side=(np.abs(p.N[...,2])<.6)*1.
 c=c*(1+.045*G0+.035*G1+.02*a1)[...,None];c=mix(c,.16*step(a2+.4*a1,.6,2.),(58,54,48));r=r+.03*G1
 if door and front.any(): # hands round the pull, scratches below it
  X=np.where(p.x<0,-97.5,428.5);d=np.hypot((p.x-X)/75,(p.z-1057)/170);k=front*np.exp(-d**2)*step(G2+.6*G3+.6,-.6,1.2);c=mix(c,.34*k,(48,45,40));r=r-.07*k
  t=front*step(p.S('Scratches003',i=5,k=2.),.42,.9)*step(1.5*np.exp(-d**2)+.5*G1,.45,1.5);c=mix(c,.55*t,(134,134,130));r=r+.05*t
 t=side*step(p.S('Scratches003',i=2,k=1.),.45,.9)*step(G1+.5*G0+1.1*np.exp(-((p.z-850)/260)**2),.7,2.);c=mix(c,.42*t,(126,126,123)) # carts and shoulders
 k=side*step(-np.abs(p.z-150-25*G1),-70,-10)*step(runs(p,17,60,7),1.,1.7)*step(G1,-.2,1.);c=mix(c,.55*k,(26,25,24)) # shoe marks
 e=1.25*p.crest+.42*G2+.34*G3+.16*G4+.95*low+.25*G1;gone=step(e-(.6 if 'louver' in p.key else 0),1.74,1.86);soft=step(e,1.,1.7)
 R0=n(p.S('Rust004','Color',3,3).mean(2)) if p.S('Rust004','Color',3,3).ndim==3 else n(p.S('Rust004','Color',3,3))
 b=full(p,(118,116,111))*(1+.06*R0)[...,None];rr=step(1.6*low+.5*G2+.4*G3+.3*R0,.5,1.4);b=mix(b,.85*rr,(80,58,43));b=mix(b,.3*rr*step(G3+.4*R0,.2,1.6),(118,80,50))
 c=mix(c,.3*soft*low,(96,72,52));c=c*(1-gone)[...,None]+b*gone[...,None];r=r*(1-gone)+(.42+.36*rr)*gone;m=.75*gone*(1-rr);h=h-.09*gone
 return dirt(p,q,c,sat(r),sat(m),h,s,grime=(40,37,33),dust=(118,113,103))
def case(p,w):return paintwork(p,w,(97,98,97),'case')
def door(p,w):return paintwork(p,w,(72,73,73),'door')
def hinge(p,w):
 c,r,m,h,s=paintwork(p,w,(92,93,92),'hinge');z=(p.z-p.z.min())/62.*5;k=np.exp(-((z-np.round(z))/.045)**2)*(z>.4)*(z<4.6)*(np.abs(p.N[...,2])<.5);return mix(c,.85*k,(44,32,25)),sat(r+.2*k),m*(1-k),h-.25*k,s
def steel(p,w):
 a=n(p.S('Metal009','Roughness',4,3)) if 'Metal009' in sc.ROWS else n(p.S('PaintedMetal009','Roughness',4,3));c=full(p,(128,127,123))*(1+.03*a)[...,None];r=.36+.04*a;m=np.full(p.shape,.9,'f');h=.5+.02*a;s=p.slope('PaintedMetal009',4.,6.,3)
 if not w:return c,r,m,h,s
 G=grain(p,6,16);G3=grain(p,7,5);k=step(G+.6*G3-.8*p.crest,.0,1.5);c=mix(c,.5*k,(84,79,71));r=r+.17*k;c=mix(c,.4*p.crest,(172,171,166));k=step(G3+.4*G-1.*p.crest,1.3,1.9);c=mix(c,.7*k,(112,72,46));r=r+.3*k;m=m*(1-.8*k)
 return dirt(p,soil(p),c,sat(r),sat(m),h,s,grime=(40,36,31),dust=(120,112,98))
if __name__=='__main__':run(globals())
