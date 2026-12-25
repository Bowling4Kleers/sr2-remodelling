"""Steel frame in worn olive grey paint (average of the old picture 85,81,67, light parts 150,142,115), rusted through at the foot, the edges and the seam round the middle, dark stripe round the outside and rust run down from the bars as on the old picture. Bars flaking dark rust (77,62,56), weld beads rusty. See guide/paint.md."""
from painter import *
from math import pi
import re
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
BARS=((13.5,-3.),(-9.5,239.),(23.5,-246.))
def rusty(c,r,m,G,F,e,lo=1.75):
 "Rust breaks through the paint where e is high: stain, thin orange rim, dark scale."
 b_=.45*G[0]+.6*G[1]+.55*G[2]+.25*G[3]+e;st=step(b_,.8,2.4);y=b_+.5*F[0]+.5*F[1];k=step(y,lo,lo+.7);thick=step(b_,1.5,2.7);rim=step(y,lo-.35,lo)*(1-k);c=mix(c,.40*st,(98,76,54));c=mix(c,.45*rim,(126,82,50))
 q=np.broadcast_to(np.array((82,58,44),'f'),c.shape)*(1+.10*F[1]+.08*F[0])[...,None];q=mix(q,.40*step(F[0]+.5*F[1],.4,1.8),(110,72,46));q=mix(q,.55*thick*step(-F[0]-.4*F[1],-.4,1.4),(58,45,39));c=c*(1-k)[...,None]+q*k[...,None]
 return c,r+.06*st+.20*k,m*(1-k),k
def steel(p,w):
 "Old olive grey paint on rolled steel, rusted through along edges, seams, bolts and foot."
 G=[grain(p,300+i,g) for i,g in enumerate((190,60,20,7))];F=(grain(p,310,4.6),grain(p,311,2.3));N=p.N;up=step(N[...,2],.35,.9);face=step(np.abs(N[...,0]),.5,.9);edge=1-face
 c=full(p,(113,108,90))*(1+.030*G[0]+.035*G[1]+.025*G[2]+.015*G[3])[...,None];r=.60+.03*G[1]+.02*G[2];m=np.full(p.shape,.12,'f');gap=ga(p.x+.4*G[2],4.)*edge;H=.10*G[1]+.07*G[2]+.05*F[0]-2.6*gap
 if not w:return c,r,m,.5+.02*G[2],folds(p,H)
 p.ao=np.maximum(p.ao,.4);c=mix(c,.22*step(G[1]+.5*G[2],.4,1.9),(136,131,111));c=mix(c,.26*step(-G[1]+.4*G[2],.5,2.),(82,79,65));dark=ga(p.x+4*G[2],26.)*edge;c=mix(c,.45*dark,(58,54,44))
 run=np.abs(N[...,0])*(.8*soft(320,p.y/16.,p.z/150.)+.5*soft(321,p.y/6.,p.z/80.));c=mix(c,.30*step(run+.3*G[1],.6,2.),(76,64,48));mid=np.exp(-(p.y/250)**2);wet=sat(face*mid*(p.z<125)*step(run+.35,0,1.4));c=mix(c,.35*wet,(60,56,43))
 ru=np.zeros(p.shape,'f')
 for i,(bx,by) in enumerate(BARS):
  q=p.y-by+5*soft(330+i,p.z/45,p.x/45);wd=(34,27,38)[i];a=up*(p.z<130)*np.exp(-(q/(46+.3*np.abs(p.x-bx)))**2)*.95;z=np.clip(p.z/112,0,1);t=face*(p.z<125)*(.8*np.exp(-(q/(wd*(.6+.4*z)))**2)+.5*np.exp(-((q-wd*1.3)/6)**2))*(.3+.6*z);ru=np.maximum(ru,a+t)
 ru=sat(ru*(.8+.22*G[1]+.22*G[2]+.14*G[3]));c=mix(c,.62*ru,(108,68,40))
 low=np.exp(-np.maximum(p.z,0)/45.);e=1.15*low+.55*sat(p.crest)+.75*sat(p.crease)+.8*gap+.35*ru+.45*up*(p.z>300)-.10
 c,r,m,k=rusty(c,r,m,G,F,e);b=step(p.crest+.3*G[2],.5,1.)*(1-k);c=mix(c,.25*b,(146,142,124));c=mix(c,.7*gap,(44,38,32));q=soil(p);q.dust=.25*q.dust;q.grime=.8*q.grime;return dirt(p,q,c,sat(np.clip(r,.35,.95)),sat(m),.5+.02*G[2],folds(p,H+.35*k*(1+.5*F[0])-.10*step(k,.0,.4)),grime=(44,40,32),dust=(120,114,96))
def bolt(p,w):
 G=[grain(p,400+i,g) for i,g in enumerate((40,14,5,2.4))];H=.12*G[1]+.10*G[2]+.06*G[3];c=full(p,(100,90,74))*(1+.07*G[1]+.05*G[2])[...,None];r=.66+.04*G[1];m=np.full(p.shape,.2,'f')
 if not w:return c,r,m,.5+.02*G[1],folds(p,H)
 p.ao=np.maximum(p.ao,.45);k=step(.7*G[0]+.7*G[1]+.4*G[2]+.4*sat(p.crest),-.2,1.2);c=mix(c,.8*k,(88,61,45));r=r+.14*k;return dirt(p,soil(p),c,sat(np.clip(r,.35,.95)),m*(1-k),.5+.02*G[1],folds(p,H),grime=(44,36,29),dust=(118,110,92))
def iron(p,w):
 "Square bar rusted into layers: long flakes along the bar, deep pits, dark old rust with brighter fresh spots."
 sd=700+10*int(p.key[3]);an=np.where(np.abs(p.N[...,0])>np.abs(p.N[...,1]),p.y,p.x+90);a=p.z
 f1=soft(sd,a/46,an/34);f2=soft(sd+1,a/15,an/12);f3=soft(sd+2,a/5.2,an/4.8);f4=soft(sd+3,a/1.9,an/1.8);e=f1+.55*f2+.22*f3;la=step(e,.25,.38)+step(e,1.15,1.28);rim=ga(e-.25,.10)+ga(e-1.15,.09) # scale lifting in rounded patches, as iron does; no lines along the bar
 bl=step(soft(sd+4,a/8,an/8)+.3*f3,1.5,2.1);H=.55*la+.10*f2+.16*f3+.16*f4+.6*bl
 c=full(p,(80,63,56))*(1+.05*f2+.06*f3+.08*f4)[...,None];c=mix(c,.55*np.minimum(la,1),(66,56,53));c=mix(c,.45*step(la,1.3,1.8),(78,70,68));c=mix(c,.42*rim*step(f2+.4*f3,-.6,.8),(118,72,46));c=mix(c,.30*step(-e+.4*f4,.6,1.8),(104,66,46));r=.84+.03*f3+.03*f4-.09*np.minimum(la,1);s=folds(p,H)
 if not w:return c,r,0*r,.5+.04*H,s
 p.ao=np.maximum(p.ao,.4);k=step(f1-.5*f2,.7,1.9);c=mix(c,.25*k,(98,84,80));lo=1-step(p.z+10*f2,112,190);c=mix(c,.45*lo,(58,36,26));r=r+.05*soft(sd+5,a/160,an/60)+.04*f1
 q=soil(p);q.dust=.3*q.dust;c=c*1.10;return dirt(p,q,c,sat(np.clip(r,.4,.97)),0*r,.5+.04*H,s,grime=(38,30,25),dust=(120,104,88))
def weld(p,w):
 "Bead of weld round the foot of a bar, rusted over."
 G=[grain(p,800+i,g) for i,g in enumerate((30,9,3.5,1.6))];t=np.arctan2(p.v-p.v.mean(),p.u-p.u.mean());H=.35*np.sin(t*34+.6*G[1])+.25*G[1]+.18*G[2];c=full(p,(94,68,52))*(1+.07*G[1]+.06*G[2]+.04*G[3])[...,None];r=.80+.03*G[1];s=folds(p,H)
 if not w:return c,r,0*r+.1,.5+.03*H,s
 p.ao=np.maximum(p.ao,.45);k=step(G[0]+.6*G[1],0,1.6);c=mix(c,.5*k,(116,74,46));k=step(-G[0]+.5*G[2],.5,1.7);c=mix(c,.45*k,(62,50,44));return dirt(p,soil(p),c,sat(np.clip(r,.35,.95)),0*r+.08,.5+.03*H,s,grime=(44,34,27),dust=(120,108,90))
if __name__=='__main__':run(globals())
