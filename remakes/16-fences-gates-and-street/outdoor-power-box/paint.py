"""Warm grey weathered zinc with cloudy flakes, tones measured from the old model, thin rust at joints, screws and lower folds; the old model's yellow high voltage triangle printed on the cabinet door. No words, no numbers: the same run hangs in two places. See guide/paint.md."""
from painter import *
from math import pi
ga=lambda a,b:np.exp(-(a/b)**2)
def full(p,c):return np.broadcast_to(np.array(c,'f'),(*p.shape,3)).copy()
def soft(seed,u,v):
 "Soft random field, u and v already divided by the size wanted."
 t=np.random.default_rng(seed).standard_normal((512,512),dtype='f');t=cv.GaussianBlur(np.pad(t,8,'wrap'),(0,0),1.1)[8:-8,8:-8];t=np.pad(t/t.std(),(0,1),'wrap');return cv.remap(t,np.float32((u*2+256)%512),np.float32((v*2+256)%512),cv.INTER_LINEAR)
def grain(p,seed,mm,tall=1.):
 "Laid out by real position so it runs on from piece to piece."
 o=np.zeros(p.shape,'f')
 for ax in range(3):a,b,k=[(p.y,p.z,tall),(p.x,p.z,tall),(p.x,p.y,1.)][ax];o+=np.abs(p.N[...,ax])*soft(seed+1000*ax,a/mm,b/mm/k) # own pattern per direction: a shared one lines up into fur on sloped faces
 return o
def runs(p,seed,wide,tall):
 "Streaks that hang down, by real position."
 return soft(seed,np.where(np.abs(p.N[...,0])>.6,p.y+700,p.x)/wide,p.z/tall)*(np.abs(p.N[...,2])<.6)
def folds(p,H):
 "Relief of a height field in millimetres."
 gy,gx=np.gradient(cv.GaussianBlur(H.astype('f'),(0,0),.6));return np.stack([-gx,gy],-1)*p.s
def rusty(p,G,F):
 b=full(p,(94,66,48))*(1+.10*G[4]+.06*G[3]+.10*F)[...,None];b=mix(b,.42*step(G[3]+.6*G[4]+.4*F,.4,2.),(118,79,52));b=mix(b,.55*step(-G[2]+.6*G[4]+.5*F,.2,1.7),(58,44,37));return mix(b,.6*step(-F-.5*G[4],1.0,2.),(40,31,27))
@lru_cache(1)
def cells():
 "Zinc crystals: a repeating picture of cells, each with its own two random values."
 g=np.random.default_rng(77);n=768;q=np.ones((n,n),np.uint8);k=g.integers(0,n,(900,2));q[k[:,0],k[:,1]]=0;q=np.tile(q,(3,3));L=cv.distanceTransformWithLabels(q,cv.DIST_L2,5,labelType=cv.DIST_LABEL_PIXEL)[1];l=L[n:2*n,n:2*n]
 yy,xx=np.nonzero(q==0);a,b=g.uniform(-1,1,(2,n,n)).astype('f');va,vb=np.zeros((2,L.max()+1),'f');va[L[yy,xx]]=a[yy%n,xx%n];vb[L[yy,xx]]=b[yy%n,xx%n];o=[cv.GaussianBlur(np.pad(v[l],8,'wrap'),(0,0),.8)[8:-8,8:-8] for v in(va,vb)];return [np.pad(v,(0,1),'wrap') for v in o]
def spangle(p,mm):
 "Crystals about mm wide, laid out by real position on the side a face looks to."
 ax=np.abs(p.N).argmax(-1);u=np.where(ax==0,p.y+900,p.x)*25.6/mm;v=np.where(ax==2,p.y,p.z)*25.6/mm;return [cv.remap(c,np.float32(u%768),np.float32(v%768),cv.INTER_LINEAR) for c in cells()]
PEEL=.045
def zinc(p,w,e,lim=1.75,tone=(127,122,114),run=None):
 """Smooth galvanized sheet. Age is told by color and shine; relief is only a faint wide waviness, fine peel near the pixel limit, scratches and chip edges.
 e: how close rust is, 0 to 1.5; run: 0 to 1 where brown water has run."""
 G=[grain(p,i,g) for i,g in((3,260),(5,85),(7,28),(9,10),(11,3.6))];F=grain(p,91,1.5);f=grain(p,93,.42);a_,b_=spangle(p,13);fl=grain(p,13,15,1.9)
 c=full(p,tone)*(1+.050*a_+.022*np.tanh(1.2*fl)+.010*F+.016*G[2])[...,None];r=.47+.075*b_-.02*a_+.015*F;m=np.full(p.shape,.18,'f');H=.10*G[0]+PEEL*f;h=.55+.02*G[0];s=folds(p,H)
 if not w:return c,r,m,h,s
 p.ao=np.maximum(p.ao,.42);q=soil(p);c=mix(c,.26*step(G[1]+.4*G[2]+.4*G[0],.2,2.),(150,147,141));k=step(-G[1]+.4*G[2]-.4*G[0],.2,2.);c=mix(c,.24*k,(98,93,86));r=r+.09*step(G[1]+.4*G[2]+.4*G[0],.2,2.)-.03*k # chalky bloom, darker weathered fields
 a=runs(p,21,15,260)+.5*runs(p,23,6,150);k=step(a,1.0,2.2);c=mix(c,.24*k,(94,88,80));r=r+.07*k;k=step(-a,1.1,2.3);c=mix(c,.18*k,(162,159,152)) # rain
 e=e+.42*G[2]+.42*G[3]+.2*G[4]+.22*G[1]+.35*p.crest+.16*F;st=step(e,lim-.7,lim);gone=step(e,lim,lim+.05);c=mix(c,.36*st,(122,96,74));c=c*(1-gone)[...,None]+rusty(p,G,F)*gone[...,None];r=r*(1-gone)+.84*gone+.06*st;m=m*(1-gone)
 sc_=np.maximum(step(p.S('Scratches003',i=5,k=2.),.4,.85),.8*step(p.S('Scratches003',i=9,k=3.),.45,.9))*(1-gone)*(.35+.65*step(G[1]+.4*G[2],-.6,1.2));c=mix(c,.34*sc_,(170,167,161));r=r-.06*sc_
 s=s+folds(p,-.22*gone-.09*sc_+(.05*F+.04*f)*gone);h=h-.05*gone
 if run is not None:k=run*step(a+.6*G[2]+.7,-.3,1.6)*(1-gone);c=mix(c,.42*k,(118,84,60));r=r+.06*k
 k=sat(p.N[...,2])*step(G[2]+.5*G[1]+1.,-.4,1.5);c=mix(c,.24*k,(104,97,86));r=r+.14*k
 q.dust=.3*q.dust;return dirt(p,q,c,sat(np.clip(r,.28,.95)),sat(m),h,s,grime=(52,46,40),dust=(134,127,116))
JZ=(2674.,2726.,1746.,1838.,620.,1500.,2350.,3080.) # coupling, tee, straps on the upright pipe
def pipe(p,w):
 k_=p.key;e=np.zeros(p.shape,'f');run=np.zeros(p.shape,'f');up=(p.x<-20)&(p.x>-110)&(p.z>420)&(p.z<3200)
 if k_.startswith('pipe'):
  for z in JZ:d=np.abs(p.z-z)+1e3*(~up);b=np.maximum(z-p.z,0)+1e3*((p.z>z)|~up);e=np.maximum(e,.85*np.exp(-d/7.)+.3*np.exp(-d/28.));run=np.maximum(run,.8*np.exp(-b/70.)*(b<900))
  for x,z in((257.,162.),(-263.,3421.)):d=np.abs(p.x-x)+1e3*(np.abs(p.z-z)>60);e=np.maximum(e,.85*np.exp(-np.maximum(d-20,0)/8.)+.3*np.exp(-d/40.))
  e=e+.30*(p.z<200)
 elif k_.startswith('stub/'):e=1.35*np.exp(-np.maximum(p.z,0)/16.)+.3
 elif k_.split('/')[0] in('roundbox','lid'):d=np.hypot(p.x-164.5,p.z-1792);e=.55*(p.y<16)+.6*np.exp(-np.abs(d-43)/4.);run=.5*ga(p.x-164.5,16)*(p.z<1775)
 elif k_.startswith('nut'):
  v=soft(71,p.u/22,p.v/22);e=.45+.25*v
 else:e=.42+e
 o=zinc(p,w,e,run=run)
 if k_.startswith('coup'):c,r,m,h,s=o;g=np.maximum(ga(p.z-2675.5,1.),ga(p.z-2724.5,1.));return mix(c,.5*g,(48,40,34)),r,m,h,s
 return o
def box(p,w):
 k_=p.key.split('/')[0]
 if k_ in('body','door'):x0,x1,z0,z1=(257.,700.,96.,1264.) if k_=='body' else (262.,695.,101.,1259.)
 elif k_.startswith('pull'):x0,x1,z0,z1=-454.,-263.,3240.,3477.
 else:x0,x1,z0,z1=-700.,-631.,3240.,3477.
 big=k_ in('body','door');dx=np.maximum(np.minimum(p.x-x0,x1-p.x),0);dz=np.maximum(np.minimum(p.z-z0,z1-p.z),0);ed=np.minimum(dx,dz);low=np.maximum(p.z-z0,0)
 e=.62*np.exp(-ed/6.)+.75*np.exp(-low/(26. if big else 12.))+.22*np.exp(-low/90.);run=np.zeros(p.shape,'f');f=p.N[...,1]>.5
 if k_=='door':
  for z in(390.,970.):d=np.hypot(p.x-303,p.z-z);e=e+.8*np.exp(-np.maximum(d-15,0)/7.);run=np.maximum(run,ga(p.x-303,11)*np.exp(-np.maximum(z-14-p.z,0)/75.)*(p.z<z-12))
  for z in(330.,680.,1030.):e=e+.5*np.exp(-np.hypot(p.x-695,np.maximum(np.abs(p.z-z)-34,0))/9.)
 if k_ in('pulllid','endlid'):
  for x,z in((-440.,3255.),(-277.,3255.),(-440.,3462.),(-277.,3462.),(-665.5,3254.),(-665.5,3463.)):d=np.hypot(p.x-x,p.z-z);e=e+.75*np.exp(-np.maximum(d-5,0)/5.);run=np.maximum(run,ga(p.x-x,5)*np.exp(-np.maximum(z-p.z,0)/40.)*(p.z<z))
 if big:p.ao=np.maximum(p.ao,.5)
 c,r,m,h,s=zinc(p,w,e*(1. if w else 0),lim=1.8,tone=(121,116,108) if big else (128,123,115),run=run*f)
 if k_=='door':return sign(p,w,c,r,m,h,s)
 return c,r,m,h,s
CX,CZ,Q=478.5,960.,12 # triangle: middle, lower edge of the yellow field, pixels per mm
@lru_cache(1)
def triangle():
 "Masks: whole sign, black band, yellow field, black arrow of lightning."
 S=170;M=[Image.new('L',(S*Q,S*Q),0) for _ in range(4)];d=[ImageDraw.Draw(m) for m in M];P=lambda L:[((x+S/2)*Q,(S-20-z)*Q) for x,z in L]
 def tri(k,w,h,z,r): # rounded triangle: a smaller one with thick round edges
  a=w/2;q=P([(-a+r*1.7,z+r),(a-r*1.7,z+r),(0,z+h-r*2.1)]);d[k].polygon(q,fill=255)
  for i in range(3):d[k].line([q[i],q[(i+1)%3]],fill=255,width=int(2*r*Q));x,y=q[i];d[k].ellipse([x-r*Q,y-r*Q,x+r*Q,y+r*Q],fill=255)
 tri(0,147.,146.,-11.,5.);tri(1,138.,136.,-7.5,4.);tri(2,104.,101.,0.,2.)
 d[3].polygon(P([(6,69),(-13,36),(0,37.5),(-6,20),(-11.5,22),(-3.5,4),(9.5,17.5),(3.5,18),(14,46),(1.5,44.5),(12,67)]),fill=255)
 return [np.asarray(m).astype('f')/255 for m in M]
def sign(p,w,c,r,m,h,s):
 S=170;u,v=(CX-p.x)+S/2,S-20-(p.z-CZ);f=(p.N[...,1]>.9)*(np.abs(p.x-CX)<82)*(p.z>942)*(p.z<1105)
 A_=[f*cv.remap(cv.GaussianBlur(a,(0,0),max(.6,Q/max(p.s,.5)*.35)),np.float32(u*Q-.5),np.float32(v*Q-.5),cv.INTER_LINEAR) for a in triangle()];al=A_[0];G1,G2,G3=grain(p,81,40),grain(p,82,13),grain(p,83,4)
 L=full(p,(33,32,30))*(1+.05*G2)[...,None];y=full(p,(216,190,0))*(1+.02*G2+.015*G3)[...,None]
 if w:y=mix(y,.08*step(G1+.4*G2,-.2,1.8),(216,194,60));y=mix(y,.16*step(-G1+.5*G2,.2,1.8),(168,140,40));L=mix(L,.3*step(G1+.4*G2,0,1.9),(70,68,64))
 L=L*A_[1][...,None]+y*.66*(1-A_[1])[...,None];L=L*(1-A_[2])[...,None]+y*A_[2][...,None];L=mix(L,.95*A_[3],(36,34,31))
 if w:e=.55*G2+.5*G3+.3*G1+.75*np.exp(-np.hypot(p.x-CX+64,p.z-CZ+6)/16.);al=al*(1-.95*step(e,1.9,2.05)) # flaked, most at one corner
 c=c*(1-al)[...,None]+L*al[...,None];r=r*(1-al)+(.60+.03*G2)*al;m=m*(1-al);s=s*(1-.35*al)[...,None]+folds(p,.08*al);return c,sat(r),m,h,s
def steel(p,w):
 "Straps, screws, hinges, latches: copies share one picture, so everything goes by p.u and p.v."
 G=[soft(50+i,(p.u+90)/g,(p.v+90)/g) for i,g in enumerate((60,22,9,4,1.8))];c=full(p,(112,107,100))*(1+.05*G[2]+.04*G[3]+.03*G[4])[...,None];r=.52+.04*G[3];m=np.full(p.shape,.18,'f');H=PEEL*soft(57,(p.u+90)/.42,(p.v+90)/.42);s=folds(p,H);h=.5+.02*H
 if not w:return c,r,m,h,s
 p.ao=np.maximum(p.ao,.42);k=step(G[1]+.7*G[2]+.5*G[3]+.5*p.crest,.6,1.8);c=mix(c,.72*k,(106,74,52));m=m*(1-k);r=r+.2*k;q=soil(p);q.dust=.4*q.dust;return dirt(p,q,c,sat(r),sat(m),h,s,grime=(44,38,33),dust=(128,122,112))
def dark(p,w):
 G=grain(p,85,9);c=full(p,(38,35,32))*(1+.06*G)[...,None];z=np.zeros(p.shape,'f');return c,z+.85,z,z+.4,folds(p,.05*G)
if __name__=='__main__':run(globals())
