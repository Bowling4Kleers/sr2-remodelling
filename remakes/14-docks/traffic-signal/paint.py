"""Sign yellow (255,203,82) and black (49,45,43) from the old texture, a little faded; rim chipped to grey metal in places; cloudy grey back; pale grey green post (160,157,142) with dark round holes, dirt and a little lichen. No lettering. See guide/paint.md."""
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
def zinc(p,sd,tone,k=1.):
 "Galvanised steel: soft cloudy flakes, fine streaks."
 q=p.x+p.y*.7;a=n(p.S('Metal049B','Roughness',2.4,5));f=soft(1+sd,q/17,p.z/17);f2=soft(2+sd,q/8,p.z/9);f3=soft(3+sd,q/46,p.z/46);e=np.tanh(1.6*(f+.5*f2))
 c=full(p,tone)*(1+k*(.045*e+.045*f3)+.02*a)[...,None];return c,.50+.045*e*k+.03*f3+.03*a,.12*e+.05*f2
CH=np.array([(28,1882),(249,1882),(-21,1449),(249,1014),(30,1014),(-240,1449)],float)
def chevron(p):
 "How far inside the black chevron a place lies, in mm."
 im=np.zeros((1900,1600),'u1');cv.fillPoly(im,[np.int32(np.round(np.column_stack([(CH[:,0]+400)*2,(1925-CH[:,1])*2])))],255);d=cv.distanceTransform(im,cv.DIST_L2,5)-cv.distanceTransform(255-im,cv.DIST_L2,5)
 return cv.remap(d.astype('f'),np.float32((p.x+400)*2),np.float32((1925-p.z)*2),cv.INTER_LINEAR)/2
HX,Z0,Z1=387.,988.,1913.
def inside(p):
 "Distance to the plate's outline with its round corners."
 a,b=HX-42-np.abs(p.x),(Z1-Z0)/2-42-np.abs(p.z-(Z0+Z1)/2);return 42-np.where((a<0)&(b<0),np.hypot(a,b),np.maximum(-a,-b))
def rust(p,G3,G4):return full(p,(104,70,48))*(1+.07*G3+.05*G4)[...,None]
def face(p,w):
 "Reflective film on aluminium: faint honeycomb, sun faded, chipped along the rim."
 h1=soft(11,p.x/1.6,p.z/1.6);o=n(p.S('SurfaceImperfections008',k=1.3,i=5));ink=step(chevron(p),-.35,.35)
 c=full(p,(243,192,80))*(1+.012*o+.012*h1)[...,None];c=mix(c,ink,(48,45,44));r=.36+.05*o+.05*ink;m=np.zeros(p.shape,'f');h=.5+0*o;s=folds(p,.02*h1+.05*ink)+p.slope('Plastic004',2.,9.,3)
 if not w:return c,r,m,h,s
 p.ao=np.maximum(p.ao,.5);G0,G1,G2,G3,G4=[grain(p,i,g) for i,g in((21,420),(22,130),(23,42),(24,13),(25,5))]
 pale=step(G0+.5*G1,-.4,1.8)*(1-ink);c=mix(c,.20*pale,(246,212,134));c=mix(c,.13*ink*step(G0+.6*G1,0,1.8),(98,92,86));c=c*(1+.02*G1+.015*G2)[...,None];r=r+.05*G1+.03*G2
 ed=inside(p);e=ed-2.5-3.*G2-2.4*G3-1.3*G4-5.*G1;gone=step(-e,-.5,.5)*step(26-ed,0,4)
 near_=sat(cv.GaussianBlur(gone,(0,0),max(1.,2.2*p.s))*1.5)*(1-gone);zc,zr,zh=zinc(p,50,(138,136,132));c=mix(c,.30*near_,(170,132,66));c=c*(1-gone)[...,None]+zc*gone[...,None];r=r*(1-gone)+zr*gone;m=.55*gone;s=s+folds(p,-.16*gone)
 l=soft(31,p.x/7,p.z/900)+.4*soft(32,p.x/22,p.z/500);run=step(l,.9,2.2)*np.exp(-np.maximum(Z1-p.z,0)/520);c=mix(c,.22*run*(1-.85*ink),(150,122,74));r=r+.06*run
 sc=step(p.S('Scratches003',i=5,k=1.3),.6,.98)*step(G1+.4*G2,.5,1.6)*(1-gone);c=mix(c,.30*sc,(206,186,140));r=r+.06*sc
 st=np.zeros(p.shape,'f')
 for z in(1120.,1690.):d=np.hypot(p.x-3.5,p.z-z);st=np.maximum(st,.6*ga(d-11,5)+.55*ga(p.x-3.5-2*soft(33,p.x*0,p.z/60),4.5)*np.exp(-np.maximum(z-p.z,0)/75)*(p.z<z))
 c=mix(c,.55*sat(st*(.85+.25*G3)),(116,78,46));q=soil(p);q.dust=.5*q.dust;return dirt(p,q,c,sat(np.clip(r,.25,.95)),sat(m),h,s,grime=(84,68,44),dust=(176,158,116))
def metal(p,w,tone,sd,dirty):
 c,r,H=zinc(p,sd,tone);m=np.full(p.shape,.45,'f');h=.5+.02*H;s=folds(p,.35*H)+p.slope('Metal049B',1.2,7.,5)
 if not w:return c,r,m,h,s
 p.ao=np.maximum(p.ao,.45);G1,G2,G3,G4=[grain(p,i+sd,g) for i,g in((61,150),(62,44),(63,14),(64,5))];l=p.x+.7*p.y
 k=step(soft(65+sd,l/11,p.z/420)+.5*G1,.2,1.9);c=mix(c,dirty*.40*k,(104,99,84));r=r+.08*k;m=m*(1-.5*k);k=step(-soft(65+sd,l/11,p.z/420)+.4*G2,.7,2.);c=mix(c,.24*k,(186,185,176))
 k=step(G1+.6*G2+.5*G3,1.1,2.);c=mix(c,dirty*.42*k,(124,130,96));r=r+.12*k;m=m*(1-k) # lichen
 k=step(p.crest+.4*G3+.3*G4+.5*G2,1.35,1.8);c=mix(c,.6*k,(112,76,52));r=r+.12*k;m=m*(1-.7*k)
 return c,r,m,h,s
def back(p,w):
 c,r,m,h,s=metal(p,w,(133,135,134),0,.45)
 if not w:return c,r,m,h,s
 st=np.zeros(p.shape,'f')
 for z in(1120.,1690.):st=np.maximum(st,.5*np.exp(-np.maximum(z-p.z,0)/90)*(p.z<z)*ga(np.abs(p.x-3.5)-48,7))
 c=mix(c,.5*st,(104,82,62));return dirt(p,soil(p),c,sat(np.clip(r,.3,.95)),sat(m),h,s,grime=(62,60,54),dust=(150,146,134))
def rim(p,w):return metal(p,w,(140,138,132),0,.4)
def post(p,w):
 c,r,m,h,s=metal(p,w,(196,193,177),100,.85);x=p.x-3.5;web=(np.abs(x)<17.5)*step(p.y,20,23)*(np.abs(p.N[...,1])>.8) # holes on the flat web, one every 25 mm
 d=np.hypot(x,(p.z-12.5+12.5)%25-12.5);hole=step(6.6-d,-.35,.35)*web;ring=ga(d-7.5,.9)*web*(1-hole);c=mix(c,.95*hole,(20,19,18));c=mix(c,.35*ring,(196,193,182));r=r*(1-hole)+.95*hole;m=m*(1-hole);h=h-.45*hole;s=s+folds(p,-1.6*hole*(p.s>0)+.25*ring)
 if not w:return c,r,m,h,s
 l=ga(x+2*soft(70,0*x,p.z/50),3.5)*web*step((p.z%25)/25,.2,.55)*(1-hole);c=mix(c,.28*l,(98,82,64))
 low=np.exp(-np.maximum(p.z,0)/150);G=grain(p,71,30);k=step(low*1.5+.35*G,.75,1.4);c=mix(c,.55*k,(92,80,62));r=r+.15*k;m=m*(1-.7*k)
 q=soil(p);q.dust=.6*q.dust;return dirt(p,q,c,sat(np.clip(r,.3,.97)),sat(m),h,s,grime=(56,53,44),dust=(150,144,126))
def zincp(p,w,tone,rusty,skin):
 "Zinc plated steel, dulled: bolt, washer and nut differ in tone, rust and how scratched they are."
 c,r,m,h,s=metal(p,w,tone,200,.5);m=m+.2;fine=soft(74,(p.x+.6*p.y)/.32,(p.z+.4*p.y)/.32);c=c*(1+skin*fine)[...,None];r=r+.5*skin*fine
 if not w:return c,r,m,h,s
 k=step(grain(p,72,7)+.4*grain(p,73,2.5),.3,1.2);c=mix(c,rusty*k,(118,80,54));return dirt(p,soil(p),c,sat(r+.12*k),sat(m-.4*k),h,s,grime=(48,44,38),dust=(140,132,116))
def bolt(p,w):return zincp(p,w,(176,176,172),.4,.03)
def nut(p,w):return zincp(p,w,(186,189,188),.35,.01)
def washer(p,w):return zincp(p,w,(150,148,142),.5,.13)
if __name__=='__main__':run(globals())
