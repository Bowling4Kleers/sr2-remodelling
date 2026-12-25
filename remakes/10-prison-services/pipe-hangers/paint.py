"""Old hanger steel: blue gray remains of paint over brown rust, pale flecks and ochre streaks, the tones of the old model's two textures (rods and blocks 91,88,81; beam and strap a little grayer, 124,120,118). Rust gathers at the ends, under the nuts and low on the rods; dust on top. Many copies hang in the prison: no single marks. See guide/paint.md."""
from painter import *
def full(p,c):return np.broadcast_to(np.array(c,'f'),(*p.shape,3)).copy()
def soft(seed,u,v):
 "Soft random field, u and v already divided by the size wanted."
 t=np.random.default_rng(seed).standard_normal((512,512),dtype='f');t=cv.GaussianBlur(np.pad(t,8,'wrap'),(0,0),1.1)[8:-8,8:-8];t=np.pad(t/t.std(),(0,1),'wrap');return cv.remap(t,np.float32((u*2+256)%512),np.float32((v*2+256)%512),cv.INTER_LINEAR)
def grain(p,seed,a,b=None):
 "Size a across and b along the bar."
 b=b or a;lie=p.key.startswith(('beam','strap'));sx,sy,sz=(b,a,a) if lie else (a,a,b);o=np.zeros(p.shape,'f')
 for ax,(u,v) in enumerate(((p.y/sy,p.z/sz),(p.x/sx,p.z/sz),(p.x/sx,p.y/sy))):o+=np.abs(p.N[...,ax])*soft(seed+1000*ax,u,v)
 return o
def folds(p,H):gy,gx=np.gradient(cv.GaussianBlur(H.astype('f'),(0,0),.6));return np.stack([-gx,gy],-1)*p.s
def skin(p,w,G,F,f,e):
 "e: how much of the paint is gone."
 c=full(p,(94,98,97))*(1+.05*G[1]+.05*G[2]+.04*G[3]+.03*F)[...,None];r=.66+.03*G[2]+.03*G[3]
 a=e+.50*G[1]+.46*G[2]+.60*G[3]+.58*G[4]+.36*F;k=step(a,-.30,.50);thinned=step(e+.55*G[1]+.6*G[2]+.35*G[3],-1.1,.2);c=mix(c,.62*thinned,(89,82,70)) # paint stained brown before it lets go
 warm=full(p,(74,66,57))*(1+.09*G[2]+.10*G[3]+.10*G[4]+.08*F)[...,None];warm=mix(warm,.42*step(.8*G[3]+.6*G[2]+.4*F,.6,1.8),(92,72,55));warm=mix(warm,.45*step(-.7*G[2]-.6*G[4],.7,1.8),(62,55,47));c=c*(1-k)[...,None]+warm*k[...,None];r=r*(1-k)+(.86+.02*G[3])*k
 crust=k*step(.7*G[3]+.7*G[4]+.35*F,.1,1.1);pit=k*step(-F-.4*G[4]-.3*f,.8,1.7);rim=np.exp(-((a+.08)/.10)**2);H=.17*(1-k)+.30*crust+.10*k*F+.08*k*f-.16*pit+.04*rim+.015*F
 c=c*(1-.24*pit)[...,None];c=mix(c,.34*rim*(G[3]>-.5),(124,126,119)) # broken edge of the paint
 t=(1-k)*step(.9*G[2]+.8*G[4]+.5*F-.2*G[1],1.1,2.2);c=mix(c,.55*t,(141,151,153));r=r+.06*t # chalky flecks
 return c,r,H,k
def finish(p,w,e,tone=1.,cool=0.,drip=.3):
 p.ao=np.maximum(p.ao,np.where(p.N[...,2]<-.3,.72,.3)) # it hangs: no floor under it
 G=[grain(p,i,a,b) for i,a,b in((3,260,520),(5,55,95),(7,22,33),(9,9.5,12.5),(11,4.2,5.))];F=grain(p,91,2.);f=grain(p,93,1.2);e=e+.16*G[0]+.35*sat(.75-p.ao)+.15*sat(p.N[...,2])
 c,r,H,k=skin(p,w,G,F,f,e);h=.5+.03*H;c=c*tone*.90;c=mix(c,cool*(1-.5*k),(112,111,111))
 if not w:return c,sat(r),0*k,h,folds(p,H)
 q=soil(p);s=grain(p,21,9,150);c=mix(c,drip*step(s+.5*G[2],.9,2.)*(.4+.6*k),(121,99,66));j=p.crest*step(G[1]+.5*G[2],-.2,1.2);c=mix(c,.30*j,(122,112,98));r=r-.04*j
 q.dust=.5*q.dust;q.grime=.6*q.grime;return dirt(p,q,c,sat(np.clip(r,.5,.96)),0*k,h,folds(p,H),grime=(46,40,33),dust=(118,112,101))
def iron(p,w):return finish(p,w,np.where(p.z<300,-.22+.35*np.exp(-np.abs(np.abs(p.y)-392)/60.),-.05),np.where(p.z<300,1.12,1.)[...,None],.25*(p.z<300))
def rod(p,w):return finish(p,w,-.12+.35*np.exp(-np.maximum(p.z-215,0)/160.)+.25*np.exp(-np.maximum(2370-p.z,0)/90.))
def pin(p,w):return finish(p,w,.22,.98,0.,.15)
if __name__=='__main__':run(globals())
