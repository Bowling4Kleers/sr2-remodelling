"""Old white dress shirt, washed to a light gray as in the game: fine plain weave, front strip and collar with double seams, one breast pocket edge, fine creases that run out from the neck. No label, no number, no single stain, since it can lie in several places. See guide/paint.md."""
from painter import *
from math import pi
ga=lambda a,b:np.exp(-(a/b)**2)
def full(p,c):return np.broadcast_to(np.array(c,'f'),(*p.shape,3)).copy()
def soft(seed,u,v):
 "Soft random field, u and v already divided by the size wanted."
 t=np.random.default_rng(seed).standard_normal((512,512),dtype='f');t=cv.GaussianBlur(np.pad(t,8,'wrap'),(0,0),1.1)[8:-8,8:-8];t=np.pad(t/t.std(),(0,1),'wrap');return cv.remap(t,np.float32((u*2+256)%512),np.float32((v*2+256)%512),cv.INTER_LINEAR)
def grain(p,seed,mm):
 o=np.zeros(p.shape,'f')
 for ax in range(3):a,b=[(p.y,p.z),(p.x,p.z),(p.x,p.y)][ax];o+=np.abs(p.N[...,ax])*soft(seed,a/mm,b/mm)
 return o
def folds(p,H):
 "Relief of a height field in millimetres."
 gy,gx=np.gradient(cv.GaussianBlur(H.astype('f'),(0,0),.7));return np.stack([-gx,gy],-1)*p.s
def rays(p,seed,wide,long):
 "Soft creases running out from the neck."
 x,y=p.x,p.y-70;R=np.hypot(x,y)+1e-3;a=np.arctan2(x,-y);b=np.where(np.abs(a)>2.6,1.,0.);f=soft(seed,a*130/wide,R/long+.25*soft(seed+1,p.x/60,p.y/60));g=soft(seed+2,x/wide,y/long);k=step(np.abs(a),2.2,2.9);f=f*(1-k)+g*k;return f*step(R,45,95)
def ridge(f,w=.5):return np.exp(-(f/w)**2)
def seam(d,along,pitch=2.6):
 "Row of stitches in a shallow groove: depth in mm, and how much thread shows."
 g=ga(d,1.1);return -.11*g+.10*ga(d,.55)*step(np.sin(along*2*pi/pitch),-.5,.4),ga(d,.6)*step(np.sin(along*2*pi/pitch),-.5,.4)
def weave(p,a,b):
 f=grain(p,9,1.2);return f,.5*np.sin(a*2*pi/1.3+.6*f)+.5*np.sin(b*2*pi/1.3+.6*f)
def finish(p,w,c,H,r):
 s=folds(p,H)+.65*p.slope('Fabric030',5,8.,3);z=np.zeros(p.shape,'f');h=.5+.02*np.clip(H,-2,2)
 if not w:return c,sat(r),z,h,s
 q=soil(p);q.dust=.12*q.dust;q.grime=.35*q.grime;return dirt(p,q,c,sat(r),z,h,s,grime=(84,83,79),dust=(150,149,144))
def base(p,a,b):
 G=[grain(p,i,g) for i,g in((3,120),(5,45),(6,16),(7,6))];f,wv=weave(p,a,b);t=n(p.S('Fabric030','Color',5,3).mean(2) if p.S('Fabric030','Color',5,3).ndim==3 else p.S('Fabric030','Color',5,3))
 c=full(p,(154,154,152))*(1+.022*t+.020*wv+.014*G[0]+.014*G[1]+.010*G[2])[...,None];return c,G,.040*wv+.03*f+.05*G[2],.86+.015*G[1]+.01*t
def cotton(p,w):
 x,y=p.x,p.y;c,G,H,r=base(p,x+.3*p.z,y+.3*p.z);p.ao=np.maximum(p.ao,.30);head=p.key.startswith('top');face=step(p.N[...,2],.0,.5) if head else 0.
 under=p.key=='low/low';A_=soft(44,(x+.4*y)/34,(y-.4*x)/120)*.6 if under else rays(p,41,17,90);B_=soft(45,(x-.7*y)/20,(y+.7*x)/80)*.5 if under else rays(p,51,8,48);k=step(G[1]+.4*G[0],-.6,1.);H=H+.75*A_+.60*ridge(A_,.30)+(.30*B_+.42*ridge(B_,.25))*k;C_=rays(p,55,4.5,30);H=H+.20*(0 if under else 1)*ridge(C_,.25)*step(G[1]-.5*G[0],.1,1.3);c=c*(1-.035*ridge(A_-.5,.22)-.03*ridge(B_-.5,.2)*k)[...,None] # broad pulls, then fine creases in places
 H=H+.36*ridge(soft(61,(x+.5*y)/26,(y-.5*x)/70),.22)*step(G[1],-.2,1.2);c=c*(1+.016*np.clip(A_,-2,2)*(1 if head else .6))[...,None]
 rimmed=p.key.endswith('/rim')*step(p.N[...,2],.80,.55)
 for z0,sd,gap in((3.8 if p.key.startswith('low') else 14.6 if p.key.startswith('mid') else 27.2,65,.0),(10.2 if p.key.startswith('low') else 21.4 if p.key.startswith('mid') else 34.6,66,.25)): # edges of the single cloths inside each fold
  a=np.arctan2(y,x)*170;d=p.z-z0-1.3*soft(sd,a/75,0*a)-.4*soft(sd+5,a/22,0*a);k=rimmed*step(soft(sd+9,a/90,0*a),-.55+gap,.75+gap);H=H-.55*ga(d,.8)*k+.28*step(d,-.4,.6)*k;c=c*(1-.24*ga(d,.75)*k)[...,None]
 if not head:lie=soft(71,(np.arctan2(y,x)*160)/70,p.z/3.2);H=H+.10*lie
 if head:
  on=step(y,40,30)*step(p.z,24,30)*(p.N[...,2]>-.4)
  # front strip: its left edge lies on top and throws a thin shade, as in the old picture
  L=x+24.+.7*soft(81,y/60,0*y);R=x-13.-.6*soft(82,y/60,0*y);st=step(L,-.5,.5)*step(R,.5,-.5)*on;H=H+.55*st;sh=ga(L+1.2,1.3)*on;c=c*(1-.30*sh)[...,None];c=c*(1-.10*ga(R-.9,1.)*on)[...,None]
  T_=np.zeros(p.shape,'f')
  for d in(L-2.2,L-8.,R+2.2,R+8.):a,b=seam(d,y);H=H+a*on;T_=np.maximum(T_,b*on)
  for yb in(-14.,-107.):d=np.hypot(x+3,y-yb);H=H-.35*ga(d-6.2,3.)*on;k=ga(x+3,.7)*step(np.abs(y-yb),8.6,8.)*on;H=H-.15*k;c=c*(1-.18*k)[...,None] # cloth is drawn in round the button, buttonhole
  # pocket on the wearer's left side: hem on top, faint seams down the sides
  X,Y=x-89.-.03*(y+40),y+40.-.05*(x-89);t=1.0*soft(83,x/40,0*x);Yt=Y+.8*t;inn=step(np.abs(X),43.,42.)*step(Yt,.5,-.5)*step(Y+.0*X,-122,-121)*on;H=H+.50*inn;m=step(np.abs(X),43.5,41.5)*on;c=c*(1-.34*ga(Yt-1.2,1.3)*m)[...,None];dn=step(Yt,1,-1)*step(Y,-122,-120)*on
  for d in(np.abs(X)-40.4,np.abs(X)-36.):a,b=seam(d,y);H=H+a*dn;T_=np.maximum(T_,b*dn)
  for d in(Yt+20.,Yt+22.6,Y+118.):a,b=seam(d,x);H=H+a*m;T_=np.maximum(T_,b*m)
  c=c*(1-.10*ga(np.abs(X)-43.,.9)*dn)[...,None];c=mix(c,.30*T_,(176,176,173))
 return finish(p,w,c,H,r)
def collar(p,w):
 u,v=p.u,p.v;c,G,H,r=base(p,u,v);p.ao=np.maximum(p.ao,.34 if p.key.endswith('/c') else .75);mid=v.max()/2 if p.key.endswith('/c') else 0
 if p.key.endswith('/c'):
  d=np.abs(v-mid);e=np.minimum(u,u.max()-u);leaf=step(d,54,50);out=leaf;T_=np.zeros(p.shape,'f')
  for q in(6.,8.4):a,b=seam(d-q,u);k=out*step(e,q-.6,q+.4);H=H+a*k;T_=np.maximum(T_,b*k);a,b=seam(e-q,v);k=out*step(d,q-.6,q+.4);H=H+a*k;T_=np.maximum(T_,b*k)
  H=H+.35*ga(np.minimum(d,np.where(out>.5,e,99))-2.5,2.6)*leaf;puck=soft(91,u/7,d/16);H=H+.09*puck*step(d,24,8)*leaf # turned edge, small puckers at the seam
  H=H+.45*soft(92,u/46,v/60)+.40*ridge(soft(93,u/38,v/30),.22)*step(G[1],0,1.3);c=mix(c,.30*T_,(176,176,173))
  k=step(p.z,74,86)*step(p.N[...,2],-.3,.6);c=mix(c,.16*k*step(G[1]+.5*G[2],-1.2,1.),(146,141,128)) # worn line along the fold
 return finish(p,w,c,H,r)
def button(p,w):
 p.ao=np.maximum(p.ao,.7);g=grain(p,21,2.2);c=full(p,(176,174,166))*(1+.02*g)[...,None];z=np.zeros(p.shape,'f');s=folds(p,.02*g);r=.36+.03*g
 u,v=p.u-(p.u.max()+p.u.min())/2,p.v-(p.v.max()+p.v.min())/2;d=np.hypot(u,v)
 if p.u.max()>8 and p.v.max()>8:
  hole=step(np.hypot(np.abs(u)-1.25,np.abs(v)-1.25),.75,.45);th=np.maximum(ga(np.abs(u)-1.25,.35)*step(np.abs(v),1.3,1.),0*u);c=mix(c,.7*hole,(70,69,66));c=mix(c,.8*th,(168,168,164));r=r+.3*th
 q=(c,sat(r),z,.5+.01*g,s);return dirt(p,soil(p),*q) if w else q
if __name__=='__main__':run(globals())
