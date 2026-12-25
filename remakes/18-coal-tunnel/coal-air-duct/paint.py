"""Zinc sheet of a coal room duct in the old model's gray (123): crystals, sheets folded crosswise, light rust at joints and bolts, black coal dust on everything that faces up and in fine runs down the sides. Wall collar in blue gray zinc with rust patches (104,103,104), ropes and caps brown steel (65,58,45). No print. See guide/paint.md."""
from painter import *
FL=np.array((-6531.,-5124.,-3719.,-2336.,-977.,428.,1835.,3242.,4647.,6632.));Z0=1190.;HW=350.
yc=lambda x:10.5-(x+6524.)*.01083
ga=lambda a,b:np.exp(-(a/b)**2)
def full(p,c):return np.broadcast_to(np.array(c,'f'),(*p.shape,3)).copy()
def soft(seed,u,v):
 t=cv.GaussianBlur(np.tile(np.random.default_rng(seed).standard_normal((512,512),dtype='f'),(2,2)),(0,0),1.1)[256:768,256:768];t=np.pad(t/t.std(),(0,1),'wrap');return cv.remap(t,np.float32((u*2+256)%512),np.float32((v*2+256)%512),cv.INTER_LINEAR)
def grain(p,seed,mm,up=1.):
 o=np.zeros(p.shape,'f')
 for ax in range(3):a,b=[(p.y,p.z/up),(p.x,p.z/up),(p.x,p.y)][ax];o+=np.abs(p.N[...,ax])*soft(seed+1000*ax,a/mm,b/mm)
 return o
@lru_cache(1)
def cells():
 "Zinc crystals: a repeating picture of cells, each with its own random value."
 g=np.random.default_rng(78);n=768;q=np.ones((n,n),np.uint8);k=g.integers(0,n,(900,2));q[k[:,0],k[:,1]]=0;q=np.tile(q,(3,3));L=cv.distanceTransformWithLabels(q,cv.DIST_L2,5,labelType=cv.DIST_LABEL_PIXEL)[1];l=L[n:2*n,n:2*n]
 yy,xx=np.nonzero(q==0);a,b=g.uniform(-1,1,(2,n,n)).astype('f');va,vb=np.zeros((2,L.max()+1),'f');va[L[yy,xx]]=a[yy%n,xx%n];vb[L[yy,xx]]=b[yy%n,xx%n];o=[cv.GaussianBlur(np.pad(v[l],8,'wrap'),(0,0),.8)[8:-8,8:-8] for v in(va,vb)];return [np.pad(v,(0,1),'wrap') for v in o]
def spangle(p,mm):
 n_=np.abs(np.stack([p.N[...,0],p.N[...,1],p.N[...,2]])).argmax(0);x=np.where(n_==0,p.y+900,p.x)*25.6/mm;y=np.where(n_==2,p.y,p.z)*25.6/mm;return [cv.remap(k,np.float32(x%768),np.float32(y%768),cv.INTER_LINEAR) for k in cells()]
def folds(p,H):gy,gx=np.gradient(cv.GaussianBlur(H.astype('f'),(0,0),.6));return np.stack([-gx,gy],-1)*p.s
def end(p,c,r,m,h,s,dust=.2,ao=.4,grime=(40,39,37)):
 p.ao=np.maximum(p.ao,ao);q=soil(p);q.dust=dust*q.dust;q.grime=.7*q.grime;return dirt(p,q,c,sat(np.clip(r,.25,.95)),sat(m),h,s,grime=grime,dust=(70,68,64))
def rusty(c,r,m,G,F,e,lo=1.95):
 b_=.45*G[0]+.6*G[1]+.55*G[2]+.25*G[3]+e;st=step(b_,.9,2.5);y=b_+.55*F[0]+.60*F[1];k=step(y,lo,lo+1.05);thick=step(b_,1.6,2.8);c=mix(c,.42*st,(110,95,79));q=np.broadcast_to(np.array((86,64,48),'f'),c.shape)*(1+.10*F[1]+.08*F[0])[...,None];q=mix(q,.45*step(F[0]+.5*F[1],.4,1.8),(110,76,50));q=mix(q,.5*step(-F[0]-.6*F[1],.4,1.8),(58,46,38));k=k*(.6+.4*thick);c=c*(1-k)[...,None]+q*k[...,None]
 return c,r+.10*st+.22*k,m*(1-.5*st)*(1-k),k
def coal(p,c,r,m,G,more=0.):
 "Black dust: thick and uneven on top, streaks where damp has washed it down the sides."
 up=step(p.N[...,2],.35,.9);wall=np.sqrt(np.maximum(0,1-p.N[...,2]**2));run=.8*grain(p,65,34.,14.)+.5*grain(p,66,12.,12.);k=up*(.36+.20*step(.7*G[0]+.6*G[1]+.35*G[2],-1.7,1.9));w_=wall*step(run+.4*G[1]+more,.7,2.3)*.30;c=mix(c,k,(46,45,44));c=mix(c,w_,(62,61,59));return c,r+.30*k+.10*w_,m*(1-.9*k)*(1-.5*w_)
def zinc(p,w,base,e,H0=0.,tone=0.,mm=26.):
 G=[grain(p,i,g) for i,g in((1,420),(2,130),(3,42),(4,14))];a,b=spangle(p,mm);wall=np.sqrt(np.maximum(0,1-p.N[...,2]**2));run=(.8*grain(p,5,46.,16.)+.5*grain(p,6,17.,14.))*wall
 c=full(p,base)*(1+.03*G[0]+.03*G[1]+.02*G[2]+.050*a+tone)[...,None];r=.47+.05*G[1]+.07*b+.02*G[2];m=np.full(p.shape,.38,'f');H=H0+.22*G[1]+.10*G[2]+.03*a
 if not w:return c,r,m,.5+.02*G[2],folds(p,H)
 c=mix(c,.30*step(run+.4*G[1],.3,2.1),(90,92,94));c=mix(c,.30*step(-run+.5*G[1],.5,2.2),(156,157,152));c=mix(c,.24*step(.8*G[0]-.6*G[1],.5,2.),(104,104,98))
 c,r,m,k=rusty(c,r,m,G,(grain(p,8,7.),grain(p,9,3.4)),e+.45*sat(p.crest)+.3*sat(p.crease));c,r,m=coal(p,c,r,m,G);return end(p,c,r,m,.5+.02*G[2],folds(p,H-.3*k))
def duct(p,w):
 a0=p.y-yc(p.x);b0=p.z-Z0;side=np.abs(p.N[...,1])>np.abs(p.N[...,2]);a=np.where(side,b0,a0);sg=np.where(side,np.sign(p.N[...,1]),-np.sign(p.N[...,2]));H=np.zeros(p.shape,'f');tone=H.copy();e=H-.35;x=p.x
 endf=np.abs(p.N[...,0])>.7;i=np.clip(np.searchsorted(FL,x)-1,0,8);x0=FL[i]+13;x1=np.where(i<8,FL[np.minimum(i+1,9)]-13,FL[9]);n=np.where(i<8,2,3);L=(x1-x0)/n;s_=np.clip(np.floor((x-x0)/L),0,n-1);u=(x-x0-(s_+.5)*L)/(L/2)
 fa,fz=np.abs(a)/HW,np.abs(u);t=1-np.maximum(fa,fz);d=np.abs(fa-fz)*HW*(L/2)/np.hypot(HW,L/2);edge=step(t,0,.10);ok=~endf
 H=H+ok*(12.*t+1.8*ga(d,7.)*edge);tone=tone+ok*np.where(fa>fz,.026*np.sign(a)*sg,.020*np.sign(u))*step(d,0,8)*step(t,0,.03)
 mid=np.min(np.stack([np.abs(x-(x0+q*L)) if 0 else np.where(q<n,np.abs(x-(x0+q*L)),9e3) for q in(1,2)]),0);H=H+ok*2.2*ga(mid,7.);j=np.minimum(x-x0,np.where(i<8,x1-x,9e3));lock=a*sg-(HW-32);H=H+ok*2.4*ga(lock,8.)
 dot=np.hypot(np.abs((a+58)%117-58),mid-24);H=H+ok*3.*step(8-dot,0,4);e=e+ok*(.8*np.exp(-np.maximum(j,0)/45.)+.35*np.exp(-np.maximum(j,0)/200.)+.4*np.exp(-mid/25.)+.9*np.exp(-np.maximum(dot-7,0)/8.))
 return zinc(p,w,(133,134,132),e,H,tone)
def bend(p,w):
 e=-.25+.6*np.exp(-np.maximum(840-p.z,0)/60.);return zinc(p,w,(131,132,130),e,2.4*ga(p.z-520,7.)*(np.abs(p.N[...,0])<.5))
def trim(p,w):
 g=ga(np.min(np.abs(p.x[...,None]-FL[:9].astype('f')),-1),2.2)*(np.abs(p.N[...,0])<.5)*('flange' in p.key);c,r,m,h,s=zinc(p,w,(128,129,127),.10+.5*g,-2.*g,0.,18.);return mix(c,.65*g,(44,42,40)),r,m,h,s
def hood(p,w):
 G=[grain(p,i,g) for i,g in((41,420),(42,130),(43,42),(44,14))];c=full(p,(113,115,118))*(1+.03*G[0]+.04*G[1]+.03*G[2]+.02*G[3])[...,None];r=.56+.04*G[1]+.03*G[2];m=np.full(p.shape,.34,'f');H=.16*G[1]+.12*G[2]+.06*G[3]
 if not w:return c,r,m,.5+.02*G[2],folds(p,H)
 c=mix(c,.30*step(.5*G[1]+.8*G[2],.2,1.6),(136,139,143));c=mix(c,.30*step(-.5*G[1]-.8*G[2],.3,1.8),(88,90,94));c,r,m,k=rusty(c,r,m,G,(grain(p,46,7.),grain(p,47,3.8)),.50+.4*sat(p.crest)+.5*sat(p.crease));c,r,m=coal(p,c,r,m,G);return end(p,c,r,m,.5+.02*G[2],folds(p,H-.3*k))
def rope(p,w):
 "Twisted wire rope: six strands, each of fine wires laid the other way."
 W=max(float(p.u.max()),float(p.u.max()-p.u.min()));t=p.u/W;v=p.v;q=(t*6+v/92.*6/6*1.)%1.;st=np.sqrt(np.maximum(0,1-(2*q-1)**2));wi=.5+.5*np.cos(2*np.pi*(v/6.4-q*1.4));n=soft(71,v/60.,t*2.);H=3.2*st+.5*wi*st
 c=full(p,(82,71,55))*(.62+.40*st+.10*wi*st+.05*n)[...,None];r=.66+.04*n;m=np.full(p.shape,.35,'f');s=folds(p,H)
 if not w:return c,r,m,.45+.1*st,s
 p.ao=np.maximum(p.ao,.5);k=step(n+.4*soft(72,v/14.,t*4.),.3,1.8);c=mix(c,.5*k*st,(104,68,44));c=mix(c,.35*step(-n,.4,1.8),(46,43,38));return c,sat(r+.15*k),sat(m*(1-k)),.45+.1*st,s
def cast(p,w):
 G=[grain(p,i,g) for i,g in((81,160),(82,48),(83,15),(84,5))];c=full(p,(76,68,55))*(1+.05*G[0]+.05*G[1]+.04*G[2]+.03*G[3])[...,None];r=.68+.04*G[1]+.03*G[2];m=np.full(p.shape,.25,'f');H=.16*G[1]+.14*G[2]+.12*G[3]
 if not w:return c,r,m,.5+.02*G[2],folds(p,H)
 c,r,m,k=rusty(c,r,m,G,(grain(p,85,5.),grain(p,86,2.6)),.45+.4*sat(p.crest)+.4*sat(p.crease));b=sat(p.crest)*(1-k)*step(G[2],-.2,1.);c=mix(c,.3*b,(126,118,102));return end(p,c,r,m,.5+.02*G[2],folds(p,H-.3*k))
def bolt(p,w):
 G=[grain(p,i,g) for i,g in((51,40),(52,14),(53,5))];c=full(p,(100,95,88))*(1+.06*G[1]+.05*G[2])[...,None];r=.58+.04*G[1];m=np.full(p.shape,.35,'f');H=.10*G[1]+.08*G[2]
 if not w:return c,r,m,.5+.02*G[1],folds(p,H)
 k=step(.6*G[0]+.7*G[1]+.4*G[2],.1,1.5);c=mix(c,.7*k,(92,66,49));m=m*(1-k);r=r+.16*k;b=sat(p.crest);c=mix(c,.35*b,(138,134,126));return end(p,c,r,m,.5+.02*G[1],folds(p,H),.3,.5)
def dark(p,w):
 G=grain(p,31,40);c=full(p,(24,24,23))*(1+.08*G)[...,None];return c,.85+.02*G,0*G,.5+0*G,folds(p,.05*G)
if __name__=='__main__':run(globals())
