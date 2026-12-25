"""Brown sandy soil skin (the game's picture is 104,84,61, its light parts 148,123,95) with crumbs, pale root threads and knife marks; ends with a true spiral of soil and pressed dark green grass, drawn blade by blade; cut edge soil outside, roots, grass inside. See guide/paint.md."""
from painter import *
from math import pi,cos,sin
A=lambda *a:np.array(a,'f')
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
R,T,N,A0=236.,44.,4,np.radians(205.)
def ramp(f):t=np.clip((f-.3)/.7,0,1);return t*t*(3-2*t)
def layers(y,z):
 "Which turn, how far through its layer (0 soil side, 1 grass side)."
 r=np.hypot(y,z);f=((A0-np.arctan2(z,y))/(2*pi))%1;w=(R-T*ramp(f)-r)/T;k=np.floor(w);return k,w-k,r,f
_C={}
def blades():
 "End seen in (y, z), 480 x 480 mm: grass blades as brightness, tint and height, and how much they cover."
 if 'b' in _C:return _C['b']
 Q=3;n=480*Q;g=np.random.default_rng(5);sh=np.zeros((n,n),'f');ti=np.zeros((n,n),'f');co=np.zeros((n,n),'f')
 for i in range(30000):
  y,z=g.uniform(-238,238,2);r=np.hypot(y,z)
  if r>232:continue
  k,w,_,f=layers(y,z);core=k>=N or r<16
  if not core and not(.55+.10*g.normal()<w<1.02):continue
  t=np.arctan2(z,y)+pi/2;a=g.uniform(0,2*pi) if core else t+g.normal(0,.42)+(pi if g.random()<.5 else 0);l=g.uniform(9,30) if core else g.uniform(8,24);b=g.normal(0,.35);P=[(y,z)]
  for j in range(6):a+=b/6;P.append((P[-1][0]+cos(a)*l/6,P[-1][1]+sin(a)*l/6))
  P=np.int32(np.round((A(*P)+240)*Q*16));v=.45+.55*(i/30000)+g.normal(0,.10);q=1. if g.random()<.13 else 0.;th=int(g.integers(2,5))
  cv.polylines(sh,[P],False,float(v*.72),th+2,cv.LINE_AA,4);cv.polylines(sh,[P],False,float(v),th,cv.LINE_AA,4);cv.polylines(ti,[P],False,float(q),th+1,cv.LINE_AA,4);cv.polylines(co,[P],False,1.,th+2,cv.LINE_AA,4)
 _C['b']=(sh,ti,co,Q);return _C['b']
def threads():
 "Root threads on the skin, laid out along the sheet: 1560 x 540 mm."
 if 't' in _C:return _C['t']
 Q=3;g=np.random.default_rng(9);im=np.zeros((540*Q,1560*Q),'f')
 for i in range(11000):
  x,y,a=g.uniform(0,1560),g.uniform(0,540),g.uniform(0,2*pi);P=[(x,y)]
  for j in range(int(g.integers(4,16))):a+=g.normal(0,.55);P.append((P[-1][0]+3.6*cos(a),P[-1][1]+3.6*sin(a)))
  cv.polylines(im,[np.int32(np.round(A(*P)*Q*16))],False,float(g.uniform(.25,1.)),1 if g.random()<.82 else 2,cv.LINE_AA,4)
 _C['t']=(im,Q);return _C['t']
def pick(im,p,u,v,Q):k=max(1e-3,.45*Q/max(p.s,.2));im=cv.GaussianBlur(im,(0,0),k) if k>.45 else im;return cv.remap(im,np.float32(u*Q),np.float32(v*Q),cv.INTER_LINEAR,borderValue=0)
def earth(p,sd,u,v):
 "Crumbly soil, scraped lengthwise by the sod cutter: ridges, crumbs, dark cracks. Colour and height in millimetres."
 wu=u+3*soft(sd+8,u/30,v/30);wv=v+3*soft(sd+9,u/30,v/30);f=lambda i,a,b:soft(sd+i,wu/a,wv/b)
 A_,B=f(0,90.,120.),f(1,16.,34.);r1=1-np.abs(f(2,4.4,10.));r2=1-np.abs(f(3,2.1,4.2));d,e=f(4,1.7,2.4),f(5,.8,1.)
 H=.45*B+.75*r1+.45*r2+.22*d+.12*e;k=np.tanh(.75*(H-.45));crack=step(-H-.15*d,-.1,.9);crumb=step(f(6,2.6,3.2)+.4*e,1.5,2.1);H=H+.55*crumb-.35*crack
 c=full(p,(128,102,73))*(1+.20*k+.03*A_+.05*B+.05*d+.04*e)[...,None];c=mix(c,.50*crack,(62,45,30));c=mix(c,.45*crumb,(166,139,104));c=mix(c,.30*step(f(7,1.9,2.6),1.6,2.2),(70,52,35));return c,H,.85+.05*A_+.05*B-.03*k+.03*d
def finish(p,c,r,H,m0=None,dusty=.5):
 q=soil(p);q.dust=dusty*q.dust;r=r+.045*soft(3,p.u/70,p.v/70)+.03*soft(4,p.u/16,p.v/16);return dirt(p,q,c,sat(np.clip(r,.6,.98)),np.zeros(p.shape,'f'),.5+.04*H,folds(p,H),grime=(56,42,28),dust=(150,126,94))
# the name soil belongs to the painter's shared masks, so the skin keeps its own name here
def skin(p,w):
 u,v=p.u.astype('f'),p.v.astype('f');c,H,r=earth(p,10,u,v);im,Q=threads();t=pick(im,p,u,v,Q)*step(soft(20,u/60,v/60)+.4*soft(21,u/17,v/17),-1.6,.4);c=mix(c,.60*t,(186,163,125));H=H+.35*t
 k=np.zeros(p.shape,'f')
 for a,s_ in((188.,1),(561.,2),(1034.,3)):d=v*0+u-a-5*soft(30+s_,v/160,0*v);k=np.maximum(k,ga(d,1.4)*step(soft(33+s_,v/45,0*v),-.6,.3)) # knife marks across
 c=mix(c,.55*k,(66,49,33));H=H-1.3*k
 if not w:return c,r,0*r,.5+.04*H,folds(p,H)
 p.ao=np.maximum(p.ao,.5);G=soft(40,u/210,v/150);c=mix(c,.10*step(G,.1,1.8),(98,75,51));c=mix(c,.08*step(-G,.4,1.9),(160,134,100));g=step(soft(41,u/2.2,v/14)+.7*soft(42,u/70,v/70),2.6,3.1);c=mix(c,.5*g,(98,104,58));return finish(p,c,r,H)
def ends(p,w):
 y,z=p.y.astype('f'),(p.z-237.).astype('f');k,q,r_,f=layers(y,z);core=np.maximum(step(k,N-.5,N-.4),step(20-r_,0,8));c,H,r=earth(p,50,y,z);n_=.07*soft(60,y/9,z/9)+.03*soft(61,y/3,z/3)
 g=np.maximum(step(q+n_,.54,.64)*(1-step(q,.985,1.)),core);root=step(q+n_,.34,.56)*(1-g);c=mix(c,.30*root,(170,148,112));c=c*(1-.38*ga(q,.05)*(1-core)*(r_<R-8))[...,None]
 sh,ti,co,Q=blades();s_,t_,o=[pick(i,p,y+240,z+240,Q) for i in(sh,ti,co)]
 cg=full(p,(60,80,50))*(.22+1.02*s_)[...,None];cg=mix(cg,.75*t_,(126,122,76));cg=mix(cg,1-sat(o),(34,42,22));k_=np.maximum(g*.92,.85*sat(o)*step(q+n_,.40,.60)*(1-step(q,.99,1.01)));c=c*(1-k_)[...,None]+cg*k_[...,None];H=H*(1-k_)+(1.5*s_-.5)*k_;r=r*(1-k_)+(.74+.06*s_)*k_
 if not w:return c,r,0*r,.5+.04*H,folds(p,H)
 p.ao=np.maximum(p.ao,.42);G=soft(70,y/75,z/75);c=c*(1+.05*G)[...,None];c=mix(c,.28*step(soft(71,y/24,z/24)+.5*G,.9,2.)*k_,(136,128,76));c=mix(c,.4*step(soft(72,y/3.4,z/3.4),1.9,2.5),(126,101,73));return finish(p,c,r,H,dusty=.3)
def cut(p,w):
 u,v=p.u.astype('f'),p.v.astype('f');q=u/T;c,H,r=earth(p,80,v,u);n_=.08*soft(90,v/11,u/40)+.03*soft(91,v/3,u/9);g=step(q+n_,.62,.72);b=soft(92,v/1.5,u/22);c=mix(c,.3*step(q+n_,.4,.6)*(1-g),(176,154,118));cg=full(p,(62,82,50))*(.72+.24*b)[...,None];cg=mix(cg,.7*step(soft(93,v/1.7,u/26),1.2,1.7),(126,122,76));c=c*(1-g)[...,None]+cg*g[...,None];H=H*(1-g)+.5*b*g
 if not w:return c,r,0*r,.5+.04*H,folds(p,H)
 p.ao=np.maximum(p.ao,.42);return finish(p,c,r,H,dusty=.3)
if __name__=='__main__':run(globals())
