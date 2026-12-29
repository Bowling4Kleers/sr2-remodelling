"""Magazine file: pale gray-beige board with browner cut edges and a printed blank label, dark navy bound cover, cream paper. Colors are the old model's. No writing: it stands on many desks. See guide/paint.md."""
from painter import *
from functools import lru_cache
from PIL import Image,ImageDraw,ImageFont
ga=lambda a,b:np.exp(-(a/b)**2)
def full(p,c):return np.broadcast_to(np.array(c,'f'),(*p.shape,3)).copy()
def soft(seed,a,b):
 "Soft random field, a and b already divided by the size wanted."
 t=cv.GaussianBlur(np.random.default_rng(seed).standard_normal((512,512),dtype='f'),(0,0),1.1);t/=t.std();return cv.remap(t,np.float32((a*2+256)%510),np.float32((b*2+256)%510),cv.INTER_LINEAR)
def grain(p,seed,mm):
 o=np.zeros(p.shape,'f')
 for ax in range(3):a,b=[(p.y,p.z),(p.x,p.z),(p.x,p.y)][ax];o+=np.abs(p.N[...,ax])*soft(seed,a/mm,b/mm)
 return o
def folds(p,H):
 "Relief of a height field in millimetres."
 gy,gx=np.gradient(cv.GaussianBlur(H.astype('f'),(0,0),.7));return np.stack([-gx,gy],-1)*p.s

U=np.array([220,107],'f')/np.hypot(220,107)
def own(p):
 "The file's own directions: x to the rear, y across, z up."
 if getattr(p,'done',0):return p
 x,y=p.x.copy(),p.y.copy();N=p.N.copy();p.x,p.y=x*U[0]+y*U[1],-x*U[1]+y*U[0];p.N=np.stack([N[...,0]*U[0]+N[...,1]*U[1],-N[...,0]*U[1]+N[...,1]*U[0],N[...,2]],-1).astype('f');p.done=1;return p
def rect(a,b,x0,x1,y0,y1,s=.35):return step(a,x0-s,x0+s)*step(-a,-x1-s,-x1+s)*step(b,y0-s,y0+s)*step(-b,-y1-s,-y1+s)
def board(p,w):
 own(p);f=grain(p,11,1.1)+.6*grain(p,12,3.);W=grain(p,13,75);M=grain(p,14,22);c=full(p,(148,142,127))*(1+.022*f+.05*W+.02*M)[...,None];r=.72+.055*W+.03*M+.01*f;h=.018*f+.03*M
 top=np.where(p.x>30,337.,np.where(p.x<-105,169.,169+(p.x+105)*149/135));d=top-p.z
 if w:
  e=step(6-d+3*grain(p,15,14),0,9);c=mix(c,.22*e,(116,98,72));b=step(16-p.z+7*grain(p,16,30),0,24);c=mix(c,.25*b,(98,90,76));m=step(W+.5*M,.9,2.4);c=mix(c,.22*m,(122,112,94));r=r+.06*b
  k=ga(128-np.abs(p.x),3.)*ga(40-np.abs(p.y),3.)*step(grain(p,17,16),-.2,1.);c=mix(c,.4*k,(172,160,136))
 fr=(p.N[...,0]<-.8)*(p.x<-126) # printed label, blank, on the front
 l=fr*rect(p.y,p.z,-26,26,92,128);c=mix(c,.92*l,(198,192,172));h=h+.35*l
 for z in(104,114):c=mix(c,.5*fr*rect(p.y,p.z,-21,21,z-.4,z+.4),(120,122,132))
 q=fr*(rect(p.y,p.z,-24.4,24.4,93.6,126.4)-rect(p.y,p.z,-23.2,23.2,94.8,125.2));c=mix(c,.65*np.clip(q,0,1),(96,58,50))
 return c,sat(r),0*r,.5+.004*f,folds(p,h+.5*grain(p,18,60))
def cut(p,w):
 own(p);f=grain(p,21,.9);v=grain(p,22,5.);c=full(p,(138,124,100))*(1+.05*f+.05*v)[...,None];r=.84+.03*v;return c,sat(r),0*r,.5+.03*f,folds(p,.09*f+.06*v)
def cover(p,w):
 own(p);x=p.x*1.;f=grain(p,31,.9)+.5*grain(p,32,2.6);W=grain(p,33,70);c=full(p,(36,36,54))*(1+.05*f+.07*W)[...,None];r=.52+.05*W+.03*f
 top=step(p.z,357.2,359.4);side=np.maximum(top,step(-p.x,117.5,120.))
 if w:
  k=side*step(grain(p,34,13)+.4*f,.1,1.5);c=mix(c,.42*k,(112,106,100));r=r+.12*k;m=step(grain(p,35,34)+.4*grain(p,36,9),.9,2.);r=r+.08*m;c=mix(c,.10*m,(70,70,84))
 g=ga(p.x-109,1.1)*(np.abs(p.N[...,1])>.8) # hinge groove beside the spine
 c=c*(1-.35*g)[...,None];return c,sat(r),0*r,.5+.006*f,folds(p,.035*f-.7*g+.4*grain(p,37,50))
@lru_cache(1)
def leaves():
 r=np.random.default_rng(5);a=r.normal(size=4096).astype('f');return cv.GaussianBlur(a[None],(0,0),1.1)[0]*1.9,cv.GaussianBlur(a[None,::-1].copy(),(0,0),5.)[0]*4
def paper(p,w):
 own(p);lean=10*(p.z-4)/356*np.clip((p.y+32)/42,0,1);y=(p.y+lean+60)*9;s=lambda a:np.interp(y.ravel(),np.arange(4096),a).reshape(y.shape).astype('f');a,b=leaves();e=s(a);g=s(b)
 edge=np.abs(p.N[...,1])<.5;e,g=e*edge,g*edge;f=grain(p,41,1.3);W=grain(p,42,60);c=full(p,(208,203,187))*(1+.045*e+.05*g+.012*f+.025*W)[...,None]
 if w:d=step(grain(p,43,26)+.6*g,.7,2.2);c=mix(c,.25*d,(172,158,128));c=mix(c,.28*step(-g,1.2,2.4),(120,112,98))
 q=(p.y+31.6)/(12.5+1.5*p.x/120-10*(p.z-4)/356-3.5+31.6);k=np.maximum(ga(q-.305,.011),ga(q-.625,.011))*edge*(p.x<114);c=c*(1-.62*k)[...,None] # dark lines between the stacks
 r=.80+.03*W+.02*e;return c,sat(r),0*r,.5+.05*e,folds(p,-.25*k+.10*e+.10*g+.04*f)
if __name__=='__main__':run(globals())
