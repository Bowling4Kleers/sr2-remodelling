"""Old cream paint (128,128,114 in the game's picture) on sawn grey softwood: brush lines along the grain, fine cracks, some flaking at feet, edges and nails, green dirt low down. Painted nail heads, two at every crossing. See guide/paint.md."""
from painter import *
ga=lambda a,b:np.exp(-(a/b)**2)
def full(p,c):return np.broadcast_to(np.array(c,'f'),(*p.shape,3)).copy()
def soft(seed,u,v):
 "Soft random field, u and v already divided by the size wanted."
 t=cv.GaussianBlur(np.random.default_rng(seed).standard_normal((512,512),dtype='f'),(0,0),1.1);t/=t.std();return cv.remap(t,np.float32((u*2+256)%510),np.float32((v*2+256)%510),cv.INTER_LINEAR)
def grain(p,seed,mm):
 "Laid out by real position so it runs on from piece to piece."
 o=np.zeros(p.shape,'f')
 for ax in range(3):a,b=[(p.y,p.z),(p.x,p.z),(p.x,p.y)][ax];o+=np.abs(p.N[...,ax])*soft(seed,a/mm,b/mm)
 return o
def folds(p,H):
 "Relief of a height field in millimetres."
 gy,gx=np.gradient(cv.GaussianBlur(H.astype('f'),(0,0),.6));return np.stack([-gx,gy],-1)*p.s
def timber(p,a,b,seed,knots,tone):
 "Sawn softwood: a along the grain, b across, in mm. Lines bend round the knots. Returns color and relief height in mm."
 W=9*soft(seed,a/700,b/160)+3*soft(seed+1,a/210,b/70);q=b+W;kn=np.zeros(p.shape,'f');ring=kn.copy()
 for a0,b0,R in knots:
  da,db=(a-a0)/2.4,b-b0;d=np.hypot(da,db);k=np.exp(-(d/(2.6*R))**2);q=q*(1-k)+(b0+np.tanh(db/7)*d*1.25+W)*k;e=np.hypot((a-a0)/1.15,db);kn=np.maximum(kn,step(R*.62-e+1.2*soft(seed+9,a/5,b/5),-1.2,1.6));ring=np.maximum(ring,ga(e-R*.8,R*.20))
 g1=soft(seed+2,a/1500,q/15);g2=soft(seed+3,a/800,q/5.);g3=soft(seed+4,a/260,q/1.7);po=step(soft(seed+5,a/34,q/.95),1.1,2.2);cl=soft(seed+6,a/240,b/70)
 t=.5+.13*g1+.10*g2+.05*g3+.06*cl;c=np.array(tone,'f')*(.62+.76*np.clip(t,0,1))[...,None];c=mix(c,.34*po,(48,42,35));c=mix(c,.6*ring,(64,52,41));c=mix(c,.85*kn,(50,39,30));cr=step(soft(seed+7,a/300,q/3.4),2.05,2.6);c=mix(c,.7*cr,(30,25,20)) # drying cracks
 return c,.16*g1+.20*g2+.11*g3-.25*po-.9*cr+.5*kn-.2*ring,g2
XS=[-1003.5+227.*i for i in range(10)];RAIL=(365.5,933.5)
KN={'A':[(300,-20,11),(840,30,9)],'B':[(620,14,12)],'C':[(210,34,9),(700,-28,10)],'D':[(480,-8,11),(960,26,8)],'E':[(560,30,10)]}
def coat(p,w,a,b,seed,knots,low,nails,edge_=None):
 "a along the grain, b across, low: height above the ground, nails: places in (a, b)."
 wood,Hw,g2=timber(p,a,b,seed,knots,(134,126,110));L1=soft(seed+21,a/520,b/1.7);L2=soft(seed+22,a/160,b/3.6);L3=soft(seed+23,a/300,b/42);o=n(p.S('SurfaceImperfections008',k=1.4,i=5))
 c=full(p,(151,150,134))*(1+.022*L1+.018*L2+.03*L3+.012*o)[...,None];H=.10*L1+.08*L2+.22*Hw+.03*soft(seed+24,a/9,b/9);r=.60+.035*L2+.03*o+.03*L3;m=np.zeros(p.shape,'f')
 ck=step(soft(seed+25,a/75,b/1.5)+.35*soft(seed+26,a/240,b/14),1.75,2.3);G0,G1,G2,G3,G4=[grain(p,i,g) for i,g in((3,420),(5,130),(7,42),(9,13),(11,5))]
 nd=np.full(p.shape,1e3,'f');st=np.zeros(p.shape,'f')
 for na,nb in nails:nd=np.minimum(nd,np.hypot(a-na,b-nb))
 foot=np.exp(-np.maximum(low,0)/85);e=.95*soft(seed+27,a/85,b/8)+.55*soft(seed+28,a/28,b/3.6)+.35*G1+1.15*foot+.75*p.crest+.8*ga(nd,14);gone=step(e,2.05,2.17);halo=sat(cv.GaussianBlur(gone,(0,0),max(1.,1.6*p.s))*1.7)*(1-gone)
 c=mix(c,.55*ck,(92,88,74));c=mix(c,.28*halo,(112,108,92));wd=wood*np.array((.92,.93,.95),'f');c=c*(1-gone)[...,None]+wd*gone[...,None];r=r*(1-gone)+.86*gone;H=H*(1-gone)+(.75*Hw-.42)*gone-.30*ck*(1-gone)
 hd=step(4.6-nd,-.4,.4);H=H+hd*(.9-.035*nd**2)-.5*ga(nd-5.6,1.)
 c=mix(c,hd*.8,(124,112,92));s=folds(p,H);h=.5+.05*H
 if not w:return c,r,m,h,s
 p.ao=np.maximum(p.ao,.5);c=c*(1+.035*G0+.03*G1)[...,None];r=r+.045*G1+.03*G2
 c=mix(c,.24*step(L3+.5*G1+.3*L2,.4,1.9),(112,108,88));c=mix(c,.20*step(-L3+.4*G2,.7,2.),(170,167,150)) # rain streaks and clean strips
 for na,nb in nails:st=np.maximum(st,.75*ga(np.hypot(a-na,b-nb),8))
 k=step(1.25*np.exp(-np.maximum(low,0)/170)+.35*G1+.25*G2,.75,1.5);c=mix(c,.40*k,(88,90,66));r=r+.08*k;c=mix(c,.34*foot,(84,75,58))
 c=mix(c,.6*sat(st*(.8+.3*G3)),(112,74,48));q=soil(p);q.dust=.45*q.dust;o_=dirt(p,q,c,sat(np.clip(r,.35,.96)),m,h,s,grime=(62,60,46),dust=(142,136,116));return (np.minimum(o_[0]*1.07,235).astype('f'),*o_[1:])
def board(p,w):
 k=p.key.split('/')[0][5];i='ABCDE'.index(k);x=((p.x-XS[0]+113.5)%227)-113.5;X=np.abs(p.N[...,0])>.6
 b=np.where(X,np.sign(x)*(68+(p.y+46)),np.where(p.N[...,1]>.5,x+300,x)).astype('f') # the back shows other wood than the front
 nl=[(z-92+dz,dx) for z in RAIL for dx,dz in((-31+4*(i%3),24-5*(i%2)),(30-3*(i%2),-26+4*(i%3)))];o=coat(p,w,(p.z-92).astype('f'),b,600+40*i,KN[k],p.z-92,nl);return trail(p,o,x,nl) if w else o
def trail(p,o,x,nl):
 "Thin rust below each nail, painted last so the grime does not hide it."
 t=np.zeros(p.shape,'f')
 for a,b in nl:d=a-(p.z-92);t=np.maximum(t,(d>0)*np.exp(-np.maximum(d,0)/38)*ga(x-b-1.2*soft(77,0*x+b,d/22),3.2))
 return (mix(o[0],.38*t*(p.N[...,1]<-.5),(112,78,54)),*o[1:])
def rail(p,w):
 up=p.key.startswith('railA');z0=857. if up else 289.;Z=np.abs(p.N[...,2])>.6;b=np.where(Z,np.where(p.N[...,2]>0,153+p.y+14,-15-p.y),p.z-z0+300*(p.N[...,1]<0)).astype('f');i=0 if up else 1
 return coat(p,w,(p.x+1171).astype('f'),b,900+50*i,[(260+500*i,60,13),(1240-200*i,110,12),(1980,40,14)],p.z,[])
def post(p,w):
 x,y=p.x+1171,p.y-1;b=np.where(np.abs(p.N[...,1])>np.abs(p.N[...,0]),np.where(p.N[...,1]<0,x,x+400),np.where(p.N[...,0]>0,y+800,y+1200)).astype('f');top=np.abs(p.N[...,2])>.6
 return coat(p,w,np.where(top,1213+x,p.z).astype('f'),np.where(top,y,b).astype('f'),1100,[(420,14,15),(900,812,13),(700,410,14)],p.z,[])
def sawn(p,w):
 "End grain below and at the ends, grey, with rests of paint."
 u=np.where(np.abs(p.N[...,0])>.6,p.y,p.x);v=np.where(np.abs(p.N[...,0])>.6,p.z,p.y);d=np.hypot(u%140-70,v+90)+2*soft(1300,u/30,v/30);g=np.sin(d*1.3);c=full(p,(112,104,90))*(1+.10*g+.05*grain(p,1301,4))[...,None];c=mix(c,.4*step(grain(p,1302,16),.3,1.2),(146,144,128));m=np.zeros(p.shape,'f');s=folds(p,.25*g+.1*grain(p,1303,2.5));r=.86+.02*g
 if not w:return c,r,m,m+.5,s
 p.ao=np.maximum(p.ao,.5);return dirt(p,soil(p),c,r+.04*grain(p,1304,30),m,m+.5,s,grime=(56,52,42),dust=(130,122,104))
if __name__=='__main__':run(globals())
