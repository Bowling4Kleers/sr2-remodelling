"""Weathered grey dressed stone (old picture 152, with darker joints): every stone its own tone, fine pits, dirt in the joints, black water streaks, algae low down and rust runs below the bars. Fresh breaks brownish and rough (96,89,81). Liner dark brown rust (83,64,49), bars greyer brown (93,80,70) with scale. No print. See guide/paint.md."""
from painter import *
import re
XX,XY=.21498,-.97662
ga=lambda a,b:np.exp(-(a/b)**2)
def full(p,c):return np.broadcast_to(np.array(c,'f'),(*p.shape,3)).copy()
def soft(seed,u,v):
 t=np.random.default_rng(seed).standard_normal((512,512),dtype='f');t=cv.GaussianBlur(np.pad(t,8,'wrap'),(0,0),1.1)[8:-8,8:-8];t/=t.std();return cv.remap(t,np.float32((u*2+256)%512),np.float32((v*2+256)%512),cv.INTER_LINEAR,borderMode=cv.BORDER_WRAP)
def flat(p):return p.x*XX+p.y*XY,p.x*.97662+p.y*.21498 # the ring's own flat view: across, into the wall
def grain(p,seed,mm,up=1.):
 x,d=flat(p);nx=np.abs(p.N[...,0]*XX+p.N[...,1]*XY);nd=np.abs(p.N[...,0]*.97662+p.N[...,1]*.21498);return nx*soft(seed,d/mm,p.z/mm/up)+nd*soft(seed,x/mm,p.z/mm/up)+np.abs(p.N[...,2])*soft(seed,x/mm,d/mm)
def folds(p,H):gy,gx=np.gradient(cv.GaussianBlur(H.astype('f'),(0,0),.6));return np.stack([-gx,gy],-1)*p.s
SPALL=(((1200,1927),(1407,1906),(1496,1838),(1654,1800),(1735,1850),(1700,1960),(1745,2060),(1650,2154),(1588,2277),(1605,2341),(1548,2447),(1406,2462),(1300,2557),(1200,2640)),((-1200,2356),(-1318,2169),(-1351,2124),(-1304,2056),(-1277,1990),(-1200,1951)),((-1200,2901),(-1300,2889),(-1306,2832),(-1330,2771),(-1371,2733),(-1405,2690),(-1420,2640),(-1200,2640)))
@lru_cache(1)
def broken():
 "Map of the broken faces, 4 mm a pixel: how far inside (+) or outside (-) the edge."
 m=np.zeros((1250,1000),np.uint8)
 for q in SPALL:cv.fillPoly(m,[np.int32([((x+2000)/4,(z+100)/4) for x,z in q])],1)
 return (cv.distanceTransform(m,cv.DIST_L2,5)-cv.distanceTransform(1-m,cv.DIST_L2,5)).astype('f')*4
def rock(p,sd):
 G=[grain(p,sd+i,g) for i,g in enumerate((420,130,42,14,5.2))];pit=step(-G[3]-.6*G[4]+.35*G[2],1.5,2.4);ho=step(soft(sd+9,(flat(p)[0]+flat(p)[1])/38,p.z/31)+.35*G[3],2.2,2.8);return G,pit,ho
def fresh(p,G):
 "Broken stone: coarse, stepped, a little brown."
 a=np.abs(grain(p,60,70));b=np.abs(grain(p,61,26));H=3.2*np.minimum(a,1)+1.8*np.minimum(b,1)+.7*G[3]+.4*G[4];c=full(p,(100,93,84))*(1+.10*(np.minimum(a,1)-.5)+.07*G[3]+.05*G[4]+.04*G[1])[...,None];return mix(c,.35*step(.25-b,0,.25),(66,60,53)),H
def wall(p,w,sd,lev,brk):
 G,pit,ho=rock(p,20);x,d=flat(p);front=step(-(p.N[...,0]*.97662+p.N[...,1]*.21498),.5,.9);H=.8*G[1]+.6*G[2]+.45*G[3]+.22*G[4]-1.3*pit-2.4*ho
 c=full(p,(171+8*lev[0],170+7.6*lev[0],165+7*lev[0]+2*lev[1]))*(1+.035*G[0]+.05*G[1]+.04*G[2]+.04*G[3]+.03*G[4])[...,None];c=mix(c,.45*pit,(112,110,103));c=mix(c,.5*ho,(80,78,72))
 fc,fh=fresh(p,G);c=c*(1-brk)[...,None]+fc*brk[...,None];H=H*(1-brk)+fh*brk;r=.80+.055*G[1]+.055*G[2]+.05*G[3]+.05*brk;s=folds(p,H)
 if not w:return c,r,0*r,.5+.02*H,s
 p.ao=np.maximum(p.ao,.4);run=(.8*grain(p,70,60.,14.)+.5*grain(p,71,21.,13.));old=1-.95*brk
 c=mix(c,.34*old*step(run+.5*G[1],.5,2.1),(74,73,68));c=mix(c,.20*old*step(-run+.5*G[1],.7,2.2),(172,170,162))
 up=step(p.N[...,2],.3,.9);c=mix(c,.50*up*step(.6*G[1]+.5*G[2],-1.,1.4),(72,71,64));j=sat(p.crease);c=mix(c,.55*step(j+.12*G[2],.15,.7),(62,59,53));e=step(p.crest+.35*G[2],.45,1.);c=mix(c,.25*e*old,(172,170,162))
 low=1-step(p.z+70*G[1]+40*G[2],250,1300);c=mix(c,.30*low,(86,88,66));ms=step(low*1.1+.6*j+.55*G[1]+.35*G[2],1.35,2.3);f=grain(p,77,6.);c=mix(c,.55*ms,(74,82,48));c=c*(1+.10*ms*f)[...,None];s=s+folds(p,.8*ms*f)
 z=p.z;ru=0*z # rust washed down from the liner over the lower stones
 for k,(a,q) in enumerate(((-735,60),(-440,75),(-150,50),(140,85),(430,60),(760,70))):
  t=560+.00022*a*a;l=np.clip((t+60-z)/np.array((330,480,300,520,360,300)[k],'f'),0,1);ru=np.maximum(ru,ga(x-a+14*soft(80+k,z/120,x/200),q*(.55+.35*l))*step(t+70-z,0,60)*(1-l)**.8)
 ru=ru*front*(.8+.25*G[2]+.2*G[3]);c=mix(c,.55*sat(ru),(118,82,54));r=r+.03*G[1]
 q=soil(p);q.dust=.25*q.dust;q.grime=.8*q.grime;return dirt(p,q,c,sat(np.clip(r,.4,.97)),0*r,.5+.02*H,s,grime=(52,49,43),dust=(140,136,126))
def stone(p,w):
 i=int(re.match(r'stone(\d+)',p.key)[1]);lev=np.random.default_rng(300+i).normal(0,1,2);x,d=flat(p);G=grain(p,62,60);b=cv.remap(broken(),np.float32((x+2000)/4),np.float32((p.z+100)/4),cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE);front=step(-(p.N[...,0]*.97662+p.N[...,1]*.21498),.2,.5);return wall(p,w,20,np.clip(lev,-1.6,1.6),step(b+13*G+6*grain(p,63,18),2,8)*front)
def back(p,w):
 i=int(re.match(r'stone(\d+)',p.key)[1]);lev=np.random.default_rng(300+i).normal(0,1,2);return wall(p,w,20,np.clip(lev,-1.6,1.6)-A_,.35*np.ones(p.shape,'f'))
A_=np.array((.8,0.))
def core(p,w):return wall(p,w,20,(0,0),np.ones(p.shape,'f'))
def scale(p,w,f,base,sd,deep):
 "Old rust in flakes: rounded patches of dark scale with warmer rust at their rims."
 e=f[0]+.55*f[1]+.22*f[2];la=step(e,.25,.38)+step(e,1.15,1.28);rim=ga(e-.25,.10)+ga(e-1.15,.09);bl=step(f[1]+.5*f[2]-.4*f[0],1.5,2.2);H=deep*(.55*la+.12*f[1]+.16*f[2]+.14*f[3]+.5*bl)
 b=np.array(base,'f');c=full(p,b)*(1+.05*f[1]+.06*f[2]+.07*f[3])[...,None];c=mix(c,.45*np.minimum(la,1),b*.80);c=mix(c,.30*step(la,1.3,1.8),b*1.02+8);c=mix(c,.42*rim*step(f[1]+.4*f[2],-.6,.8),(120,76,48));c=mix(c,.28*step(-e+.4*f[3],.6,1.8),(108,72,48));r=.83+.04*f[1]+.05*f[2]+.05*f[3]-.17*np.minimum(la,1);s=folds(p,H)
 if not w:return c,r,0*r,.5+.03*H,s
 p.ao=np.maximum(p.ao,.45);c=mix(c,.5*step(sat(p.crease),.2,.8),(48,34,26));low=1-step(p.z+60*f[0],500,1200);c=mix(c,.25*low,(58,46,34));q=soil(p);q.dust=.25*q.dust;q.grime=.7*q.grime;return dirt(p,q,c,sat(np.clip(r+.03*f[0],.45,.97)),0*r,.5+.03*H,s,grime=(40,31,25),dust=(122,108,92))
def iron(p,w):return scale(p,w,[grain(p,90+i,g) for i,g in enumerate((95,30,10,3.8))],(90,69,53),90,1.6)
def bar(p,w):
 "Old round iron: dark hard scale with small pits, broken open in short crusty patches of dull rust. No long grain, or it reads as wood."
 sd=100+10*(sum(map(ord,p.key.split('/')[0]))%40);W=max(float(np.ptp(p.u)),1.);t=p.u/W*245;f=[soft(sd+i,p.v/g,t/g) for i,g in enumerate((61.25,20.4,8.17,3.5))]
 e=.55*f[0]+.7*f[1]+.45*f[2]+.2*f[3];cr=step(e,.35,.6);rim=ga(e-.42,.10);pit=step(-f[2]-.7*f[3],1.2,2.);H=1.5*cr*(.6+.35*np.abs(f[2])+.3*f[3])+.18*f[3]+.14*f[2]-.9*pit*(1-cr)
 c=full(p,(82,70,62))*(1+.05*f[0]+.05*f[2]+.06*f[3])[...,None];c=mix(c,.75*cr,(110,82,64));c=mix(c,.4*cr*step(f[2]+.6*f[3],.2,1.4),(128,88,62));c=mix(c,.45*rim,(54,43,37));c=mix(c,.5*pit,(56,44,37));r=.66+.04*f[1]+.05*f[2]+.05*f[3]+.21*cr;s=folds(p,H)
 if not w:return c,r,0*r,.5+.03*H,s
 p.ao=np.maximum(p.ao,.45);c=mix(c,.5*step(sat(p.crease),.2,.8),(46,35,29));q=soil(p);q.dust=.2*q.dust;q.grime=.7*q.grime;return dirt(p,q,c,sat(np.clip(r,.4,.97)),0*r,.5+.03*H,s,grime=(42,35,30),dust=(122,110,98))
if __name__=='__main__':run(globals())
