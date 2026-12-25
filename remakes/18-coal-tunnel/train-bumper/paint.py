"""Scuffed orange yellow machine paint with brown film and bare rusty edges, the old model's SRR stencil on both braces, dark bolts, black rubber rubbed blue grey. See guide/paint.md."""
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
FZ,WZ=182.,91.
BR=(((-580.2,-166.5,513.0),(.24163,.87602,.41739),(.42091,-.48218,.76833),(-.87433,.00997,.48523)),((593.0,-166.5,513.0),(-.2425,.87582,.41729),(-.42082,-.48252,.76817),(.87413,.01067,.48558))) # braces: middle, along, up, out
SRR=(300,126) # stencil in mm: letters between two bars
@lru_cache(1)
def stencil():
 Q=6;im=Image.new('L',(SRR[0]*Q,SRR[1]*Q),0);d=ImageDraw.Draw(im);d.rectangle([0,0,SRR[0]*Q,13*Q],fill=255);d.rectangle([0,(SRR[1]-13)*Q,SRR[0]*Q,SRR[1]*Q],fill=255)
 f=font('ariblk.ttf',600);x=4;W_=(SRR[0]-8-2*10)/3
 for t in 'SRR':
  b=f.getbbox(t);g=Image.new('L',(b[2]-b[0],b[3]-b[1]),0);ImageDraw.Draw(g).text((-b[0],-b[1]),t,fill=255,font=f);im.paste(g.resize((int(W_*Q),76*Q),Image.LANCZOS),(int(x*Q),25*Q));x+=W_+10
 return np.asarray(im).astype('f')/255,Q
def marks(p):
 "SRR on both sides of both braces, read from the side one stands on."
 o=np.zeros(p.shape,'f')
 if 'brace' not in p.key:return o
 im,Q=stencil();c,t,u,f=[np.array(v,'f') for v in BR['brace1' in p.key]];d=p.P-c;s=np.sign((p.N@f));on=(np.abs(p.N@f)>.95)*(np.abs(d@f)<14)
 r=np.cross(u,f);a=(d@r)*s;b=d@u;im=cv.GaussianBlur(im,(0,0),max(.6,Q/max(p.s,.3)*.30));return on*cv.remap(im,np.float32((a+SRR[0]/2)*Q),np.float32((SRR[1]/2-b)*Q),cv.INTER_LINEAR)
def yellow(p,w):
 "Thick orange yellow machine paint: scuffed grey-brown, dark in the recesses, bare and rusty at edges, bolts and joints."
 G=[grain(p,i,g) for i,g in((3,420),(5,140),(7,48),(9,16),(11,6))];c=full(p,(196,132,38))*(1+.03*G[2]+.02*G[3]+.02*G[4]+.03*G[1])[...,None];r=.50+.03*G[3]+.02*G[4]+.03*G[1];m=np.zeros(p.shape,'f');H=.10*G[4]+.12*G[3];h=np.full(p.shape,.55,'f');s=folds(p,H)+p.slope('PaintedMetal009',1.6,13.,4)+.5*p.slope('Plastic010',2.5,7.,64);K=marks(p)
 if not w:return mix(c,.94*K,(30,29,28)),r,m,h,s
 p.ao=np.maximum(p.ao,.42);q=soil(p);up=sat(p.N[...,2]);o_=sum(map(ord,p.key))%37;t_=.8*soft(31,p.v/330+o_,p.u/26+o_)+.6*soft(32,p.v/120+o_,p.u/11+o_) if p.key.endswith('/b') else soft(31,(p.x+p.y*.9)/170,(p.z*1.2+p.y*.35)/38) # streaks run along the beams
 c=mix(c,.38*step(G[0]+.6*G[1],-.2,1.7),(190,138,58));c=mix(c,.26*step(-G[0]+.5*G[1],.1,1.8),(196,116,24)) # faded and richer fields, as in the old picture
 k=step(G[1]+.5*G[2]+.3*G[3],.6,2.1);c=mix(c,.34*k,(120,98,60));r=r+.08*k # brown grey film
 k=step(t_+.3*G[2]+.35*G[3]+.3*G[4],.75,2.5);c=mix(c,.60*k,(78,68,54));r=r+.1*k # scuffs, slanting
 c=mix(c,.94*K*(1-.35*step(G[3]+.5*G[4],.9,1.8)),(30,29,28));r=r+.06*K
 e=1.15*p.crest+.46*G[2]+.42*G[3]+.24*G[4]+.25*G[1]+.16*grain(p,92,2.6)
 if 'floor' in p.key:
  end=np.minimum(p.y+1173,1064-p.y);e=e+.9*np.exp(-np.maximum(end,0)/22.)+.35*np.exp(-np.maximum(p.z,0)/22.);b=np.abs((p.y+1088+86)%172-86);bd=np.hypot(b,p.z-WZ)*(np.abs(p.N[...,0])>.8)+1e3*(np.abs(p.N[...,0])<=.8);e=e+.75*np.exp(-np.maximum(bd-29,0)/9.)
  k=np.exp(-np.maximum(bd-29,0)/16.)*step(G[2]+.6*G[3]+.6,-.6,1.4);c=mix(c,.55*k,(84,66,46));run=(np.abs(p.N[...,0])>.8)*ga(b+3*G[3],15)*step(WZ-p.z,14,34)*(p.z<WZ);c=mix(c,.42*run,(112,72,42)) # dirt and rust below the bolts
 if 'cross' in p.key:e=e+.7*np.exp(-np.maximum(np.minimum(p.x+581,575-p.x),0)/16.)
 if 'post' in p.key or 'brace' in p.key:
  j=np.maximum(p.z-(196 if 'post' in p.key else FZ),0);j=j if 'post' in p.key else np.minimum(j,np.maximum(540-p.y,0));W=np.exp(-j/9.);s=s+folds(p,2.2*W*(1+.25*np.sin((p.x+p.y)/3.2)));c=mix(c,.35*W,(96,72,44));e=e+.35*np.exp(-j/28.) # weld at the joints
 gone=step(e,1.72,1.80);soft_=step(e,1.05,1.72);c=mix(c,.36*soft_,(126,86,44));lip=step(e,1.55,1.70)*(1-gone);c=mix(c,.35*lip,(150,140,118));b=rusty(p,G);c=c*(1-gone)[...,None]+b*gone[...,None];r=r*(1-gone)+.80*gone;s=s+folds(p,-.30*gone+.14*G[4]*gone);h=h-.05*gone
 k=step(p.S('Scratches003',i=5,k=1.5),.45,.92)*step(G[1]+.3*G[2],-.1,1.3)*(1-gone);c=mix(c,.42*k,(92,78,58));r=r+.05*k
 k=up*step(G[1]+.6*G[2]+.9,-.6,1.5);c=mix(c,.34*k,(112,98,76));r=r+.16*k # coal dust and grit lying on top
 q.dust=.3*q.dust;return dirt(p,q,c,sat(np.clip(r,.3,.95)),m,h,s,grime=(52,40,26),dust=(116,104,84))
def iron(p,w):
 "Dark bolts and pressed square washers. Bolts share one texture, so everything goes by p.u and p.v."
 G=[soft(60+i,(p.u+300)/g,(p.v+300)/g) for i,g in enumerate((60,24,11,5,2.4))];pad='pad' in p.key and 'bolt' not in p.key;c=full(p,(146,140,130) if pad else (66,68,72))*(1+.05*G[2]+.05*G[3]+.04*G[4])[...,None];r=.52+.05*G[3];m=np.full(p.shape,.25,'f');H=.10*G[3]+.09*G[4];h=np.full(p.shape,.5,'f');s=folds(p,H)+p.slope('Metal049B',2.,7.,9)
 if not w:return c,r,m,h,s
 p.ao=np.maximum(p.ao,.42);k=step(G[1]+.7*G[2]+.5*G[3]+(.2 if pad else -.1),.5,1.7);c=mix(c,.72*k,(98,68,46));r=r+.2*k;m=m*(1-k);k=sat(p.crest)*step(G[2]+.8,-.6,1.);c=mix(c,.5*k,(146,140,130));r=r-.1*k;q=soil(p);q.dust=.3*q.dust;return dirt(p,q,c,sat(r),sat(m),h,s,grime=(38,33,28),dust=(112,102,86))
def rubber(p,w):
 "Hard black rubber, blue grey where trains have rubbed it."
 G=[grain(p,70+i,g) for i,g in enumerate((320,110,38,13,5))];F=grain(p,76,2.6);c=full(p,(37,39,43))*(1+.05*G[2]+.05*G[3]+.04*G[4])[...,None];r=.58+.04*G[3]+.03*G[2];m=np.zeros(p.shape,'f');H=.10*G[4]+.10*F;h=np.full(p.shape,.5,'f');s=folds(p,H)+p.slope('Rubber004',2.,13.,4)
 if not w:return c,r,m,h,s
 p.ao=np.maximum(p.ao,.42);q=soil(p);nose=step(p.y,1040,1165);k=nose*step(G[1]+.5*G[2]+.4*G[3]+.7,-.4,1.5);c=mix(c,.42*k,(82,88,98));r=r-.12*k
 k=step(p.S('Scratches003',i=5,k=1.4),.42,.9)*step(G[1]+.4*G[2]+.6*nose,-.1,1.2);c=mix(c,.50*k,(112,114,118));s=s+folds(p,-.18*k);r=r+.06*k
 e=.8*p.crest+.5*G[2]+.5*G[3]+.3*F;k=step(e,1.55,1.68)*step(p.y,975,1030);c=mix(c,.7*k,(24,24,25));s=s+folds(p,-1.1*k+.25*F*k);r=r+.14*k # torn bits on the lips
 a=np.abs(soft(77,p.x/120,(p.z+p.y)/70)+.3*soft(78,p.x/34,(p.z+p.y)/30));k=step(-a,-.030,-.006)*step(G[1]+.4*G[0],.3,1.2);c=mix(c,.7*k,(17,17,18));s=s+folds(p,-.6*k) # fine cracks
 y=step(grain(p,79,60)+.6*G[3]+.4*F,2.0,2.3)*nose;c=mix(c,.5*y,(150,108,44))
 k=sat(p.N[...,2])*step(G[1]+.5*G[2]+1.,-.4,1.6);c=mix(c,.34*k,(92,86,76));r=r+.14*k
 q.dust=.4*q.dust;return dirt(p,q,c,sat(np.clip(r,.3,.95)),m,h,s,grime=(26,25,24),dust=(104,98,88))
if __name__=='__main__':run(globals())
