"""python -X utf8 paint.py [sheet names] [clean] [worn]. Partition track: off-white enamel, mill aluminium, zinc, rubber."""
import sys;from pathlib import Path
sys.path.insert(0,str(Path.cwd().parents[2]/'Office/Kit'))
from painter import *
BR=Path.cwd().parents[2]/'Office/Brand'
ga=lambda a,b:np.exp(-(a/b)**2)
def full(p,c):return np.broadcast_to(np.array(c,'f'),(*p.shape,3)).copy()
def spots(p,seed,mm,cover):
 g=np.random.default_rng(p.seed+seed);a=n(cv.GaussianBlur(g.standard_normal(p.shape,dtype='f'),(0,0),max(.5,mm*p.s*.35)))+.35*n(cv.GaussianBlur(g.standard_normal(p.shape,dtype='f'),(0,0),max(.5,mm*p.s*.1)));return a-np.quantile(a[::7,::7],1-cover) if a.size>400 else a-9
def chips(p,q,c,r,m,h,bias,mm=3.4,rusty=.5):
 "Paint broken off: grey primer rim, bare steel, brown where water stood, stain around it."
 ch=step(bias+.32*spots(p,11,mm,.5)-.95,0,.09);deep=step(spots(p,12,mm*.7,.6),-.2,.5)*ch;ru=step(spots(p,14,mm,.4)+rusty-.5,0,.5)*deep
 t=full(p,(150,150,146));t=mix(t,deep,(112,108,102));t=mix(t,ru,(106,62,36));c=c*(1-ch[...,None])+t*ch[...,None];r=r*(1-ch)+.6*ch;m=m+.6*ch*deep*(1-ru);h=h-.10*ch
 halo=sat(cv.GaussianBlur(ru,(0,0),2.4*p.s)*1.8-ch);return mix(c,.5*halo,(132,88,54)),r+.1*halo,m,h
def far(p,k,i):return n(p.S('SurfaceImperfections008',k=k,i=i))
def white(p,w):
 "Off-white shop enamel, painted over once by brush in place."
 a=n(p.S('PaintedMetal014','Roughness',4,61));c=full(p,(187,193,190))*(1+.014*a+.010*far(p,.7,6))[...,None];r=.43+.035*a;m=np.zeros(p.shape,'f');h=.5+.014*a;s=.8*p.slope('Plastic010',4,8.,64);k0=p.key.split('/')[0];side=np.abs(p.N[...,1])>.7
 if k0=='housing0':
  # maker's print on both sides, stencilled, a little rubbed
  for sg in(-1,1):
   K=16;a_=Image.open(BR/'wordmark.png').getchannel('A');a_=a_.crop(a_.getbbox());W_=52;H_=W_*a_.height/a_.width;t=cv.GaussianBlur(cv.copyMakeBorder(np.asarray(a_.resize((W_*K,int(H_*K)),Image.LANCZOS)).astype('f')/255,K,K,K,K,cv.BORDER_CONSTANT),(0,0),.5*K/p.s);u=(p.x+2296)*(1 if sg<0 else -1)+W_/2;v=H_/2-(p.z-2416);q_=cv.remap(t,np.float32((u+1)*K),np.float32((v+1)*K),cv.INTER_AREA if 0 else cv.INTER_LINEAR,borderValue=0)*(p.N[...,1]*sg>.7);c=mix(c,.93*q_*(sat(.93+.12*far(p,2.2,17)) if w else 1),(56,60,62))
 if not w:return c,r,m,h,s
 q=soil(p);f=far(p,.55,83);b=far(p,.16,85);c=c*(1+.03*q.cloud+.035*f+.03*b)[...,None]*np.array([1.,.988,.945],'f')
 up=sat(p.N[...,2]);dn=sat(-p.N[...,2]);inner=(k0.startswith('housing'))*sat(1.5*(1-p.ao)-.2)
 k=sat(1.2*p.crease+1.15*sat(.9-p.ao)*(.4+.6*q.film)+.2*q.film);c=mix(c,.58*k,(102,92,74));r=r+.14*k
 g=sat(q.scr*(.4+.5*q.cloud));c=mix(c,.45*g,(148,144,132));h=h-.04*g
 bias=1.15*p.crest*(.1+.4*q.cloud+.6*step(f,.1,1.4))-.05
 if k0.startswith('housing') or k0.startswith('cap') or 'plate' in k0:
  d=up*step(p.z,2430,2438)*(p.z<2600)*sat(.62+.22*q.film+.18*f);fl=n(cv.GaussianBlur(np.random.default_rng(p.seed+4).standard_normal(p.shape,dtype='f'),(0,0),1.1*p.s));c=mix(c,.86*d,(128,120,106));c=c*(1+.05*fl*d)[...,None];r=r*(1-d)+.95*d;h=h+.02*d*fl
  low=ga(p.z-2397,5)*sat(.35+.5*q.film+.3*f);c=mix(c,.55*low,(120,104,80));bias=bias+.10*ga(p.z-2397,3)
  g_=np.random.default_rng(9)
  for x0,L in[(g_.uniform(-2350,900),g_.uniform(8,60)) for _ in range(15)]:k=step(np.abs(p.x-x0),L*.5,L*.2)*ga(p.z-g_.uniform(2398,2426)-.05*(p.x-x0),g_.uniform(.5,1.6))*side*sat(.3+.8*q.film);c=mix(c,.7*k,(62,60,57)) # poles and bed tops passing below
  for x0,L,bb in((-1365,43,7),(-2417+16,40,5),(-420,36,4),(520,40,5)):k=ga(p.x-x0-2*np.sin(p.z/6.),bb)*step(p.z,2439-L,2439-.4*L)*side*sat(.4+.5*far(p,3.,8));c=mix(c,.42*k,(150,118,70)) # brown water that ran off the top
  j=ga(p.x+1365,1.4)*(1-up);c=mix(c,.7*j,(70,60,46));c=mix(c,.45*inner*sat(.6+.3*f),(84,78,68))
 if k0=='post':
  g_=np.random.default_rng(3)
  for zc,cn in((612,16),(782,14),(905,6),(300,6)):
   for _ in range(cn):
    y0,z0,L,bb,an=g_.uniform(-70,70),zc+g_.normal(0,16),g_.uniform(30,120),g_.uniform(.6,3.2),g_.normal(0,.05);on=g_.integers(0,3);t=(p.y if on==0 else p.x-1010);v=p.z-z0-an*(t-y0);fc=(np.abs(p.N[...,0])>.7) if on==0 else (p.N[...,1]*(1 if on==1 else -1)>.7);k=step(np.abs(t-y0),L*.5,L*.2)*ga(v,bb)*fc*sat(.35+.8*q.film);c=mix(c,.78*k,(52,50,48));r=r+.06*k;h=h-.05*k
  ed=sat(p.crest)*np.exp(-((p.z-700)/230)**2);bias=bias+.75*ed*(.6+.4*f)
  hand=np.exp(-((p.z-1180)/150)**2)*step(p.x,985,955)*sat(.25+.5*q.film+.5*q.hand);c=mix(c,.42*hand,(112,94,68));r=r-.05*hand
  lo=step(p.z,150,20);c=mix(c,.5*lo*sat(.4+.4*q.film+.2*f),(104,92,72));wx=step(p.z,34+9*f,20)*sat(.7+.3*q.cloud);c=mix(c,.5*wx,(84,72,54));r=r-.05*wx;bias=bias+.25*step(p.z,40,8) # floor wax and mop water
  for a0,y0,L,bb in((0,-60,900,2.4),(0,22,500,3.),(1,30,1100,2.6),(2,-25,700,3.4)):t=2394-p.z;u=(p.y if a0==0 else p.x-1010)-y0-1.6*q.cloud;fc=(p.N[...,0]<-.7) if a0==0 else (p.N[...,1]*(1 if a0==1 else -1)>.7);k=ga(u,bb)*step(t,0,20)*np.exp(-np.maximum(t,0)/L)*fc;c=mix(c,.38*k,(152,128,88));r=r+.1*k
  tape=step(np.maximum(np.abs(p.z-1510)-34,np.abs(p.x-1005)-24)+1.4*far(p,4.,7),1.,-1.)*(p.N[...,1]<-.7)*sat(.5+.4*q.film);c=mix(c,.45*tape,(166,150,112));r=r+.2*tape
 if k0=='rod':
  t=3560-p.z;d=ga(p.x+1434.5-6-1.2*q.cloud,2.2)*step(t,0,30)*np.exp(-np.maximum(t,0)/120.)*(p.N[...,1]<-.6);c=mix(c,.6*d,(212,210,202));h=h+.06*d # run of ceiling paint
  du=step(p.z,2560,2470)*sat(.3+.5*q.film);c=mix(c,.35*du,(126,118,104))
 if k0.startswith('top'):cau=ga(p.z-3565,2.4)*sat(.5+.6*f);c=mix(c,.7*cau,(204,200,188))
 if k0.startswith('foot'):bias=bias+.35
 c,r,m,h=chips(p,q,c,r,m,h,bias,3.6,.45+.4*step(p.z,60,10));q.dust=q.dust*(.25 if k0.startswith('housing') else .7);return dirt(p,q,c,r,m,h,s)
def weld(p,w):
 c,r,m,h,s=white(p,0);t=p.v if p.t['h']>p.t['w'] else p.u;h=h+.05*np.sin(t*2*np.pi/2.4)
 if w:q=soil(p);c=mix(c,.5*sat(.35+.5*q.film+.4*q.cloud),(112,98,74));c,r,m,h=chips(p,q,c,r,m,h,.2+.25*q.cloud,2.4,.8);return dirt(p,q,c,r,m,h,s)
 return c,r,m,h,s
def mill(p,w):
 "Extruded aluminium: fine lines along the length; the wheels keep the lips bright, black dust beside them."
 c,r,m,h,s=metal(p,w,(160,160,156),'Metal041A',4.,2.2,.42,.05,.4,.0,.8)
 if w:q=soil(p);lip=step(p.z,2409,2406.5);run_=lip*ga(np.abs(p.y)-9.5,1.7);bl=lip*sat(ga(np.abs(p.y)-6.4,1.2)+ga(np.abs(p.y)-13,1.4))*sat(.5+.5*q.film);c=mix(c,.7*bl,(40,39,38));r=r+.2*bl;c=mix(c,.6*run_,(200,200,196));r=r-.16*run_;c=mix(c,.35*(1-lip)*sat(.4+q.film),(96,92,84))
 return c,r,m,h,s
def rubber(p,w):
 a=n(p.S('Rubber004','Roughness',4,3));c=full(p,(37,37,36))*(1+.05*a)[...,None];r=.76+.04*a;m=np.zeros(p.shape,'f');h=np.full(p.shape,.5,'f')+.012*a;s=p.slope('Rubber004',5,8,4)
 if not w:return c,r,m,h,s
 q=soil(p);hit=(p.N[...,0]>.6)*sat(.5+.6*q.cloud);c=mix(c,.4*hit,(92,90,86));r=r-.12*hit;k=sat(.4*q.film+p.crease);c=mix(c,.5*k,(112,106,96));return dirt(p,q,c,r,m,h,s)
def zinc(p,w):
 c,r,m,h,s=metal(p,w,(160,160,155),'Metal041A',5.,2.4,.42,.06,.5,1.4,.8)
 if w:k=step(spots(p,5,2.4,.18),0,.5);c=mix(c,.4*k,(198,197,190));r=r+.2*k;m=m*(1-.5*k)
 return c,r,m,h,s
run(globals())
