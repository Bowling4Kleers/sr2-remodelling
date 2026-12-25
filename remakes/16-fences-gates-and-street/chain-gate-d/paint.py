"""Old galvanized pipe in the old gate's plain gray (144), cloudy spangle, darker where water runs, thin rust only at cut ends, under straps and low down; cast caps a little rougher; net a darker gray (115) drawn as woven wire on a clear sheet. Several gates stand along the harbor road: no single marks. See guide/paint.md."""
from painter import *
ga=lambda a,b:np.exp(-(a/b)**2)
def full(p,c):return np.broadcast_to(np.array(c,'f'),(*p.shape,3)).copy()
@lru_cache(None)
def tile(seed):t=np.random.default_rng(seed).standard_normal((512,512),dtype='f');t=cv.GaussianBlur(np.pad(t,8,'wrap'),(0,0),1.1)[8:-8,8:-8];return np.pad(t/t.std(),(0,1),'wrap')
def soft(seed,u,v):return cv.remap(tile(seed),np.float32((u*2+256)%512),np.float32((v*2+256)%512),cv.INTER_LINEAR)
def grain(p,seed,mm,up=1.):
 nx,ny,nz=[np.abs(p.N[...,k]) for k in range(3)];return nx*soft(seed,p.y/mm,p.z/mm/up)+ny*soft(seed+500,p.x/mm,p.z/mm/up)+nz*soft(seed+900,p.x/mm,p.y/mm)
def folds(p,H):gy,gx=np.gradient(cv.GaussianBlur(H.astype('f'),(0,0),.6));return np.stack([-gx,gy],-1)*p.s
def end(p,c,r,m,h,s,dust=.3,ao=.42,grime=(46,45,40)):
 p.ao=np.maximum(p.ao,ao);q=soil(p);q.dust=dust*q.dust;q.grime=.75*q.grime;return dirt(p,q,c,sat(np.clip(r,.25,.95)),sat(m),h,s,grime=grime,dust=(128,126,116))
def rust(c,r,m,G,F,e):
 b=.50*G[0]+.55*G[1]+.50*G[2]+.25*G[3]+e;st=step(b,1.0,2.6);y=b+.5*F[0]+.55*F[1];k=step(y,2.1,2.9);c=mix(c,.42*st,(100,84,70))
 q=np.broadcast_to(np.array((82,59,50),'f'),c.shape)*(1+.10*F[1]+.08*F[0])[...,None];q=mix(q,.4*step(F[0]+.5*F[1],.4,1.8),(98,70,56));q=mix(q,.5*step(-F[0]-.6*F[1],.4,1.8),(58,44,38));k=k*(.65+.35*step(b,1.8,2.8));c=c*(1-k)[...,None]+q*k[...,None];return c,r+.08*st+.20*k,m*(1-k),k
def zinc(p,w,base=(160,160,160),e=0.,dull=0.):
 G=[grain(p,20+i,g) for i,g in enumerate((420,130,42,14))];c=full(p,base)*(1+.03*G[0]+.03*G[1]+.04*G[2]+.03*G[3])[...,None];r=.50+dull+.05*G[1]+.055*G[2]+.03*G[3];m=np.full(p.shape,.35,'f');H=.35*G[1]+.16*G[2]
 if not w:return c,r,m,.5+.02*G[2],folds(p,H)
 wall=np.sqrt(np.maximum(0,1-p.N[...,2]**2));run=(.75*grain(p,25,55.,14.)+.5*grain(p,26,20.,14.))*wall;c=mix(c,.36*step(run+.4*G[1],.2,2.),(84,85,84));lo=step(-p.N[...,2],-.1,.7);c=mix(c,.30*step(G[1]+.6*G[2]+lo,.7,2.),(166,167,165))
 c,r,m,k=rust(c,r,m,G,(grain(p,28,9.),grain(p,29,4.5)),e+.35*lo+.5*sat(p.crest)+.9*sat(p.crease)-.15);return end(p,c,r,m,.5+.02*G[2],folds(p,H-.4*k),.35)

def low(p,d=160.):return np.exp(-np.maximum(p.z-30,0)/d)
_z=zinc
def spangle(p,q):
 "Zinc crystals: small patches a touch lighter or darker."
 G=[grain(p,s,m) for s,m in((61,16.),(62,34.))];c,r,m,h,s=q;k=step(G[0]+.6*G[1],-.3,.5);return c*(1+.055*(k-.5)*2)[...,None],r+.05*(.5-k)+.03*G[1],m,h,s
def zinc(p,w):return spangle(p,_z(p,w,e=-.5+.6*low(p)))
def cast(p,w):
 G=[grain(p,70+i,g) for i,g in enumerate((60,18,5.))];c,r,m,h,s=_z(p,w,base=(152,152,151),e=-.2);return c*(1+.03*G[1]+.03*G[2])[...,None],sat(r+.06+.04*G[1]),m,h,s+folds(p,.12*G[2])
def band(p,w):return spangle(p,_z(p,w,base=(147,147,146),e=.05))
def bolt(p,w):return _z(p,w,base=(122,119,115),e=.55)
def rod(p,w):
 c,r,m,h,s=_z(p,w,base=(149,149,148),e=-.1+.5*low(p,60.));k=ga(p.z-806,28.);return mix(c,.35*k,(170,170,167)),r-.08*k,m,h,s # rubbed bright where the collar guides it
def wire(p,w):
 "Woven net: wires both ways, one over the other in turn. The sixth value says how solid each point is."
 W,H=1101/15.,1095.5/15.;x,z=(p.y+556)/W,(p.z-72)/H;a,b=x+z,x-z;L=.7071*W;da,db=((a%1)-.5)*L,((b%1)-.5)*L;R=2.8;ha,hb=np.sqrt(np.maximum(0,R*R-da*da)),np.sqrt(np.maximum(0,R*R-db*db))
 over=((np.floor(a)+np.floor(b))%2)<1;lift=1.4;on_a,on_b=ha+lift*(over*2.-1)*np.exp(-(db/9.)**2),hb-lift*(over*2.-1)*np.exp(-(da/9.)**2);ia=(np.abs(da)<R)&((np.abs(db)>=R)|(on_a>on_b))
 H_=np.where(ia,on_a,np.where(np.abs(db)<R,on_b,0.));d=np.minimum(np.abs(da),np.abs(db));solid=step(R+.3-d,0,.6)
 G=[grain(p,80+i,g) for i,g in enumerate((420,90,26,7.))];c=full(p,(146,147,147))*(1+.05*G[1]+.05*G[2]+.04*G[3])[...,None];r=.56+.05*G[2]+.05*G[3];m=np.full(p.shape,.35,'f')
 c=c*(.72+.28*np.clip(H_/R,0,1))[...,None]
 if w:ru=step(.6*G[1]+.6*G[2]+.4*G[3]+.8*np.exp(-np.maximum(p.z-72,0)/140.),1.5,2.4);c=mix(c,.6*ru,(98,72,54));r=r+.12*ru;m=m*(1-.8*ru);p.ao=np.maximum(p.ao,.93)
 return c,sat(r),m,.5+.1*H_,folds(p,np.where(solid>.1,H_,0)),solid
if __name__=='__main__':run(globals())
