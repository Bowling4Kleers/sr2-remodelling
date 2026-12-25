"""Wood olive brown with dark smudges round the joints like the old picture (average 82,69,48), oiled and a little dry on the arms. Cushion dark green canvas (60,75,52), folds run to the buttons. See guide/paint.md."""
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
def lay(p):
 "Along and across the board, in millimetres."
 a,i=p.key.split('/');u,v=p.u.astype('f'),p.v.astype('f')
 if i.startswith('s_edge') or i.startswith('r_edge') or i.startswith('k_edge'):return u,v
 if a.startswith('seat') or a.startswith('block'):return u,v
 return v,u
def wood(p,w):
 a,q=lay(p);sd=sum(map(ord,p.key.split('/')[0]))%97*7;G=[grain(p,900+i,g) for i,g in enumerate((210,60,17,5.))]
 q=q+2.4*soft(sd+1,a/260,q/45);g1=soft(sd+2,a/600,q/11);g2=soft(sd+3,a/300,q/3.4);g3=soft(sd+4,a/110,q/1.3);po=step(soft(sd+5,a/16,q/.8),1.2,2.2)
 c=full(p,(105,87,60))*(1+.07*g1+.065*g2+.045*g3+.03*G[1])[...,None];c=mix(c,.32*step(g1+.5*g2,.6,1.9),(84,64,40));c=mix(c,.30*step(-g1+.4*g2,.9,2.),(132,112,78));c=mix(c,.45*po,(58,44,30))
 H=.05*g1+.13*g2+.10*g3-.26*po;r=.56+.03*g2+.025*g3+.03*po;s=folds(p,H)
 if not w:return c,r,0*r,.5+.04*H,s
 p.ao=np.maximum(p.ao,.45);x,y,z=np.abs(p.x),p.y,p.z;k=p.key.split('/')[0]
 j=ga(z-446,46)*(k!='front') # darker round every joint, as on the old picture
 if k=='hoop':j=j+ga(z-728,34)+.9*ga(x-243,24)*(z>940)+.8*ga(z,55)
 if k.startswith('arm'):j=j+ga(y-168,40)*(z>600)+.7*ga(z-600,30)+.8*ga(z,55)
 if k.startswith('rib'):j=j+.8*ga(z,55)+.7*ga(z-612,40)
 if k.startswith('slat'):j=j+ga(z-1032,46)
 if k=='front':j=j+ga(x-285,40)
 d=sat(1.25*j*(.8+.35*G[1]+.25*G[2]))+.6*step(G[0]+.6*G[1]+.35*G[2],.6,1.9);c=mix(c,.74*sat(d),(46,37,28));r=r+.05*sat(d)
 up=step(p.N[...,2],.5,.9);dry=up*(k.startswith('arm'))*step(G[1]+.6*g1+.4*G[2],-.5,1.3)*step(-y,-60,60);c=mix(c,.42*dry,(148,130,98));r=r+.13*dry
 e=step(p.crest+.25*G[2]+.2*g1,.4,.95);c=mix(c,.36*e,(146,124,86));r=r+.08*e+.045*G[0]+.045*G[1]
 if k=='hoop':
  l=1-step(np.abs(x-243-(z-1016)*.2),.4,1.1);l=l*(z>985);c=mix(c,.7*l,(34,26,20));s=s+folds(p,-.5*l) # glued joint of leg and top rail
 q_=soil(p);q_.dust=.3*q_.dust;q_.grime=.7*q_.grime;return dirt(p,q_,c,sat(np.clip(r,.3,.95)),0*r,.5+.04*H,s,grime=(44,35,26),dust=(134,124,104))
BUT=((-107,-105),(107,-105),(-104,38),(104,38))
def cloth(p,w):
 G=[grain(p,940+i,g) for i,g in enumerate((170,48,14,4.))];ax=np.abs(p.N[...,2])>.6;a=np.where(ax,p.x,p.x+p.y);b=np.where(ax,p.y,p.z);we=.5*soft(960,a/1.5,b/9)+.5*soft(961,a/9,b/1.5)
 c=full(p,(57,74,52))*(1+.025*G[0]+.035*G[1]+.03*G[2]+.05*we)[...,None];H=.10*we+.05*G[3];f=np.zeros(p.shape,'f');x,y=p.x,p.y
 if p.key.split('/')[0]=='cushion' :
  t=step(p.N[...,2],.3,.8);wob=5*soft(962,x/60,y/60)
  def line(p0,p1,wd,k):
   d=np.array(p1,float)-p0;L=np.hypot(*d);d/=L;u=(x-p0[0])*d[0]+(y-p0[1])*d[1];v=(x-p0[0])*-d[1]+(y-p0[1])*d[0]+wob*np.sin(np.clip(u/L,0,1)*pi);on=step(u,-4,6)*(1-step(u,L*.7,L));return k*ga(v,wd*(1+.6*np.clip(u/L,0,1)))*on*(1-.55*np.clip(u/L,0,1))
  B=BUT
  for i in range(4):
   sx,sy=np.sign(B[i][0]),(-1 if B[i][1]<0 else 1)
   for q in(B[i^1],B[i^2]):f=np.maximum(f,line(B[i],(np.array(B[i])*.35+np.array(q)*.65),6.5,1.))
   for q,k in(((sx*265,B[i][1]+sy*22),.8),((B[i][0]+sx*18,-290 if sy<0 else 176),.8),((sx*225,-255 if sy<0 else 150),.6)):f=np.maximum(f,line(B[i],q,6.,k))
   f=np.maximum(f,1.*ga(np.hypot(x-B[i][0],y-B[i][1])-17,5))
  f=f*t;H=H-1.7*f+.55*t*soft(963,x/42,y/42)
 r=.90+.02*G[2]+.015*we;s=folds(p,H)
 if not w:return c,r,0*r,.5+.02*H,s
 p.ao=np.maximum(p.ao,.45);c=mix(c,.38*sat(f),(38,50,34));up=step(p.N[...,2],.4,.9);fade=up*step(.5*G[0]+.4*G[1]-y/170,-.6,1.6)*(1-.8*sat(f));c=mix(c,.16*fade,(84,98,68));st=up*step(G[0]*.5+.5*G[1]+1-np.hypot(x/170,(y+30)/130),.1,1.4);c=mix(c,.16*st,(66,68,50))
 e=step(p.crest+.3*G[2],.45,1.);c=mix(c,.16*e,(92,106,76));r=r+.045*G[0]+.04*G[1]-.04*st
 q=soil(p);q.dust=.35*q.dust;q.grime=.6*q.grime;return dirt(p,q,c,sat(np.clip(r,.55,.99)),0*r,.5+.02*H,s,grime=(40,46,34),dust=(128,130,108))
if __name__=='__main__':run(globals())
