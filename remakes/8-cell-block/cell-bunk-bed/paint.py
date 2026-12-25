"""Prison bunk: blue-grey enamel chipped to rust on posts, rails and decks, cotton sheets with folds, sweat rings and soil, a limp pillow with a head mark. See guide/paint.md."""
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
 gy,gx=np.gradient(cv.GaussianBlur(H.astype('f'),(0,0),.8));return np.stack([-gx,gy],-1)*p.s
def crease(x,y,a,b,w,bend=0.):
 "One soft fold from a to b: a rounded ridge that thins out at both ends."
 a,b=np.array(a,float),np.array(b,float);l=np.linalg.norm(b-a);d=(b-a)/l;t=((x-a[0])*d[0]+(y-a[1])*d[1])/l;q=(x-a[0])*-d[1]+(y-a[1])*d[0]-bend*4*t*(1-t);k=np.clip(4*t*(1-t),0,1)**.6;return ga(q,w*(.55+.45*k))*k
def enamel(p,w):
 a=n(p.S('PaintedMetal014','Roughness',5,61));G0,G1,G2,G3,G4=G_(p);k=p.key.split('/')[0];c=full(p,(98,107,111))*(1+.025*a)[...,None];r=.47+.05*a;m=np.zeros(p.shape,'f');h=.6+.02*a+.008*G4;s=p.slope('PaintedMetal009',3.,5.,64)
 if not w:return c,r,m,h,s
 p.ao=np.maximum(p.ao,.4);q=soil(p);c=mix(c,.36*step(.7*G0+.6*G1,-.3,1.5),(80,88,90));c=mix(c,.30*step(-G1+.5*G2,.3,1.6),(122,127,124))
 deck=k.startswith('deck');up=step(p.N[...,2],.5,.9);dn=step(-p.N[...,2],.5,.9);post=k.startswith('post');rail=k.startswith('rail')
 # hands and shoes: posts between knee and chest, tops of the climbing rails, long edge of the deck
 use=.45*(post*(ga(p.z-1250,260)+.9*step(330-p.z,0,240)))+.55*rail*up+.55*(deck*step(np.abs(p.N[...,1]),.6,.9)*ga(p.x-150,700));e=.62*G2+.62*G3+.40*G4+1.15*p.crest+use+.35*step(.75-p.ao,0,.4)
 chip=step(e,1.42,1.56);thin=step(e,.95,1.4)*(1-chip);c=mix(c,.35*thin,(128,130,124));R=rusted(p,G2,G3,G4);c=c*(1-.95*chip)[...,None]+R*.95*chip[...,None];r=r+.30*chip;h=h-.16*chip
 lip=sat(cv.GaussianBlur(chip,(0,0),max(1.,.7*p.s))*1.7)*(1-chip);c=mix(c,.35*lip,(148,150,143))
 bare=chip*step(use+.7*p.crest+.3*G3,.55,1.2);c=mix(c,.6*bare,(128,124,116));r=r-.24*bare;m=m+.75*bare
 halo=sat(cv.GaussianBlur(chip,(0,0),max(1.,4*p.s))*1.5)*(1-chip);c=mix(c,.34*halo,(116,84,58))
 if deck:
  run=step(soft(71,p.x/9.+p.y/9.,p.z/120)+.5*G1,.8,1.9)*(1-up)*(1-dn);c=mix(c,.42*run,(108,74,48));r=r+.10*run
  for j in(-430.,430.):c=mix(c,.35*dn*ga(np.abs(np.abs(p.x-j)-31),5.)*step(G2,-.6,1.),(92,60,40)) # rust along the stiffener welds
  u_=dn*step(.8*G1+.5*G2,.35,1.3);c=mix(c,.55*u_,(106,76,54));r=r+.14*u_
 if post:
  for z in(738.,1602.,1905.,464.,1512.):t=ga(p.z-z,26)*step(G2+.6*G3,-.4,1.1);c=mix(c,.40*t,(110,76,50));r=r+.08*t
  low=step(300-p.z,0,260);sm=low*step(soft(77,p.x/30+p.y/30,p.z/7)+.4*G2,.5,1.5);c=mix(c,.5*sm,(44,44,43));r=r-.06*sm
 sc_=step(q.scr,.42,.9);c=mix(c,.34*sc_,(142,144,138));h=h-.03*sc_
 return dirt(p,q,c,sat(np.clip(r,.25,.95)),sat(m),h,s,grime=(48,43,36),dust=(140,134,122))
def cloth(p,rgb,sd):
 "Plain cotton: threads, thin and thick places."
 b=p.S('Fabric030','Roughness',9.,4);b=n(b);c=full(p,rgb)*(1+.022*b+.02*soft(sd,p.x/60,p.y/60))[...,None];return c,.87+.025*b,np.zeros(p.shape,'f'),.5+.02*b,p.slope('Fabric030',9.,9.,4)
def sheet(p,w):
 k=p.key.split('/')[0];sd=300 if k.endswith('0') else 340;g=np.random.default_rng(sd);x,y=p.x,p.y;top=step(p.N[...,2],.5,.9);py=-20. if k.endswith('0') else -114.
 c,r,m,h,s=cloth(p,(184,177,159),sd)
 if not w:return c*np.array([.80,.82,.855],'f'),r,m,h,s
 p.ao=np.maximum(p.ao,.35+.5*top);H=np.zeros(p.shape,'f')
 for i in range(26): # pulled toward the hips and toward the turned corner
  a=(g.uniform(-520,1150),g.uniform(-470,470));t=g.normal(1.15,.38)*(1 if g.random()<.75 else -1);l=g.uniform(160,520);H+=g.uniform(4.,9.)*crease(x,y,a,(a[0]+l*np.cos(t),a[1]+l*np.sin(t)),g.uniform(6,14),g.uniform(-34,34))
 for i in range(9):t=np.pi*(.12+.19*i)+g.normal(0,.08);a=(-915+250*np.cos(t),py+320*np.sin(t));l=g.uniform(60,190);H+=g.uniform(3.5,7)*crease(x,y,a,(a[0]+l*np.cos(t),a[1]+l*np.sin(t)),g.uniform(5,9)) # pressed out by the pillow
 X=p.x+p.y*.0;side=1-top;H+=side*2.4*(soft(sd+3,(x+y*1.)/26,p.z/210)) # tucked in: upright pleats
 H+=3.*soft(sd+4,(x*.5+y*.86)/150,(x*.86-y*.5)/34)+.7*soft(sd+5,(x*.8-y*.6)/60,(x*.6+y*.8)/14)
 edge=-600+300*step(y,-60,470)+9*soft(sd+6,y/120,y*0+2)-x;turn=step(edge,-1.2,1.2)*top;H+=3.4*turn+1.3*ga(edge-9,3.) # sheet folded back at the head end, with its hem
 seam=ga(edge-19,.9)*top;H-=.7*seam;c=mix(c,.62*turn,(206,202,192));c=mix(c,.34*ga(np.minimum(edge+1.5,0),7)*(edge<0)*top,(120,110,94));c=mix(c,.22*seam,(150,143,130))
 L=cv.GaussianBlur(H.astype('f'),(0,0),max(1.,3*p.s))-cv.GaussianBlur(H.astype('f'),(0,0),max(1.,16*p.s));c=c*(1+.028*np.clip(L,-3,3))[...,None]
 G0,G1,G2,G3,G4=G_(p);q=soil(p);c=mix(c,.30*step(.8*G0+.5*G1,-.2,1.7),(178,168,144));body=ga(x-60,620)*ga(y,300)*top;c=mix(c,.34*body*step(G1+.5*G2+.7,-.6,1.4),(172,161,136))
 for X_,Y_,R,k_ in((-330.,60.,150.,.8),(-250.,-60.,95.,.7),(170.,-150.,84.,1.),(255.,-120.,52.,.9),(720.,180.,110.,.5)): # sweat dries with a dark rim
  if sd==340:X_,Y_=X_+190,-Y_*.8
  d=np.hypot(x-X_,(y-Y_)*1.15)*(1+.09*G1+.07*G2)-R;c=mix(c,.30*k_*step(-d,-6,26)*top,(186,160,112));c=mix(c,.42*k_*ga(d+4,5.)*step(G2+.8,-.6,1.2)*top,(150,116,72))
 d=np.hypot(x-150,(y+40)*1.6)*(1+.22*G2+.16*G3)-62;c=mix(c,.34*step(-d,-4,16)*top*(sd==300 or 1),(168,106,62)) # rusty brown mark of the original
 hem=step(p.crease+.7*step(.85-p.ao,0,.4),.15,1.)*step(G2+.8,-.4,1.2);c=mix(c,.40*hem,(128,117,98));c=mix(c,.30*side*step(G1+.5*G2,-.3,1.3),(158,147,124));c=mix(c,.10*sat(q.speck*1.2),(120,108,90))
 c=c*np.array([.80,.82,.855],'f') # grayer and a little darker than the pillow, as in the game
 return c,sat(r+.03*G2),m,sat(h),s+folds(p,H)
def pillow(p,w):
 k=p.key.split('/')[0];sd=400;cx,cy,t=((-915.,-20.,6.5) if k.endswith('0') else (-915.,-114.,-10.9));t=np.radians(t);X,Y=p.x-cx,p.y-cy;x,y=X*np.cos(t)+Y*np.sin(t),-X*np.sin(t)+Y*np.cos(t);g=np.random.default_rng(sd);c,r,m,h,s=cloth(p,(172,165,160),sd)
 if not w:return c,r,m,h,s
 H=2.4*soft(sd+1,(x*.6+y*.8)/90,(x*.8-y*.6)/24)+.7*soft(sd+2,x/40,y/11);E=np.minimum(232-np.abs(x),306-np.abs(y))
 for sx in(-1,1):
  for sy in(-1,1):
   for i in range(4):f=.35+.32*i+g.normal(0,.05);a=(sx*(205-6*i),sy*(275-5*i));l=g.uniform(70,170);H+=g.uniform(3.5,7.)*crease(x,y,a,(a[0]-sx*l*np.cos(f),a[1]-sy*l*np.sin(f)),g.uniform(5,9),g.uniform(-9,9)) # drawn from the four corners
 for i in range(6):f=g.uniform(0,6.28);a=(-23+g.normal(0,30),24+g.normal(0,30));l=g.uniform(70,150);H+=g.uniform(-3.4,-1.8)*crease(x,y,a,(a[0]+l*np.cos(f),a[1]+l*np.sin(f)),g.uniform(6,10),g.uniform(-14,14))
 H+=1.6*step(E,2.,12.)*soft(sd+5,(x+y)/9.,E/60.)*step(34-E,0,26);seam=ga(E-9.,.9);H-=.6*seam # gathers and stitching along the seam
 L=cv.GaussianBlur(H.astype('f'),(0,0),max(1.,3*p.s))-cv.GaussianBlur(H.astype('f'),(0,0),max(1.,14*p.s));c=c*(1+.03*np.clip(L,-3,3))[...,None];up=step(p.N[...,2],.0,.5)
 G0,G1,G2,G3,G4=G_(p);q=soil(p);c=mix(c,.25*step(.7*G1+.5*G2,-.3,1.5),(168,158,146));head=np.exp(-((x+23)/125)**2-((y-24)/135)**2)*up;c=mix(c,.42*head*step(G2+1.2,-.5,1.4),(150,138,122))
 for X_,Y_,R,k_ in((-90.,150.,62.,1.),(-40.,185.,44.,.8),(95.,-130.,50.,.6)):d=np.hypot(x-X_,y-Y_)*(1+.09*G2+.05*G3)-R;c=mix(c,.30*k_*step(-d,-4,16)*up,(176,146,98));c=mix(c,.40*k_*ga(d+3,3.6)*up*step(G2+.8,-.6,1.2),(142,110,72))
 c=mix(c,.22*seam,(140,132,124));c=mix(c,.32*(1-up),(150,142,132));c=mix(c,.10*sat(q.speck*1.2),(116,106,94))
 c=c*np.array([1.13,1.145,1.16],'f') # the lightest thing on the bed
 return c,sat(r+.03*G2),m,sat(h),s+folds(p,H)
def plug(p,w):
 a=sc1(p,'Plastic012A','Roughness',3.,7);_,G1,G2,G3,G4=G_(p);c=full(p,(34,34,35))*(1+.05*a)[...,None];r=.55+.05*a;m=np.zeros(p.shape,'f');h=.5+.02*a;s=p.slope('Plastic012A',3.,5.,7)
 if w:k=step(p.crest+.4*G3,.6,1.2);c=mix(c,.4*k,(88,87,84));return dirt(p,soil(p),c,sat(r),m,h,s,grime=(52,47,40),dust=(128,122,111))
 return c,r,m,h,s
def bolt(p,w):
 a=sc1(p,'Metal041A','Roughness',1.5,4);_,G1,G2,G3,G4=G_(p);c=full(p,(112,114,110))*(1+.05*a)[...,None];r=.46+.05*a;m=np.full(p.shape,.85,'f');h=.5+.02*a;s=p.slope('Metal041A',1.5,5.,4)
 if w:k=step(.6*G3+.6*G4+.7,-.2,1.1);R=rusted(p,G2,G3,G4);c=c*(1-.8*k)[...,None]+R*.8*k[...,None];r=r+.3*k;m=m*(1-.9*k);return dirt(p,soil(p),c,sat(r),sat(m),h,s,grime=(40,32,25),dust=(130,118,104))
 return c,r,m,h,s
if __name__=='__main__':run(globals())
