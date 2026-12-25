"""Old galvanized steel: cool blue-gray with cloudy lighter and darker fields, clusters of dark brown rust specks as on the old model, thicker rust on torn ends, rivets, feet and packing. No print. Laid out by real position. See guide/paint.md."""
from painter import *
from functools import lru_cache
def full(p,c):return np.broadcast_to(np.array(c,'f'),(*p.shape,3)).copy()
def soft(seed,u,v):
 t=np.random.default_rng(seed).standard_normal((512,512),dtype='f');t=cv.GaussianBlur(np.pad(t,8,'wrap'),(0,0),1.1)[8:-8,8:-8];t=np.pad(t/t.std(),(0,1),'wrap');return cv.remap(t,np.float32((u*2+256)%512),np.float32((v*2+256)%512),cv.INTER_LINEAR)
def lay(p):return p.x*.5746-p.y*.8185,p.x*.8185+p.y*.5746
def grain(p,seed,a,b=None):
 "Along the ladder a, across b."
 b=b or a;u,v=lay(p);n=(np.abs(p.N[...,0]*.5746-p.N[...,1]*.8185),np.abs(p.N[...,0]*.8185+p.N[...,1]*.5746),np.abs(p.N[...,2]));o=np.zeros(p.shape,'f')
 for ax,(q,r) in enumerate(((v/b,p.z/a),(u/a,p.z/b),(u/a,v/b))):o+=n[ax]*soft(seed+1000*ax,q,r)
 return o
def folds(p,H):
 gy,gx=np.gradient(cv.GaussianBlur(H.astype('f'),(0,0),.6));return np.stack([-gx,gy],-1)*p.s
def fields(p):return [grain(p,i,a,b) for i,a,b in((3,420,300),(5,110,75),(7,34,26),(9,12,9),(11,4.5,4.))],grain(p,91,2.),grain(p,93,1.1)
@lru_cache(1)
def cells():
 "Zinc crystals: a repeating picture of cells, each with its own two random values."
 g=np.random.default_rng(77);n=768;q=np.ones((n,n),np.uint8);k=g.integers(0,n,(900,2));q[k[:,0],k[:,1]]=0;q=np.tile(q,(3,3));L=cv.distanceTransformWithLabels(q,cv.DIST_L2,5,labelType=cv.DIST_LABEL_PIXEL)[1];l=L[n:2*n,n:2*n]
 yy,xx=np.nonzero(q==0);a,b=g.uniform(-1,1,(2,n,n)).astype('f');va,vb=np.zeros((2,L.max()+1),'f');va[L[yy,xx]]=a[yy%n,xx%n];vb[L[yy,xx]]=b[yy%n,xx%n];o=[cv.GaussianBlur(np.pad(v[l],8,'wrap'),(0,0),.8)[8:-8,8:-8] for v in(va,vb)];return [np.pad(v,(0,1),'wrap') for v in o]
def spangle(p,mm):
 "Zinc crystals about mm wide, on the side a face looks to."
 u,v=lay(p);n=np.stack([np.abs(p.N[...,0]*.5746-p.N[...,1]*.8185),np.abs(p.N[...,0]*.8185+p.N[...,1]*.5746),np.abs(p.N[...,2])]).argmax(0);x=np.where(n==0,v+900,u)*25.6/mm;y=np.where(n==2,v,p.z)*25.6/mm;return [cv.remap(k,np.float32(x%768),np.float32(y%768),cv.INTER_LINEAR) for k in cells()]
def steel(p,G,F,f,e,sp=None):
 "Zinc with crystals; clustered fine brown rust specks in soft stains, solid rust only where e is high."
 a_,b_=sp if sp else (0*F,0*F);cl=.95*G[2]+.70*G[1]+.25*G[0]+.55;c=full(p,(126,130,132))*(1+.035*G[1]+.02*G[2]+.012*G[3]+.045*a_+.010*F)[...,None];c=mix(c,.30*step(-G[1]*.7-.5*G[2]+.3*G[0],.5,2.),(92,98,103));r=.57+.04*G[1]+.055*b_+.02*G[2];m=np.full(p.shape,.18,'f')
 base=e+.72*cl;a=base+.42*G[3]+.62*G[4]+.62*F+.30*f;st=step(base+.25*G[3],.35,1.7);k=step(a,1.75,2.65);thick=step(base,1.3,2.4)
 c=mix(c,.40*st,(104,92,78));b=full(p,(76,58,43))*(1+.09*G[4]+.12*F+.07*f)[...,None];b=mix(b,.38*step(.6*G[3]+.6*G[4]+.4*F,.5,1.9),(98,69,46));b=mix(b,.55*step(-.5*G[3]-.5*G[4]-.5*F,.3,1.6),(50,40,33));k=k*(.72+.28*thick);c=c*(1-k)[...,None]+b*k[...,None];r=r*(1-k)+.87*k+.09*st*(1-k);m=m*(1-k)*(1-.5*st)
 return c,r,m,.08*G[1]+.012*f+k*(.07*F+.07*f)-.04*st,k
NEAR=((1494,1.),(777,1.),(-1270,1.),(139,1.),(-504,1.))
def zinc(p,w):
 k_=p.key.split('/')[0];G,F,f=fields(p);u,v=lay(p);e=0.*u
 if k_[0]=='r' and k_[1]!='a' or k_ in('ra',):e=e+.05
 if k_.startswith('rail') or k_[0]=='f':
  for q,_ in NEAR:e=e+.75*np.exp(-((u-q-22)/42)**2)*(np.abs(v)<54)
 ends={'ra':(280,1),'rb':(358,1),'rc':(411,1),'rd':(411,1),'rf':(411,-1),'rg':(411,-1),'rh':(411,-1)}
 if k_ in ends:z,s=ends[k_];e=e+2.1*np.exp(-np.maximum((z-p.z)*s-6,0)/20.)
 if k_=='re':e=e+1.3*np.exp(-((p.z-411)/26.)**2)
 if k_=='fgone':e=e+1.2*np.exp(-np.maximum(u-790,0)/12.)
 if '/in' in p.key or '/back' in p.key:e=e+1.
 if k_.startswith(('sleeve','slide')):e=e+.55*np.exp(-np.abs(u-1189)/22.)+.35*np.exp(-np.abs(u-2021)/40.)+.5*np.exp(-np.abs(u-737)/22.)
 if '/tip' in p.key:e=e+2.2
 if w:e=e+.45*sat(p.crest)+.5*sat(.75-p.ao)
 c,r,m,H,k=steel(p,G,F,f,e,spangle(p,11));h=.5+.03*G[1]-.05*k
 if not w:return c,sat(r),sat(m),sat(h),folds(p,H)
 if k_.startswith('slide'):
  a=soft(61,u/420.,(v+p.z)/2.6)+.5*soft(62,u/160.,(v+p.z)/1.6);s=step(a,1.1,2.2)*(1-k)*(u<1800);c=mix(c,.30*s,(146,150,153));r=r-.08*s # rub marks along the slide
 up=sat(p.N[...,2]);d=up*step(G[2]+.6*G[1]+.6,-.4,1.6);c=mix(c,.20*d,(92,86,77));r=r+.08*d
 if '/in' in p.key or '/back' in p.key:c=c*.55
 q=soil(p);q.dust=.15*q.dust;q.grime=.7*q.grime;return dirt(p,q,c,sat(np.clip(r,.5,.95)),sat(m),sat(h),folds(p,H),grime=(46,42,37),dust=(104,100,92))
def iron(p,w):
 G,F,f=fields(p);c,r,m,H,k=steel(p,G,F,f,.7+0*F,spangle(p,8));h=.5+.03*G[1]
 if not w:return c,sat(r),sat(m),sat(h),folds(p,H)
 q=soil(p);q.dust=.15*q.dust;return dirt(p,q,c,sat(np.clip(r,.55,.95)),sat(m),sat(h),folds(p,H),grime=(44,40,35),dust=(104,100,92))
def stud(p,w):
 "Rivets share one picture: everything by p.u and p.v."
 G=[np.zeros(p.shape,'f')]+[(.4,.8,1,1)[i]*soft(50+i,(p.u+90)/g,(p.v+90)/g) for i,g in enumerate((20,11,6,3.2))];F=soft(61,(p.u+90)/1.7,(p.v+90)/1.7);f=soft(62,(p.u+90)/1.,(p.v+90)/1.);c,r,m,H,k=steel(p,G,F,f,1.75+0*F)
 if w:p.ao=np.maximum(p.ao,.5);c=c*(.62+.24*step(p.ao,.45,.85))[...,None]
 return c,sat(r),0*m,sat(.5+.03*F),folds(p,H)
if __name__=='__main__':run(globals())
