"""Prison cell door: white paint in thick old coats, chipped through to brown rust on bars, crossbars and frame, a rusty lock box where the paint curls off in cracked flakes. See guide/paint.md."""
from painter import *
ga=lambda a,b:np.exp(-(a/b)**2)
def full(p,c):return np.broadcast_to(np.array(c,'f'),(*p.shape,3)).copy()
def grain(p,seed,mm):
 "Soft random patches of about mm size, laid out by real position so they run on from piece to piece."
 g=np.random.default_rng(seed);o=np.zeros(p.shape,'f')
 for ax in range(3):
  t=cv.GaussianBlur(g.standard_normal((512,512),dtype='f'),(0,0),1.1);t/=t.std();a,b=[(p.y,p.z),(p.x,p.z),(p.x,p.y)][ax];o+=np.abs(p.N[...,ax])*cv.remap(t,np.float32((a/mm*2+256)%510),np.float32((b/mm*2+256)%510),cv.INTER_LINEAR)
 return o
def rusted(p,G2,G3,G4):c=full(p,(88,63,49))*(1+.08*G3+.05*G4)[...,None];c=mix(c,.4*step(G2+.5*G4,.2,1.6),(124,83,55));return mix(c,.4*step(-G2+.6*G3,.3,1.6),(58,45,39))
def sc1(p,name,kind,k,i):
 a=p.S(name,kind,k,i);return n(a.mean(2) if a.ndim==3 else a)
def G_(p):return [grain(p,i,k) for i,k in((3,300),(5,95),(6,32),(7,11),(8,3.8))]
def brushed(p,w,tone,rough,k=5.,deg=.9):
 a=p.S('Metal009','Color',k,11,True);a=a.mean(2) if a.ndim==3 else a;a=n(a) if False else np.clip((a-a[p.on].mean())/(a[p.on].std()+1e-6),-3,3);b=sc1(p,'Metal055A','Roughness',2.6,12)
 return full(p,tone)*(1+.022*a)[...,None],rough+.015*a+.025*b,np.ones(p.shape,'f'),.55+.01*a,p.slope('Metal009',k,deg,11,True)
def soft(seed,u,v):
 t=cv.GaussianBlur(np.random.default_rng(seed).standard_normal((512,512),dtype='f'),(0,0),1.1);t/=t.std();return cv.remap(t,np.float32((u*2+256)%510),np.float32((v*2+256)%510),cv.INTER_LINEAR)
def folds(p,H):
 "Relief of a height field in millimetres."
 gy,gx=np.gradient(cv.GaussianBlur(H.astype('f'),(0,0),.7));return np.stack([-gx,gy],-1)*p.s
def tight(p,seed,mm):
 "Patches laid out along the piece itself, for thin bars."
 g=np.random.default_rng(seed);t=cv.GaussianBlur(g.standard_normal((512,512),dtype='f'),(0,0),1.1);t/=t.std();return cv.remap(t,np.float32((p.u/mm*2+31)%510),np.float32((p.v/mm*2+77)%510),cv.INTER_LINEAR)
def cells(p,mm,seed):
 "Cracks between old flakes: distance to the border of a random cell, in millimetres."
 g=np.random.default_rng(seed);w,h=int(p.u.max()/mm)+4,int(p.v.max()/mm)+4;P=np.stack(np.meshgrid(np.arange(w),np.arange(h)),-1)+g.uniform(.1,.9,(h,w,2));x,y=p.u/mm+1,p.v/mm+1;i,j=np.floor(x).astype(int),np.floor(y).astype(int);a=np.full(x.shape,9.);b=a.copy()
 for di in(-1,0,1):
  for dj in(-1,0,1):q=P[np.clip(j+dj,0,h-1),np.clip(i+di,0,w-1)];d=np.hypot(x-q[...,0],y-q[...,1]);b=np.where(d<a,a,np.minimum(b,d));a=np.minimum(a,d)
 return ((b-a)*.5*mm).astype('f')
def coat(p,w,lost,seed,big=False):
 "Paint over rust. lost says how much paint is gone at each place."
 a=n(p.S('PaintedMetal014','Roughness',5,61));G0,G1,G2,G3,G4=G_(p);T1,T2,T3=tight(p,seed,34),tight(p,seed+1,11),tight(p,seed+2,4.2)
 c=full(p,(196,196,188))*(1+.014*a)[...,None];r=.44+.04*a;m=np.zeros(p.shape,'f');h=.62+.012*a+.01*G4;H=.10*T2;s0=p.slope('PaintedMetal009',3.,4.,64)
 if not w:return c,r,m,h,s0+folds(p,H)
 p.ao=np.maximum(p.ao,.45);q=soil(p);c=mix(c,.34*step(.7*G0+.6*G1,-.3,1.5),(176,172,154));c=mix(c,.22*step(-G1+.5*G2,.2,1.6),(168,176,172))
 e=(.55*T1+.62*T2+.42*T3 if not big else .75*T1+.45*T2+.25*T3)+lost;gone=step(e,1.18,1.26);edge=sat(cv.GaussianBlur(gone,(0,0),max(1.,.8*p.s))*1.8)*(1-gone)
 k_=cells(p,13. if big else 7.,seed+5);crack=step(.42-k_,0,.3)*step(e,.55,1.05)*(1-gone);c=mix(c,.8*crack,(78,54,38));H=H-.16*crack
 rst=full(p,(92,64,48))*(1+.10*G3+.07*T3)[...,None];rst=mix(rst,.5*step(T2+.5*G2,.1,1.5),(112,72,46));rst=mix(rst,.5*step(-T2+.6*T3,.3,1.6),(74,49,38));rst=mix(rst,.3*step(T3,1.,1.8),(128,88,58))
 yellow=step(e,1.02,1.18)*(1-gone);c=mix(c,.42*yellow,(186,160,112));halo=sat(cv.GaussianBlur(gone,(0,0),max(1.,3.5*p.s))*1.4)*(1-gone);c=mix(c,.26*halo,(156,112,74));c=mix(c,.4*edge,(214,212,202))
 c=c*(1-gone)[...,None]+rst*gone[...,None];r=r+(.36+.05*G4)*gone;H=H-.38*gone+.05*T3*gone+.12*edge;h=h-.18*gone
 sc_=step(q.scr,.42,.9)*(1-gone);c=mix(c,.24*sc_,(140,134,122))
 return c,r,m,h,s0*(1-.5*gone[...,None])+folds(p,H),gone,(G1,G2,G3,G4),q
def paint(p,w):
 k=p.key.split('/')[0];bar=k[:3] in('lon','low','up') or k.startswith(('long','low','up','lock'));flat_=not bar;import zlib
 sd=zlib.crc32(k.encode())%5000;z,x=p.z,p.x;up=step(p.N[...,2],.5,.9);lost=np.zeros(p.shape,'f')
 for a,b in((333,363),(1025,1055),(1225,1255),(1730,1760)):
  d=np.maximum(np.maximum(a-z,z-b),0)
  if bar:lost=np.maximum(lost,.75*ga(d,16)) # rust starts at every weld
 if bar:lost=lost+.42*ga(z-1330,330)-.02+.35*step(130-z,0,110) # hands above the slot, water and mops below
 else:
  if k.startswith('cross'):lost=lost+.42+.40*up+.5*ga(np.min([np.abs(x-v) for v in(-544,-323.5,-107,113.5,333.5,553.5)],0),15)
  else:lost=lost+.05+.5*step(160-z,0,150)+.45*ga(z-1050,320)*(x>0)
  lost=lost+.75*p.crest
 R_=coat(p,w,lost,sd)
 if not w:return R_
 c,r,m,h,s,gone,(G1,G2,G3,G4),q=R_
 if bar: # polished by hands
  rub=ga(z-1330,240)*step(-p.N[...,1],.0,.7)*step(G2+.4,-.4,1.2);c=mix(c,.45*rub*gone,(120,104,92));r=r-.22*rub*gone;m=m+.5*rub*gone;c=mix(c,.25*rub*(1-gone),(150,142,124));r=r-.08*rub
 else:run=step(1-np.abs(p.N[...,2]),.4,.8)*step(tight(p,sd+9,9)*.3+soft(sd+8,x/9+p.y/9,z/150),1.1,2.);c=mix(c,.45*run,(140,92,58));r=r+.1*run
 low=step(110-z,0,100);c=mix(c,.4*low*step(G2+.5*G3+.3,-.4,1.1),(74,62,50))
 return dirt(p,q,c,sat(np.clip(r,.25,.95)),sat(m),h,s,grime=(62,48,36),dust=(146,136,120))
def lock(p,w):
 k=p.key.split('/')[0];front=step(-p.N[...,1],.5,.9);x,z=p.x-492,p.z-884;import zlib
 lost=np.zeros(p.shape,'f')+1.12+.55*p.crest
 lost=lost+.8*ga(np.hypot(x-44,z+41),58)+.35*step(-z,20,130)+.5*ga(np.minimum(np.abs(np.abs(x)-121),200)*(np.abs(np.abs(z)-114)<30)+300*(np.abs(np.abs(z)-114)>=30),20)
 if k in('collar','bolt'):lost=lost+.35
 R_=coat(p,w,lost,zlib.crc32(k.encode())%5000+7,big=k in('cover','box'))
 if not w:return R_
 c,r,m,h,s,gone,(G1,G2,G3,G4),q=R_
 d=np.hypot(x-44,z+38);rub=step(62-d+12*G2,0,34)*front*gone;c=mix(c,.5*rub,(118,98,84));r=r-.26*rub;m=m+.6*rub # keys and knuckles
 if k=='cover':
  g=np.random.default_rng(3);sc=np.zeros(p.shape,'f')
  for i in range(22):t=g.normal(.6,.8);x0,z0=44+g.normal(0,26),-46+g.normal(0,24);l=g.uniform(6,24);a,b=x-x0,z-z0;sc=np.maximum(sc,ga(-a*np.sin(t)+b*np.cos(t),.4)*step(l-np.abs(a*np.cos(t)+b*np.sin(t)),0,4))
  sc=sc*front;c=mix(c,.6*sc,(158,146,132));m=m+.5*sc;r=r-.12*sc
  for sx,sz in((-1,-1),(1,-1),(1,1),(-1,1)):v=ga(x-sx*121+1.5*np.sin(z/9),4.5)*step(sz*114-z,4,12)*np.exp(-np.maximum(sz*114-z,0)/42);c=mix(c,.55*v*front,(92,56,36))
 return dirt(p,q,c,sat(np.clip(r,.22,.95)),sat(m),h,s,grime=(48,36,28),dust=(136,122,104))
def bolt(p,w):return lock(p,w)
if __name__=='__main__':run(globals())
