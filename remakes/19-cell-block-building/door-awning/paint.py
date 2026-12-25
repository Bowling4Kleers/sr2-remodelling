"""Old zinc: pale ribs, darker blue grey valleys, thin rust at sheet ends, the lap and round the screws, tones measured from the old model. The box frame is smooth galvanized sheet with rust on the folds. Nothing printed. See guide/paint.md."""
from painter import *
from math import pi
T_=np.arctan2(23.,1520.);CT,ST=np.cos(T_),np.sin(T_)
X,Y=760.2,704.6;XR=759.;PI_=2*XR/20;SCREWS=[(-XR+PI_*(k+.5),y) for y in(-235.,22.,235.,668.) for k in(1,5,10,14,18)]
RIV=[(y,z) for y,q in((676.,(18.,56.)),(-Y+18.,(24.,100.,176.,252.))) for z in q]
ga=lambda a,b:np.exp(-(a/b)**2)
def full(p,c):return np.broadcast_to(np.array(c,'f'),(*p.shape,3)).copy()
def straight(p):
 "Places and directions in the hood's own frame."
 if getattr(p,'done',0):return p
 x,y=p.x*CT+p.y*ST,p.y*CT-p.x*ST;N=p.N.copy();N[...,0],N[...,1]=p.N[...,0]*CT+p.N[...,1]*ST,p.N[...,1]*CT-p.N[...,0]*ST;p.x,p.y,p.N=x,y,N;p.done=1;return p
def soft(seed,u,v):
 "Soft random field, u and v already divided by the size wanted."
 t=np.random.default_rng(seed).standard_normal((512,512),dtype='f');t=cv.GaussianBlur(np.pad(t,8,'wrap'),(0,0),1.1)[8:-8,8:-8];t=np.pad(t/t.std(),(0,1),'wrap');return cv.remap(t,np.float32((u*2+256)%512),np.float32((v*2+256)%512),cv.INTER_LINEAR)
def grain(p,seed,mm):
 "Laid out by real position, so it runs on from piece to piece."
 o=np.zeros(p.shape,'f')
 for ax in range(3):a,b=[(p.y,p.z),(p.x,p.z),(p.x,p.y)][ax];o+=np.abs(p.N[...,ax])*soft(seed+1000*ax,a/mm,b/mm)
 return o
def folds(p,H):
 "Relief of a height field in millimetres."
 gy,gx=np.gradient(cv.GaussianBlur(H.astype('f'),(0,0),.6));return np.stack([-gx,gy],-1)*p.s
def rusty(p,G,F):
 b=full(p,(92,66,49))*(1+.10*G[4]+.06*G[3]+.10*F)[...,None];b=mix(b,.45*step(G[3]+.6*G[4]+.4*F,.4,2.),(106,72,50));return mix(b,.6*step(-G[2]+.6*G[4]+.5*F,.2,1.7),(58,44,37))
@lru_cache(1)
def cells():
 "Zinc crystals: a repeating picture of cells, each with its own two random values."
 g=np.random.default_rng(77);n=768;q=np.ones((n,n),np.uint8);k=g.integers(0,n,(900,2));q[k[:,0],k[:,1]]=0;q=np.tile(q,(3,3));L=cv.distanceTransformWithLabels(q,cv.DIST_L2,5,labelType=cv.DIST_LABEL_PIXEL)[1];l=L[n:2*n,n:2*n]
 yy,xx=np.nonzero(q==0);a,b=g.uniform(-1,1,(2,n,n)).astype('f');va,vb=np.zeros((2,L.max()+1),'f');va[L[yy,xx]]=a[yy%n,xx%n];vb[L[yy,xx]]=b[yy%n,xx%n];o=[cv.GaussianBlur(np.pad(v[l],8,'wrap'),(0,0),.8)[8:-8,8:-8] for v in(va,vb)];return [np.pad(v,(0,1),'wrap') for v in o]
def spangle(p,mm):
 ax=np.abs(p.N).argmax(-1);u=np.where(ax==0,p.y+900,p.x)*25.6/mm;v=np.where(ax==2,p.y,p.z)*25.6/mm;return [cv.remap(c,np.float32(u%768),np.float32(v%768),cv.INTER_LINEAR) for c in cells()]
def fields(p):return [grain(p,i,g) for i,g in((3,260),(5,85),(7,28),(9,10),(11,3.6))],grain(p,91,1.5)
def end(p,c,r,m,h,s,ao=.42,dust=.12):
 p.ao=np.maximum(p.ao,ao);q=soil(p);q.dust=dust*q.dust;return dirt(p,q,c,sat(np.clip(r,.3,.95)),sat(m),h,s,grime=(50,48,45),dust=(130,126,117))
def sheet(p,w,below=False):
 straight(p);G,F=fields(p);low=.5+.5*np.cos(2*pi*(p.x+XR)/PI_);a_,b_=spangle(p,15) # low: 1 in the valleys, 0 on the ribs
 if below:low=1-low
 t=(112,114,111) if below else (143,145,142);c=full(p,t)*(1+.045*a_+.014*F+.02*G[3])[...,None];r=.52+.06*b_+.02*F;m=np.full(p.shape,.15,'f');H=.10*G[1]+.07*G[3]+.075*G[4]+(.135 if below else .115)*F;h=.5+.02*H
 if not w:return c,r,m,h,folds(p,H)
 flow=soft(21,p.x/9,p.y/190)+.5*soft(23,p.x/4,p.y/90) # water runs down the valleys, toward the front
 if not below:
  k=step(low+.16*flow+.10*G[1],.22,.95);c=mix(c,.80*k,(76,85,89));r=r+.08*k # wet, dirty valleys
  k=step(low+.12*flow+.12*G[2],.86,1.12);c=mix(c,.5*k,(58,60,58));r=r+.12*k # silt on the bottom
  k=step(1-low+.3*G[2]+.2*G[1],.7,1.6);c=mix(c,.22*k,(164,165,160)) # chalky bloom on the ribs
 k=step(G[1]+.5*G[2],.5,2.);c=mix(c,.22*k,(150,142,122));k=step(flow+.4*G[1],1.0,2.4);c=mix(c,.25*k,(96,97,94))
 e=np.zeros(p.shape,'f')
 if p.key.startswith('upper'):e+=.95*np.exp(-np.maximum(45-p.y,0)/9.)+.40*np.exp(-np.maximum(45-p.y,0)/45.)+.5*np.exp(-np.maximum(p.y+655,0)/40.)
 elif p.key.startswith('lower'):e+=1.0*np.exp(-np.maximum(Y-p.y,0)/9.)+.42*np.exp(-np.maximum(Y-p.y,0)/55.)+.75*np.exp(-np.maximum(p.y-45,0)/16.)
 else:e+=.55*np.exp(-np.maximum(Y-p.y,0)/30.)+.35*np.exp(-np.abs(np.abs(p.y)-235)/28.)
 e+=.5*np.exp(-np.maximum(XR-np.abs(p.x),0)/14.);stain=np.zeros(p.shape,'f')
 for x,y in SCREWS:
  d=np.hypot(p.x-x,p.y-y);e+=(.9 if not below else .6)*np.exp(-np.maximum(d-8,0)/6.)
  if not below:stain=np.maximum(stain,ga(p.x-x,9+.03*np.abs(p.y-y))*np.exp(-np.maximum(p.y-y,0)/75.)*(p.y>y))
 k=stain*step(flow+.6*G[2]+1.,-.2,1.6);c=mix(c,.5*k,(124,92,66));r=r+.05*k
 e=e+.36*G[2]+.42*G[3]+.24*G[4]+.22*G[1]+.17*F+.12*low;lim=1.62;st=step(e,lim-.75,lim);gone=step(e,lim,lim+.07);c=mix(c,.42*st,(126,100,76));c=c*(1-gone)[...,None]+rusty(p,G,F)*gone[...,None];r=r*(1-gone)+.86*gone+.06*st;m=m*(1-gone)
 pit=step(.7*G[4]+.7*F+.25*G[2],2.1,2.7)*(1-gone);c=mix(c,.35*pit,(92,84,75));H=H-.22*gone-.12*pit+(.10*F+.10*G[4])*gone
 if below:
  c=c*(.90+.10*step(p.y,-650,300))[...,None];k=step(-np.abs(p.y+Y)+60+20*G[2],0,60);c=mix(c,.4*k,(66,62,56));return end(p,c,r,m,h-.05*gone,folds(p,H),.72,.0)
 return end(p,c,r,m,h-.05*gone,folds(p,H),.5,.12)
def roof(p,w):return sheet(p,w)
def under(p,w):return sheet(p,w,True)
def coat(p,w,tone,e,run,ao=.45):
 "Smooth old galvanized sheet: crystals, rain streaks, rust on the folds."
 G,F=fields(p);t=soft(41,np.where(np.abs(p.N[...,0])>.6,p.y+700,p.x)/70,p.z/5.);a_,b_=spangle(p,17);H=.04*t+.05*G[1]+.02*G[3]+.05*G[4]+.075*F;c=full(p,tone)*(1+.03*G[1]+.04*a_+.012*F)[...,None];r=.47+.055*b_+.02*F;m=np.full(p.shape,.15,'f');h=.55+.02*H
 if not w:return c,r,m,h,folds(p,H)
 a=soft(43,np.where(np.abs(p.N[...,0])>.6,p.y+700,p.x)/12,p.z/170.)*(np.abs(p.N[...,2])<.6);c=mix(c,.22*step(G[1]+.25*G[2],.1,1.9),(158,161,160));c=mix(c,.22*step(-G[1]+.25*G[2],.3,2.),(106,109,109));c=mix(c,.30*step(a,.7,2.2),(92,90,84))
 e=e+.42*G[2]+.46*G[3]+.26*G[4]+.2*G[1]+.3*p.crest+.17*F;lim=1.7;st=step(e,lim-.6,lim);bare=step(e,lim-.13,lim-.08);gone=step(e,lim,lim+.05);c=mix(c,.35*st,(134,108,82));c=mix(c,.8*bare,(120,112,102));c=c*(1-gone)[...,None]+rusty(p,G,F)*gone[...,None];r=r+.3*gone;m=m*(1-gone);H=H-.25*bare-.12*gone+(.10*F+.10*G[4])*gone
 k=run*step(a+.6*G[2]+.8,-.3,1.7)*(1-gone);c=mix(c,.5*k,(122,88,62));return end(p,c,r,m,h-.05*gone,folds(p,H),ao)
def steel(p,w):
 straight(p);k=p.key.split('/')[0]
 if k.startswith('rivet'):return coat(p,w,(132,135,135),np.full(p.shape,.45,'f'),0*p.x)
 if k.startswith('lip') or p.N[...,2].mean()<-.8:return coat(p,w,(126,129,129),.35+0*p.x,0*p.x,.8)
 e=.8*np.exp(-np.maximum(p.z,0)/9.)+.25*np.exp(-np.maximum(p.z,0)/40.);run=0*p.x
 if k.startswith('side'):
  ed=np.minimum(694-p.y,p.y+Y);e=e+.5*np.exp(-np.maximum(ed,0)/7.)
  for y,z in RIV:d=np.hypot(p.y-y,p.z-z);e=e+.6*np.exp(-np.maximum(d-4.5,0)/4.);run=np.maximum(run,.8*ga(p.y-y,4)*np.exp(-np.maximum(z-p.z,0)/28.)*(p.z<z))
 else:e=e+.5*np.exp(-np.maximum(X-np.abs(p.x),0)/8.);run=.7*np.exp(-np.maximum(72-p.z,0)/22.)*ga(np.sin(pi*(p.x+XR)/PI_+0.),.35) # rust water that drips from each valley
 return coat(p,w,(134,137,137),e,run)
def inner(p,w):straight(p);return coat(p,w,(114,117,117),.42+.3*np.exp(-np.maximum(p.z,0)/12.)+0*p.x,0*p.x,.72)
def flash(p,w):
 straight(p);G,F=fields(p);a_,b_=spangle(p,13);H=.12*G[1]+.09*G[3]+.10*G[4]+.07*F;c=full(p,(134,137,136))*(1+.05*a_+.02*G[2]+.014*F)[...,None];r=.5+.06*b_;m=np.full(p.shape,.15,'f')
 if not w:return c,r,m,.5+0*m,folds(p,H)
 d=np.maximum(-642-p.y,0);k=step(-p.y-Y+20+5*G[2],0,9);c=mix(c,.7*k,(70,66,59));e=.75*np.exp(-d/7.)+.3*np.exp(-d/30.)+.5*np.exp(-(X-np.abs(p.x))/14.)+.42*G[2]+.44*G[3]+.25*G[4]+.17*F;st=step(e,.95,1.6);g=step(e,1.6,1.67);c=mix(c,.4*st,(126,100,76));c=c*(1-g)[...,None]+rusty(p,G,F)*g[...,None];c=mix(c,.3*step(-G[1]+.5*G[2],.2,1.9),(94,97,96));return end(p,c,r+.3*g,m*(1-g),.5+0*m,folds(p,H-.2*g+.1*F*g),.5)
def lead(p,w):
 G=[soft(60+i,(p.u+90)/g,(p.v+90)/g) for i,g in enumerate((9,3.5,1.4))];c=full(p,(104,105,104))*(1+.07*G[0]+.05*G[1]+.03*G[2])[...,None];z=np.zeros(p.shape,'f')
 if not w:return c,z+.62,z+.1,z+.5,folds(p,.05*G[1])
 return end(p,mix(c,.4*step(G[0]+.6*G[1],.3,1.8),(112,82,60)),z+.68+.04*G[1],z+.08,z+.5,folds(p,.06*G[1]+.04*G[2]))
def hard(p,w):
 G=[soft(50+i,(p.u+90)/g,(p.v+90)/g) for i,g in enumerate((12,5,2,.9))];c=full(p,(110,106,100))*(1+.05*G[1]+.04*G[2])[...,None];z=np.zeros(p.shape,'f');r=z+.5
 if not w:return c,r,z+.3,z+.5,folds(p,.05*G[2])
 k=step(G[0]+.6*G[1]+.4*p.crest,-.5,.8);c=mix(c,.85*k,(100,69,49));c=mix(c,.4*step(G[1]+.5*G[2],.4,1.8),(62,47,39));return end(p,c,r+.28*k,z+.3*(1-k),z+.5,folds(p,.07*G[2]+.05*G[3]),.55)
if __name__=='__main__':run(globals())
