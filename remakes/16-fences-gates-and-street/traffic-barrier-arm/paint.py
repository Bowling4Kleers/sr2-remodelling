"""Weathered white paint on softwood, slanted orange stripes, an orange battery lamp with amber lenses. Colors follow the old model's texture. No numbers or names: ten of these stand along one road. The lens is not lit, the game brings the light. See guide/paint.md."""
from painter import *
ga=lambda a,b:np.exp(-(a/b)**2)
C_,S_=.94155,.33686
def full(p,c):return np.broadcast_to(np.array(c,'f'),(*p.shape,3)).copy()
def soft(seed,u,v):
 "Soft random field, u and v already divided by the size wanted."
 t=cv.GaussianBlur(np.random.default_rng(seed).standard_normal((512,512),dtype='f'),(0,0),1.1);t/=t.std();return cv.remap(t,np.float32((u*2+256)%510),np.float32((v*2+256)%510),cv.INTER_LINEAR)
def local(p):
 "Which half, then place on it: x across, t up the slope, k outward; and the length and width of this piece of lumber."
 s=1. if '/' in p.key and p.key[0]=='r' else -1.;y=(p.y+3)*s-211.3;z=p.z-558.4;t=z*C_-y*S_;k=y*C_+z*S_;return s,p.x,t,k
def grain(p,seed,mm):
 s,x,t,k=local(p);o=np.zeros(p.shape,'f');a=np.abs(p.N[...,0]);b=1-a;return b*soft(seed,x/mm,(t+k)/mm)+a*soft(seed+1,t/mm,k/mm)
def lumber(p,w,stripe):
 import zlib
 if '_far' in p.key:p.ao=np.full(p.shape,.96,'f')
 part=p.key.split('/')[0];sd=zlib.crc32(part.encode())%9000+40;s,x,t,k=local(p);leg='leg' in part;g=np.random.default_rng(sd)
 u,v=(t,x) if leg else (x,t);end=step(np.abs((p.N[...,2]*C_-p.N[...,1]*s*S_) if leg else p.N[...,0]),.75,.93);out=step(p.N[...,1]*s*C_+p.N[...,2]*S_,.6,.9)
 a=v+k*.8;fib=n(p.S('Wood051','Color',2.2,3,leg));fine=soft(sd+5,u/70,a/1.7)*(1-end);wide=soft(sd+6,u/300,a/14)*(1-end);o=n(p.S('Plastic012A','Roughness',3,4))
 white=full(p,(181,182,180));c=white*(1+.012*o+.012*fine)[...,None]
 if stripe:
  X=(x+367)*(1 if s<0 else -1)+(0 if s<0 else 734);T=t-292+0*k;q=(X-.27*T+9)/122.33;f=q%2;aa=.5/122/max(p.s,.2)*1.2;d=np.minimum(np.minimum(np.abs(f),np.abs(f-1)),np.abs(f-2));edge=step(d,0,2*aa);or_=np.where(f<1,.5+.5*edge,.5-.5*edge);c=mix(c,or_,(206,98,14))*(1+.012*fine)[...,None]
 r=.52+.03*o+.02*fine;m=np.zeros(p.shape,'f');h=.6+.028*fine+.012*fib+.012*wide;sl=p.slope('Wood051',2.2,13.,3,leg)*(1-.7*end)[...,None]+p.slope('Plastic004',4.,9.,6);r=r+.08*end
 if not w:return c,r,m,h,sl
 p.ao=np.maximum(p.ao,.42);Q=soil(p);G0,G1,G2,G3,G4=[grain(p,i,j) for i,j in((3,280),(5,90),(7,30),(9,10),(11,3.6))]
 if stripe:c=mix(c,.10*or_*step(G0+.5*G1,-.4,1.4),(216,132,72)) # sun
 c=c*(1+.012*G0+.012*G1)[...,None];low=step(p.z,200,20)
 c=mix(c,.22*step(.6*G1+.5*wide+.5*G2,.2,1.8),(136,137,132));run=soft(sd+9,x/9.,p.z/190)*(1-end);c=mix(c,.20*step(run+.4*G1,.7,2.),(118,114,104)) # rain streaks
 # paint worn through along edges, ends and grain
 e=1.05*p.crest+.55*end+.40*G2+.36*G3+.18*G4+.40*wide+.22*fine+.75*low+.15*G1-(.1 if stripe else 0);gone=step(e,1.62,1.78);thinp=step(e,1.05,1.7)
 wd=full(p,(124,114,99))*(1+.09*fib+.08*fine)[...,None];wd=mix(wd,.45*step(wide+.6*G2,.0,1.6),(92,84,74));c=mix(c,.22*thinp,(150,143,130));c=c*(1-gone)[...,None]+wd*gone[...,None];r=r+.26*gone;h=h-.10*gone+.03*fine*gone
 dist=(367-np.abs(x) if stripe else 345-np.abs(x)) if not leg else np.minimum(t+596,624-t);cr=step(np.abs(soft(sd+14,u/420,a/17)),.05,.0)*step(soft(sd+15,u/200,a/26)+1.2*np.exp(-np.maximum(dist,0)/90),1.05,1.7)*(1-end);c=mix(c,.75*cr,(52,45,38));h=h-.22*cr
 if not leg: # rust runs below the bolts
  tm=410.5 if stripe else (-234.5 if s<0 else -249.5);H=np.zeros(p.shape,'f')
  for bx in((-296.5,284.) if s<0 else (-337.,324.5)):
   for bt in((tm-62,tm+62) if stripe else (tm,)):
    dx,dt=x-bx,bt-t;H=np.maximum(H,.8*ga(np.maximum(np.hypot(dx,dt)-11,0),3.));H=np.maximum(H,.55*ga(dx+1.5*G3,5.5)*np.exp(-np.maximum(dt-8,0)/34)*(dt>0))
  H=H*out*step(G2+.6*G3+1.1,-.3,1.);c=mix(c,.75*H,(112,62,34));r=r+.1*H
 mud=low*step(G1+.7*G2+.9,-.2,1.6);c=mix(c,.5*mud,(104,94,79));r=r+.12*mud;sc_=step(Q.scr,.5,.95);c=mix(c,.22*sc_*out,(120,116,108))
 Q.grime=.6*Q.grime;Q.dust=.6*Q.dust;return dirt(p,Q,c,sat(np.clip(r,.35,.95)),m,h,sl,grime=(52,48,42),dust=(142,136,123))
def white(p,w):return lumber(p,w,False)
def stripe(p,w):return lumber(p,w,True)
def pos(p,seed,mm):
 o=np.zeros(p.shape,'f')
 for ax in range(3):a,b=[(p.y,p.z),(p.x,p.z),(p.x,p.y)][ax];o+=np.abs(p.N[...,ax])*soft(seed,a/mm,b/mm)
 return o
def steel(p,w):
 if '_far' in p.key:p.ao=np.full(p.shape,.96,'f')
 a=n(p.S('Metal041A','Roughness',2.,4));c=full(p,(132,133,130))*(1+.05*a)[...,None];r=.47+.05*a;m=np.full(p.shape,.8,'f');h=.5+.02*a;s=p.slope('Metal041A',2.,5.,4)
 if not w:return c,r,m,h,s
 G2,G3,G4=pos(p,21,24),pos(p,22,8),pos(p,23,3);k=step(.5*G2+.5*G3+.3*G4+.2,.1,1.3);R=full(p,(94,62,44))*(1+.08*G4)[...,None];R=mix(R,.4*step(G3,.2,1.4),(128,80,48));c=c*(1-.7*k)[...,None]+R*.7*k[...,None];r=r+.28*k;m=m*(1-.9*k);return dirt(p,soil(p),c,sat(r),sat(m),h,s,grime=(44,36,29),dust=(134,124,110))
def plastic(p,w,tone,rough):
 if '_far' in p.key:p.ao=np.full(p.shape,.96,'f')
 a=n(p.S('Plastic012A','Roughness',4,2));return full(p,tone)*(1+.012*a)[...,None],rough+.03*a,np.zeros(p.shape,'f'),.5+.008*a,p.slope('Plastic004',5.,14.,3)
def worn(p,c,r,m,h,s,pale):
 G1,G2,G3=pos(p,31,60),pos(p,32,20),pos(p,33,6);q=soil(p);up=step(p.N[...,2],.3,.95);c=mix(c,.20*up*step(G1+.8,-.4,1.4),pale);k=step(.85*p.crest+.4*G2+.4*G3,.95,1.7);c=mix(c,.35*k,pale);r=r+.08*k
 t=step(p.S('Scratches003',i=5,k=3.),.5,.95)*step(G1,-.2,1.2);c=mix(c,.3*t,pale);r=r+.05*t;q.dust=.7*q.dust;return dirt(p,q,c,sat(r),m,h,s,grime=(48,34,24),dust=(150,132,108))
def box(p,w):
 "Orange battery box, two bands of white reflective tape on the faces toward the traffic."
 c,r,m,h,s=plastic(p,w,(208,86,16),.46);x=p.x+229;f=step(np.abs(p.N[...,1]),.75,.9)*(p.z<1172)*(p.z>1086);b=f*step(8.5-np.abs(np.abs(x)-19),0,1.);cell=np.maximum(ga((x+p.z)%5-2.5,.35),ga((x-p.z)%5-2.5,.35));c=mix(c,b,(196,200,198));c=mix(c,.14*b*cell,(150,156,156));r=r*(1-b)+.34*b;h=h+.04*b
 if not w:return c,r,m,h,s
 k=b*step(pos(p,41,9)+.7*pos(p,42,3),1.35,1.6);c=mix(c,k,(196,88,28));h=h-.04*k;return worn(p,c,r,m,h,s,(222,142,92))
def rim(p,w):
 c,r,m,h,s=plastic(p,w,(132,42,14),.44);return worn(p,c,r,m,h,s,(170,92,60)) if w else (c,r,m,h,s)
def lens(p,w):
 "Amber lens: fine upright ribs, rings in the middle, darker toward the rim. The middle is paler, as in the old texture, but nothing glows."
 if '_far' in p.key:p.ao=np.full(p.shape,.98,'f')
 x,z=p.x+229,p.z-1293.5;d=np.hypot(x,z);bull=step(24-d,-.6,.6);rib=.5+.5*np.cos(2*np.pi*x/3.4);cross=.5+.5*np.cos(2*np.pi*z/10.);ring=.5+.5*np.cos(2*np.pi*d/4.);k=sat(d/86)
 c=np.array([246,166,26],'f')*(1-step(k,.1,1.))[...,None]+np.array([222,98,10],'f')*step(k,.1,1.)[...,None];c=mix(c,.30*(1-rib)*(1-bull),(176,58,6));c=mix(c,.10*(1-cross)*(1-bull),(186,70,8));c=mix(c,.24*(1-ring)*bull,(214,120,12));c=mix(c,.6*step(d,80,87),(120,36,10))
 r=np.full(p.shape,.20,'f');m=np.zeros(p.shape,'f');h=.5+(.10*rib+.03*cross)*(1-bull)+.09*ring*bull;s=p.slope('Plastic004',5.,3.,3)
 if not w:return c,r,m,h,s
 q=soil(p);G1,G2=pos(p,51,40),pos(p,52,12);du=sat(.30*step(-z+20*G1,-60,90)+.12*step(G1+.5*G2,.3,1.6))*(.5+.5*(1-rib));c=mix(c,.55*du,(168,134,96));r=r+.30*du;t=step(p.S('Scratches002',k=3.5,i=6),.45,.95);c=mix(c,.2*t,(250,196,120));r=r+.1*t;return dirt(p,type('q',(),dict(grime=.5*q.grime,dust=.35*q.dust))(),c,sat(r),m,h,s,grime=(70,36,16),dust=(160,134,104))
if __name__=='__main__':run(globals())
