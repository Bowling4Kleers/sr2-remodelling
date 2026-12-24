"""Rust as on the old picture (average 100,81,66): brown ground, orange patches, thin grey remains of the surface, long soft runs. Cast surface with scale lifting in patches and fine pits, no shell growth, because copies also stand on land. See guide/paint.md."""
from painter import *
from math import pi
ga=lambda a,b:np.exp(-(a/b)**2)
def full(p,c):return np.broadcast_to(np.array(c,'f'),(*p.shape,3)).copy()
def soft(seed,u,v):
 "Soft random field, u and v already divided by the size wanted."
 t=np.random.default_rng(seed).standard_normal((512,512),dtype='f');t=cv.GaussianBlur(np.pad(t,8,'wrap'),(0,0),1.1)[8:-8,8:-8];t/=t.std();return cv.remap(t,np.float32((u*2+256)%512),np.float32((v*2+256)%512),cv.INTER_LINEAR,borderMode=cv.BORDER_WRAP)
def grain(p,seed,mm):
 "Laid out by real position so it runs on from piece to piece."
 o=np.zeros(p.shape,'f')
 for ax in range(3):a,b=[(p.y,p.z),(p.x,p.z),(p.x,p.y)][ax];o+=np.abs(p.N[...,ax])*soft(seed,a/mm,b/mm)
 return o
def folds(p,H):
 "Relief of a height field in millimetres."
 gy,gx=np.gradient(cv.GaussianBlur(H.astype('f'),(0,0),.6));return np.stack([-gx,gy],-1)*p.s
def scale(p,sd,k=1.):
 "Old rust on thick cast steel. Returns color, relief in mm, roughness and the noise layers."
 G=[grain(p,sd+i,g) for i,g in enumerate((620,210,78,30,12,5.))];e=G[1]+.65*G[2]+.4*G[3]+.15*G[4];la=step(e,.35,.5)+step(e,1.35,1.5);rim=ga(e-.35,.12)+ga(e-1.35,.11);pit=step(-G[4]-.6*G[5]+.3*G[2],1.35,2.1)
 H=k*(1.5*la+.9*G[3]+.75*G[4]+.6*G[5]-1.7*pit)
 c=full(p,(108,87,71))*(1+.05*G[0]+.06*G[2]+.05*G[3]+.05*G[4]+.06*G[5])[...,None];o=step(G[2]*.6+.9*soft(sd+9,(p.x+p.y*.5)/150,(p.y-p.x*.5)/60+p.z/60)+.3*G[4],.45,1.5);c=mix(c,.50*o,(144,94,58));g=step(e+.35*G[5],.9,1.7);c=mix(c,.70*g,(134,127,118));c=mix(c,.45*rim*step(G[3],-.8,.8),(128,78,46));c=mix(c,.42*step(-e+.3*G[4],.8,2.),(74,55,46));c=mix(c,.5*pit,(58,42,35))
 return c,H,.84+.025*G[3]+.03*G[5]-.07*g+.03*o,G,e
def steel(p,w):
 bl=p.key.startswith('blade');sd={'h':500,'c':540}.get(p.key[0],580);c,H,r,G,e=scale(p,sd,.7 if bl else .4);R=np.hypot(p.x-493,p.y-97.5);s=folds(p,H)
 if not w:return c,r,0*r,.5+.015*H,s
 p.ao=np.maximum(p.ao,.42);up=step(p.N[...,2],.2,.8);an=np.arctan2(p.y-97.5,p.x-493)
 if not bl:
  wall=1-step(np.abs(p.N[...,2]),.45,.8);t=soft(sd+20,an*11,p.z/900)+.5*soft(sd+21,an*34,p.z/500);run=wall*step(t+.2*G[3],.5,1.6);c=mix(c,.42*run,(84,58,42));c=mix(c,.30*wall*step(-t+.2*G[3],.7,1.8),(136,96,64));r=r+.03*run
  v=up*(R>700)*(R<862)*(p.z<700);c=mix(c,.45*sat(v*(.8+.3*G[2])),(66,52,42)) # dirt lies in the bolt ring
 else:
  k=np.clip((1500-R)/600,0,1);c=mix(c,.22*k*step(G[2],-.6,1.),(80,60,48));t=step(R,2150,2700)*step(G[2]+.4*G[3],-.2,1.3);c=mix(c,.26*t,(132,122,110)) # tips scoured paler
 k=step(G[0]+.5*G[1],.5,1.8);c=mix(c,.20*k,(86,68,56));r=r+.05*G[0]+.045*G[1];q=np.maximum(p.crest-.2,0);c=mix(c,.25*step(q+.2*G[4],.3,.9),(136,112,92))
 q=soil(p);q.dust=.3*q.dust;q.grime=.7*q.grime;return dirt(p,q,c*1.04,sat(np.clip(r,.4,.97)),0*r,.5+.015*H,s,grime=(48,38,31),dust=(132,120,102))
def bolt(p,w):
 c,H,r,G,e=scale(p,660,.35);H=H+.5*soft(671,p.u/4,p.v/4);s=folds(p,H);c=c*1.05
 if not w:return c,r,0*r,.5+.03*H,s
 p.ao=np.maximum(p.ao,.45);return dirt(p,soil(p),c,sat(np.clip(r,.4,.97)),0*r,.5+.03*H,s,grime=(48,38,31),dust=(132,120,102))
if __name__=='__main__':run(globals())
