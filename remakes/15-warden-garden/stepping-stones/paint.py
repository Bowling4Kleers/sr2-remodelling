"""Weathered grey stone laid from split blocks, as in the game's picture (105,98,95; light parts 148,142,140, joints 43,40,41): grey, some blocks brown or pinkish, dark sunk joints with a little moss, tops worn paler, earth round the foot. Three stones, each with its own blocks. See guide/paint.md."""
from painter import *
from math import pi
ga=lambda a,b:np.exp(-(a/b)**2)
def full(p,c):return np.broadcast_to(np.array(c,'f'),(*p.shape,3)).copy()
def soft(seed,u,v):
 "Soft random field, u and v already divided by the size wanted."
 t=np.random.default_rng(seed).standard_normal((512,512),dtype='f');t=cv.GaussianBlur(np.pad(t,8,'wrap'),(0,0),1.1)[8:-8,8:-8];t/=t.std();return cv.remap(t,np.float32((u*2+256)%512),np.float32((v*2+256)%512),cv.INTER_LINEAR,borderMode=cv.BORDER_WRAP)
def grain(p,seed,mm):
 "Laid out by real position so it runs on from piece to piece."
 o=np.zeros(p.shape,'f')
 for ax in range(3):a,b=[(p.y,p.z),(p.x,p.z),(p.x,p.y)][ax];o+=np.abs(p.N[...,ax])*soft(seed,a/mm,b/mm)
 return o
def folds(p,H):
 "Relief of a height field in millimetres."
 gy,gx=np.gradient(cv.GaussianBlur(H.astype('f'),(0,0),.6));return np.stack([-gx,gy],-1)*p.s
_B={}
def blocks(k):
 "Split rectangles over 1300 x 1300 mm: number of the block and distance to its joint."
 if k in _B:return _B[k]
 Q=2;n=1300*Q;g=np.random.default_rng(40+k);L=[(0,0,n,n)];O=[]
 while L:
  x,y,w,h=L.pop();a,b=max(w,h)/Q,min(w,h)/Q
  if a<g.uniform(190,330) and a<2.1*b or a<150:O.append((x,y,w,h));continue
  t=g.uniform(.36,.64);L+=[(x,y,int(w*t),h),(x+int(w*t),y,w-int(w*t),h)] if w>=h*g.uniform(.8,1.25) else [(x,y,w,int(h*t)),(x,y+int(h*t),w,h-int(h*t))]
 N=np.zeros((n,n),'f');E=np.zeros((n,n),'f')
 for i,(x,y,w,h) in enumerate(O):
  yy,xx=np.mgrid[0:h,0:w].astype('f');r=26*Q;ax=np.minimum(xx,w-xx);ay=np.minimum(yy,h-yy);d=np.where((ax<r)&(ay<r),r-np.hypot(r-ax,r-ay),np.minimum(ax,ay));N[y:y+h,x:x+w]=i;E[y:y+h,x:x+w]=d/Q
 _B[k]=(N,E,Q,len(O));return _B[k]
def stone(p,w):
 k='ABC'.index(p.key.split('/')[0][5]);sd=100*k;u,v=p.u.astype('f'),p.v.astype('f');a=(.35,1.25,-.5)[k];cu,cv_=u-560,v-560;x=cu*np.cos(a)-cv_*np.sin(a);y=cu*np.sin(a)+cv_*np.cos(a)
 x=x+13*soft(sd+1,u/150,v/150)+5*soft(sd+2,u/45,v/45)+1.6*soft(sd+3,u/12,v/12);y=y+13*soft(sd+4,u/150,v/150)+5*soft(sd+5,u/45,v/45)+1.6*soft(sd+6,u/12,v/12)
 N,E,Q,n_=blocks(k);X,Y=np.float32((x+650)*Q),np.float32((y+650)*Q);num=cv.remap(N,X,Y,cv.INTER_NEAREST,borderMode=cv.BORDER_REFLECT).astype(int);d=cv.remap(E,X,Y,cv.INTER_LINEAR,borderMode=cv.BORDER_REFLECT)
 g=np.random.default_rng(70+k);lev=g.normal(0,1,n_)[num].astype('f');hue=g.random(n_)[num].astype('f');tl=g.normal(0,1,(n_,2)).astype('f')[num]
 f1,f2,f3,f4,f5=[soft(sd+10+i,u/m+7*lev,v/m) for i,m in enumerate((60.,20.,7.,2.6,1.1))];o=np.abs(soft(sd+17,u/38+5*lev,v/11));split=np.maximum(0,1-o*2.2) # split faces: shallow ledges
 pit=step(-f3-.6*f4,1.6,2.4);H=.9*lev+.9*f1+.75*f2+.5*np.abs(f3)+.2*f4+.10*f5-.8*split-1.1*pit+.010*(tl[...,0]*cu+tl[...,1]*cv_)*0
 j=1-step(d+1.5*f3+.6*f4,2.5,9.);H=H-4.2*j-1.6*(1-step(d,6,20))
 c=full(p,(122,115,114))*(1+.14*lev+.045*f1+.05*f2+.035*f3+.045*f4+.03*f5)[...,None];c=mix(c,.42*step(hue,.70,.72),(136,108,94));c=mix(c,.38*step(.22-hue,0,.02),(92,92,97));c=mix(c,.42*split,(92,86,82));c=mix(c,.45*pit,(68,63,60))
 sp=step(f4+.7*f5,1.5,2.1);c=mix(c,.30*sp,(172,167,160));c=mix(c,.92*j,(38,35,33));r=.80+.03*f2+.025*f3+.03*lev+.08*j;s=folds(p,H)
 if not w:return c,r,0*r,.5+.03*H,s
 p.ao=np.maximum(p.ao,.5);G=soft(sd+20,u/230,v/230);up=step(p.N[...,2],.93,.985);rr=np.hypot(cu,cv_);wear=up*step(330-rr+60*G+25*f1,0,170)*(1-j);c=mix(c,.13*wear,(160,153,150));r=r-.10*wear
 st=step(G+.4*f1,.3,1.9);c=mix(c,.24*st,(92,84,74));ms=step(j*.9+.5*f2+.45*G-.25*wear,1.0,1.7);c=mix(c,.55*ms,(74,80,48));r=r+.08*ms
 li=step(soft(sd+21,u/26,v/26)+.35*f3+.4*G,1.9,2.25)*(1-j);c=mix(c,.40*li,(160,160,138));foot=step(rr+22*f1+9*f2,470,590);c=mix(c,.42*foot,(72,60,48));r=r+.07*foot
 r=r+.035*G+.02*soft(sd+22,u/90,v/90);q=soil(p);q.dust=.2*q.dust;q.grime=.7*q.grime;return dirt(p,q,c,sat(np.clip(r,.45,.97)),0*r,.5+.03*H,s,grime=(58,51,42),dust=(134,127,120))
if __name__=='__main__':run(globals())
