"""Zinc jackets in the old model's gray (113,114,111), bare riveted steel in its brown gray (105,98,93) with rust, pale lime runs from the lid and dark plates, lid in blue gray zinc (109,108,110) with fine rust patches. Jackets and straps repeat every quarter turn, so their paint does too; the steel and the lid run round without a seam. No print. See guide/paint.md."""
from painter import *
W0=18;TAU=2*np.pi;ARC=1784.;ZS=(1503.,2238.,2983.)
ga=lambda a,b:np.exp(-(a/b)**2)
def full(p,c):return np.broadcast_to(np.array(c,'f'),(*p.shape,3)).copy()
def ring_(seed,t,z,nu,mz,nv=24):
 "Noise on a wall: t runs 0 to 1 and closes, nu blobs round, blobs mz high."
 g=np.random.default_rng(seed).standard_normal((nv,nu),dtype='f');g=np.tile(g,(3,3));k=8 if nu*nv<30000 else 3;q=cv.resize(g,None,fx=k,fy=k,interpolation=cv.INTER_CUBIC);q=q/q.std();return cv.remap(q,np.float32(((t%1)*nu+nu)*k),np.float32(((z/mz)%nv+nv)*k),cv.INTER_LINEAR)
def soft(seed,u,v):
 t=cv.GaussianBlur(np.tile(np.random.default_rng(seed).standard_normal((512,512),dtype='f'),(2,2)),(0,0),1.1)[256:768,256:768];t=np.pad(t/t.std(),(0,1),'wrap');return cv.remap(t,np.float32((u*2+256)%512),np.float32((v*2+256)%512),cv.INTER_LINEAR)
def grain(p,seed,mm):
 o=np.zeros(p.shape,'f')
 for ax in range(3):a,b=[(p.y,p.z),(p.x,p.z),(p.x,p.y)][ax];o+=np.abs(p.N[...,ax])*soft(seed+1000*ax,a/mm,b/mm)
 return o
def turn_(p):return (np.arctan2(p.y,p.x)/TAU)%1.
def quarter(p):return (turn_(p)*4)%1.
def loop(p,seed,mm,mz=None):mz=mz or mm;return ring_(seed,quarter(p),p.z,max(3,round(ARC/mm)),mz,max(4,round(3200/mz)))
def folds(p,H):gy,gx=np.gradient(cv.GaussianBlur(H.astype('f'),(0,0),.6));return np.stack([-gx,gy],-1)*p.s
def end(p,c,r,m,h,s,dust=.3,ao=.4,grime=(44,42,39)):
 p.ao=np.maximum(p.ao,ao);q=soil(p);q.dust=dust*q.dust;q.grime=.7*q.grime;return dirt(p,q,c,sat(np.clip(r,.25,.95)),sat(m),h,s,grime=grime,dust=(136,131,121))
def rusty(c,r,m,G,F,e,lo=1.95):
 b_=.45*G[0]+.6*G[1]+.55*G[2]+.25*G[3]+e;st=step(b_,.9,2.5);y=b_+.55*F[0]+.60*F[1];k=step(y,lo,lo+1.05);thick=step(b_,1.6,2.8);c=mix(c,.48*st,(112,92,74));q=np.broadcast_to(np.array((90,65,47),'f'),c.shape)*(1+.10*F[1]+.08*F[0])[...,None];q=mix(q,.45*step(F[0]+.5*F[1],.4,1.8),(116,78,49));q=mix(q,.5*step(-F[0]-.6*F[1],.4,1.8),(60,47,38));k=k*(.6+.4*thick);c=c*(1-k)[...,None]+q*k[...,None]
 return c,r+.10*st+.22*k,m*(1-.5*st)*(1-k),k
def zinc(p,w):
 t=quarter(p);f=t*W0;wave=np.cos(TAU*f);G=[loop(p,i,g) for i,g in((1,420),(2,130),(3,42),(4,14))];run=.7*ring_(5,t,p.z,W0,700.,6)+.6*loop(p,6,40.,420.)+.3*loop(p,7,16.,200.);z=p.z
 c=full(p,(130,131,127))*(1+.025*G[1]+.02*G[2]+.02*G[3])[...,None];r=.52+.04*G[1]+.03*G[2];m=np.full(p.shape,.35,'f');H=8.*wave+.10*G[2]+.06*G[3]
 near=np.abs(f/2-np.rint(f/2))*2*ARC/W0;zs=(90.,1022.,1440.,2300.,2920.);d=np.min([np.hypot(near,z-q) for q in zs],0);below=np.min([np.where(z<q,q-z,9e3) for q in zs],0);seam=np.abs(f-6.5)*ARC/W0;cut=ga(seam-2.,3.5);lid=step(12.-d,-1.2,1.2);H=H-1.6*cut+4.*step(12.5-d,0,5)
 if not w:return c,r,m,.5+.1*wave,folds(p,H)
 c=c*(1-.34*step(-wave,-.5,1.))[...,None];c=mix(c,.22*step(wave,.4,1.),(158,158,153));c=mix(c,.42*step(run+.4*G[1],.3,2.),(86,90,93));c=mix(c,.36*step(-run+.5*G[1],.4,2.1),(150,149,142))
 lap=np.min([np.where(z<q,q-z,9e3) for q in(985.,1503.,2983.)],0);e=.9*np.exp(-lap/45.)+.45*np.exp(-lap/220.)+.9*np.exp(-np.maximum(d-12,0)/15.)+.8*np.exp(-(near/10.)**2-below/100.)+.5*np.exp(-seam/14.)+1.1*np.exp(-np.maximum(z,0)/60.)+.5*np.exp(-np.maximum(z,0)/260.)-.2
 c,r,m,k=rusty(c,r,m,G,(loop(p,8,8.5),loop(p,9,4.6)),e);c=mix(c,.7*cut,(52,52,50));c=mix(c,.75*ga(z-982,6.),(40,40,39));c=mix(c,.8*lid,(116,112,104));c=mix(c,.6*ga(d-14.5,2.6),(46,43,39));return end(p,c,r,m,.5+.1*wave,folds(p,H-.3*k))
def strap(p,w):
 G=[loop(p,i,g) for i,g in((11,420),(12,130),(13,42),(14,14))] if p.key.startswith('strap') else [grain(p,i,g) for i,g in((11,420),(12,130),(13,42),(14,14))];F=[grain(p,17,8.),grain(p,18,4.4)] if not p.key.startswith('strap') else [loop(p,17,8.5),loop(p,18,4.6)]
 c=full(p,(92,89,85))*(1+.04*G[1]+.04*G[2]+.03*G[3])[...,None];r=.56+.04*G[1]+.03*G[2];m=np.full(p.shape,.35,'f');H=.14*G[2]+.10*G[3]
 if not w:return c,r,m,.5+.02*G[2],folds(p,H)
 c,r,m,k=rusty(c,r,m,G,F,.45+.4*step(p.N[...,2],.6,.95)+.4*sat(p.crest)+.5*sat(p.crease));b=sat(p.crest)*(1-k)*step(G[2],-.2,1.);c=mix(c,.3*b,(138,135,129));return end(p,c,r,m,.5+.02*G[2],folds(p,H-.3*k))
def steel(p,w):
 t=turn_(p);z=p.z;n=lambda s,mm,mz=None:ring_(s,t,z,max(3,round(4*ARC/mm)),mz or mm,max(5,round(2700/(mz or mm))));G=[n(i,g) for i,g in((21,600),(22,170),(23,52),(24,17))];F=(n(26,8.5),n(27,4.8))
 c=full(p,(105,98,92))*(1+.05*G[0]+.05*G[1]+.03*G[2]+.025*G[3])[...,None];r=.60+.04*G[1]+.03*G[2];m=np.full(p.shape,.30,'f');H=.30*G[1]+.16*G[2]+.10*G[3]
 up=z>2600;arc=TAU*1118.;s1=np.where((z>3700)|~up,.31,.06);dv=(((t-s1)*3+.5)%1-.5)*arc/3;hz=np.where(up,z-3700.,9e3) # plate joints: three upright laps, one round lap
 def rivets(off,along,pitch):return np.hypot(off,(along/pitch-np.rint(along/pitch))*pitch)
 pr=arc/3/33;d=np.minimum(np.minimum(rivets(np.abs(dv+20)-0.,z-3700.,72.),rivets(hz+22,(t-.06)*arc,pr)),np.where(up,rivets(z-4436.,(t-.06)*arc,pr),9e3));dome=np.sqrt(np.maximum(0,1-(d/13.)**2));H=H+6.*dome;lap=step(dv,-.8,.8)*step(60-np.abs(dv),0,30)*2.4;H=H-lap-2.4*step(hz,-.8,.8)*step(60-hz,0,30)
 if not w:return c,r,m,.5+.03*G[2],folds(p,H)
 top=np.where(up,4477.-z,2238.-z);s2=n(28,75.,760.)+.55*n(29,24.,330.);patch=n(30,900.,900.)
 c=mix(c,.45*step(.8*G[0]-.7*G[1]+.3*G[2],.2,2.),(76,71,68));c=mix(c,.35*step(G[1]+.6*G[2]-.4*G[0],.4,2.),(128,120,112))
 lime=step(.75*patch+.8*s2+.35*G[2]+.25*G[3]-top/1100.,-.15,1.7);speck=step(.8*patch+.7*G[2]+.7*G[3]+.6*F[0]-top/1100.,1.1,2.4);c=mix(c,.60*lime,(152,148,142));c=mix(c,.50*speck,(160,155,148));r=r+.10*lime+.08*speck
 e=.55*np.exp(-np.maximum(top,0)/130.)-.35*patch+.55*np.exp(-np.abs(dv)/18.)+.45*np.exp(-np.abs(hz)/18.)+.8*np.exp(-np.maximum(d-12,0)/8.)+.5*np.exp(-np.where(up,z-3013,z-1533).clip(0)/50.)-.05
 c,r,m,k=rusty(c,r,m,G,F,e);fl=step(n(31,60.,520.)+.6*G[1]-.6*patch,1.1,2.5);c=mix(c,.24*fl*(1-k),(122,88,60))
 c=mix(c,.7*ga(dv-1.5,3.),(42,38,36));c=mix(c,.7*ga(hz-1.5,3.),(42,38,36));c=mix(c,.45*ga(d-15.5,2.6),(46,41,38));c=mix(c,.22*step(dome,.75,1.)*(1-k),(142,134,126));return end(p,c,r,m,.5+.03*G[2],folds(p,H-.3*k))
def lid(p,w):
 G=[grain(p,i,g) for i,g in((41,520),(42,150),(43,46),(44,15))];q=np.hypot(p.x,p.y);t=turn_(p);side=step(1-np.abs(p.N[...,2]),.5,.9);base=np.array((114,117,121),'f')*(1-side)[...,None]+np.array((88,90,93),'f')*side[...,None]
 c=base*(1+.02*G[0]+.025*G[1]+.03*G[2]+.025*G[3])[...,None];r=.62+.03*G[1]+.03*G[2];m=np.full(p.shape,.30,'f');H=.10*G[1]+.12*G[2]+.08*G[3];g=np.abs((t*8+.5)%1-.5)*TAU*q/8;weld=ga(g,8.)*(q>420)*(q<1150)*(p.z>4870)+ga(q-420,8.)*(p.z>5000);H=H+2.2*weld
 if not w:return c,r,m,.5+.02*G[2],folds(p,H)
 c=mix(c,.30*step(.5*G[1]+.8*G[2]+.5*G[3],.2,1.6),(136,140,146));c=mix(c,.28*step(-.5*G[1]-.8*G[2]-.4*G[3],.3,1.8),(90,91,94));s1=ring_(45,t,p.z,100,500.,8);c=mix(c,.35*step(s1,.4,2.)*side,(66,66,67));pool=np.exp(-np.maximum(q-0,0)*0-np.abs(q-1165)/40.)*(p.z>4840)
 c,r,m,k=rusty(c,r,m,G,(grain(p,46,8.),grain(p,47,4.4)),.45-.40*G[0]-.25*G[1]+.5*weld+.6*pool+.3*sat(p.crest)+.5*np.exp(-np.maximum(p.z-4491,0)/40.)*side,1.85);b=sat(p.crest)*(1-k)*step(G[2],-.6,1.);c=mix(c,.4*b,(156,158,160));return end(p,c,r,m,.5+.02*G[2],folds(p,H-.3*k))
def under(p,w):
 G=[grain(p,i,g) for i,g in((51,300),(52,70),(53,20))];c=full(p,(62,59,56))*(1+.06*G[0]+.05*G[1]+.04*G[2])[...,None];return c,.8+.03*G[1],0*G[0]+.1,.5+.02*G[1],folds(p,.2*G[1]+.1*G[2])
def bolt(p,w):
 G=[grain(p,i,g) for i,g in((61,40),(62,14),(63,5))];c=full(p,(98,92,85))*(1+.06*G[1]+.05*G[2])[...,None];r=.58+.04*G[1];m=np.full(p.shape,.35,'f');H=.10*G[1]+.08*G[2]
 if not w:return c,r,m,.5+.02*G[1],folds(p,H)
 k=step(.6*G[0]+.7*G[1]+.4*G[2],.0,1.4);c=mix(c,.7*k,(94,67,49));m=m*(1-k);r=r+.16*k;b=sat(p.crest);c=mix(c,.35*b,(138,132,124));return end(p,c,r,m,.5+.02*G[1],folds(p,H),.3,.5)
if __name__=='__main__':run(globals())
