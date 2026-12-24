"""Dark brown baked enamel on canopy, rod, shells and irons; pale warm gray enamel on ring and blades: tones measured from the old model. Smooth paint, so age is told by color and shine: dust on what faces up, dust rolls on the blade edges, grease thrown out from the hub, small rust breaks at screws and corners. No words or numbers, six copies hang in the halls. See guide/paint.md."""
from painter import *
from math import pi
CX,CY,ANG=-148.6,116.8,(15.1,135.,255.)
ga=lambda a,b:np.exp(-(a/b)**2)
def full(p,c):return np.broadcast_to(np.array(c,'f'),(*p.shape,3)).copy()
def soft(seed,u,v):
 "Soft random field, u and v already divided by the size wanted."
 t=np.random.default_rng(seed).standard_normal((512,512),dtype='f');t=cv.GaussianBlur(np.pad(t,8,'wrap'),(0,0),1.1)[8:-8,8:-8];t=np.pad(t/t.std(),(0,1),'wrap');return cv.remap(t,np.float32((u*2+256)%512),np.float32((v*2+256)%512),cv.INTER_LINEAR)
def grain(p,seed,mm):
 "Laid out by real position so it runs on from piece to piece."
 o=np.zeros(p.shape,'f')
 for ax,(a,b) in enumerate(((p.y,p.z),(p.x,p.z),(p.x,p.y))):o+=np.abs(p.N[...,ax])*soft(seed+1000*ax,a/mm,b/mm)
 return o
def folds(p,H):
 "Relief of a height field in millimetres."
 gy,gx=np.gradient(cv.GaussianBlur(H.astype('f'),(0,0),.6));return np.stack([-gx,gy],-1)*p.s
def age(p):
 "Dust, dirt and scratch masks without the floor dirt: this hangs from a ceiling."
 z=p.z;p.z=p.z+2000.;q=soil(p);p.z=z;return q
def rusty(p,G,F):
 b=full(p,(92,62,44))*(1+.10*G[4]+.06*G[3]+.10*F)[...,None];b=mix(b,.42*step(G[3]+.6*G[4]+.4*F,.4,2.),(124,80,50));return mix(b,.55*step(-G[2]+.6*G[4]+.5*F,.2,1.7),(54,40,33))
def enamel(p,w,tone,e,lim=1.75,bare=(126,120,110)):
 "Smooth baked paint; e: how close rust is, 0 to 1.5. Returns the layers and its noise fields."
 G=[grain(p,i,g) for i,g in((3,260),(5,85),(7,28),(9,10),(11,3.6))];F=grain(p,91,1.5);f=grain(p,93,.6)
 c=full(p,tone)*(1+.03*G[1]+.02*G[2]+.012*F)[...,None];r=.40+.035*G[1]+.02*G[2]+.01*F;m=np.zeros(p.shape,'f');H=.06*G[1]+.006*f;h=np.full(p.shape,.55,'f');s=folds(p,H)
 if not w:return c,r,m,h,s,G,F,0*r
 e=e+.42*G[2]+.42*G[3]+.2*G[4]+.22*G[1]+.35*p.crest+.16*F;st=step(e,lim-.55,lim);gone=step(e,lim,lim+.05);c=mix(c,.30*st,(112,82,58));c=c*(1-gone)[...,None]+rusty(p,G,F)*gone[...,None];r=r*(1-gone)+.84*gone+.08*st
 k=np.maximum(step(p.S('Scratches003',i=5,k=2.2),.42,.9),.8*step(p.S('Scratches003',i=9,k=3.2),.5,.92))*(1-gone)*step(G[1]+.4*G[2],-.5,1.3);c=mix(c,.30*k,bare);r=r+.05*k
 s=s+folds(p,-.10*gone-.02*k+(.03*F)*gone);return c,r,m,h-.05*gone,s,G,F,gone
def brown(p,w):
 k_=p.key.split('/')[0];R=np.hypot(p.x-CX,p.y-CY);e=np.zeros(p.shape,'f')
 if k_=='canopy':e=.75*np.exp(-np.maximum(796-p.z,0)/5.)*(p.N[...,2]<.9)-.6*(p.N[...,2]>.9)+.55*np.exp(-np.abs(p.z-686)/7.)
 elif k_.startswith('shell'):e=.45*np.exp(-np.abs(R-136.5)/3.)+.35*np.exp(-np.maximum(R-35,0)/6.)*(R>34)
 elif k_=='rod':e=-.15+.45*np.exp(-np.abs(p.z-217)/10.)+.4*np.exp(-np.abs(p.z-680)/10.)
 elif k_=='coupling':e=e+.4
 elif k_.startswith('rotoriron'):
  a=np.radians(ANG[int(k_[-1])]);u,v=(p.x-CX)*np.cos(a)+(p.y-CY)*np.sin(a),-(p.x-CX)*np.sin(a)+(p.y-CY)*np.cos(a);e=e+.35
  for x,y in((190.,-20.),(190.,6.),(256.,-7.)):e=np.maximum(e,.35+.75*np.exp(-np.maximum(np.hypot(u-x,v-y)-6.,0)/3.5))
 c,r,m,h,s,G,F,gone=enamel(p,w,(27,18,11),e,lim=1.8,bare=(98,84,70))
 slot=None
 if k_=='shellup' or k_=='shelllow': # air slots pressed through the sloping sides, painted with depth
  a=np.degrees(np.arctan2(p.y-CY,p.x-CX));d=((a+15)%30-15)*pi/180*R;z0,z1=(137.,157.) if k_=='shellup' else (40.,59.);q=np.maximum(np.abs(d)-3.2,np.maximum(z0-p.z,p.z-z1));slot=step(-q,-.25,.35);lip=ga(q-1.,.9)*(1-slot);s=s*(1-slot)[...,None]+folds(p,-.8*slot);c=mix(c,.10*lip,(120,104,88))
 if not w:
  if slot is not None:c=mix(c,slot,(3,3,2));r=r*(1-slot)+.96*slot
  return c,sat(r),m,h,s
 q=age(p);up=sat(p.N[...,2])
 k=step(G[1]+.4*G[2]+.3*G[0],.2,2.);c=mix(c,.14*k,(56,43,33));r=r+.10*k;k=step(-G[1]+.4*G[2],.3,2.);r=r-.07*k # dulled and still shiny fields
 k=up*step(.6*G[1]+.5*G[2]+.25*G[3]+.9,-.6,1.5);c=mix(c,.24*k*(1-.5*gone),(96,84,69));r=r+.26*k # dust on what faces up
 k=step(q.hand,.45,.9)*(p.N[...,2]<-.4);r=r+.10*k
 if k_=='shelllow':k=step(G[2]+.6*G[1]+1.2*np.exp(-np.maximum(R-36,0)/9.),.7,2.2);c=mix(c,.30*k,(18,14,11));r=r-.08*k # oil creeping out of the bearing
 q.dust=.3*q.dust;c,r,m,h,s=dirt(p,q,c,sat(np.clip(r,.24,.95)),m,h,s,grime=(22,16,11),dust=(104,92,77))
 if slot is not None:c=mix(c,slot,(3,3,2));r=r*(1-slot)+.96*slot;m=m*(1-slot)
 return c,r,m,h,s
def blade(p,w):
 k_=p.key.split('/')[0];X,Y=p.x-CX,p.y-CY;R=np.hypot(X,Y);e=np.zeros(p.shape,'f')
 if k_=='rotorring':
  c,r,m,h,s,G,F,gone=enamel(p,w,(134,130,120),e+.45*np.exp(-np.minimum(np.abs(p.z-80),np.abs(p.z-114))/2.5))
  if not w:return c,sat(r),m,h,s
  q=age(p);k=step(G[1]+.5*G[2]+.5*G[3],-.2,1.8);c=mix(c,.45*k,(96,84,70));r=r+.1*k;return dirt(p,q,c,sat(r),m,h,s,grime=(50,42,34),dust=(130,120,104))
 n_=int(k_[-1]);a=np.radians(ANG[n_]);u,v=X*np.cos(a)+Y*np.sin(a),-X*np.sin(a)+Y*np.cos(a);lo,hi=-101.+25.*(u-153.)/982.,88.-26.*(u-153.)/936.;end=np.minimum(1135.-.145*(v+76),1125.-.522*(v+7));ed=np.minimum(np.minimum(v-lo,hi-v),np.minimum(u-153.,end-u));ed=np.maximum(ed,0);up=p.N[...,2]>0
 tip=np.minimum(np.hypot(u-1129,v+70),np.hypot(u-1086,v-57));e=.50*np.exp(-ed/3.)+.75*np.exp(-tip/14.)+.35*np.exp(-np.maximum(u-153,0)/12.)
 for x,y in((190.,-20.),(190.,6.),(256.,-7.)):e=np.maximum(e,.7*np.exp(-np.maximum(np.hypot(u-x,v-y)-17.,0)/9.))
 c,r,m,h,s,G,F,gone=enamel(p,w,(143,139,129),e,lim=1.78)
 L=soft(41+7*n_,u/210.,v/5.)+.6*soft(43+7*n_,u/90.,v/2.4);c=c*(1+.020*L)[...,None];r=r+.012*L # brush-fine streaks along the blade, as in the old texture
 if not w:return c,sat(r),m,h,s
 q=age(p);sd=60+10*n_
 k=step(G[1]+.4*G[2]+.4*G[0],.1,2.);c=mix(c,.30*k,(158,152,138));r=r+.10*k;k=step(-G[1]+.4*G[2]-.3*G[0],.2,2.);c=mix(c,.30*k,(116,109,96));r=r-.06*k # chalked and yellowed fields
 wave=1.+.45*soft(sd,u/70.,0*u)+.25*soft(sd+1,u/22.,0*u);lead=v-lo
 k=np.exp(-np.maximum(lead,0)/(7.*np.clip(wave,.35,2.2)))*step(u,170,320)*(.55+.45*step(G[2]+.5*G[3]+.6,-.6,1.4));c=mix(c,.62*k*np.where(up,1.,.55),(84,73,60));r=r+.22*k # dust roll on the leading edge
 k=up*step(.7*G[1]+.5*G[2]+.3*G[3]+.6,-.5,1.7);c=mix(c,.36*k,(126,115,98));r=r+.22*k # settled dust
 k=(~up)*step(.7*soft(sd+2,u/190.,v/9.)+.5*soft(sd+3,u/80.,v/4.)+1.9*np.exp(-np.maximum(u-170,0)/210.)-.35,.5,2.4);c=mix(c,.42*k,(92,78,60));r=r-.10*k # grease thrown outward
 k=step(u,1010,1120)*step(soft(sd+4,u/9.,v/60.)+.4*G[2],.5,1.7);c=mix(c,.24*k,(176,171,160)) # rub marks at the tip
 q.dust=.5*q.dust;return dirt(p,q,c,sat(np.clip(r,.26,.95)),m,h,s,grime=(62,52,42),dust=(134,124,108))
def steel(p,w):
 "Screws: copies share one picture, so everything goes by p.u and p.v."
 G=[soft(50+i,(p.u+90)/g,(p.v+90)/g) for i,g in enumerate((9,4,1.8))];c=full(p,(104,98,90))*(1+.05*G[0]+.03*G[2])[...,None];r=.45+.04*G[1];m=np.full(p.shape,.4,'f');h=np.full(p.shape,.5,'f');s=folds(p,.004*G[2])
 if not w:return c,r,m,h,s
 p.ao=np.maximum(p.ao,.42);k=step(G[0]+.6*G[1]+.5*p.crest,.3,1.6);c=mix(c,.7*k,(92,62,44));m=m*(1-k);r=r+.3*k;return dirt(p,age(p),c,sat(r),sat(m),h,s,grime=(38,31,25),dust=(118,106,90))
def dark(p,w):
 G=grain(p,85,9);c=full(p,(24,20,17))*(1+.06*G)[...,None];z=np.zeros(p.shape,'f');return c,z+.85,z,z+.4,folds(p,.01*G)
if __name__=='__main__':run(globals())
