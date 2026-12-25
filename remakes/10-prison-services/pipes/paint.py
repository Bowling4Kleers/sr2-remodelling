"""Old steel riser: dark blue gray paint gone chalky, brown stains running down from every joint, rust on edges and bolts, dust on top of the bend. Tones of the old picture (gray violet 92,91,97 with brown bands at the joints). See guide/paint.md."""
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
JOINTS=(30,1632,2449,2621,3516,4045,4242,6132,827,3000,5224)
def below(p):
 "Stains under each joint, and the edge just above it."
 o=np.zeros(p.shape,'f')
 for z in JOINTS:o=np.maximum(o,np.where(p.z<z+2,np.exp(-np.maximum(z-p.z,0)/210.),0));o=np.maximum(o,.8*ga(p.z-z-75,26.)*(p.z>z+30))
 return np.where(p.z>6200,.55*ga(p.x-20,50.),o)
def steel(p,w,tone=(98,97,106),e=0.,rough=.52):
 G=[grain(p,20+i,g) for i,g in enumerate((330,110,34,11.,4.2))];st=grain(p,31,26,14.);sf=grain(p,32,8,22.)
 c=full(p,tone)*(1+.05*G[0]+.05*G[1]+.04*G[2]+.03*G[3])[...,None];c=mix(c,.30*step(st+.4*G[2],.3,1.8),(118,117,125));r=rough+.04*G[2]+.03*G[3]
 if not w:return c,sat(r),np.full(p.shape,.15,'f'),.5+.02*G[2],folds(p,.10*G[2]+.05*G[4])
 b=below(p);run=b*(.55+.45*step(st+.5*sf,-.6,1.2));c=mix(c,np.clip(.62*run,0,.7),(74,60,50));c=mix(c,.30*run*step(sf+.4*G[3],.6,1.8),(92,68,52))
 F5=grain(p,26,1.7);k=step(e+.75*b+.45*G[2]+.5*G[3]+.55*G[4]+.55*F5+.35*G[1],1.75,3.3);c=mix(c,.80*k,full(p,(68,48,38))*(1+.10*G[3]+.10*G[4])[...,None]);r=r+.28*k+.08*run
 d=sat(p.N[...,2])*step(G[1]+.5*G[2],-1.2,1.)*.45;c=mix(c,d,(124,119,110));r=r+.2*d;c=c*(1-.28*sat(.75-p.ao))[...,None]
 return c,sat(r),.15*(1-k),.5+.02*G[2]+.1*k,folds(p,.10*G[2]+.05*G[4]+.05*k*G[4]+.03*k*F5)
def pipe(p,w):return steel(p,w)
def collar(p,w):return steel(p,w,(92,90,98),.25+.45*(p.crest if w else 0),.55)
def clamp(p,w):return steel(p,w,(104,104,107),.30,.50)
def bolt(p,w):return steel(p,w,(92,88,88),.55,.55)
def gasket(p,w):g=grain(p,60,9.);c=full(p,(44,42,41))*(1+.08*g)[...,None];return c,.88+.03*g,0*g,.5+.02*g,folds(p,.15*g)
def inside(p,w):
 G=[grain(p,70+i,g) for i,g in enumerate((60,16,5.))];c=full(p,(56,42,33))*(1+.10*G[0]+.12*G[1]+.10*G[2])[...,None];return c,.88+.02*G[1],0*G[0],.5+.05*G[1],folds(p,.4*G[1]+.3*G[2])
if __name__=='__main__':run(globals())
