"""Indoor prison stair in the tones of the old model's two textures: beams, risers, nosings, posts and rail in worn blue-gray steel with brown in the low places (old average 58,59,59 with the shade in it), treads in gray concrete (108,107,102) with fine pores. Traffic: treads and nosings paler in the walking lanes, rail rubbed on top. Ribs of the nosings, welds and pores are relief, not geometry. No marks. See guide/paint.md."""
from painter import *
from math import cos,sin,atan,pi
def full(p,c):return np.broadcast_to(np.array(c,'f'),(*p.shape,3)).copy()
def soft(seed,u,v):
 "Soft random field, u and v already divided by the size wanted."
 t=np.random.default_rng(seed).standard_normal((512,512),dtype='f');t=cv.GaussianBlur(np.pad(t,8,'wrap'),(0,0),1.1)[8:-8,8:-8];t=np.pad(t/t.std(),(0,1),'wrap');return cv.remap(t,np.float32((u*2+256)%512),np.float32((v*2+256)%512),cv.INTER_LINEAR)
CS,SN=cos(atan(3874/6461.)),sin(atan(3874/6461.))
def axes(p,slant):
 "Real place and facing; for the long bars turned so that the first axis runs up the flight."
 if not slant:return (p.x,p.y,p.z),np.abs(p.N)**2
 return (p.x*CS+p.z*SN,p.y,-p.x*SN+p.z*CS),np.abs(np.stack([p.N[...,0]*CS+p.N[...,2]*SN,p.N[...,1],-p.N[...,0]*SN+p.N[...,2]*CS],-1))**2
def grain(C,k,seed,a,long=1.):
 "Laid out by real position; long stretches it along the first axis."
 o=np.zeros(C[0].shape,'f');X,Y,Z=C[0]/long,C[1],C[2]
 for ax,(u,v) in enumerate(((Y,Z),(X,Z),(X,Y))):o+=k[...,ax]*soft(seed+1000*ax,u/a,v/a)
 return o/np.sqrt((k**2).sum(-1)+1e-6)
def folds(p,H):
 "Relief of a height field in millimetres."
 gy,gx=np.gradient(cv.GaussianBlur(H.astype('f'),(0,0),.6));return np.stack([-gx,gy],-1)*p.s
def lines(p):
 "Faint rolling and drawing lines along the long side of a piece."
 a,b=(p.v,p.u) if np.ptp(p.v)<np.ptp(p.u) else (p.u,p.v);return .8*soft(91,a/2.1,b/520.)+.6*soft(92,a/4.3,b/800.)
def steel(p,slant=False,long=1.,rusty=0.,gray=0.,calm=0.):
 "Smooth worn steel, blue-gray with a thin brown film. The relief comes from faint rolling lines and from small crisp rust chips in loose groups; all-over grain or waves read as cork and stone. Gives color, roughness, metal, height (mm), slope, fields."
 C,k=axes(p,slant);G=[grain(C,k,3+i,m,long if m>30 else 1.) for i,m in enumerate((420,130,42,14,5.))];g0,g1=G[0]*(1-calm),G[1]*(1-calm);F=grain(C,k,11,2.6);L=lines(p)
 c=full(p,(88,94,97))*(1+.03*g0+.025*g1+.006*L+.008*F)[...,None];c=mix(c,sat(.08+.2*gray+.06*G[0]),(118,125,128));c=mix(c,.42*(1-.4*calm)*step(.6*G[0]+.7*G[1]+.35*G[2],.0,2.),(92,84,72));r=.42+.022*g0+.034*g1+.016*L+.008*F;m=np.zeros(p.shape,'f')+.40
 q=.42*G[1]+.55*G[2]+.45*G[3]+.62*G[4]+.40*F+.5*rusty;film=step(q,.2,2.0);c=mix(c,.34*film,(88,76,62));r=r+.08*film;m=m-.10*film # thin film round the chips
 f=grain(C,k,12,1.7);s=step(q,1.42+.55*calm,1.58+.55*calm);c=mix(c,.70*s,(70,55,43));c=c*(1+.08*s*F)[...,None];r=r+.24*s;m=m-.26*s # rust chips
 H=.040*L*(1-s)-.50*s+.20*s*F+.15*s*f;return c,r,m,H,np.zeros((*p.shape,2),'f'),G,F,C
def done(p,w,c,r,m,H,s,g=.4,d=.18):
 s=np.clip(s+folds(p,H),-1.3,1.3);h=.5+.03*np.clip(H,-6,6)
 if not w:return c,sat(r),sat(m),h,s
 q=soil(p);q.grime=g*q.grime;q.dust=d*q.dust*(p.N[...,2]>.3);return dirt(p,q,c,sat(np.clip(r,.34,.95)),sat(m),h,s,grime=(50,48,43),dust=(122,119,110))
def edge(p,w,c,r,m,G,k=.5):
 "Corners rubbed to gray metal."
 if not w:return c,r,m
 e=k*step(p.crest+.12*G[3]+.1*G[4],.45,1.1);return mix(c,e,(148,145,134)),r-.18*e,m+.25*e
def bead(d,along_,wide):
 "Hand laid weld: d is the distance from its middle line."
 t=np.clip(1-(d/(wide*(1+.12*soft(77,along_/17,along_*0))))**2,0,1);return t,t**.6*(1+.13*np.sin(along_/1.7+1.5*soft(78,along_/23,along_*0)))
def weld_heat(p,c,r,H,d,al,wide,F):
 "Bead and the rusty ring beside it."
 b,bh=bead(d,al,wide);c=mix(c,.34*np.exp(-(np.maximum(np.abs(d)-wide,0)/16.)**2),(104,74,50));c=mix(c,.5*b,(94,82,66));return c,r+.05*b,H*(1-b)+1.5*bh
X0,Z0,RUN,RISE,MID=-3288.,386.2,336.7,201.76,8.75
TINT={'a':(-.6,.5),'b':(.6,-.2),'c':(.1,.2),'d':(.35,-.5)} # rusty, gray
def kind(p):return p.key.split('/')[0][-1]
def lane(y):return np.exp(-((np.abs(y-MID)-520)/330.)**2) # people keep to the left and to the right
def riser(p,w):
 ru,gr=TINT[kind(p)];c,r,m,H,s,G,F,C=steel(p,rusty=.3*ru-.35,gray=.3*gr);v=p.v;y=p.y-MID
 on=step(v,212,214)*step(1225-np.abs(y),0,6);g=(v-217.)/7.6;rib=np.abs(g-np.round(g))*7.6;z=on*(np.round(g)>=0)*(np.round(g)<=4)*(1-step(rib,1.3,2.3));H=H-1.5*z;c=mix(c,.6*z,(50,46,41));r=r+.2*z;m=m-.2*z # five grooves against slipping
 if w:
  p.ao=np.maximum(p.ao,.42);k=lane(p.y);t=step(v,196,214)*(1-z)*k*step(.4*G[2]+.4*G[3]+.3*G[1]+.9,-.3,1.3);c=mix(c,.62*t,(142,143,140));r=r-.13*t;m=m+.3*t;H=H*(1-.5*t)
  k=np.exp(-np.clip(v-6,0,None)/26.)*step(.5*G[2]+.4*G[3]+.8,-.2,1.6);c=mix(c,.42*k,(56,51,44));r=r+.1*k;m=m-.12*k # dirt in the corner above the tread
  k=step(soft(61,p.u/150.,v/260.)+.35*G[3],.9,2.2)*step(v,20,60)*(1-step(v,170,200));c=mix(c,.26*k,(46,47,46));r=r+.05*k # shoe scuffs
 c,r,m=edge(p,w,c,r,m,G,.14);return done(p,w,c,r,m,H,s)
def tread(p,w):
 "Concrete with a rubbed-down surface: fine sand, open pores, darker where dirt stays."
 ru,gr=TINT[kind(p)];sd=ord(kind(p))*40;n=lambda i,a,b=None:soft(sd+i,p.u/a,p.v/(b or a));G=[n(0,460),n(1,150,110),n(2,48),n(3,15),n(4,5.)];F=n(5,2.4);y=p.y
 t=.5*G[0]+.6*G[1]+.35*G[2];c=full(p,(118,116,109))*(1+.05*gr+.035*G[0]+.045*G[1]+.03*G[2]+.025*G[3]+.03*G[4]+.03*F)[...,None];c=mix(c,.30*step(t,.3,2.),(120,108,95));c=mix(c,.34*step(-t+.3*G[3],.5,2.2),(84,84,77))
 st=step(np.abs(n(6,260,180)+.12*G[3]),0,.09);c=c*(1-.07*(1-st))[...,None] # dried edges of old mop water
 r=.80+.03*G[1]+.03*G[3]+.02*F;m=np.zeros(p.shape,'f');H=.10*F+.16*G[4]+.22*G[3]+.3*G[2]
 q=n(7,3.1)+.35*n(8,40);po=step(q,2.25,2.6);q=n(9,6.5)+.3*n(8,40);po=np.maximum(po,step(q,2.6,2.85));c=mix(c,.62*po,(58,55,49));H=H-1.6*po;r=r+.08*po
 q=step(n(10,1.9),1.5,2.2);c=mix(c,.25*q,(150,147,138)) # pale sand grains
 if w:
  p.ao=np.maximum(p.ao,.4);k=lane(y)*np.exp(-np.clip(p.v-120,0,None)**2/90.**2)*step(.4*G[2]+.3*G[1]+.9,-.4,1.3);c=mix(c,.26*k,(146,143,134));r=r-.12*k;H=H*(1-.35*k)
  b=np.exp(-np.clip(279-p.v,0,None)/30.);b=np.maximum(b,np.exp(-np.clip(1288-np.abs(y-MID),0,None)/60.));b=np.maximum(b,.8*np.exp(-p.v/6.));b=b*step(.5*G[2]+.4*G[3]+1.,-.2,1.6);c=mix(c,.42*b,(66,62,54));r=r+.05*b
 s=np.zeros((*p.shape,2),'f');return done(p,w,c,r,m,H,s,.5,.1)
def kick(p,w):
 c,r,m,H,s,G,F,C=steel(p,rusty=.15)
 if w:p.ao=np.maximum(p.ao,.42);k=step(soft(63,p.u/170.,p.v/120.)+.35*G[3],.7,2.);c=mix(c,.28*k,(46,47,46));r=r+.05*k
 c,r,m=edge(p,w,c,r,m,G,.45);return done(p,w,c,r,m,H,s)
def under(p,w):
 "Bottom plate, never touched: one even satin tone with rolling lines; large blotches and spread chips read as marble."
 c,r,m,H,s,G,F,C=steel(p,True,3.,rusty=-.1 if kind(p)=='b' else 0.,calm=1.);c=c*.95;r=r+.10;m=m-.04
 if w:
  p.ao=np.maximum(p.ao,.5);k=np.exp(-np.minimum(p.v,p.v.max()-p.v)/45.)*step(.5*G[2]+.4*G[3]+.8,-.2,1.6);c=mix(c,.4*k,(62,55,46));r=r+.06*k # dirt along the beams
 return done(p,w,c,r,m,H,s,.4,0.)
def strap(p,w):return plain(p,w,.2)
def plain(p,w,ru=.1,k=.5):
 c,r,m,H,s,G,F,C=steel(p,rusty=ru)
 if w:p.ao=np.maximum(p.ao,.45);c,r,m=edge(p,w,c,r,m,G,k)
 return done(p,w,c,r,m,H,s)
def plate(p,w):return plain(p,w,.2,.55)
def foot(p,w):return plain(p,w,.4,.55)
def shoe(p,w):return plain(p,w,.25,.55)
def bolt(p,w):
 c,r,m,H,s,G,F,C=steel(p,rusty=.4,gray=-.3);c=mix(c,.25,(62,58,54))
 if w:p.ao=np.maximum(p.ao,.45);c,r,m=edge(p,w,c,r,m,G,.6)
 return done(p,w,c,r,m,H,s,.5,.1)
def beam(p,w):
 c,r,m,H,s,G,F,C=steel(p,True,3.);y=p.y-MID;sg=np.sign(y);inn=step(-p.N[...,1]*sg,.7,.95);out=step(p.N[...,1]*sg,.7,.95)
 x=(p.x-X0)/RUN;i=np.clip(np.floor(x),0,18);z=p.z-Z0-RISE*i;fx=(x-i)*RUN # from the front of this step, above its tread
 d=np.minimum(np.abs(z),np.minimum(np.hypot(fx,np.clip(z,0,None)+np.clip(-RISE-z,0,None)),np.hypot(RUN-fx,np.clip(z-RISE,0,None)+np.clip(-z,0,None))));d=np.where(inn>.5,d,99.)
 al=np.where(np.abs(z)<np.minimum(fx,RUN-fx),p.x,p.z);b,bh=bead(d,al,6.);c=mix(c,.45*b,(74,70,62));H=H*(1-b)+1.4*bh
 if w:
  p.ao=np.maximum(p.ao,.42);c,r,m=edge(p,w,c,r,m,G,.55);k=np.exp(-np.clip(d-5,0,None)/22.)*step(.5*G[2]+.4*G[3]+.8,-.2,1.6);c=mix(c,.42*k,(56,51,44));r=r+.09*k;m=m-.1*k
  h=(p.z-(p.x+3309)*3874/6461.)*CS;k=out*step(h+2*G[2]+3*G[4],42,14);c=mix(c,.34*k,(70,56,43));r=r+.08*k # dirt lies in the lower corner
  zb=Z0+RISE*i-48-p.z;u=np.minimum(np.abs(fx-95),np.abs(fx-235));k=out*np.exp(-(u/(5+.03*np.clip(zb,0,None)))**2)*step(zb,8,20)*np.exp(-np.clip(zb,0,None)/70.)*step(soft(82,p.x/95.,p.x*0),.1,1.1);c=mix(c,.4*k,(92,68,47));r=r+.06*k # rust below some of the bolts
 return done(p,w,c,r,m,H,s)
def post(p,w):
 c,r,m,H,s,G,F,C=steel(p,rusty=.05);c,r,H=weld_heat(p,c,r,H,p.v-15.,p.u,4.5,F);c,r,H=weld_heat(p,c,r,H,p.v.max()-7-p.v,p.u,4.5,F)
 if w:p.ao=np.maximum(p.ao,.5)
 c,r,m=edge(p,w,c,r,m,G,.5);return done(p,w,c,r,m,H,s)
def rail(p,w):
 c,r,m,H,s,G,F,C=steel(p,True,3.,rusty=-.1-1.6*step(p.N[...,2],.1,.7),gray=.5)
 if w:
  p.ao=np.maximum(p.ao,.5);t=step(p.N[...,2],.2,.85)*sat(.85+.08*G[0]+.06*G[1]+.05*G[4]);c=mix(c,.36*t*sat(.9+.18*G[2]+.14*G[3]),(134,138,137));r=r-.08*t;m=m+.24*t;H=H*(1-.45*t);s=s*(1-.6*t)[...,None] # smooth where hands slide
 return done(p,w,c,r,m,H,s,.5,.15)
if __name__=='__main__':run(globals())
