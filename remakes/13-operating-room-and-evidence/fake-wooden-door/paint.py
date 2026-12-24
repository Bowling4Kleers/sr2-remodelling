"""Old brown door leaf with level grain and tan worn streaks, dark trim with pale chips, dirty tread plate, dark blue grey handle iron, blank grey green board. Tones measured from the old model. No words, no numbers: the old board is blank. See guide/paint.md."""
from painter import *
from math import pi
E_=np.array([(.999733,-.022314,.005959),(.022405,.999627,-.015625),(-.005608,.015755,.99986)]);O_=(7.96,-56.22,9.536)
ga=lambda a,b:np.exp(-(a/b)**2)
def full(p,c):return np.broadcast_to(np.array(c,'f'),(*p.shape,3)).copy()
def straight(p):
 "Places and directions in the door's own frame."
 if getattr(p,'done',0):return p
 d=np.stack([p.x-O_[0],p.y-O_[1],p.z-O_[2]],-1)@E_.T.astype('f');p.N=p.N@E_.T.astype('f');p.x,p.y,p.z=d[...,0],d[...,1],d[...,2];p.done=1;return p
def soft(seed,u,v):
 "Soft random field, u and v already divided by the size wanted."
 t=np.random.default_rng(seed).standard_normal((512,512),dtype='f');t=cv.GaussianBlur(np.pad(t,8,'wrap'),(0,0),1.1)[8:-8,8:-8];t=np.pad(t/t.std(),(0,1),'wrap');return cv.remap(t,np.float32((u*2+256)%512),np.float32((v*2+256)%512),cv.INTER_LINEAR)
def grain(p,seed,mm):
 o=np.zeros(p.shape,'f')
 for ax in range(3):a,b=[(p.y,p.z),(p.x,p.z),(p.x,p.y)][ax];o+=np.abs(p.N[...,ax])*soft(seed+1000*ax,a/mm,b/mm)
 return o
def folds(p,H):
 "Relief of a height field in millimetres."
 gy,gx=np.gradient(cv.GaussianBlur(H.astype('f'),(0,0),.6));return np.stack([-gx,gy],-1)*p.s
def end(p,c,r,m,h,s,dust=.3,ao=.35):
 p.ao=np.maximum(p.ao,ao);q=soil(p);q.dust=dust*q.dust;return dirt(p,q,c,sat(np.clip(r,.25,.95)),sat(m),h,s,grime=(40,34,28),dust=(126,117,104))
def leaf(p,w):
 straight(p);x,z=p.x,p.z;q=z+16*soft(1,x/900,z/240)+5*soft(2,x/260,z/80);G=[grain(p,i,g) for i,g in((3,300),(5,90),(7,26))]
 b1,b2,b3,b4=soft(11,x/1500,q/46),soft(12,x/620,q/15),soft(13,x/240,q/5.),soft(14,x/60,q/1.9);pore=step(soft(15,x/17,q/1.25)+.3*b2,1.0,2.1)
 c=full(p,(99,76,57))*(1+.030*b1+.030*b2+.034*b3+.032*b4)[...,None];r=.56+.03*b3;m=np.zeros(p.shape,'f');H=.05*b2+.07*b3+.10*b4-.24*pore;c=mix(c,.34*pore,(56,41,30))
 if not w:return c,r,m,.5+.02*H,folds(p,H)
 worn=soft(16,x/230,q/13)+.55*soft(17,x/75,q/4.5)+.30*G[1];k=step(worn,1.0,2.3);c=mix(c,.30*k,(128,97,69));r=r+.12*k # finish worn thin along the grain
 k=step(-worn+.3*G[0],1.05,2.4);c=mix(c,.16*k,(72,54,41))
 d=np.hypot((x-550)*1.25,(z-880)*.72);k=ga(d,150)*step(G[1]+.6*G[2]+1.6,-.2,2.);c=mix(c,.42*k,(56,43,33));r=r-.12*k # hands
 k=np.exp(-np.maximum(z-345,0)/26.)*step(G[1]+.6*G[2]+1.,-.3,1.7);c=mix(c,.45*k,(54,42,33));r=r+.08*k # dirt above the plate
 e=np.minimum(670-np.abs(x),2367-z);c=mix(c,.55*np.exp(-np.maximum(e,0)/5.),(38,28,20))
 for i,(u,v,l,t) in enumerate(((-380,455,150,.10),(-120,520,95,-.16),(210,430,190,.05),(330,610,80,.2),(-520,600,70,-.08))): # rubber scuffs from carts and shoes
  X,Z=(x-u)*np.cos(t)+(z-v)*np.sin(t),(z-v)*np.cos(t)-(x-u)*np.sin(t)-((x-u)/l)**2*7;k=ga(Z,2.1+.9*soft(20+i,x/30,z/30))*step(l*.5-np.abs(X),0,l*.35)*step(soft(30+i,x/9,z/4)+.9,-.2,1.2);c=mix(c,.55*k,(33,28,25))
 k=ga(x+8,7+.02*np.maximum(1905-z,0))*(z<1905)*np.exp(-np.maximum(1905-z,0)/45.);c=mix(c,.35*k,(74,48,32))
 return end(p,c,r,m,.5+.02*H,folds(p,H),.15,.6)
def raw(p,w):
 straight(p);x,z=p.x,p.z;b=soft(41,x/500,z/14)+.6*soft(42,x/160,z/4.);c=full(p,(104,82,59))*(1+.07*b)[...,None];H=.12*b+.08*soft(43,x/40,z/2.);z0=np.zeros(p.shape,'f')
 if not w:return c,z0+.85,z0,.5+.02*H,folds(p,H)
 return end(p,mix(c,.3*step(grain(p,44,120),.2,1.8),(70,56,42)),z0+.86,z0,.5+.02*H,folds(p,H),.3,.7)
def trim(p,w):
 straight(p);hd=p.key.startswith('trim_h');a=p.x if hd else p.z;ac=(p.z-2367) if hd else (np.abs(p.x)-669.5);b=np.where(np.abs(p.N[...,1])>.6,ac,p.y+130)+(0 if hd else np.where(p.x>0,400,0))
 q=b+7*soft(51,a/900,b/90)+2.5*soft(52,a/240,b/30);g1,g2,g3=soft(53,a/1300,q/17),soft(54,a/520,q/5.5),soft(55,a/170,q/2.1);G=[grain(p,i,g) for i,g in((56,240),(57,60),(58,16))]
 c=full(p,(80,58,37))*(1+.09*g1+.08*g2+.07*g3)[...,None];r=.52+.03*g2;m=np.zeros(p.shape,'f');H=.10*g1+.13*g2+.15*g3
 if not w:return c,r,m,.5+.02*H,folds(p,H)
 v=soft(59,a/34,q/4.2)+.6*soft(60,a/11,q/2.)+.35*G[1]+.5*p.crest+.55*np.exp(-np.maximum(ac,0)/7.)+(.0 if hd else .5*np.exp(-np.maximum(p.z,0)/90.));k=step(v,1.85,2.15);rim=step(v,1.45,1.85)*(1-k);c=mix(c,.35*rim,(58,40,25));c=mix(c,.82*k,(150,108,66));r=r+.2*k;H=H-.5*k+.12*rim # chips down to light wood
 f=soft(61,a/520,q/9.);k=ga(f-1.35,.10)*step(soft(62,a/600,b/60),-.1,.6);c=mix(c,.8*k,(24,16,11));H=H-1.2*k # drying cracks
 L=[(t,o) for t in(np.arange(170,2350,420) if not hd else (-560,-190,190,560)) for o in(19,52)]
 for t,o in L:d=np.hypot(a-t,ac-o)+1e3*(p.N[...,1]>-.6);c=mix(c,.6*step(3.6-d,0,1),(46,32,21));c=mix(c,.25*ga(d-4.5,2.2),(110,82,55));H=H-.35*step(3.2-d,0,1.2)
 k=step(-G[0]+.5*G[1],.2,2.);c=mix(c,.25*k,(54,40,27));k=.7*np.exp(-np.maximum(ac,0)/3.5)*(p.N[...,1]<-.5);c=mix(c,.4*k,(34,24,16))
 return end(p,c,r,m,.5+.02*H,folds(p,H),.55)
def tread(p,w):
 "Diamond plate: raised bars in two crossing directions."
 straight(p);S=17.;x,z=p.x+4,p.z-10;i,j=np.floor(x/S),np.floor(z/S);u,v=x-(i+.5)*S,z-(j+.5)*S;t=np.where((i+j)%2>0,1.,-1.);l,o=(u+t*v)*.7071,(v-t*u)*.7071;f=(p.N[...,1]<-.6);bar=step(3.1*(1-(l/11.2)**2)-np.abs(o),-.35,.9)*f
 G=[grain(p,n_,g) for n_,g in((71,170),(72,45),(73,13),(74,4.),(75,1.6))];c=full(p,(128,127,121))*(1+.03*G[2]+.03*G[4])[...,None];r=.46+.04*G[2];m=np.full(p.shape,.62,'f');H=1.15*bar+.04*G[3]+.05*G[4]
 if not w:return c,r,m,.5+.05*bar,folds(p,H)
 mid=ga(p.x,420)*ga(p.z-190,150);k=(1-bar)*step(G[1]+.5*G[2]+.35*G[0]+1.5-.9*mid,-.6,1.9);c=mix(c,.62*k,(66,61,53));m=m*(1-.55*k);r=r+.22*k # packed dirt between the bars
 k=bar*(.35+.65*mid)*step(G[2]+1.,-.5,1.5);c=mix(c,.5*k,(168,166,159));r=r-.10*k
 e=np.minimum(np.minimum(p.z-10,350-p.z),664-np.abs(p.x));y=.95*np.exp(-np.maximum(p.z-10,0)/16.)+.45*np.exp(-np.maximum(e,0)/6.)
 for z0 in(21.,339.):
  for x0 in np.linspace(-651,651,8):y=y+.75*np.exp(-np.maximum(np.hypot(p.x-x0,p.z-z0)-4.6,0)/4.)
 for x0 in(-652.,652.):
  for z0 in(127.,233.):y=y+.75*np.exp(-np.maximum(np.hypot(p.x-x0,p.z-z0)-4.6,0)/4.)
 y=y+.36*G[1]+.42*G[2]+.3*G[3]+.15*G[4];st=step(y,.85,1.6);g=step(y,1.6,1.72);c=mix(c,.45*st,(104,76,52));c=c*(1-g)[...,None]+(full(p,(92,60,40))*(1+.12*G[3]+.10*G[4])[...,None])*g[...,None];r=r+.3*g+.1*st;m=m*(1-g)*(1-.3*st)
 return end(p,c,r,m,.5+.05*bar,folds(p,H-.15*g+.10*G[4]*g),.25,.5)
def uv(p,L):return [soft(80+i,(p.u+90)/g,(p.v+90)/g) for i,g in enumerate(L)]
def iron(p,w):
 G=uv(p,(38,13,4.5,1.5));c=full(p,(66,71,72))*(1+.05*G[1]+.04*G[2]+.04*G[3])[...,None];z=np.zeros(p.shape,'f');r=z+.47+.04*G[2];m=z+.45;H=.05*G[1]+.05*G[2]+.06*G[3]
 if not w:return c,r,m,.5+.02*H,folds(p,H)
 straight(p);k=step(p.crest+.35*G[1]+.25*G[2],.45,1.2)
 if p.key.startswith(('grip','thumb')):k=np.maximum(k,.55*step(-p.N[...,1]+.25*G[1]+.2*G[2],.55,1.1))
 c=mix(c,.55*k,(122,125,124));m=m+.25*k;r=r-.12*k;y=.55*G[0]+.6*G[1]+.5*G[2]+.3*G[3]-.4*k;g=step(y,1.75,1.95);c=mix(c,.4*step(y,1.1,1.75),(74,60,50));c=mix(c,.85*g,(92,62,43));m=m*(1-g);r=r+.3*g
 return end(p,c,r,m,.5+.02*H,folds(p,H-.12*g),.2,.42)
def barrel(p,w):
 straight(p);c,r,m,h,s=iron(p,w);x,z=p.x-549,p.z-1060;f=p.N[...,1]<-.6;d=np.hypot(x,z);k=np.maximum(step(2.1-np.hypot(x,z-2.5),0,.7),step(1.1-np.abs(x),0,.6)*step(4.5-np.abs(z+1.5),0,.7))*f;c=mix(c,.25*f*step(12-d,0,1.),(128,122,106));c=mix(c,.4*f*ga(d-9.6,.6),(34,34,33));return mix(c,.95*k,(9,8,8)),sat(r+.4*k),m*(1-k),h,s
def screw(p,w):
 G=uv(p,(9,3.5,1.3));z=np.zeros(p.shape,'f');c=full(p,(112,110,104))*(1+.06*G[1]+.05*G[2])[...,None];r=z+.48;m=z+.5;H=.04*G[1]+.05*G[2]
 if p.key.endswith('/t'):
  u,v=p.u-p.u.mean(),p.v-p.v.mean();k=np.maximum(step(.55-np.abs(u),0,.5)*step(2.-np.abs(v),0,.5),step(.55-np.abs(v),0,.5)*step(2.-np.abs(u),0,.5));c=mix(c,.85*k,(26,23,20));H=H-.4*k
 if not w:return c,r,m,.5+.02*H,folds(p,H)
 k=step(G[0]+.6*G[1],.0,1.5);return end(p,mix(c,.65*k,(94,64,44)),r+.25*k,m*(1-k),.5+.02*H,folds(p,H),.2,.5)
def slot(p,w):
 G=uv(p,(9,3.5,1.3));z=np.zeros(p.shape,'f');c=full(p,(68,62,55))*(1+.06*G[1]+.05*G[2])[...,None];r=z+.5;m=z+.4;H=.04*G[1]+.05*G[2]
 if p.key.endswith('/t'):k=step(.6-np.abs(p.v-p.v.mean()),0,.5);c=mix(c,.85*k,(18,16,14));H=H-.45*k
 if not w:return c,r,m,.5+.02*H,folds(p,H)
 return end(p,mix(c,.45*step(G[0]+.6*G[1],.2,1.6),(88,60,42)),r+.08,m,.5+.02*H,folds(p,H),.2,.45)
def nail(p,w):
 G=uv(p,(9,3.5,1.3));z=np.zeros(p.shape,'f');c=full(p,(84,76,68))*(1+.08*G[1]+.06*G[2])[...,None];H=.05*G[1]+.05*G[2]
 if w:c=mix(c,.6*step(G[0]+.6*G[1],-.2,1.3),(92,62,43));return end(p,c,z+.66,z+.3,.5+.02*H,folds(p,H),.2,.45)
 return c,z+.5,z+.5,.5+.02*H,folds(p,H)
def board(p,w):
 "Blank board: old grey green paint on wood, thin at the edges."
 straight(p);t=np.radians(-1.05+1.2);X,Z=p.x+13.2,p.z-1725+.018*(p.x+13.2);G=[grain(p,i,g) for i,g in((91,150),(92,44),(93,13),(94,4.),(95,1.6))];b=soft(96,X/190,Z/7.)+.5*soft(97,X/70,Z/2.4)
 c=full(p,(122,122,109))*(1+.025*G[1]+.02*b+.015*G[4])[...,None];r=.68+.03*G[2];m=np.zeros(p.shape,'f');H=.08*b+.05*G[3]+.07*G[4]
 if not w:return c,r,m,.5+.02*H,folds(p,H)
 c=mix(c,.30*step(G[0]+.6*G[1],.1,1.9),(140,139,125));c=mix(c,.32*step(-G[0]+.6*G[1],.2,1.9),(96,98,87));k=step(soft(98,X/7,Z/120.)+.4*G[1],.8,2.3)*step(Z+95,0,60);c=mix(c,.24*k,(92,86,70))
 e=np.minimum(247.5-np.abs(X),95.5-np.abs(Z));v=.95*np.exp(-np.maximum(e,0)/3.)+.35*np.exp(-np.maximum(e,0)/18.)+.4*G[2]+.42*G[3]+.2*G[4]+.35*p.crest;k=step(v,1.35,1.5);c=mix(c,.25*step(v,.9,1.35),(98,90,72));c=mix(c,.85*k,(112,86,58));H=H-.3*k
 for x0 in(-222,222):d=np.hypot(X-x0,(p.y-12)*1.)+1e3*(p.N[...,2]<.6);c=mix(c,.9*step(3.4-d,0,1),(26,22,18))
 return end(p,c,r+.1*k,m,.5+.02*H,folds(p,H),.3,.45)
def string(p,w):
 G=uv(p,(60,12,3.));t=np.sin(2*pi*(p.u/6.9+p.v/9.));t2=np.sin(2*pi*(p.u/9.+p.v/6.9));t=np.where(np.abs(np.gradient(p.u,axis=1)).mean()>0,t,t2);z=np.zeros(p.shape,'f');c=full(p,(138,126,103))*(1+.10*t+.05*G[1]+.05*G[2])[...,None];H=.35*t
 if not w:return c,z+.9,z,.5+.02*H,folds(p,H)
 return end(p,mix(c,.4*step(G[0]+.5*G[1],.0,1.7),(96,84,66)),z+.9,z,.5+.02*H,folds(p,H),.2,.5)
if __name__=='__main__':run(globals())
