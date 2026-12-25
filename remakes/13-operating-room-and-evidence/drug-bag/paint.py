"""Clear zip bag with dried herb: milky film with soft creases, clear where it lies on the contents, whiter welds, red line and pale yellow band at the zip, crumbs along the edge of the heap. No text, no brand."""
from painter import *
ga=lambda a,b:np.exp(-(a/b)**2)
def full(p,c):return np.broadcast_to(np.array(c,'f'),(*p.shape,3)).copy()
def field(seed,a,b,mx,my):
 g=np.random.default_rng(seed).standard_normal((512,512),dtype='f');t=cv.GaussianBlur(np.pad(g,8,'wrap'),(0,0),1.1)[8:-8,8:-8];t=np.pad(t/t.std(),(0,1),'wrap');return cv.remap(t,np.float32((a/mx*2+256)%512),np.float32((b/my*2+256)%512),cv.INTER_LINEAR)
def folds(p,H):
 gy,gx=np.gradient(cv.GaussianBlur(H.astype('f'),(0,0),.7));return np.stack([-gx,gy],-1)*p.s
def heaped(x,y):
 "How far inside the outline of the contents a point is, in mm."
 e=2.2*field(3,x,y,16,16)+1.4*field(4,x,y,6,6);return np.minimum(79-np.abs(x),np.minimum(y+101,52-y))+e
def skin(p,w,top):
 p.ao=np.maximum(p.ao,.97);x,y=p.x,p.y;G=[field(20+i+10*top,x,y,a,a) for i,a in enumerate((70,26,9,3.5))];inn=heaped(x,y);on=step(inn,-5,7)
 c=full(p,(206,213,207));m=np.zeros(p.shape,'f');r=.24+.035*G[1]+.02*G[2];H=m.copy();white=m.copy()
 # soft creases: from the corners, in from the sides, and small crinkles near the zip
 for i,(cx,cy) in enumerate(((-95,-117),(95,-117),(-95,86),(95,86))):
  dx,dy=x-cx,y-cy;R=np.hypot(dx,dy);f=field(40+i,np.arctan2(dy,dx)*60+.02*R*G[1],R,9,150);k=np.exp(-R/48.)*step(R,3,16);H=H+.75*k*f;white=np.maximum(white,k*step(f,1.1,2.4))
 d=95-np.abs(x);f=field(50,y+.12*d+1.5*G[1],d+200*(x>0),6.5,70);k=np.exp(-d/15.)*step(y,92,70);H=H+.42*k*f;white=np.maximum(white,.8*k*step(f,.9,2.2))
 d=y+117;f=field(51,x+1.5*G[1],d,8,70);k=np.exp(-d/12.);H=H+.35*k*f;white=np.maximum(white,.7*k*step(f,1.,2.3))
 f=field(52,x+.35*y,y,13,34);k=step(y,40,72)*step(y,99,90);H=H+.36*k*f;white=np.maximum(white,.55*k*step(f,1.1,2.4))
 for j,g_ in enumerate((.6,-.5)): # a few long soft creases across the middle
  X,Y=x*np.cos(g_)+y*np.sin(g_),-x*np.sin(g_)+y*np.cos(g_);f=field(55+j,X+2*G[1],Y,10,95);k=step(G[1]*(1-2*j),-.3,1.2)*step(95-np.abs(x),2,12);H=H+.26*k*f;white=np.maximum(white,.42*k*step(f,1.5,2.7))
 # clear where the film touches the contents, milky where it stands off
 touch=step(field(60,x,y,15,15)+.5*G[2],-.2,1.)*on;a=.36+(.05*G[0]+.04*G[1])*(1-.65*on)-.25*on-.07*touch;a=a+.42*white
 e=np.minimum(95-np.abs(x)-1.5,np.minimum(117-np.abs(y),9));weld=step(e,3.0,2.0);a=a+.30*weld;H=H-.10*ga(e-3.,.5);c=mix(c,.5*weld,(222,227,223))
 # zip: two ribs, a pale yellow band, the red line, then the open lip
 rib=ga(y-91.2,.75)+ga(y-86.4,.75);side=np.abs(x)<92.5;H=H+.34*rib;a=a+.30*rib+.10*ga(y-88.8,2.4);r=r-.05*rib
 band=step(y,88.0,89.2)*step(y,99.2,98.0);b=band*sat(.8+.12*G[2]);c=mix(c,b,(212,205,150));a=a+.24*b
 red=step(np.abs(y-100.9),1.75,1.35);b=red*sat(.93+.05*G[3]);c=mix(c,b,(164,44,40));a=np.maximum(a,.88*b)
 lip=step(y,102.8,104.5);a=a+.10*lip;c=mix(c,.4*lip,(220,226,223))
 if w:
  q=soil(p);hand=sat(q.hand)*sat(.45+.4*q.cloud);r=r+.17*hand+.09*q.cloud;a=a+.05*hand+.025*q.cloud;scr=sat(q.scr)*sat(.4+.4*q.cloud);r=r+.12*scr;a=a+.10*scr
  dust=sat(.55*np.exp(-np.maximum(np.abs(inn),0)/9.)*sat(.6+.4*G[2])+.5*np.exp(-np.maximum(y+113,0)/9.)*sat(.5+.5*G[1]));c=mix(c,.55*dust*(1-red),(150,148,92));a=a+.10*dust;r=r+.05*dust
 # crumbs that lie against the film, thick at the heap's edge and thin toward the zip
 n1=field(70+top,x,y,2.6,2.0);n2=field(72+top,x*.8+y*.6,y*.8-x*.6,1.5,3.6);near=np.exp(-np.maximum(-inn,0)/12.)*step(inn,9,-1)*(np.abs(x)<91)*(y>-113);thr=3.2-1.95*near
 cr=np.maximum(step(n1,thr,thr+.25),step(n2,thr+.1,thr+.35))*(near>.12);tone=field(74,x,y,3,3)[...,None];cc=np.clip(np.array([96,88,46],'f')+tone*np.array([26,20,10],'f'),18,190);c=c*(1-cr[...,None])+cc*cr[...,None];a=np.maximum(a,.92*cr);r=r+.35*cr;H=H+.10*cr
 return c,sat(np.clip(r,.16,.8)),m,sat(.5+.1*H),folds(p,H),np.clip(a,.07,.95)
def film(p,w):return skin(p,w,1)
def under(p,w):return skin(p,w,0)
def flakes(seed,w_,h_,q=5.):
 "Dried leaf crumbs lying over each other: at every point the highest one shows. Gives height in mm, colour and how near its rim a point is."
 g=np.random.default_rng(seed);W_,H_=int(w_*q)+1,int(h_*q)+1;Z=np.full((H_,W_),-9.,'f');C=np.zeros((H_,W_,3),'f');E=np.zeros((H_,W_),'f')
 pal=np.array([(98,100,42),(82,84,34),(124,116,52),(76,60,29),(54,41,22),(134,134,84),(112,82,37),(104,108,60)],'f');pr=np.array([.21,.17,.16,.12,.08,.12,.05,.09])
 k=np.linspace(0,1,64);tone=cv.GaussianBlur(np.random.default_rng(seed+1).standard_normal((H_,W_)).astype('f'),(0,0),18*q/2.);tone/=tone.std()
 for n_ in range(int(w_*h_*.20)):
  big=n_%7==0;stem=n_%60==0;hair=n_%23==0;L=g.uniform(3.6,6.5) if big else g.uniform(1.3,3.8);B=L*g.uniform(.20,.44)
  if stem:L,B=g.uniform(4,9),g.uniform(.35,.6)
  if hair:L,B=g.uniform(1.4,2.6),.2
  x0,y0,t=g.uniform(0,w_),g.uniform(0,h_),g.uniform(0,2*np.pi);R=int(L*q)+2;ix,iy=int(x0*q),int(y0*q);xa,xb,ya,yb=max(ix-R,0),min(ix+R+1,W_),max(iy-R,0),min(iy+R+1,H_)
  if xb-xa<2 or yb-ya<2:continue
  yy,xx=np.mgrid[ya:yb,xa:xb].astype('f');dx,dy=xx/q-x0,yy/q-y0;u=(dx*np.cos(t)+dy*np.sin(t))/L;v=-dx*np.sin(t)+dy*np.cos(t);v=v-g.normal(0,.16)*L*u*u*(1 if not stem else .3);ph=g.uniform(0,6);lim=B*np.sqrt(np.clip(1-u*u,0,1))*(1+(.0 if stem or hair else .15)*np.sin(u*L*g.uniform(1.4,3.)+ph)+(.0 if stem or hair else .09)*np.sin(u*L*4.3+2*ph))
  on=np.abs(v)<lim;s=v/np.maximum(lim,1e-3);z=g.uniform(0,1.8)+(.5 if stem or hair else 0)+u*L*g.normal(0,.16)+v*g.normal(0,.22)+(.22*B*(1-s*s) if g.random()<.6 else .16*B*s*s);k=on&(z>Z[ya:yb,xa:xb])
  i=g.choice(8,p=pr) if tone[min(iy,H_-1),min(ix,W_-1)]<g.normal(.6,.8) else g.choice([2,5,7,0]);c=pal[i]*g.uniform(.82,1.18)+g.normal(0,4,3)
  if stem:c=np.array([150,128,74])*g.uniform(.8,1.1)
  if hair:c=np.array([168,104,42])*g.uniform(.85,1.1)
  c=c*(1+.10*u[...,None]-.13*np.exp(-(v/.22)**2)[...,None]*(not stem and not hair));Z[ya:yb,xa:xb][k]=z[k];C[ya:yb,xa:xb][k]=c[k];E[ya:yb,xa:xb][k]=np.abs(s)[k]
 return Z,C,E
def herb(p,w):
 u,v=p.u-p.u.min(),p.v-p.v.min();Z,C,E=flakes(11 if p.key.endswith('top') else 12,float(u.max())+1,float(v.max())+1);U,V_=np.float32(u*5),np.float32(v*5);C=np.where(Z[...,None]<-5,np.array([34,27,14],'f'),C);Z=np.where(Z<-5,-.6,Z).astype('f')
 wide_=cv.GaussianBlur(Z,(0,0),9.);pit=sat((wide_-Z)/1.5);get=lambda a:cv.remap(a.astype('f'),U,V_,cv.INTER_LINEAR);H=get(Z);pit=get(pit);c=get(C);E=get(E);G=[field(10+i,u,v,a,a) for i,a in enumerate((44,13,4.5,1.2))]
 c=c*(1+.05*G[1]+.04*G[2]+.05*G[3])[...,None];c=mix(c,.26*step(G[0]+.4*G[1],.2,1.6),(150,150,104));c=mix(c,.52*step(-G[0]+.6*G[1],.1,1.7),(48,35,18))
 c=c*np.array([1.02,1.01,.78],'f');c=mix(c,.66*step(pit,.18,.95),(38,30,14));c=mix(c,.14*step(E,.6,1.),(160,154,96));p.ao=sat(1-.40*pit)
 mid=cv.GaussianBlur(c,(0,0),1.1*p.s);dev=mid-cv.GaussianBlur(c,(0,0),11*p.s);c=c-dev+19*np.tanh(dev/19) # no single crumb or gap stands out from far away
 r=.80+.07*G[1]+.05*G[2]-.09*step(H,1.2,2.6)+.05*G[3];return np.clip(c,8,235),np.clip(r,.42,.97),np.zeros(p.shape,'f'),sat(.5+.1*(H-1.)),folds(p,cv.GaussianBlur(H,(0,0),1.2)+.04*G[3])*.45
run(globals())
