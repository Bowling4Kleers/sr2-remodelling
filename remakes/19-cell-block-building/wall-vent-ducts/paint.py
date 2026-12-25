"""Old galvanized sheet in the old model's gray (121): cloudy zinc with crystals, every sheet folded crosswise so its four triangles catch the light differently, stains that run down, small rust specks at joints, screws and foot. Collars darker (75) and rustier. Laid out in the duct's own directions. No print. See guide/paint.md."""
from painter import *
CX,CY,C0,S0=-80.,2.,.9398,.3417;W2,H2=390.5,386.;PAN=((70.,1135.),(1135.,2199.),(2199.,3263.),(3263.,4326.),(4396.,5213.),(5213.,6030.))
ga=lambda a,b:np.exp(-(a/b)**2)
def full(p,c):return np.broadcast_to(np.array(c,'f'),(*p.shape,3)).copy()
def soft(seed,u,v):
 t=cv.GaussianBlur(np.tile(np.random.default_rng(seed).standard_normal((512,512),dtype='f'),(2,2)),(0,0),1.1)[256:768,256:768];t=np.pad(t/t.std(),(0,1),'wrap');return cv.remap(t,np.float32((u*2+256)%512),np.float32((v*2+256)%512),cv.INTER_LINEAR)
def lay(p):
 x,y=p.x-CX,p.y-CY;return x*C0+y*S0,-x*S0+y*C0,p.N[...,0]*C0+p.N[...,1]*S0,-p.N[...,0]*S0+p.N[...,1]*C0
def grain(p,seed,mm,up=1.):
 u,v,nu,nv=lay(p);o=np.zeros(p.shape,'f')
 for ax,(n_,a,b) in enumerate(((nu,v,p.z/up),(nv,u,p.z/up),(p.N[...,2],u,v))):o+=np.abs(n_)*soft(seed+1000*ax,a/mm,b/mm)
 return o
@lru_cache(1)
def cells():
 "Zinc crystals: a repeating picture of cells, each with its own two random values."
 g=np.random.default_rng(78);n=768;q=np.ones((n,n),np.uint8);k=g.integers(0,n,(900,2));q[k[:,0],k[:,1]]=0;q=np.tile(q,(3,3));L=cv.distanceTransformWithLabels(q,cv.DIST_L2,5,labelType=cv.DIST_LABEL_PIXEL)[1];l=L[n:2*n,n:2*n]
 yy,xx=np.nonzero(q==0);a,b=g.uniform(-1,1,(2,n,n)).astype('f');va,vb=np.zeros((2,L.max()+1),'f');va[L[yy,xx]]=a[yy%n,xx%n];vb[L[yy,xx]]=b[yy%n,xx%n];o=[cv.GaussianBlur(np.pad(v[l],8,'wrap'),(0,0),.8)[8:-8,8:-8] for v in(va,vb)];return [np.pad(v,(0,1),'wrap') for v in o]
def spangle(p,mm):
 u,v,nu,nv=lay(p);n_=np.stack([np.abs(nu),np.abs(nv),np.abs(p.N[...,2])]).argmax(0);x=np.where(n_==0,v+900,u)*25.6/mm;y=np.where(n_==2,v,p.z)*25.6/mm;return [cv.remap(k,np.float32(x%768),np.float32(y%768),cv.INTER_LINEAR) for k in cells()]
def folds(p,H):gy,gx=np.gradient(cv.GaussianBlur(H.astype('f'),(0,0),.6));return np.stack([-gx,gy],-1)*p.s
def end(p,c,r,m,h,s,dust=.25,ao=.4,grime=(44,43,40)):
 p.ao=np.maximum(p.ao,ao);q=soil(p);q.dust=dust*q.dust;q.grime=.7*q.grime;return dirt(p,q,c,sat(np.clip(r,.25,.95)),sat(m),h,s,grime=grime,dust=(134,131,122))
def rusty(c,r,m,G,F,e):
 b_=.45*G[0]+.6*G[1]+.55*G[2]+.25*G[3]+e;st=step(b_,.9,2.5);y=b_+.55*F[0]+.60*F[1];k=step(y,1.95,3.0);thick=step(b_,1.6,2.8);c=mix(c,.46*st,(112,96,80));q=np.broadcast_to(np.array((86,64,48),'f'),c.shape)*(1+.10*F[1]+.08*F[0])[...,None];q=mix(q,.45*step(F[0]+.5*F[1],.4,1.8),(110,76,50));q=mix(q,.5*step(-F[0]-.6*F[1],.4,1.8),(58,46,38));k=k*(.6+.4*thick);c=c*(1-k)[...,None]+q*k[...,None]
 return c,r+.10*st+.22*k,m*(1-.5*st)*(1-k),k
def zinc(p,w,base,e,H0=0.,tone=0.,mm=26.):
 G=[grain(p,i,g) for i,g in((1,420),(2,130),(3,42),(4,14))];a,b=spangle(p,mm);wall=np.sqrt(np.maximum(0,1-p.N[...,2]**2));run=(.8*grain(p,5,46.,16.)+.5*grain(p,6,17.,14.))*wall
 c=full(p,base)*(1+.03*G[0]+.03*G[1]+.02*G[2]+.050*a+tone)[...,None];r=.47+.05*G[1]+.07*b+.02*G[2];m=np.full(p.shape,.38,'f');H=H0+.22*G[1]+.10*G[2]+.03*a
 if not w:return c,r,m,.5+.02*G[2],folds(p,H)
 c=mix(c,.34*step(run+.4*G[1],.3,2.1),(88,91,94));c=mix(c,.34*step(-run+.5*G[1],.5,2.2),(156,157,152));c=mix(c,.26*step(.8*G[0]-.6*G[1],.5,2.),(104,104,98));r=r+.05*step(np.abs(run),.6,2.)
 c,r,m,k=rusty(c,r,m,G,(grain(p,8,7.),grain(p,9,3.4)),e+.45*sat(p.crest)+.3*sat(p.crease));return end(p,c,r,m,.5+.02*G[2],folds(p,H-.3*k))
def duct(p,w):
 u,v,nu,nv=lay(p);side=np.abs(nu)>np.abs(nv);a=np.where(side,v,u);h=np.where(side,H2,W2);sg=np.where(side,np.sign(nu),-np.sign(nv));H=np.zeros(p.shape,'f');tone=H.copy();e=H.copy()-.25;z=p.z
 for z0,z1 in PAN:
  on=(z>=z0)&(z<z1);hz=(z1-z0)/2;fa,fz=np.abs(a)/h,np.abs(z-(z0+z1)/2)/hz;t=1-np.maximum(fa,fz);d=np.abs(fa-fz)*h*hz/np.hypot(h,hz);edge=step(t,.0,.10)
  H=H+on*(14.*t+1.8*ga(d,7.)*edge);tone=tone+on*np.where(fa>fz,.030*np.sign(a)*sg,.022*np.sign(z-(z0+z1)/2))*step(d,0,8)*step(t,0,.03)
 lock=a*sg-(h-34);H=H+2.6*ga(lock,8.);dz=np.min([np.abs(z-q) for q in(1135.,2199.,3263.,5213.,6030.)],0);below=np.min([np.where(z<q,q-z,9e3) for q in(1135.,2199.,3263.,4326.,5213.,6030.)],0)
 s_=np.abs((a+65)%130-65);dot=np.hypot(s_,dz-42);H=H+3.*step(9-dot,0,4);e=e+.55*np.exp(-np.maximum(below-20,0)/55.)+.9*np.exp(-np.maximum(z-70,0)/80.)+.35*np.exp(-np.maximum(z-70,0)/420.)+.9*np.exp(-np.maximum(dot-8,0)/9.)+.6*np.exp(-(s_/8.)**2-np.maximum(below-40,0)/90.)*(below<400)+.5*np.exp(-np.maximum(z-4396,0)/60.)*(z>4390)
 return zinc(p,w,(133,134,132),e,H,tone)
def head(p,w):
 u,v,nu,nv=lay(p);H=2.4*ga(p.z-6330-.35*u,7.)*(np.abs(nv)>.7);e=-.25+.5*np.exp(-np.maximum(p.z-6054,0)/60.)+.5*np.exp(-np.maximum(590-u,0)/40.);return zinc(p,w,(133,134,132),e,H)
def trim(p,w):return zinc(p,w,(126,127,125),.05+0*p.x,0.,0.,18.)
def bar(p,w):
 G=[grain(p,i,g) for i,g in((11,420),(12,130),(13,42),(14,14))];c=full(p,(88,88,86))*(1+.04*G[1]+.04*G[2]+.03*G[3])[...,None];r=.58+.04*G[1]+.03*G[2];m=np.full(p.shape,.3,'f');H=.16*G[2]+.12*G[3]
 if not w:return c,r,m,.5+.02*G[2],folds(p,H)
 top=step(p.N[...,2],.6,.95);c,r,m,k=rusty(c,r,m,G,(grain(p,18,7.),grain(p,19,3.4)),.45+.35*top+.6*sat(p.crease)+.3*sat(p.crest));b=sat(p.crest)*(1-k)*step(G[2],-.2,1.);c=mix(c,.35*b,(136,136,132));return end(p,c,r,m,.5+.02*G[2],folds(p,H-.3*k))
def bolt(p,w):
 G=[grain(p,i,g) for i,g in((51,40),(52,14),(53,5))];c=full(p,(98,94,88))*(1+.06*G[1]+.05*G[2])[...,None];r=.58+.04*G[1];m=np.full(p.shape,.35,'f');H=.10*G[1]+.08*G[2]
 if not w:return c,r,m,.5+.02*G[1],folds(p,H)
 k=step(.6*G[0]+.7*G[1]+.4*G[2],.1,1.5);c=mix(c,.7*k,(92,66,49));m=m*(1-k);r=r+.16*k;b=sat(p.crest);c=mix(c,.35*b,(138,134,126));return end(p,c,r,m,.5+.02*G[1],folds(p,H),.3,.5)
def dark(p,w):
 G=grain(p,31,40);c=full(p,(24,24,23))*(1+.08*G)[...,None];return (c,.85+.02*G,0*G,.5+0*G,folds(p,.05*G))
if __name__=='__main__':run(globals())
