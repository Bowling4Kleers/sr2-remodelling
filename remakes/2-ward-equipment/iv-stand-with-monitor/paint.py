"""python -X utf8 paint.py [sheet names] [clean] [worn]. IV stand with the teal monitor: worn chrome, teal rubber boot, printed film, lit dot screen, olive clamp, clear tube."""
import sys;from pathlib import Path
sys.path.insert(0,str(Path.cwd().parents[2]/'Office/Kit'))
from painter import *
BR=Path.cwd().parents[2]/'Office/Brand'
ga=lambda a,b:np.exp(-(a/b)**2)
font=lambda f,s:ImageFont.truetype(FONT+f,s)
TOPZ=1155.;PX,PY=-62.,72.;CUP=(150.,-53.)
def full(p,c):return np.broadcast_to(np.array(c,'f'),(*p.shape,3)).copy()
def spots(p,seed,mm,cover):
 g=np.random.default_rng(p.seed+seed);a=n(cv.GaussianBlur(g.standard_normal(p.shape,dtype='f'),(0,0),max(.5,mm*p.s*.35)))+.35*n(cv.GaussianBlur(g.standard_normal(p.shape,dtype='f'),(0,0),max(.5,mm*p.s*.1)));return a-np.quantile(a[::7,::7],1-cover) if a.size>400 else a-9
def stamp(p,im,W,H,u=None,v=None):
 a=np.asarray(im).astype('f');f=min(1.,p.s*1.6*W/a.shape[1]);a=cv.resize(a,None,fx=f,fy=f,interpolation=cv.INTER_AREA);u=p.u if u is None else u;v=p.v if v is None else v;return cv.remap(a,np.float32(u/W*a.shape[1]-.5),np.float32((1-v/H)*a.shape[0]-.5),cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
def chips(p,q,c,r,m,h,bias,mm=3.4,rusty=.5):
 "Paint broken off: grey primer rim, bare steel, brown where water stood, stain around it."
 ch=step(bias+.32*spots(p,11,mm,.5)-.95,0,.09);deep=step(spots(p,12,mm*.7,.6),-.2,.5)*ch;ru=step(spots(p,14,mm,.4)+rusty-.5,0,.5)*deep
 t=full(p,(150,150,146));t=mix(t,deep,(112,108,102));t=mix(t,ru,(106,62,36));c=c*(1-ch[...,None])+t*ch[...,None];r=r*(1-ch)+.6*ch;m=m+.6*ch*deep*(1-ru);h=h-.10*ch
 halo=sat(cv.GaussianBlur(ru,(0,0),2.4*p.s)*1.8-ch);return mix(c,.5*halo,(132,88,54)),r+.1*halo,m,h
def plastic(p,w,base,rough=.52,scan='Plastic012B',soilk=1.,relief=11.,k_=5):
 a=n(p.S(scan,'Roughness',5,3));c=full(p,base)*(1+.03*a)[...,None];r=rough+.03*a;m=np.zeros(p.shape,'f');h=np.full(p.shape,.5,'f')+.006*a;s=p.slope('Plastic010',k_,relief,4)
 if not w:return c,r,m,h,s
 q=soil(p);c=c*(1+.06*q.cloud)[...,None];rub=sat(p.crest*(.35+.5*q.cloud));hi=np.minimum(np.array(base)*1.4+24,215);c=mix(c,.45*rub,hi);r=r-.05*rub;k=sat(q.scr*(.4+.5*q.cloud));c=mix(c,.45*k,hi);h=h-.04*k;q.grime=q.grime*soilk;q.dust=q.dust*soilk*1.2;return dirt(p,q,c,r,m,h,s)
def label(p,im,w,base,rough=.36):
 "Printed label under a thin gloss film, scuffed, one corner lifted."
 W,H=p.t['w'],p.t['h'];face=p.key.endswith('_top');u,v=p.u,p.v;c=full(p,base);m=np.zeros(p.shape,'f');h=np.full(p.shape,.5,'f')+.002*n(p.S('Paper004','Roughness',9,9));r=np.full(p.shape,rough,'f');s=p.slope('Paper004',9,2.,95)
 if face:c=stamp(p,im,W,H)
 if w and face:
  q=soil(p);c=c*(1+.03*q.cloud)[...,None]*np.array([1.,.975,.90],'f');k=sat(p.S('Scratches003',k=9,i=3)*1.5)*sat(.35+.5*q.cloud);c=mix(c,.5*k,(166,160,146));r=r+.2*k
  e=np.minimum(np.minimum(u,W-u),np.minimum(v,H-v));k=ga(np.maximum(e,0),1.3)*sat(.4+q.film);c=mix(c,.6*k,(88,77,60));r=r+.15*k
  for cx,cy,R in((0,H,5.),(W,0,3.2)):t=step(np.hypot(u-cx,v-cy)+1.1*n(p.S('SurfaceImperfections008',k=14,i=5)),R,R-1.);c=mix(c,t,(178,170,152));r=r+.3*t;h=h-.05*t
  c=mix(c,.2*sat(q.film*q.speck),(120,108,88))
 return c,sat(r),m,h,s

LG=Path('HOME/Desktop/coding brah/PrisonNext/Library/brands/logos')
S0,C0=np.sin(np.radians(22.6)),np.cos(np.radians(22.6))
def mon(p):"Place on the monitor: right, up from its foot, out of its front.";y,z=p.y-94,p.z-1134.6;return -p.x,-y*S0+z*C0,y*C0+z*S0
def at(im,box,u,v):
 "Read a drawing that covers box=(left,low,right,high) in monitor millimetres."
 a=np.asarray(im).astype('f');h,w=a.shape[:2];x0,y0,x1,y1=box;return cv.remap(a,np.float32((u-x0)/(x1-x0)*w-.5),np.float32((y1-v)/(y1-y0)*h-.5),cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
def chrome(p,w):
 c,r,m,h,s=metal(p,w,(172,173,174),'Metal049B',5.,1.6,.20,.03,.25,0.,.5);k0=p.key.split('/')[0]
 if not w:return c,r,m,h,s
 q=soil(p);far=n(p.S('SurfaceImperfections008',k=.5,i=81));flatbar=k0.startswith('bar')
 pit=step(spots(p,3,1.5,.022)+.62*step(p.z,130,85)*sat(q.cloud*.9+.05)+.1*q.cloud-.52,0,.45)
 if k0=='pole':
  g=np.random.default_rng(12);an=np.arctan2(p.y,p.x);k=np.zeros(p.shape,'f')
  for _ in range(90):a0,z0,l=g.uniform(-3.14,3.14),g.choice([g.uniform(1010,1330),g.uniform(300,1900)],p=[.6,.4]),g.uniform(20,170);k=np.maximum(k,g.uniform(.25,1.)*ga(np.angle(np.exp(1j*(an-a0)))*16-.01*(p.z-z0),g.uniform(.2,.7))*step(np.abs(p.z-z0),l*.5,l*.2))
  c=c*(1-.22*k)[...,None];r=r+.18*k;h=h-.03*k
  for z0,t in((1036,.8),(1042,.6),(1208,.5),(1282,.9),(1290,.6),(1405,.7)):k=t*ga(p.z-z0-1.2*np.sin(an+z0),1.5)*sat(.55+.5*np.sin(2*an+z0*.3));c=c*(1-.30*k)[...,None];r=r+.25*k;h=h-.06*k # old bites of the clamp
  hand=np.exp(-((p.z-1470)/140)**2)*sat(.25+.6*q.hand+.3*q.film);c=mix(c,.20*hand,(122,114,98));r=r+.20*hand;m=m*(1-.2*hand)
  k=ga(np.angle(np.exp(1j*(an+1.57)))*16,.5);h=h+.04*k;c=c*(1-.10*k)[...,None] # weld line
  for z0,l in((520,60),(1700,90)):k=ga(p.z-z0,9)*sat(.5+q.film);c=mix(c,.45*k,(168,158,128));r=r+.3*k;m=m*(1-.6*k) # glue of old tape
 if flatbar or k0.startswith('sleeve'):
  up=sat(p.N[...,2]);L=np.maximum(np.abs(p.x),np.abs(p.y));g=np.random.default_rng(p.seed+3);k=np.zeros(p.shape,'f')
  if flatbar:
   for _ in range(30):x0,y0,a,l,b=g.uniform(-265,265),g.uniform(-24,24),g.normal(.2,.8),g.uniform(12,70),g.uniform(.5,2.2);A_,B_=(p.x,p.y) if 'top' in k0 else (p.y,-p.x);u=(A_-x0)*np.cos(a)+(B_-y0)*np.sin(a);v=-(A_-x0)*np.sin(a)+(B_-y0)*np.cos(a);k=np.maximum(k,g.uniform(.3,1)*ga(v,b)*step(np.abs(u),l*.5,l*.15)*sat(.3+.9*q.film))
   c=mix(c,.72*k*up,(44,42,40));m=m*(1-.7*k*up);r=r+.25*k*up
  d=ga(np.hypot(p.x,p.y)-25,7)*up if flatbar else step(p.z,102,88);nut=sum(ga(np.hypot(p.x-x,p.y-y)-10,3.5) for x,y in((250,0),(-250,0),(0,250),(0,-250))) if flatbar else 0;ru=sat(d+nut)*sat(.3+.45*q.cloud+.5*q.film);c=mix(c,.8*ru,(118,72,40));m=m*(1-.85*ru);r=r+.4*ru;h=h+.02*ru
  sp=step(spots(p,8,3.6,.03),0,.3)*(up if flatbar else step(p.z,190,90));c=mix(c,.5*sp,(198,196,186));r=r+.3*sp;m=m*(1-.5*sp) # mop splashes
 if k0.startswith('hook'):k=np.exp(-((np.abs(p.x)-172)/26)**2)*step(p.z,1884,1872)*sat(.5+.4*q.cloud);r=r-.06*k;c=c*(1-.12*k)[...,None];k=ga(np.abs(p.x)-17,3)*sat(.3+.6*q.film);c=mix(c,.7*k,(112,70,40));m=m*(1-.7*k);r=r+.35*k
 c=mix(c,.8*pit,(86,58,40));m=m*(1-.85*pit);r=r+.4*pit;h=h-.05*pit;f=sat(q.film*.8+.4*q.hand);c=mix(c,.12*f,(130,124,112));r=r+.10*f;return c,sat(r),m,h,s
def zinc(p,w):return metal(p,w,(164,164,159),'Metal041A',5.,2.4,.40,.06,.5,1.1,.8)
def bright(p,w):
 "Bright zinc of the caster forks: still shiny, dull film, a little rust only round the axle and along the cut edges."
 c,r,m,h,s=metal(p,w,(206,208,208),'Metal049B',5.,2.,.22,.025,.10,.12,.3)
 if w:
  q=soil(p);R,v,an=wheel(p);k=sat(.25+.5*q.film+.3*q.cloud);c=mix(c,.22*k,(122,116,104));r=r+.10*k;k=sat(.9*ga(R-9.5,2.6)*(p.z<40)+.5*p.crease)*sat(.2+.6*q.film+.3*q.cloud);c=mix(c,.6*k,(112,74,46));m=m*(1-.6*k);r=r+.2*k
 return c,sat(r),sat(m),h,s
def thread_zinc(p,w):
 c,r,m,h,s=zinc(p,w);a=p.y;t=np.abs(((a/1.6)%1)-.5)*2;h=h+.22*(t-.5);c=c*(1-.28*step(t,.35,.1))[...,None]
 if w:q=soil(p);k=sat(.4+q.film)*step(t,.6,.2);c=mix(c,.6*k,(48,42,34));r=r+.1*k
 return c,sat(r),m,h,s
AXLE=[(250,0,10),(0,250,-22),(-250,0,184),(0,-250,31)]
def wheel(p):
 "Which caster, distance from its axle, place across the wheel."
 i=int(np.argmin([np.hypot(p.x.mean()-a,p.y.mean()-b) for a,b,_ in AXLE]));X,Y,t=AXLE[i];t=np.radians(t);u=(p.x-X)*np.cos(t)+(p.y-Y)*np.sin(t)+23;return np.hypot(u,p.z-25),-(p.x-X)*np.sin(t)+(p.y-Y)*np.cos(t),np.arctan2(p.z-25,u)
def tread(p,w):
 "Gray rubber tire: dull where it rolls, small flat cuts, dust pressed in."
 a=n(p.S('Rubber004','Roughness',7,3));c=full(p,(92,91,93))*(1+.02*a)[...,None];r=.66+.04*a;m=np.zeros(p.shape,'f');h=.5+.01*a;s=p.slope('Rubber004',8,9.,4)
 if not w:return c,r,m,h.astype('f'),s
 q=soil(p);R,v,an=wheel(p);T=step(R,23.6,24.8);c=c*(1+.05*q.cloud)[...,None];k=T*sat(.55+.4*q.film+.2*q.cloud);c=mix(c,.42*k,(122,115,103));r=r+.1*k;s=s*(1-.35*T)[...,None]
 g=step(spots(p,6,1.5,.03),0,.4)*T;c=mix(c,.7*g,(60,57,53));h=h-.10*g;k=(1-T)*sat(.35+.6*q.film);c=mix(c,.38*k,(118,110,96));r=r+.08*k;k=ga(R-19.6,.9)*sat(.5+q.film);c=mix(c,.55*k,(58,53,46));return c,sat(r),m,h.astype('f'),s
def hub(p,w):
 "Pale gray wheel body, hair and oily dirt round the axle."
 a=n(p.S('Plastic013B','Roughness',5,3));c=full(p,(150,154,157))*(1+.02*a)[...,None];r=.5+.03*a;m=np.zeros(p.shape,'f');h=.5+.006*a;s=p.slope('Plastic010',6,8.5,4)
 if not w:return c,r,m,h.astype('f'),s
 q=soil(p);R,v,an=wheel(p);k=sat(1.2*step(R,12,7.4)+.7*ga(R-16.6,1.6))*sat(.5+.6*q.film+.3*q.cloud);c=mix(c,.7*k,(72,65,56));r=r+.18*k;b=np.sin(R*7+1.7*np.sin(an*3))*step(R,11.5,8.5);c=c*(1-.14*sat(b))[...,None];h=h+.03*b;k=sat(.3+.4*q.film);c=mix(c,.35*k,(120,112,98));k=sat(p.crest*(.4+.5*q.cloud));c=mix(c,.4*k,(184,186,184));return c,sat(r),m,h.astype('f'),s
def enamel(p,w):
 "Gray enamel on the flat legs with a faint hammered skin: shoe rubber on top, chips along the edges, rust at the welds and nuts."
 a=n(p.S('PaintedMetal010','Roughness',5,61));b=n(cv.GaussianBlur(np.random.default_rng(p.seed).standard_normal(p.shape,dtype='f'),(0,0),.6*p.s));c=full(p,(120,116,117))*(1+.016*a+.02*b)[...,None];r=.40+.03*a;m=np.zeros(p.shape,'f');h=(.5+.03*b).astype('f');s=.6*p.slope('Plastic010',4,8.,64)
 if not w:return c,r,m,h,s
 q=soil(p);top=p.key.startswith('bar_top');A_,B_=(p.x,p.y) if top else (p.y,-p.x);up=sat(p.N[...,2]);far=n(p.S('SurfaceImperfections008',k=.5,i=81));c=c*(1+.04*q.cloud+.05*far)[...,None]
 g=np.random.default_rng(p.seed+3);k=np.zeros(p.shape,'f')
 for _ in range(34):x0,y0,an,l,bb=g.uniform(-270,270),g.uniform(-24,24),g.normal(.2,.8),g.uniform(12,70),g.uniform(.5,2.2);u=(A_-x0)*np.cos(an)+(B_-y0)*np.sin(an);v=-(A_-x0)*np.sin(an)+(B_-y0)*np.cos(an);k=np.maximum(k,g.uniform(.3,1)*ga(v,bb)*step(np.abs(u),l*.5,l*.15)*sat(.3+.9*q.film))
 c=mix(c,.7*k*up,(46,44,42));r=r+.08*k*up;sr=sat(p.S('Scratches003',k=2,i=66)*1.5)*sat(.3+.5*q.cloud);c=mix(c,.45*sr,(158,155,150));h=h-.03*sr
 d=ga(np.hypot(p.x,p.y)-25,7) if top else np.exp(-np.maximum(0,np.abs(A_)-25)/8);nut=sum(ga(np.hypot(A_-x,B_)-9.5,3.6) for x in(-250,250));ru=sat(d+nut)*sat(.3+.4*q.cloud+.5*q.film)*up;c=mix(c,.75*ru,(116,72,42));r=r+.25*ru
 dirty=up*sat(.35+.5*q.film+.3*far);c=mix(c,.34*dirty,(84,76,66));r=r+.10*dirty
 c,r,m,h=chips(p,q,c,r,m,h,1.35*p.crest*(.5+.45*q.cloud)+.35*step(np.abs(A_),240,275)+.05,4.,.7);return dirt(p,q,c,sat(r),m,h,s)
def rubber(p,w):return plastic(p,w,(46,45,44),.74,'Rubber004',1.,9.)
def black(p,w):
 c,r,m,h,s=plastic(p,w,(43,43,42),.55,relief=12.)
 if p.key.startswith('knob'):
  R=np.hypot(p.x,p.z-1095.5);f=step(R,18.4,17.6)*(p.N[...,1]<-.6);g=n(cv.GaussianBlur(np.random.default_rng(7).standard_normal(p.shape,dtype='f'),(0,0),.42*p.s));h=h+.07*g*f;c=c*(1+.10*g*f)[...,None] # grained cap as on the photographed knob
  if w:q=soil(p);k=sat(p.crest*(.6+.5*q.cloud));c=mix(c,.55*k,(128,124,116));sh=step(R,17,21)*sat(.4+.4*q.cloud);r=r-.16*sh;k=f*sat(.25+q.film*.8);c=mix(c,.38*k,(110,102,88))
 return c,sat(r),m,h,s
def olive(p,w):
 "Olive machine paint over milled aluminium."
 a=n(p.S('PaintedMetal014','Roughness',6,61));c=full(p,(112,112,82))*(1+.02*a+.02*n(p.S('Metal041A','Color',5,62)))[...,None];r=.50+.04*a;m=np.zeros(p.shape,'f');h=np.full(p.shape,.5,'f')+.006*a;s=1.4*p.slope('PaintedMetal014',7,8.,64);k0=p.key.split('/')[0]
 inner=(np.hypot(p.x,p.y)<18.2)|((p.x<0)&(np.abs(p.y)<17.2)&(np.abs(p.N[...,1])>.8)) if k0=='block' else np.zeros(p.shape,bool)
 saw=np.sin(p.z*4.2+.5*np.sin(p.x*.3));h=h+.03*saw*inner;c=c*(1+.05*saw*inner)[...,None]
 if not w:return c,r,m,h,s
 q=soil(p);c=c*(1+.05*q.cloud)[...,None];edge=0.
 if k0=='plate':edge=.55*step(p.y,-70,-75)+.35*step(np.abs(p.x),30,32)*(p.N[...,2]>-.5)
 c0=c;ch=step(1.35*p.crest*(.5+.45*q.cloud)+edge*sat(.6+.6*q.cloud)+.9*inner*(p.y<0)*sat(.2+.5*q.cloud)+.32*spots(p,11,3.,.5)-.92,0,.1);ch=np.maximum(ch,step(spots(p,15,2.6,.005),0,.35));t=mix(full(p,(150,150,142)),step(spots(p,12,2.,.6),-.2,.5),(128,130,130));c=c*(1-ch[...,None])+t*ch[...,None];r=r*(1-ch)+.42*ch;m=.85*ch;h=h-.09*ch
 k=marks(p,31,16,10,60,.4,1.8);c=mix(c,.55*k,(158,157,136));r=r+.06*k
 ring_=ga(np.hypot(p.x,p.z-1095.5)-14,5)*(p.N[...,1]<-.6)*sat(.5+.4*q.cloud);c=mix(c,.6*ring_,(150,150,142));m=m+.5*ring_;r=r-.1*ring_ # knob rubs here
 k=sat(np.exp(-np.maximum(np.hypot(p.x,p.y)-17.5,0)/4)*(p.N[...,2]>.5)+.5*p.crease)*sat(.4+q.film);c=mix(c,.7*k,(58,48,36));r=r+.15*k
 if k0=='tab': # black where the screw and the foot of the monitor work on the sheet
  u_,v_,d_=mon(p);k=np.exp(-np.maximum(np.hypot(u_,v_-31)-7,0)/2.5)*(d_<-8)*sat(.5+q.film);c=mix(c,.6*k,(66,62,48));r=r+.1*k;k=(d_>-8)*sat(.3+.6*q.film+.3*q.cloud);c=mix(c,.3*k,(84,80,62))
 return dirt(p,q,c,sat(r),sat(m),h,s)
def marks(p,seed,n_,L0,L1,b0,b1,tilt=.4):
 L,S=max(p.t['w'],p.t['h']),min(p.t['w'],p.t['h']);u,v=(p.u,p.v) if p.t['w']>=p.t['h'] else (p.v,p.u);g=np.random.default_rng(p.seed+seed);k=np.zeros(p.shape,'f')
 for _ in range(n_):x0,y0,l,b,sl,t=g.uniform(0,L),g.uniform(0,S),g.uniform(L0,L1),g.uniform(b0,b1),g.normal(0,tilt),g.uniform(.35,1.);a=(u-x0)*np.cos(sl)+(v-y0)*np.sin(sl);d=-(u-x0)*np.sin(sl)+(v-y0)*np.cos(sl);k=np.maximum(k,t*ga(d,b)*step(np.abs(a),l*.5,l*.2))
 return k*sat(.4+.35*n(p.S('SurfaceImperfections008',k=2.4,i=seed)))
def boot(p,w):
 "Pale teal rubber skin: greasy where hands hold it, black in the folds, nicked at the foot."
 a=n(p.S('Rubber004','Roughness',4,3));b=n(p.S('Rubber004','Color',4,3));c=full(p,(142,172,176))*(1+.012*a+.012*b)[...,None];r=.62+.04*a;m=np.zeros(p.shape,'f');h=np.full(p.shape,.5,'f')+.01*a;s=1.*p.slope('Rubber004',5,9.5,4);u,v,d=mon(p);k0=p.key.split('/')[0]
 if k0=='slab': # two shallow grooves down the sides of the face, and the parting line of the mould
  x=np.abs(u);e=x-(56.5+(v-60)*.098);k=ga(e,1.3)*step(np.abs(v-126),44,40)*(p.N@np.array([0,C0,S0],'f')>.6);h=h-.10*k;c=c*(1-.14*k)[...,None]
 k=ga(d-15.8,.22)*(k0=='slab');h=h+.05*k;c=c*(1+.03*k)[...,None]
 if not w:return c,r,m,h,s
 q=soil(p);far=n(p.S('SurfaceImperfections008',k=.7,i=81));c=c*(1+.035*q.cloud+.03*far)[...,None];c=c*(1-np.array([-.01,.012,.045],'f')*sat(.5+.5*far)[...,None])
 sides=step(np.abs(u),52,66)*np.exp(-((v-125)/46)**2)*(k0=='slab');hold=sat(sides*(.55+.5*q.hand+.3*q.film));c=mix(c,.42*hold,(92,104,98));r=r-.18*hold;s=s*(1-.65*hold)[...,None]
 if k0=='slab':
  U=np.maximum(np.maximum(np.abs(u)-(51.4+(v-58)*.0905),v-(189.8-np.abs(u)*.199)),58-v);k=ga(np.abs(U)-.2,2.2)*(d>24)*sat(.45+q.film);c=mix(c,.62*k,(74,72,62));r=r+.1*k
 k=sat(1.5*p.crease+1.3*sat(.86-p.ao))*sat(.4+.8*q.film);c=mix(c,.60*k,(76,72,60));r=r+.1*k
 if k0=='foot':
  k=marks(p,31,26,6,40,.4,2.2,.7);c=mix(c,.55*k,(58,60,60));cut=step(spots(p,9,2.6,.006)+.5*p.crest-.2,0,.25);c=mix(c,.8*cut,(82,96,96));h=h-.16*cut
  k=np.exp(-((u-10)/34)**2)*step(np.abs(v-36),22,8)*(d>26)*sat(.3+.7*q.hand);c=mix(c,.26*k,(98,100,88));r=r-.10*k
 rub=sat(p.crest*(.35+.5*q.cloud));c=mix(c,.40*rub,(178,196,196));r=r-.08*rub
 k=ga(v-150-.28*(d-14)+.8*np.sin(d*.9),.35)*(np.abs(d-14)<7)*(u>60);c=mix(c,.85*k,(38,52,120)) # slip of a ballpoint
 k=step(spots(p,17,3.2,.010),0,.35);c=mix(c,.35*k,(112,86,60))
 return dirt(p,q,c,sat(r),m,h,s)
FF=lambda f,k:ImageFont.truetype(FONT+f,k)
def heart(d,x,y,s,col,k):d.line([(x+s*a*k,y-s*b*k) for a,b in((0,-1),(-.9,.05),(-.95,.6),(-.5,.9),(0,.45),(.5,.9),(.95,.6),(.9,.05),(0,-1))],fill=col,width=max(1,int(.28*k)),joint='curve')
def bell(d,x,y,s,col,k,wd=.3):
 P=[(-1,-.7),(-.62,-.35),(-.6,.35),(-.3,.85),(0,.95),(.3,.85),(.6,.35),(.62,-.35),(1,-.7),(-1,-.7)];d.line([(x+a*s*k,y-b*s*k) for a,b in P],fill=col,width=int(wd*k),joint='curve');d.arc((x-.3*s*k,y+.55*s*k,x+.3*s*k,y+1.05*s*k),0,180,fill=col,width=int(wd*k))
@lru_cache(2)
def plate_art():
 k=26;x0,y0,x1,y1=BX=(-66,54,66,194);im=Image.new('RGB',(int((x1-x0)*k),int((y1-y0)*k)),(138,168,166));d=ImageDraw.Draw(im);X=lambda u:(u-x0)*k;Y=lambda v:(y1-v)*k
 F=[(-44,171),(-36,176.6),(-18,180.2),(0,181.4)] ;F=[(-44,104),(-46,162),(-41,172),(-22,186.2),(0,189),(22,186.2),(41,172),(46,162),(44,104),(38,98),(-38,98)]
 d.polygon([(X(a),Y(b)) for a,b in F],fill=(104,143,141));d.line([(X(a),Y(b)) for a,b in F+F[:1]],fill=(166,192,189),width=int(.3*k),joint='curve')
 ink=(40,56,78);wh=(222,226,220);t=lambda s,u,v,h,f='arialbd.ttf',c=ink:d.text((X(u),Y(v)),s,font=FF(f,int(h*1.39*k)),fill=c,anchor='mm')
 t('ETCO2',-37.4,150,1.75);bell(d,X(-33.4),Y(159.6),1.5,ink,k,.26);t('RPM',-37.2,125,1.75);d.line([(X(-37.2+1.55*i),Y(121.05+1.55*j)) for i,j in((-.3,-.95),(-.34,.05),(-.2,.3),(0,.38),(.2,.3),(.34,.05),(.3,-.95),(.85,-.9),(1.,-.35),(.95,.25),(.7,.72),(.3,.95),(.08,.9),(0,.7),(-.08,.9),(-.3,.95),(-.7,.72),(-.95,.25),(-1.,-.35),(-.85,-.9),(-.3,-.95),(-.34,.05))],fill=ink,width=int(.26*k),joint='curve') # lungs, as on the photographed film
 t('%SPO2',37.6,150,1.75);t('BPM',37.4,125,1.75);heart(d,X(37.4),Y(121),1.5,ink,k)
 x,y=X(37.2),Y(134.6);d.line((x-1.9*k,y,x-.8*k,y),fill=ink,width=int(.26*k));d.pieslice((x-1.*k,y-.95*k,x+.9*k,y+.95*k),90,270,fill=ink);d.rectangle((x-.1*k,y-.95*k,x+.3*k,y+.95*k),fill=ink);d.line((x+.3*k,y-.5*k,x+1.2*k,y-.5*k),fill=ink,width=int(.26*k));d.line((x+.3*k,y+.5*k,x+1.2*k,y+.5*k),fill=ink,width=int(.26*k))
 t('CAPNOGRAPH / OXIMETER',0,102.4,2.4,'arialbd.ttf',wh);return im,BX
def plate(p,w):
 im,BX=plate_art();u,v,d=mon(p);a=n(p.S('Plastic010','Roughness',6,3));c=at(im,BX,u,v)*(1+.012*a)[...,None];r=.36+.03*a;m=np.zeros(p.shape,'f');h=np.full(p.shape,.5,'f')+.004*a;s=.5*p.slope('Plastic010',6,7.,4)
 if p.key.endswith('_floor') or p.key.endswith('bar'):c=full(p,(96,133,132))*(1+.012*a)[...,None]
 if not w:return c,r,m,h,s
 q=soil(p);c=c*(1+.03*q.cloud)[...,None]*np.array([1.,.99,.955],'f');worn=sat(ga(u-20,14)*ga(v-102.4,1.6)*sat(.5+.7*q.cloud));c=mix(c,.8*worn,(110,143,140)) # last letters rubbed
 k=sat(p.S('Scratches003',k=5,i=6)*1.5)*sat(.3+.6*q.cloud+.5*ga(v-90,16));c=mix(c,.5*k,(188,200,196));r=r+.12*k;h=h-.03*k
 grease=np.exp(-((v-92)/22)**2)*sat(.3+.7*q.hand+.4*q.film);r=r+.20*grease;c=mix(c,.24*grease,(120,122,102))
 fr=np.maximum(np.abs(u)-30,np.abs(v-143)-35);k=np.exp(-np.maximum(fr,0)/1.3)*sat(.5+q.film);c=mix(c,.6*k,(66,68,60));r=r+.2*k
 bar=np.maximum(np.abs(u)-24.5,0);bd=np.abs(np.hypot(bar,v-85)-9);k=ga(bd,1.)*sat(.5+q.film);c=mix(c,.55*k,(62,64,56))
 k=sat(1.3*sat(.9-p.ao)+.6*p.crease)*sat(.4+q.film);c=mix(c,.6*k,(78,74,60));r=r+.12*k
 li=step(np.hypot(u-50,v-60)+1.3*n(p.S('SurfaceImperfections008',k=9,i=5)),7,5.5);c=mix(c,.45*li,(168,184,178));r=r+.2*li # corner of the film come loose, dust below
 return c,sat(r),m,h,s
def bar_floor(p,w):return plate(p,w)
def lilac(p,w):
 c,r,m,h,s=plastic(p,w,(122,118,130),.48,relief=8.)
 if w:q=soil(p);u,v,d=mon(p);k=step(v,113,109)*sat(.4+q.film);c=mix(c,.5*k,(92,84,74));k=sat(p.crest*(.5+.5*q.cloud));c=mix(c,.45*k,(164,160,166))
 g=ga(np.maximum(np.maximum(np.abs(mon(p)[0])-23.5,np.abs(mon(p)[1]-143)-27.5),0),1.6)*(mon(p)[2]<28.2);return c,sat(r),m,h,s,None,g[...,None]*np.array([10,30,14],'f')
@lru_cache(2)
def screen_art():
 W,H=134,157;im=Image.new('L',(W,H),0);d=ImageDraw.Draw(im);d.fontmode='1';t=lambda s,x,y,z,f='arialbd.ttf',a='la':d.text((x,y),s,font=FF(f,z),fill=255,anchor=a)
 t('34',12,2,34);t('98',74,2,34);t('mmHg',30,37,10);t('50',2,48,9,'arial.ttf');t('25',2,68,9,'arial.ttf');t('0',7,87,9,'arial.ttf')
 for x in(57,119):d.line((x-4,6,x+2,6),fill=255);d.line((x-1,6,x-1,11),fill=255);d.line((x-4,31,x+2,31),fill=255);d.line((x-1,26,x-1,31),fill=255)
 for s in(-1,1):d.ellipse((17+s*4-3,38,17+s*4+3,48),outline=255)
 d.line((17,35,17,42),fill=255)
 P=[];x=16
 for w_,hh in((30,30),(29,33),(31,28),(24,31)):P+=[(x,92),(x+5,92),(x+8,92-hh+5),(x+11,92-hh+2),(x+w_-9,92-hh),(x+w_-7,92-hh+3),(x+w_-4,90)];x+=w_
 P=[(a,b) for a,b in P if a<131];d.line(P,fill=255,width=2);d.line((15,96,131,96),fill=110)
 for x in range(16,132,8):d.point((x,98),fill=255)
 t('10',26,101,32);t('80',76,101,32);d.line((0,138,133,138),fill=255);t('Resp',4,142,10,'arial.ttf');d.rectangle((104,143,122,152),outline=255);d.rectangle((123,146,125,149),fill=255);d.rectangle((106,145,115,150),fill=255);return np.asarray(im).astype('f')/255
def screen(p,w):
 a=screen_art();H,W=a.shape;u,v,_=mon(p);x,y=(u/47+.5)*W,(.5-(v-143)/55)*H;i,j=np.clip(x.astype(int),0,W-1),np.clip(y.astype(int),0,H-1);on=a[j,i];fx,fy=np.abs(x%1-.5),np.abs(y%1-.5);cell=1-.75*step(np.maximum(fx,fy),.36,.5) if p.s>5 else 1.
 on=on*(1-.55*(i==121));on=np.maximum(on,.05);sh=.55*ga(np.maximum(0,170.6-v),1.6)
 e=np.array([20,44,29],'f')+(np.array([70,190,95],'f')-np.array([20,44,29],'f'))*(on*cell)[...,None];e=e*(1-sh)[...,None];blur=cv.GaussianBlur(on.astype('f'),(0,0),1.4*p.s*.35);e=e+blur[...,None]*np.array([7,20,10],'f')
 c=full(p,(26,30,28));r=np.full(p.shape,.14,'f');m=np.zeros(p.shape,'f');h=np.full(p.shape,.5,'f');s=p.S('Plastic010','Normal',9,3)*0
 if w:
  q=soil(p);f=sat(q.hand*.8+.3*q.film);r=r+.22*f;c=mix(c,.20*f,(120,118,106));du=ga(np.minimum(np.abs(v-170),30),1.6)*sat(.4+q.speck);c=mix(c,.4*du,(120,114,100));r=r+.3*du
  k=ga((u+14)*.5+(v-122)*.866,.16)*step(np.abs((u+14)*.866-(v-122)*.5),6,4);c=mix(c,.7*k,(130,138,132));r=r+.3*k;e=e*(1-.12*f-.35*du-.3*k)[...,None]
 return c,sat(r),m,h,s,None,e
def lens(p,w):
 c,r,m,h,s=plastic(p,0,(30,20,26),.16,relief=1.)
 if w:q=soil(p);k=sat(.3+q.film);c=mix(c,.35*k,(104,96,84));r=r+.35*k
 return c,sat(r),m,h,s
def case(p,w):
 c,r,m,h,s=plastic(p,0,(202,199,188),.52,'Plastic013B',1.,8.)
 if w:q=soil(p);c=c*(1-sat(.45+.35*q.cloud)[...,None]*np.array([.02,.06,.17],'f'));k=sat(1.3*sat(.92-p.ao)+.35*q.film);c=mix(c,.55*k,(104,92,72));r=r+.1*k;k=sat(q.scr*(.5+.5*q.cloud));c=mix(c,.5*k,(150,140,120));h=h-.04*k
 return c,sat(r),m,h,s
def case_dark(p,w):return dark(p,w)
def grip(p,w):
 c,r,m,h,s=plastic(p,0,(196,195,188),.56,'Plastic012B',1.,5.);v=mon(p)[1]
 if w:q=soil(p);c=c*(1-sat(.5+.3*q.cloud)[...,None]*np.array([.02,.045,.11],'f'));k=sat(1.1*sat(.9-p.ao)+.3*q.film);c=mix(c,.42*k,(112,102,84));r=r+.1*k
 t=((v-20)/11.6)%1;g=ga(np.minimum(t,1-t)*11.6,.7);h=h-.22*g;c=c*(1-.25*g)[...,None]
 if w:c=mix(c,.6*g,(92,78,58))
 return c,r,m,h,s
def jack(p,w):return dark(p,w)
def key(name):
 def f(p,w):
  c,r,m,h,s=plastic(p,0,(123,142,148) if name in('power','wave','bell') else (74,98,122),.5,'Rubber004' if name in('power','wave','bell') else 'Plastic010',1.,6.);W,H=p.t['w'],p.t['h'];u,v,_=mon(p);cu,cv_={'power':(-22,85),'wave':(0,85),'bell':(22,85),'menu':(-15,181.3),'up':(1,182.6),'down':(17,180.9)}[name];x,y=u-cu,v-cv_
  k=60;im=Image.new('L',(14*k,14*k),0);d=ImageDraw.Draw(im);o=7*k;L=lambda P,wd=.45:d.line([(o+a*k,o-b*k) for a,b in P],fill=255,width=int(wd*k),joint='curve')
  if name=='power':d.ellipse((o-4.3*k,o-3.4*k,o-1.1*k,o-.2*k),outline=255,width=int(.42*k));d.ellipse((o-3.*k,o-2.1*k,o-2.4*k,o-1.5*k),fill=255);L([(-2.2,-3.2),(2.2,3.2)]);d.ellipse((o+1.1*k,o+.2*k,o+4.3*k,o+3.4*k),outline=255,width=int(.42*k))
  if name=='wave':
   L([(-4+.1*i,2.1+1.1*np.sin(i*.1*2.6)) for i in range(81)],.42)
   for i in range(8):L([(-3.8+i*1.08,.1),(-3.8+i*1.08,-3.4)],.4)
   L([(-4.1,.2),(4.1,.2)],.36)
  if name=='bell':d.ellipse((o-4.2*k,o-4.2*k,o+4.2*k,o+4.2*k),outline=255,width=int(.45*k));bell(d,o,o,2.2,255,k,.42);L([(-3.,-3.),(3.,3.)])
  if name=='menu':d.rounded_rectangle((o-4.1*k,o-1.7*k,o-1.5*k,o+.5*k),int(.4*k),outline=255,width=int(.3*k));L([(-3.6,.6),(-2.,.6)],.6);L([(-.9,-1.7),(.7,1.7)],.32);L([(1.2,0),(3.1,0)],.32);L([(2.4,.7),(3.1,0),(2.4,-.7)],.32);L([(3.2,1.3),(4.,1.3),(4.,-1.3),(3.2,-1.3)],.32)
  if name=='up':L([(-1.9,-.9),(0,1.),(1.9,-.9)],.45)
  if name=='down':L([(-1.9,.9),(0,-1.),(1.9,.9)],.45)
  a=np.asarray(im).astype('f')/255;f_=min(1.,p.s*1.6/k);a=cv.resize(a,None,fx=f_,fy=f_,interpolation=cv.INTER_AREA);N_=a.shape[0];pr=cv.remap(a,np.float32((x/14+.5)*N_-.5),np.float32((.5-y/14)*N_-.5),cv.INTER_LINEAR)*(p.N@np.array([0,C0,S0],'f')>.5)
  if w:
   q=soil(p);wear=.9*(name=='power')*sat(.55+.9*q.cloud)+.25*sat(q.cloud);pr=pr*(1-sat(wear));d_=np.hypot(x,y);shine=ga(d_,4.2)*sat(.6+.3*q.cloud);r=r-.16*shine;s=s*(1-.6*shine)[...,None]
   k_=sat(1.6*sat(.93-p.ao)+.3*q.film);c=mix(c,.55*k_,(74,70,58));r=r+.1*k_;c=mix(c,.25*shine,(104,118,118))
  return mix(c,.92*pr,(214,218,212)),sat(r),m,h,s
 return f
key_power,key_wave,key_bell,key_menu,key_up,key_down=[key(k) for k in('power','wave','bell','menu','up','down')]
def lamp(col,lit_):
 def f(p,w):
  c=full(p,col);r=np.full(p.shape,.24,'f');z=np.zeros(p.shape,'f');e=np.zeros((*p.shape,3),'f')
  if lit_:e=e+np.array(lit_,'f')*(.35+.65*sat(p.N@np.array([0,C0,S0],'f')))[...,None]
  if w:q=soil(p);k=sat(1.4*sat(.9-p.ao)+.3*q.film);c=mix(c,.45*k,(90,82,68));r=r+.2*k;e=e*(1-.3*k)[...,None]
  return c,sat(r),z,z+.5+.001*n(p.S('Plastic010','Roughness',6,3)),p.slope('Plastic010',6,1.,4),None,e
 return f
lamp_red,lamp_green,lamp_amber=lamp((104,44,38),None),lamp((96,150,96),(90,200,90)),lamp((128,102,44),None)
def right(p):"Sticker directions: across to the viewer's right, up away from the viewer.";u,v,d=mon(p);return u,d
def flatlabel(p,im,w,base,u0,d0,W,H,rough=.34):
 u,d=right(p);x,y=u-u0+W/2,-(d-d0)+H/2;c=stamp(p,im,W,H,x,y);m=np.zeros(p.shape,'f');h=np.full(p.shape,.5,'f')+.002*n(p.S('Paper004','Roughness',9,9));r=np.full(p.shape,rough,'f');s=p.slope('Paper004',9,2.,95)
 if w:q=soil(p);c=c*(1+.03*q.cloud)[...,None]*np.array([1.,.975,.90],'f');k=sat(p.S('Scratches003',k=7,i=3)*1.5)*sat(.35+.5*q.cloud);c=mix(c,.55*k,(158,158,146));r=r+.2*k;e=np.minimum(np.minimum(x,W-x),np.minimum(y,H-y));k=ga(np.maximum(e,0),.9)*sat(.4+q.film);c=mix(c,.6*k,(88,80,64));c=mix(c,.3*sat(q.film*q.speck+.3*q.hand),(116,106,88));r=r+.12*k
 return c,sat(r),m,h,s
def badge(p,w):
 k=40;W,H=36,6.4;im=Image.new('RGB',(int(W*k),int(H*k)),(142,172,176));d=ImageDraw.Draw(im);d.ellipse((4,4,W*k-5,H*k-5),fill=(212,211,202));a=Image.open(LG/'blue2-science-technology.png').convert('RGB');hh=int(4.9*k);a=a.crop((2,2,172,62)).resize((int(hh*170/60),hh),Image.LANCZOS);im.paste(a,((im.width-a.width)//2,(im.height-hh)//2));return flatlabel(p,im,w,(212,211,202),-4,18.9,W,H,.28)
def warning(p,w):
 k=60;W,H=96,5.4;im=Image.new('RGB',(int(W*k),int(H*k)),(206,206,198));d=ImageDraw.Draw(im)
 for i,t in enumerate(('REMOVE PROTECTIVE BOOT TO VIEW ADDITIONAL LABELING.','FEDERAL (USA) LAW RESTRICTS THIS DEVICE TO SALE BY OR ON THE ORDER OF A PHYSICIAN.',"WARNING - DO NOT USE IN MRI'S.    DANGER - EXPLOSION RISK IF USED WITH FLAMMABLE ANESTHETICS")):d.text((W*k/2,(1.05+i*1.65)*k),t,font=FF('arialbd.ttf',int(1.42*k)),fill=(34,34,36),anchor='mm')
 return flatlabel(p,im,w,(206,206,198),0,12.8,W,H)
def serial(p,w):
 k=60;W,H=18,6.4;im=Image.new('RGB',(int(W*k),int(H*k)),(208,208,200));d=ImageDraw.Draw(im);t=lambda s,x,y,h:d.text((x*k,y*k),s,font=FF('arialbd.ttf',int(h*1.39*k)),fill=(30,30,32),anchor='lm');t('8400',.8,1.1,1.);t('SN 0412207',5.2,1.1,.95);t('2004-12',.8,5.5,.85);g=np.random.default_rng(3);x=.8
 while x<16.8:b=g.choice([.12,.2,.3]);d.rectangle((x*k,1.9*k,(x+b)*k,4.7*k),fill=(30,30,32));x+=b+g.choice([.14,.24,.32])
 return flatlabel(p,im,w,(208,208,200),34,18.9,W,H)
def guide(p,w):
 k=40;W,H=94,10.4;im=Image.new('RGB',(int(W*k),int(H*k)),(208,208,200));d=ImageDraw.Draw(im);t=lambda s,x,y,h,f='arial.ttf':d.text((x*k,y*k),s,font=FF(f,int(h*1.39*k)),fill=(30,30,34),anchor='lm')
 t('User Quick Reference Guide',6.,1.5,1.35,'arialbd.ttf');t("See Operator's Manual",58,1.5,1.35,'arialbd.ttf');d.polygon([(55*k,2.3*k),(57*k,2.3*k),(56*k,.6*k)],outline=(30,30,34),width=6)
 for x,L in((1.5,('Press to turn monitor on and off.','Press to display the menu or activate a function.','Press to switch between waveforms and trends or to exit a menu.')),(55,('Press once for 2-minute alarm silence. Press and','hold for 3 seconds for indefinite silence.','Press to scroll through menu functions.'))):
  for i,s in enumerate(L):t(s,x+2.4,3.9+i*2.2,1.05)
 d.ellipse((1.6*k,3.4*k,2.6*k,4.4*k),outline=(30,30,34),width=5);d.line([(1.5*k,6.6*k),(2.9*k,5.6*k)],fill=(30,30,34),width=5);d.line([((1.5+.1*i)*k,(8.3+.4*np.sin(i))*k) for i in range(15)],fill=(30,30,34),width=5);d.ellipse((55.1*k,3.4*k,56.3*k,4.6*k),outline=(30,30,34),width=5);d.line([(55.1*k,8.6*k),(55.7*k,7.9*k),(56.3*k,8.6*k)],fill=(30,30,34),width=5)
 return label(p,im,w,(206,206,198),.3)
def cable_k(base,rough,scan='Plastic013B'):
 def f(p,w):
  c,r,m,h,s=plastic(p,0,base,rough,scan,1.,5.)
  if w:q=soil(p);k=sat(.3*q.film+.35*q.hand+1.2*sat(.85-p.ao)+.5*step(p.z,1000,800));c=mix(c,.42*k,(112,100,80));r=r+.08*k;k=ga(np.abs(p.z-905),16)*(p.key.startswith('cable'));c=mix(c,.35*k,(92,84,70));k=sat(q.scr*(.4+.5*q.cloud));c=mix(c,.4*k,(140,134,120))
  return c,sat(r),m,h,s
 return f
cable,cable_grey=cable_k((204,203,194),.52),cable_k((158,160,158),.5)
def clip_shell(p,w):
 "Beige shells of the finger clip: greasy where they are squeezed, dark in the joint."
 c,r,m,h,s=plastic(p,0,(206,184,160),.5,'Plastic013B',1.,8.)
 if w:q=soil(p);c=c*(1+.03*q.cloud)[...,None];k=sat(.35*q.film+.3*q.hand+1.3*sat(.88-p.ao));c=mix(c,.5*k,(118,98,76));r=r+.06*k;k=sat(p.crest*(.4+.5*q.cloud));c=mix(c,.4*k,(222,206,186));r=r-.08*k;k=sat(q.scr*(.4+.5*q.cloud));c=mix(c,.4*k,(150,130,108));h=h-.03*k
 return c,sat(r),m,h,s
def clip_blue(p,w):
 c,r,m,h,s=plastic(p,0,(46,122,164),.5,'Rubber004',1.,8.)
 if w:q=soil(p);k=sat(.3*q.film+.3*q.hand+1.2*sat(.88-p.ao));c=mix(c,.45*k,(62,74,78));r=r+.08*k;k=sat(p.crest*(.5+.5*q.cloud));c=mix(c,.4*k,(110,160,184))
 return c,sat(r),m,h,s
def tube(p,w):
 c=full(p,(206,211,205));a=n(p.S('Plastic013B','Roughness',5,3));r=.2+.03*a;m=np.zeros(p.shape,'f');h=.5+.003*a;s=p.slope('Plastic010',4,2.,4);f=1-np.abs(p.N@np.array([0,.8,.6],'f'));o=.30+.45*f**2
 if w:
  q=soil(p);k=step(p.z,935,880);o=o+.35*k;c=mix(c,.4*k,(196,192,176));r=r+.2*k;g=ga(p.z-1190,6)*(p.key.startswith('tube/'));o=o+.35*g;c=mix(c,.5*g,(150,140,116));o=o+.12*q.film;c=mix(c,.42*sat(.35+q.film+.3*q.cloud),(168,150,106))
 return c,sat(r),m,h,s,sat(o)
def filter(p,w):
 c=full(p,(214,217,212));a=n(p.S('Plastic013B','Roughness',5,3));r=.26+.03*a;m=np.zeros(p.shape,'f');s=p.slope('Plastic010',4,2.,4);h=.5+.003*a
 T=np.array([27,94-130*S0-4.2*C0,1134.6+130*C0-4.2*S0]);d=np.dstack([p.x-T[0],p.y-T[1],p.z-T[2]]);t=d@np.array([0,-S0,C0]);R=np.linalg.norm(d-t[...,None]*np.array([0,-S0,C0]),axis=-1);an=np.arctan2(d[...,0],d@np.array([0,C0,S0]));o=np.full(p.shape,.42,'f')
 if p.key.startswith('filter/'):k=step(R,8,7.4)*(t>2);rib=np.cos(an*24)*step(np.abs(R-8.8),1.,.6);h=h+.10*rib;o=o+.30*k;c=mix(c,.6*k,(226,226,218));c=c*(1-.10*k*(np.cos(R*4.2)>.6))[...,None]
 if w:q=soil(p);k=sat(.4*q.film+1.*sat(.85-p.ao));c=mix(c,.22*sat(.5+.6*q.cloud+.4*q.film),(196,180,136));c=mix(c,.45*k,(128,118,96));o=o+.2*k;r=r+.15*k
 return c,sat(r),m,h.astype('f'),s,sat(o)
run(globals())
