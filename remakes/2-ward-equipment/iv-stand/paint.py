"""python -X utf8 paint.py [sheet names] [clean] [worn]. IV stand: blue-grey enamel, black hammered enamel, black plastic, orange-brown rubber feet, zinc."""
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
def blue(p,w):
 a=n(p.S('PaintedMetal014','Roughness',6,61));c=full(p,(99,105,110))*(1+.02*n(p.S('Metal041A','Color',5,62))+.014*a)[...,None];r=.42+.035*a;m=np.zeros(p.shape,'f');h=np.full(p.shape,.5,'f')+.004*a;s=.9*p.slope('Plastic010',4,7.,64);k0=p.key.split('/')[0]
 ang=np.arctan2(p.y,p.x+.0026*p.z)
 if k0=='lower':h=h+.05*ga(np.angle(np.exp(1j*(ang-1.7)))*17.5,1.1) # weld seam down the back
 if not w:return c,r,m,h,s
 q=soil(p);far=n(p.S('SurfaceImperfections008',k=.5,i=81));c=c*(1+.05*q.cloud+.03*far)[...,None]
 wide=max(p.t['w'],p.t['h'])>300
 # vertical rubbing from sliding, bed rails and hands
 g=np.random.default_rng(p.seed+5);rub=np.zeros(p.shape,'f')
 if k0 in('upper','lower'):
  R=13 if k0=='upper' else 17.5
  for _ in range(70 if k0=='upper' else 46):
   a0,z0,L,b=g.uniform(-3.14,3.14),(g.uniform(1300,1930) if k0=='upper' else g.choice([g.uniform(1040,1230),g.uniform(560,820),g.uniform(60,1200)],p=[.45,.3,.25])),g.uniform(25,190) if k0=='upper' else g.uniform(12,90),g.uniform(.25,1.3);d=np.angle(np.exp(1j*(ang-a0)))*R-.012*(p.z-z0)
   rub=np.maximum(rub,g.uniform(.3,1.)*ga(d,b)*step(np.abs(p.z-z0),L*.5,L*.15)*sat(.35+.8*q.film))
  br=step(rub,.45,.8);c=mix(c,.55*rub,(136,146,149));c=mix(c,.85*br,(166,167,163));m=m+.8*br;r=r-.08*br+.05*rub;h=h-.03*rub
 if k0=='upper':
  for z0 in(1372,1496,1683):k=ga(p.z-z0-1.2*np.sin(ang*2),1.5)*sat(.55+.5*q.cloud+.3*np.sin(ang+z0));c=mix(c,.8*k,(168,168,163));m=m+.7*k;h=h-.05*k;k=ga(p.z-z0-3.4,1.2)*sat(.4+q.film);c=mix(c,.5*k,(46,43,39)) # rings where the lock used to grip
 if k0=='lower':
  for z0,a0 in((922,.4),(958,-1.9),(1012,-.8),(1036,2.3)):
   arc=step(np.abs(np.angle(np.exp(1j*(ang-a0)))),1.25,.95);d=np.abs(p.z-z0-1.5*(ang-a0)*.6)-7;k=arc*ga(d,1.);h=h-.07*k-.03*arc*step(d,0,-2);c=mix(c,.7*k,(44,43,41));b=arc*step(d,0,-1.5)*sat(.25+.6*q.cloud+.4*q.film);c=mix(c,.4*b,(134,142,143));r=r+.10*b # clamp jaws
  hand=np.exp(-((p.z-1140)/85)**2)*sat(.35+.8*q.hand+.3*q.film);c=mix(c,.42*hand,(84,76,62));r=r-.08*hand
  lo=step(p.z,150,36);c=mix(c,.42*lo*sat(.35+q.film),(78,69,56));r=r+.12*lo
  for a0,z0,L,b in((-1.2,700,240,3.),(.6,430,170,2.2),(2.8,1000,330,3.2)):t=z0-p.z;k=ga(np.angle(np.exp(1j*(ang-a0)))*17.5-1.3*q.cloud,b)*step(t,0,8)*np.exp(-np.maximum(t,0)/L);c=mix(c,.42*k,(140,138,126));r=r+.08*k # dried saline and cleaner
  tape=step(np.maximum(np.abs(p.z-612-.05*ang*17.5)-13,0)+2*n(p.S('SurfaceImperfections008',k=8,i=7)),1.,-1.2)*sat(.35+.8*q.film);c=mix(c,.5*tape,(150,137,104));r=r+.25*tape # glue left by tape
 foot=step(p.z,78,28);pt=step(n(cv.GaussianBlur(np.random.default_rng(p.seed+8).standard_normal(p.shape,dtype='f'),(0,0),max(1,16*p.s))),.2,1.3);bias=1.25*p.crest*(.5+.4*q.cloud)+.62*foot*(k0=='lower')+(.08+.40*pt+.32*np.exp(-((p.z-690)/90)**2)+.25*np.exp(-((p.z-1205)/30)**2))*(k0=='lower')-.12+.22*pt # broken in patches: bed-rail height, under the lock, near the floor
 if k0.startswith('hook'):
  inner=np.zeros(p.shape,'f');X=np.abs(p.x)-188;Z=p.z-1998;d=np.hypot(X,Z);inner=step(d,45.5,40.5)*step(Z,-10,-34);c=mix(c,.9*inner*sat(.5+.6*q.film),(163,163,158));m=m+.8*inner;r=r-.08*inner;c=mix(c,.7*ga(d-46-2*q.cloud,2.)*step(Z,0,-20),(52,46,40));bias=bias+.2 # bag loops have worn the curl bright
 c,r,m,h=chips(p,q,c,r,m,h,bias,3.4,.45+.5*foot)
 if k0=='lower':ru=step(p.z,34+7*n(p.S('SurfaceImperfections008',k=3,i=9)),24)*sat(.4+.8*q.film);c=mix(c,.7*ru,(98,60,37));r=r+.25*ru
 q.dust=q.dust*.8;return dirt(p,q,c,r,m,h,s)
def white(p,w):
 "Off-white hammered enamel on flat bar."
 a=n(p.S('PaintedMetal010','Roughness',5,61));b=n(cv.GaussianBlur(np.random.default_rng(p.seed).standard_normal(p.shape,dtype='f'),(0,0),.55*p.s));c=full(p,(32,31,37))*(1+.012*a+.012*b)[...,None];r=.42+.03*a;m=np.zeros(p.shape,'f');h=.5+.028*b;s=.5*p.slope('Plastic010',4,6.,64)
 if not w:return c,r,m,h,s
 q=soil(p);L=np.maximum(np.abs(p.x),np.abs(p.y));up=sat(p.N[...,2]);c=c*(1+.03*q.cloud)[...,None];st=ga(L-143,9);c=mix(c,.30*sat(.4+q.film)*up,(142,130,108))
 g=np.random.default_rng(p.seed+3);k=np.zeros(p.shape,'f')
 for _ in range(26):x0,y0,an,l,bb=g.uniform(-225,225),g.uniform(-26,26),g.normal(.2,.8),g.uniform(12,60),g.uniform(.6,2.4);a_,b_=(p.x,p.y) if 'upper' in p.key else (p.y,-p.x);u=(a_-x0)*np.cos(an)+(b_-y0)*np.sin(an);v=-(a_-x0)*np.sin(an)+(b_-y0)*np.cos(an);k=np.maximum(k,g.uniform(.3,1)*ga(v,bb)*step(np.abs(u),l*.5,l*.15)*sat(.3+.9*q.film))
 c=mix(c,.72*k*up,(44,42,40));r=r+.05*k # shoe rubber
 sr=sat(p.S('Scratches003',k=2,i=66)*1.5)*sat(.3+.5*q.cloud);c=mix(c,.4*sr,(118,112,100));h=h-.03*sr
 cross=np.exp(-np.maximum(0,L-27)/9)*('upper' not in p.key)+np.exp(-(np.abs(np.hypot(p.x,p.y)-27)/6)**2)*('upper' in p.key);nut=sum(ga(np.hypot(p.x-x,p.y-y)-9.5,3.2) for x,y in((204,0),(-204,0),(0,204),(0,-204)));ru=sat(cross+nut)*sat(.35+.4*q.cloud+.5*q.film);c=mix(c,.75*ru,(134,84,46));c=mix(c,.6*step(ru,.55,.9),(84,50,30));r=r+.25*ru
 c,r,m,h=chips(p,q,c,r,m,h,1.3*p.crest*(.55+.4*q.cloud)+.5*st*up+.42*step(L,205,231)+.08,4.4,.7)
 lo=step(p.z,20.6,17)+.6*step(-p.N[...,2],.3,.8);c=mix(c,.4*sat(lo)*sat(.4+q.film),(92,80,62));return dirt(p,q,c,r,m,h,s)
def plastic(p,w):
 a=n(p.S('Plastic013B','Roughness',5,3));c=full(p,(30,29,34))*(1+.015*a)[...,None];r=.46+.03*a;m=np.zeros(p.shape,'f');h=np.full(p.shape,.5,'f')+.006*a;s=p.slope('Plastic010',6,9.,4)
 if not w:return c,r,m,h,s
 q=soil(p);c=c*(1+.03*q.cloud)[...,None];ye=sat(.5+.5*np.sin(np.arctan2(p.y,p.x)));c=c*(1-ye[...,None]*np.array([.01,.03,.09],'f'));k=sat(1.3*p.crease+1.3*sat(.92-p.ao)+.25*q.film+.3*q.hand);c=mix(c,.62*k,(92,79,60));r=r+.1*k
 k=sat(q.scr*1.3*(.5+.5*q.cloud));c=mix(c,.45*k,(120,108,88));h=h-.04*k;rub=sat(p.crest*(.4+.5*q.cloud));c=mix(c,.4*rub,(214,209,196));r=r-.08*rub
 return dirt(p,q,c,r,m,h,s)
def vinyl(p,w):
 "Soft caps on the hook ends: black, matt, greyed where bags are hung on and off."
 a=n(p.S('Rubber004','Roughness',7,3));c=full(p,(33,32,35))*(1+.03*a)[...,None];r=.6+.04*a;m=np.zeros(p.shape,'f');h=np.full(p.shape,.5,'f')+.008*a;s=p.slope('Rubber004',8,7,4)
 if not w:return c,r,m,h,s
 q=soil(p);k=sat(.55*q.film+.8*q.scr+.5*step(p.z,2020,2034));c=mix(c,.4*k,(112,107,99));r=r+.08*k;return dirt(p,q,c,r,m,h,s)
def dark(p,w):
 "Bore behind a snap pin, end of the roll pin in the legs."
 a=n(p.S('Metal041A','Roughness',6,3));return full(p,(24,23,23))*(1+.05*a)[...,None],.6+.04*a,np.zeros(p.shape,'f'),np.full(p.shape,.5,'f'),p.slope('Plastic010',6,5.,4)
def rubber(p,w):
 "Natural gum rubber: amber, slightly glossy, grey where it stands on the floor."
 a=n(p.S('Rubber004','Roughness',7,3));b=n(p.S('SurfaceImperfections008',k=1.2,i=5));c=full(p,(198,140,84))*(1+.02*a+.035*b)[...,None];r=.55+.05*a+.05*b;m=np.zeros(p.shape,'f');h=np.full(p.shape,.5,'f')+.008*a;s=p.slope('Rubber004',8,8,4)
 if not w:return c,r,m,h,s
 q=soil(p);q.film=q.film*.25;q.dust=q.dust*.3;k=sat(.75*step(p.z,6+2*b,.5)+.25*step(p.z,27,30)+.6*q.scr);c=mix(c,.5*k,(96,88,78));c=c*(1-.12*step(p.z,24,30))[...,None];r=r+.14*k;g=sat(.8-p.ao);c=mix(c,.35*g,(70,58,46));return c,r,m,h,s # no blotchy dirt: it reads as rust on this color
def zinc(p,w):
 c,r,m,h,s=metal(p,w,(160,160,155),'Metal041A',5.,2.4,.42,.06,.5,1.4,.8)
 if w:k=step(spots(p,5,2.4,.18),0,.5);c=mix(c,.4*k,(198,197,190));r=r+.2*k;m=m*(1-.5*k)
 return c,r,m,h,s
def brass(p,w):return metal(p,w,(176,142,78),'Metal041A',6.,1.6,.32,.05,.6,.0,.6)
def foil(p,w):
 "Maker foil, half scraped off by a clamp."
 W,H=p.t['w'],p.t['h'];a=Image.open(BR/'wordmark.png').getchannel('A');a=a.crop(a.getbbox());k=36;im=Image.new('RGB',(int(W*k),int(H*k)),(150,151,148));d=ImageDraw.Draw(im);d.rectangle((k,k,W*k-k,H*k-k),fill=(38,48,60));ww=int(W*k*.72);hh=int(a.height*ww/a.width);a=a.resize((ww,hh),Image.LANCZOS);im.paste(Image.new('RGB',a.size,(196,196,188)),((im.width-ww)//2,(im.height-hh)//2),a)
 t=np.asarray(im).astype('f');f=min(1.,p.s*1.6/k);t=cv.resize(t,None,fx=f,fy=f,interpolation=cv.INTER_AREA);ang=np.arctan2(p.y,p.x+.0026*p.z);u=np.angle(np.exp(1j*(ang+1.9)))*17.5+W/2;v=(197-p.z);u=np.clip(u,0,W);c=cv.remap(t,np.float32(u/W*t.shape[1]-.5),np.float32(v/H*t.shape[0]-.5),cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE);r=np.full(p.shape,.3,'f');m=np.zeros(p.shape,'f');h=np.full(p.shape,.5,'f')+.003*n(p.S('Paper004','Roughness',9,9));s=p.slope('Paper004',9,2.,95)
 if w:
  q=soil(p);k=step(u-24-3*q.cloud+.35*(v-7),-.6,1.)*sat(.75+.4*q.film)+0;k=np.maximum(k,step(q.scr*(1+.4*q.cloud),.5,.9));k=sat(k);g,rb,_,_,_=blue(p,0);c=c*np.array([1.,.97,.9],'f');c=c*(1-k[...,None])+(g*.9+np.array([18,14,4],'f'))*k[...,None];r=r*(1-k)+.62*k;h=h-.07*k;e=np.minimum(np.minimum(u,W-u),np.minimum(v,H-v));c=mix(c,.5*ga(np.maximum(e,0),.9),(70,62,50))
 return c,sat(r),m,h,s
run(globals())
