"""Weathered zinc in the old model's gray (116,116,114): corrugated sheets with dark valleys, pale crests, stains that run down, small rust spots at screws and laps; ends and outlet in old white paint (210,211,210) with rain streaks. Shell and belt repeat every quarter turn, so their paint does too. No print. See guide/paint.md."""
from painter import *
W0=36;TAU=2*np.pi;LAPS=(3657.,5668.)
ga=lambda a,b:np.exp(-(a/b)**2)
def full(p,c):return np.broadcast_to(np.array(c,'f'),(*p.shape,3)).copy()
def full_(c,t):return np.broadcast_to(np.array(t,'f'),c.shape).copy()
def soft(seed,u,v):
 t=cv.GaussianBlur(np.tile(np.random.default_rng(seed).standard_normal((512,512),dtype='f'),(2,2)),(0,0),1.1)[256:768,256:768];t=np.pad(t/t.std(),(0,1),'wrap');return cv.remap(t,np.float32((u*2+256)%512),np.float32((v*2+256)%512),cv.INTER_LINEAR)
def grain(p,seed,mm,up=1.):
 "Even noise by position; up stretches it along z."
 o=np.zeros(p.shape,'f')
 for ax in range(3):a,b=[(p.y,p.z/up),(p.x,p.z/up),(p.x,p.y)][ax];o+=np.abs(p.N[...,ax])*soft(seed+1000*ax,a/mm,b/mm)
 return o
def quarter(p):return (np.arctan2(p.y,p.x)/(np.pi/2))%1.
def loop(p,seed,mm,mz=None):
 "Noise that repeats every quarter turn: blobs mm wide and mz high."
 mz=mz or mm;nu=max(3,round(3189/mm));nv=max(4,round(4200/mz));g=np.random.default_rng(seed).standard_normal((nv,nu),dtype='f');g=np.tile(g,(3,3));k=8;q=cv.resize(g,None,fx=k,fy=k,interpolation=cv.INTER_CUBIC) if nu*nv<60000 else None;t=quarter(p)
 if q is None:
  g=np.pad(g[:nv,:nu],((0,1),(0,1)),'wrap');return cv.remap(g,np.float32((t*nu)%nu),np.float32((p.z/mz)%nv),cv.INTER_LINEAR)/.7
 q=q/q.std();return cv.remap(q,np.float32((t*nu+nu)*k),np.float32(((p.z/mz)%nv+nv)*k),cv.INTER_LINEAR)
def folds(p,H):gy,gx=np.gradient(cv.GaussianBlur(H.astype('f'),(0,0),.6));return np.stack([-gx,gy],-1)*p.s
def end(p,c,r,m,h,s,dust=.3,ao=.4,grime=(46,45,41)):
 p.ao=np.maximum(p.ao,ao);q=soil(p);q.dust=dust*q.dust;q.grime=.7*q.grime;return dirt(p,q,c,sat(np.clip(r,.25,.95)),sat(m),h,s,grime=grime,dust=(140,136,126))
def weather(c,r,m,G,run,e,F):
 "Stains, pale oxide and brown rust; e adds rust."
 c=mix(c,.42*step(run+.4*G[1],.3,2.),(86,90,93));c=mix(c,.38*step(-run+.5*G[1],.4,2.1),(150,149,142));c=mix(c,.30*step(.8*G[0]+.6*G[1],.6,2.1),(136,126,106))
 b_=.45*G[0]+.6*G[1]+.55*G[2]+.25*G[3]+e;st=step(b_,.9,2.5);y=b_+.55*F[0]+.60*F[1];k=step(y,1.95,3.0);thick=step(b_,1.6,2.8);c=mix(c,.52*st,(114,95,76))
 q=full_(c,(88,66,50))*(1+.10*F[1]+.08*F[0])[...,None];q=mix(q,.45*step(F[0]+.5*F[1],.4,1.8),(112,78,52));q=mix(q,.5*step(-F[0]-.6*F[1],.4,1.8),(60,48,40));k=k*(.6+.4*thick);c=c*(1-k)[...,None]+q*k[...,None]
 return c,r+.10*st+.22*k,m*(1-.5*st)*(1-k),k
def zinc(p,w):
 t=quarter(p);f=t*W0;wave=np.cos(TAU*f);G=[loop(p,i,g) for i,g in((1,420),(2,130),(3,42),(4,14))];rib=loop(p,5,3189/W0,900.);run=.7*rib+.6*loop(p,6,40.,520.)+.3*loop(p,7,16.,240.)
 up=np.where(p.z>LAPS[1],2,np.where(p.z>LAPS[0],1,0));tone=np.array([-.4,.5,0.],'f')[up]
 c=full(p,(131,131,128))*(1+.02*tone+.025*G[1]+.02*G[2]+.02*G[3])[...,None];r=.52+.04*G[1]+.03*G[2];m=np.full(p.shape,.35,'f');H=9.*wave+.10*G[2]+.06*G[3]
 near=np.abs(f/2-np.rint(f/2))*2*3189/W0;zs=(3118.,LAPS[0]+34,LAPS[1]+34,6300.);d=np.min([np.hypot(near,p.z-z) for z in zs],0);below=np.min([np.where(p.z<z,z-p.z,9e3) for z in zs],0)
 seam=np.abs((f-6.5+6)%12-6)*3189/W0;cut=ga(seam-2.,3.5);H=H-2.5*step(seam,-1,6)*0-1.8*cut
 lid=step(14.5-d,-1.2,1.2);H=H+5.*step(15-d,0,6)
 if not w:return c,r,m,.5+.1*wave,folds(p,H)
 c=c*(1-.34*step(-wave,-.5,1.))[...,None];c=mix(c,.22*step(wave,.4,1.),(158,158,153)) # dirt lies in the valleys
 lap=np.min([np.where(p.z<z,z-p.z,9e3) for z in(*LAPS,4188.,6347.)],0);e=1.0*np.exp(-lap/45.)+.55*np.exp(-lap/220.)+.9*np.exp(-np.maximum(d-14,0)/16.)+.9*np.exp(-(near/11.)**2-below/110.)+.5*np.exp(-seam/14.)+.3*step(-wave,.2,1.)-.15
 c,r,m,k=weather(c,r,m,G,run,e,(loop(p,8,8.5),loop(p,9,4.6)));c=mix(c,.7*cut,(52,52,50))
 for z in LAPS:c=mix(c,.75*ga(p.z-z+3,7.),(40,40,39))
 c=mix(c,.8*lid,(118,114,106));c=mix(c,.6*ga(d-17,3.),(46,43,39));r=r-.08*lid
 return end(p,c,r,m,.5+.1*wave,folds(p,H-.3*k))
def band(p,w):
 G=[loop(p,i,g) for i,g in((11,420),(12,130),(13,42),(14,14))];run=.8*loop(p,15,260.,60.)+.6*loop(p,16,50.,160.);c=full(p,(124,124,121))*(1+.03*G[1]+.025*G[2]+.02*G[3])[...,None];r=.52+.04*G[1]+.03*G[2];m=np.full(p.shape,.35,'f');H=.12*G[2]+.08*G[3];q=np.hypot(p.x,p.y);t=quarter(p)*3189
 cut=ga(np.minimum(np.abs(t-900),np.abs(t-2500)),4.);H=H-2.*cut
 if not w:return c,r,m,.5+.02*G[2],folds(p,H)
 low=step(2212-q,-4,4)*(q>2190);c=c*(1-.26*low)[...,None];c=mix(c,.25*step(q,2214,2219),(156,156,151));top=step(p.N[...,2],.6,.95)
 c,r,m,k=weather(c,r,m,G,run,.35*low+.45*top+.6*p.crease+.3*np.exp(-np.abs(np.minimum(np.abs(t-900),np.abs(t-2500)))/20.),(loop(p,17,8.5),loop(p,18,4.6)));c=mix(c,.75*cut,(50,50,48));c=mix(c,.35*top,(96,92,82));return end(p,c,r,m,.5+.02*G[2],folds(p,H-.3*k))
def white(p,w):
 G=[grain(p,i,g) for i,g in((21,900),(22,300),(23,95),(24,30),(25,10))];q=np.hypot(p.x,p.y);a=np.arctan2(p.y,p.x);c=full(p,(208,208,204))*(1+.012*G[0]+.014*G[1]+.010*G[2]+.008*G[3])[...,None];r=.46+.03*G[1]+.02*G[3];m=np.zeros(p.shape,'f');H=.30*G[1]+.14*G[2]+.05*G[4]
 dome=p.key.startswith(('top','low'));g=np.abs((a/TAU*8+.25+.5)%1-.5)*TAU*q/8 if dome else np.abs((a/TAU*2+.13+.5)%1-.5)*TAU*q/2;inner=(q>1150)*(np.abs(p.N[...,2])>.03) if dome else (p.z>40)*(p.z<2470);weld=ga(g,9.)*inner
 if dome:weld=np.maximum(weld,ga(q-1150,9.));skirt=np.minimum(np.abs(p.z-6462),np.abs(p.z-2933));weld=np.maximum(weld,ga(skirt,8.)*(q>2050))
 else:weld=np.maximum(weld,ga(p.z-1180,8.))
 H=H+2.4*weld*(1+.12*G[4])
 if not w:return c,r,m,.5+.01*G[3],folds(p,H)
 h=np.clip(np.abs(p.N[...,2]),0,1);wall=1-h*h;u=a*1300 if dome else a*420;s1=soft(31,u/70.,p.z/900.)+.5*soft(32,u/24.,p.z/420.);up=step(p.N[...,2],.3,.9)
 c=mix(c,.30*step(s1+.4*G[2],.3,2.)*wall,(150,146,132));c=mix(c,.30*step(.8*G[1]+.7*G[2],.2,1.9),(178,175,163));c=mix(c,.20*up*step(G[2]+.7*G[3]+.6*G[1],-.2,1.8),(150,147,136))
 if p.key.startswith('low') or not dome:c=mix(c,.22*step(G[1]+.6*G[2],-.6,1.4),(160,158,148))
 low=np.exp(-np.maximum(p.z,0)/90.) if not dome else 0
 y=.40*G[1]+.55*G[2]+.55*G[3]+.35*G[4]+.75*weld+.55*p.crest+1.1*low-.12;st=step(y,1.2,2.6);F=(grain(p,26,8.),grain(p,27,4.6));k=step(y+.42*F[0]+.45*F[1],2.1,2.9);c=mix(c,.42*st,(162,140,112));q_=full_(c,(102,74,54))*(1+.10*F[1])[...,None];q_=mix(q_,.5*step(-F[0]-.5*F[1],.3,1.7),(68,52,42));c=c*(1-.9*k)[...,None]+q_*(.9*k)[...,None];r=r+.06*st+.34*k
 f=step(s1,1.3,2.4)*wall*step(G[1]+.5,-.3,1.);c=mix(c,.24*f*(1-k),(142,108,76));return end(p,c,r,m,.5+.01*G[3],folds(p,H-.35*k),.5,.5,(92,88,78))
def leg(p,w):
 G=[grain(p,i,g) for i,g in((41,420),(42,130),(43,42),(44,14),(45,6))];run=.9*grain(p,46,46.,14.)+.5*grain(p,47,20.,10.);c=full(p,(118,118,115))*(1+.03*G[1]+.025*G[2]+.02*G[3]+.015*G[4])[...,None];r=.54+.04*G[1]+.03*G[2];m=np.full(p.shape,.35,'f');H=.14*G[2]+.10*G[3]+.05*G[4]
 if not w:return c,r,m,.5+.02*G[2],folds(p,H)
 z=np.maximum(p.z,0);e=1.15*np.exp(-z/90.)+.45*np.exp(-z/420.)+.4*np.exp(-np.maximum(4466-z,0)/160.)+.35*p.crest+.5*p.crease;c,r,m,k=weather(c,r,m,G,run,e,(grain(p,48,9.),grain(p,49,4.6)));b=sat(p.crest)*(1-k)*step(G[2],-.4,1.);c=mix(c,.35*b,(160,160,156));return end(p,c,r,m,.5+.02*G[2],folds(p,H-.3*k))
def bolt(p,w):
 G=[grain(p,i,g) for i,g in((51,40),(52,16),(53,7))];c=full(p,(104,98,90))*(1+.06*G[1]+.05*G[2])[...,None];r=.6+.04*G[1];m=np.full(p.shape,.3,'f');H=.10*G[1]+.08*G[2]
 if not w:return c,r,m,.5+.02*G[1],folds(p,H)
 k=step(.6*G[0]+.7*G[1]+.4*G[2],.0,1.4);c=mix(c,.7*k,(94,68,50));m=m*(1-k);r=r+.16*k;b=sat(p.crest);c=mix(c,.35*b,(138,132,124));return end(p,c,r,m,.5+.02*G[1],folds(p,H),.3,.5)
if __name__=='__main__':run(globals())
