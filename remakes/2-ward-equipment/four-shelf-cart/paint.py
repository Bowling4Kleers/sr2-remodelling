"""python -X utf8 paint.py [sheet names] [clean] [worn]. Overbed table: walnut-print top, dark edge molding, grey enamel, chrome, dark plastic, milky plastic."""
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
def ring(p,x,y,r,w,seed,k=1.):
 "Dried rim a wet cup leaves: broken, thicker on one side."
 dx,dy=p.x-x,p.y-y;a=np.arctan2(dy,dx);d=np.hypot(dx,dy)+.7*np.sin(3*a+seed)+.4*np.sin(7*a+2*seed);g=sat(.55+.6*np.sin(a+seed)+.35*np.sin(3*a+1.7*seed));return k*ga(d-r,w)*g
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
def foil(p,w):
 a=Image.open(BR/'wordmark.png').getchannel('A');a=a.crop(a.getbbox());k=30;W,H=p.t['w'],p.t['h'];im=Image.new('RGB',(int(W*k),int(H*k)),(31,32,34));ww=int(W*k*.66);hh=int(a.height*ww/a.width)
 if hh>H*k*.6:hh=int(H*k*.6);ww=int(a.width*hh/a.height)
 a=a.resize((ww,hh),Image.LANCZOS);im.paste(Image.new('RGB',a.size,(208,206,197)),((im.width-ww)//2,(im.height-hh)//2),a);return label(p,im,w,(150,149,145),.3)

def marks(p,seed,n_,L0,L1,b0,b1,tilt=.12):
 "Straight marks along the longer side: feathered, broken, each its own weight. On a panel cut into pieces they are laid out on the whole panel and run on across the cuts."
 W,H=p.t.get('span',(p.t['w'],p.t['h']));U,V=(p.su,p.sv) if 'span' in p.t else (p.u,p.v);n_=int(n_*max(1,max(W,H)/600)) if 'span' in p.t else n_
 L,S=max(W,H),min(W,H);u,v=(U,V) if W>=H else (V,U);g=np.random.default_rng((p.sseed if 'span' in p.t else p.seed)+seed);k=np.zeros(p.shape,'f');br=sat(.35+.35*n(p.S('SurfaceImperfections008',k=2.4,i=seed)));lo,hi=float(u.min()),float(u.max())
 for _ in range(n_):
  x0,y0,l,b,sl,t=g.uniform(0,L),g.uniform(0,S),g.uniform(L0,L1),g.uniform(b0,b1),g.normal(0,tilt),g.uniform(.35,1.)
  if x0+l<lo or x0-l>hi:continue
  a=u-x0;k=np.maximum(k,t*ga(v-y0-sl*a,b)*step(np.abs(a),l*.5,l*.15))
 return k*sat(br+.35)
def steel(p,w):
 "Brushed sheet steel, grain along the cart, dulled by twenty years of trays, bleach and wet cups."
 c,r,m,h,s=metal(p,w,(150,152,150),'Metal009',5.,2.4,.36,.05,.35,0.,.5)
 if not w:return c,r,m,h,s
 q=soil(p);k0=p.key.split('/')[0];far=n(p.S('SurfaceImperfections008',k=.5,i=81))
 g=np.random.default_rng(p.seed+3);sc_=np.zeros(p.shape,'f');X,Y=(0,0) if k0=='top' else (-290,0);W_,H_=(1190,650) if k0=='top' else (550,620)
 for _ in range(150 if k0=='top' else 60): # arcs left by trays pushed across
  x0,y0,l,b,an,cu=X+g.normal(0,.24)*W_,Y+g.normal(0,.24)*H_,g.uniform(30,300),g.uniform(.25,.8),g.normal(0,.5),g.normal(0,.0012);u=(p.x-x0)*np.cos(an)+(p.y-y0)*np.sin(an);v=-(p.x-x0)*np.sin(an)+(p.y-y0)*np.cos(an)-cu*u*u;sc_=np.maximum(sc_,g.uniform(.3,1.)*ga(v,b)*step(np.abs(u),l*.5,l*.3))
 sc_*=sat(.4+.7*q.film);c=c*(1+.16*sc_)[...,None];r=r+.10*sc_;h=h-.03*sc_
 ex,ey=W_/2-np.abs(p.x-X),H_/2-np.abs(p.y-Y);e=np.minimum(ex,ey);dull=sat(.35+.3*far+.3*q.film);c=mix(c,.30*dull,(128,126,118));r=r+.16*dull;m=m*(1-.25*dull)
 gr=np.exp(-np.maximum(e-1,0)/9)*sat(.45+.6*q.film+.2*q.cloud);c=mix(c,.50*gr,(84,70,54));m=m*(1-.6*gr);r=r+.3*gr # brown line along the band the cloth never reaches
 w2=np.exp(-np.maximum(e,0)/60)*sat(.2+.5*q.film+.25*far);c=mix(c,.20*w2,(112,103,88));m=m*(1-.3*w2)
 C=((-330,120,38,.8),(-275,96,38,.5),(210,-190,36,.7),(420,150,40,.6),(30,60,55,.45)) if k0=='top' else ((-350,-120,37,.8),(-190,140,38,.55)) if k0=='shelf0' else ((-250,60,52,.7),)
 for x,y,R,t in C:k=ring(p,x,y,R,1.7,x*.7,t);c=mix(c,.85*k,(92,72,48));m=m*(1-.7*k);r=r+.25*k;d=np.hypot(p.x-x,p.y-y);k=t*step(d,R,R-3);c=mix(c,.10*k,(120,112,96));r=r+.08*k
 wipe=sat(.5+.5*np.sin((p.y+.12*p.x)/26+.8*q.cloud+far));r=r-.05*wipe*(1-dull)
 rs=step(spots(p,21,4.,.02)+1.1*np.exp(-np.maximum(e,0)/12)-.6,0,.6)*sat(.4+.6*q.film);c=mix(c,.8*rs,(112,68,38));m=m*(1-.9*rs);r=r+.35*rs
 st=np.zeros(p.shape,'f') # dried spill with a dark rim, run toward the front edge
 if k0=='top':d=np.hypot((p.x+90)/92,(p.y+205)/58)+.10*far+.05*q.cloud;st=ga(d-1,.035);c=mix(c,.42*st,(112,82,60));k=step(d,1.,.9);c=mix(c,.18*k,(120,92,66));r=r+.1*k
 return c,sat(r),m,h,s
def plain(p,w):
 c,r,m,h,s=metal(p,w,(128,130,128),'Metal041A',4.,2.,.46,.05,.4,.7,.5)
 if w:q=soil(p);k=sat(.35+.4*q.film+.2*q.cloud);c=mix(c,.45*k,(96,90,80));m=m*(1-.5*k);r=r+.18*k
 return c,sat(r),m,h,s
def chipped(p,q,c,r,m,h,bias,rust,mm=3.6,prime=(150,148,141)):
 ch=step(bias+.30*spots(p,11,mm,.5)-.90,0,.10);deep=step(spots(p,12,mm*.6,.5),-.1,.5)*ch;ru=step(spots(p,14,mm*.8,.35)+rust,0,.5)*deep;lone=step(spots(p,15,mm*.8,.0022)-.8*(1-sat(.2+q.cloud)),0,.35);ch=np.maximum(ch,.9*lone)
 t=full(p,prime);t=mix(t,deep,(114,110,104));t=mix(t,ru,(108,64,38));c=c*(1-ch[...,None])+t*ch[...,None];r=r*(1-ch)+.6*ch;m=m+.5*ch*deep*(1-ru);h=h-.09*ch;halo=sat(cv.GaussianBlur(ru,(0,0),2.2*p.s)*1.7-ch);return mix(c,.45*halo,(128,86,54)),r+.1*halo,m,h
def dark_en(p,w):
 "Dark grey baked enamel. Bumped by bed frames and chair wheels below, greased round the pulls above."
 a=n(p.S('PaintedMetal014','Roughness',6,61));c=full(p,(120,121,119))*(1+.018*n(p.S('Metal041A','Color',5,62))+.014*a)[...,None];r=.47+.04*a;m=np.zeros(p.shape,'f');h=np.full(p.shape,.5,'f')+.004*a;s=1.*p.slope('Plastic010',4,8.,64);k0=p.key.split('/')[0]
 if k0=='deck':t=np.where(np.abs(p.N[...,2])<.6,1.,0.).astype('f');c=c*(1-t[...,None])+c*np.array([.667,.934,1.017],'f')*t[...,None] # teal rim of the bottom board
 if not w:return c,r,m,h,s
 q=soil(p);far=n(p.S('SurfaceImperfections008',k=.5,i=81));c=c*(1+.05*q.cloud+.05*far)[...,None];wall=np.abs(p.N[...,2])<.5
 lo=step(p.z,430,170)*wall;edge=np.zeros(p.shape,'f')
 if k0.startswith('front'):
  j=int(k0[5]);zc=(793,544,294)[j];ez=118-np.abs(p.z-zc);ex=275-np.abs(p.x-276);edge=np.exp(-np.maximum(np.minimum(ez,ex),0)/4.)*(p.N[...,1]<-.5);gz=zc+60;d=np.hypot((p.x-279)/120,(p.z-gz)/46)+.16*far
  k=np.exp(-np.maximum(d-.5,0)**2/.16)*sat(.45+.5*q.film+.3*q.hand)*(p.N[...,1]<-.5);c=mix(c,.55*k,(48,43,37));r=r-.12*k
  k=np.exp(-((p.x-279)/60)**2)*ga(np.maximum(0,gz-6-p.z)-20,24)*(p.N[...,1]<-.5)*sat(.3+.8*q.film);c=mix(c,.35*k,(118,118,112));r=r-.06*k # nails and rings behind the pull
 k=marks(p,31,int(5+22*lo.max()),25,190,.8,3.4)*sat(.25+lo)*wall;c=mix(c,.62*k,(150,150,143));r=r+.1*k;k=marks(p,32,int(4+14*lo.max()),20,120,1.,4.)*sat(.1+lo)*wall;c=mix(c,.7*k,(34,33,32))
 c,r,m,h=chipped(p,q,c,r,m,h,1.3*p.crest*(.5+.4*q.cloud)+.75*edge*sat(.4+.5*q.cloud)+.45*lo*sat(.3*far)+.10*lo,-.25+.5*lo)
 if k0 in('deck','box') and '/top' in p.key or k0=='deck':
  up=sat(p.N[...,2]);k=marks(p,33,40,30,260,.6,2.6,.5)*up;c=mix(c,.6*k,(140,140,132));k=up*sat(.3+.5*q.film*q.speck+.25*q.cloud);c=mix(c,.40*k,(126,117,102));r=r+.25*k
 for x0,z0,l,b in((-5,700,260,4.),(190,860,330,3.4),(430,640,240,3.)): # dried runs
  a_=p.x if np.abs(p.N[...,1]).mean()>.5 else p.y+x0*.6;t=z0-p.z;k=wall*ga(a_-x0-2*q.cloud,b)*step(t,0,10)*np.exp(-np.maximum(t,0)/l)*sat(.45+.5*q.film)*(not k0.startswith('front'));c=mix(c,.45*k,(124,116,98));r=r+.1*k
 k=np.exp(-np.maximum(p.z-172,0)/46)*wall*sat(.35+.55*q.film+.25*q.cloud);c=mix(c,.42*k,(112,101,84));r=r+.15*k
 q.grime=q.grime*.9;return dirt(p,q,c,r,m,h,s)
def inside(p,w):return np.broadcast_to(np.array([26,26,25],'f'),(*p.shape,3)).copy(),np.full(p.shape,.85,'f'),np.zeros(p.shape,'f'),np.full(p.shape,.5,'f'),p.slope('Plastic010',4,4.,64)
def white(p,w):
 "Off-white enamel: corner strips and round posts."
 a=n(p.S('PaintedMetal012','Roughness',5,61));c=full(p,(24,72,158) if p.key.startswith('corner') and p.x.mean()<100 else (120,121,119) if p.key.startswith('corner') else (180,182,180))*(1+.012*a)[...,None];r=.44+.03*a;m=np.zeros(p.shape,'f');h=np.full(p.shape,.5,'f')+.004*a;s=.8*p.slope('Plastic010',4,7.,64)
 if not w:return c,r,m,h,s
 q=soil(p);c=c*(1+.04*q.cloud)[...,None]*np.array([1.,.988,.95],'f');lo=step(p.z,360,170);bed=np.exp(-((p.z-560)/70)**2)
 k=marks(p,31,26,10,70,.8,3.,.5)*sat(.2+lo+bed);c=mix(c,.7*k,(52,50,48))
 c,r,m,h=chipped(p,q,c,r,m,h,1.1*p.crest*(.45+.4*q.cloud)+.34*lo*sat(.6+.4*q.cloud)+.36*bed*sat(.5+.5*q.cloud),-.1+.6*lo,3.4,(128,126,120))
 k=np.exp(-((p.z-800)/70)**2)*sat(.25+.6*q.hand+.3*q.film);c=mix(c,.30*k,(120,108,86));k=np.exp(-np.maximum(p.z-171,0)/22)*sat(.4+.6*q.film);c=mix(c,.6*k,(96,72,48));r=r+.2*k;return dirt(p,q,c,r,m,h,s)
post=white
def band(p,w):
 "Moulded blue edge band: rubbed at the cut corners, black hits at both ends, one butt joint behind."
 c,r,m,h,s=plastic(p,0,(24,72,158),.44,'Plastic013B',1.,7.);k0=p.key.split('/')[0];X,Hx,Hy=(0,607,337) if k0=='top' else (-294,287,324)
 j=ga(p.x-(-150 if k0=='top' else -260),.7)*(p.N[...,1]>.3)*(p.y>300);c=mix(c,.85*j,(58,50,40));h=h-.2*j
 if not w:return c,r,m,h,s
 q=soil(p);far=n(p.S('SurfaceImperfections008',k=.6,i=81));c=c*(1+.03*q.cloud)[...,None];ye=sat(.35+.3*far+.5*step(p.x,100,600));c=c*(1-ye[...,None]*np.array([.02,.05,.13],'f'))
 end=step(np.abs(p.x-X),Hx-70,Hx-10);cor=end*step(np.abs(p.y),Hy-70,Hy-14);wall=sat(1.2-np.abs(p.N[...,2])*1.5)
 k=marks(p,31,60,10,110,.8,3.6,.25)*sat(.12+.9*end+.5*(p.y<-300))*wall;c=mix(c,.78*k,(46,44,42));r=r+.05*k
 k=step(cor*(.55+.4*q.cloud)+.25*p.crest+.3*spots(p,5,5.,.4)-.62,0,.18);c=mix(c,.6*k,(156,150,134));r=r+.15*k;h=h-.08*k;nick=step(spots(p,6,3.,.012)+.5*cor-.3,0,.3);c=mix(c,.8*nick,(74,66,54));h=h-.15*nick
 k=(p.y<-280)*np.exp(-((p.x-279)/220)**2)*sat(.2+.6*q.hand+.4*q.film);c=mix(c,.35*k,(126,112,88));r=r-.05*k
 k=sat(p.N[...,2]*1.3)*sat(.25+.6*q.film);c=mix(c,.30*k,(140,126,102));k=ga(np.minimum(np.abs(p.z-917.5),99) if k0=='top' else 9*np.ones(p.shape,'f'),2.4)*sat(.3+.7*q.film);c=mix(c,.5*k,(92,80,62));return dirt(p,q,c,sat(r),m,h,s)
def grip(p,w):
 c,r,m,h,s=plastic(p,w,(80,113,121),.52,'Plastic010',.8,11.)
 if w:
  q=soil(p);mid=np.exp(-(p.y/170)**2)*step(p.z,1000,1040);c=mix(c,.35*mid,(98,128,134));r=r-.20*mid;s=s*(1-.7*mid)[...,None];sk=sat(marks(p,9,22,12,60,.6,2.2,.4)*sat(.4+step(np.abs(p.x),640,668)));c=mix(c,.6*sk,(150,146,136));h=h-.05*sk;k=sat(1.3*sat(.9-p.ao)+.2*q.film);c=mix(c,.45*k,(100,90,74))
 return c,sat(r),m,h,s
def black(p,w):
 k0=p.key;c,r,m,h,s=plastic(p,w,(80,113,121) if k0.startswith('pull') else (124,125,123) if k0.startswith('web') else (42,42,43),.58,relief=12.)
 if not w:return c,r,m,h,s
 q=soil(p)
 if k0.startswith('pull'):k=np.exp(-((p.x-279)/26)**2)*(p.N[...,1]<.3);r=r-.22*k;c=mix(c,.30*k,(104,132,137));s=s*(1-.7*k)[...,None];return c,sat(r),m,h,s
 if k0=='wheel/w1' or k0.startswith('wheel') and p.t['h']<60 and p.t['w']>200:t=step(np.abs(p.v-p.t['h']/2),7.5,4.5);c=mix(c,.55*t,(76,73,69));r=r-.14*t;g=step(spots(p,6,1.8,.05),0,.4)*t;c=mix(c,.8*g,(132,124,110));h=h-.05*g
 if k0.startswith('hood'):k=sat(sat(p.S('Scratches002',k=6,i=8)*1.8)*sat(.5+.4*q.cloud)+.6*step(spots(p,8,3.4,.08),0,.5));c=mix(c,.55*k,(130,127,120));h=h-.04*k
 k=sat(1.2*sat(.7-p.ao)+.30*sat(p.N[...,2])*q.film)*sat(.4+.8*q.film);c=mix(c,.7*k,(122,114,101));r=r+.2*k;return c,sat(r),m,h,s
def zinc(p,w):return metal(p,w,(166,166,161),'Metal041A',5.,2.4,.38,.06,.45,.9,.8)
def red(p,w):return plastic(p,w,(138,38,30),.5,relief=9.)
def paper(p,w,txt,hand):
 W,H=p.t['w'],p.t['h'];k=30;im=Image.new('RGB',(int(W*k),int(H*k)),(196,188,166));d=ImageDraw.Draw(im);f=font('Inkfree.ttf' if hand else 'cour.ttf',int((7.6 if hand else 6.2)*k));d.text((W*k/2,H*k/2),txt,font=f,fill=(32,40,82) if hand else (38,36,36),anchor='mm',stroke_width=6 if not hand else 5,stroke_fill=(32,40,82) if hand else (38,36,36))
 a=n(p.S('Paper004','Color',9,3));c=stamp(p,im,W,H)*(1+.02*a)[...,None];r=np.full(p.shape,.8,'f');m=np.zeros(p.shape,'f');h=.5+.01*a;s=p.slope('Paper004',9,6.,3)
 if w:q=soil(p);e=np.minimum(np.minimum(p.u,W-p.u),np.minimum(p.v,H-p.v));k=ga(np.maximum(e,0),2.4)*sat(.4+q.film);c=mix(c,.5*k,(140,112,72));c=mix(c,.4*sat(q.cloud*.6),(168,146,108));k=ga((p.u-W*.7)*.8+(p.v-H*.4),.35);c=mix(c,.4*k,(112,96,74))
 return c,r,m,h,s
def card1(p,w):return paper(p,w,'DRESSINGS',False)
def card2(p,w):return paper(p,w,'Gloves',True)
run(globals())
