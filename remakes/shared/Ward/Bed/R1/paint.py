"""python -X utf8 paint.py [sheet names] [clean] [worn]"""
import sys;from pathlib import Path
sys.path.insert(0,str(Path.cwd().parents[2]/'Office/Kit'))
from painter import *
BR=Path.cwd().parents[2]/'Office/Brand';LB=Path.home()/'Desktop/coding brah/PrisonNext/Library/brands/logos'
ga=lambda a,b:np.exp(-(a/b)**2)
lift=lambda x:.080*40*np.logaddexp(0,(x-190)/40)
def full(p,c):return np.broadcast_to(np.array(c,'f'),(*p.shape,3)).copy()
def spots(p,seed,mm,cover):
 g=np.random.default_rng(p.seed+seed);a=n(cv.GaussianBlur(g.standard_normal(p.shape,dtype='f'),(0,0),max(.5,mm*p.s*.35)))+.35*n(cv.GaussianBlur(g.standard_normal(p.shape,dtype='f'),(0,0),max(.5,mm*p.s*.1)));return a-np.quantile(a[::7,::7],1-cover) if a.size>400 else a-9
def stamp(p,im,W,H,u=None,v=None):
 "Printed picture W x H mm laid on a flat piece, sampled softly."
 a=np.asarray(im).astype('f');f=min(1.,p.s*1.6*W/a.shape[1]);a=cv.resize(a,None,fx=f,fy=f,interpolation=cv.INTER_AREA);u=p.u if u is None else u;v=p.v if v is None else v;return cv.remap(a,np.float32(u/W*a.shape[1]-.5),np.float32((1-v/H)*a.shape[0]-.5),cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
font=lambda f,s:ImageFont.truetype(FONT+f,s)
def coat(p,w,base=(200,210,195),chip=1.,low_dirt=1.):
 "Baked off-white enamel of a bed that has been pushed through doorways for twenty years."
 a=n(p.S('PaintedMetal014','Roughness',7,61));c=full(p,base)*(1+.012*n(p.S('Metal041A','Color',5,62))+.008*a)[...,None];r=.44+.03*a;m=np.zeros(p.shape,'f');h=np.full(p.shape,.5,'f')+.004*a;s=1.0*p.slope('Plastic010',4,6.,64)
 if '_weld' in p.key:h=h+.10*np.sin(2*np.pi*(p.gv if p.t['h']>p.t['w'] else p.gu)/3.1);p.crease=p.crease*.15;p.ao=sat(.55+.45*p.ao) # stacked ripples of a hand-run weld under the enamel
 if not w:return c,r,m,h,s
 q=soil(p);k0=p.key.split('/')[0];far=n(p.S('SurfaceImperfections008',k=.45,i=81));q.film=q.film*.7
 c=c*(1+.022*q.cloud+.02*far)[...,None];ye=sat(.55+.32*far+.45*step(p.x,900,1480));c=c*(1-ye[...,None]*np.array([.015,.045,.13],'f')) ; r=r+.045*q.cloud+.05*far # aged, more at the head end; cleaner has dulled the enamel in patches
 # chips on folds and corners: grey primer, then steel, a little rust
 bias=1.3*p.crest*(.5+.38*q.cloud)*chip+.30*np.exp(-np.maximum(0,p.z-235)/30)
 e=spots(p,11,4.2,.5)*.30;ch=step(bias+e-.92,0,.10);deep=step(spots(p,12,2.6,.45),-.1,.5)*ch;ru=step(spots(p,14,3.4,.35),0,.4)*deep
 lone=step(spots(p,15,5.,.009)-.5*(1-sat(.3+q.cloud)),0,.35);ch=np.maximum(ch,.9*lone)
 t=full(p,(150,150,146));t=mix(t,deep,(112,106,100));t=mix(t,ru,(112,66,38));c=c*(1-ch[...,None])+t*ch[...,None];r=r*(1-ch)+.6*ch;m=m+.45*ch*deep*(1-ru);h=h-.08*ch
 halo=sat(cv.GaussianBlur(ru,(0,0),2.2*p.s)*1.8-ch);c=mix(c,.45*halo,(142,98,62));r=r+.1*halo
 # long thin scratches with grime pressed in, black scuffs where trolleys and door frames touch
 sr=sat(p.S('Scratches003',k=1.6,i=66)*1.5)*sat(.25+.5*q.cloud);c=mix(c,.42*sr,(122,116,105));h=h-.03*sr
 wall=np.abs(p.N[...,2])<.5;g=np.random.default_rng(p.seed+31);sc_=np.zeros(p.shape,'f')
 if max(p.t['w'],p.t['h'])>250:
  L=max(p.t['w'],p.t['h']);S=min(p.t['w'],p.t['h']);u,v=(p.u,p.v) if p.t['w']>=p.t['h'] else (p.v,p.u)
  for _ in range(int(4+L/70)):x0,y0,l,b,sl,t_=g.uniform(0,L),g.uniform(0,S),g.uniform(20,210),g.uniform(.6,3.4),g.normal(0,.08),g.uniform(.35,1.);a_=u-x0;sc_=np.maximum(sc_,t_*ga(v-y0-sl*a_,b)*step(np.abs(a_),l*.5,l*.1)*sat(.3+.9*q.film))
 c=mix(c,.78*sc_*wall,(52,49,46));r=r+.06*sc_
 # runs of old cleaner and drips on every upright side
 for _ in range(11 if max(p.t['w'],p.t['h'])>400 else 0):
  x0,z0,l,b=g.uniform(-1450,1450),g.uniform(400,640),g.uniform(60,190),g.uniform(4,11);t_=z0-p.z;k=wall*ga(p.x-x0-.04*n(far)*20,b)*step(t_,0,14)*np.exp(-np.maximum(t_,0)/l);c=mix(c,.62*k*sat(.4+q.film),(126,102,70));r=r+.05*k
 lo=step(p.z,400,240)*low_dirt;c=mix(c,.5*lo*sat(.35+q.film+.25*q.cloud),(88,77,62));r=r+.1*lo
 if k0.startswith('rail_') and not k0.startswith(('rail_plate','rail_boss')): # palms have polished the top bar and left grease beside it
  top=step(p.N[...,2],.0,.7);grip=sat(top*(.45+.3*q.cloud));c=c*(1+.03*grip)[...,None];r=r-.16*grip;c=mix(c,.38*sat(q.hand*.7+.4*q.film)*sat(1-top)*(np.abs(p.N[...,2])<.6),(120,106,84))
  if 'rail_head-1' in k0:t_=step(np.abs(p.x-905),22,19)*(p.z>900);c=mix(c,.55*t_*sat(.3+.9*q.film),(196,180,140));r=r+.25*t_;c=mix(c,.5*ga(np.abs(p.x-905)-20.5,1.)*(p.z>900),(88,78,62)) # tape left on the rail
 if k0=='side_beam-1':
  for x0,W_ in((-1195,34),(470,60)):d=np.maximum(np.abs(p.x-x0)-W_,np.abs(p.z-519)-15)+2*n(p.S('SurfaceImperfections008',k=8,i=85));t_=step(d,1.,-1.)*sat(.3+.9*q.film);c=mix(c,.42*t_,(142,124,88));r=r+.25*t_
 if k0.startswith(('shoulder','pan','deck')):
  k=step(spots(p,21,24,.05)+.35*spots(p,24,5,.3)+.12*q.cloud,0,1.5)*(1. if k0.startswith('shoulder') else .75)*sat(.35+.8*n(sp0:=p.S('PaintedMetal012','Roughness',3.,23))*.5+.35);sp=p.S('PaintedMetal012','Color',3.,22);c=mix(c,.6*k,(136,92,58));c=mix(c,.5*k*step(n(sp),.1,-1.2),(86,52,32));r=r+.2*k
 q.grime=q.grime*(.45+.55*sat(p.crease+1.4*sat(.8-p.ao)+q.low));q.dust=q.dust*1.1
 return dirt(p,q,c,r,m,h,s)
def enamel(p,w):return coat(p,w,(203,203,196)) if p.key.startswith('rail') else coat(p,w)
def pan(p,w):
 c,r,m,h,s=coat(p,w,(188,198,184),.8)
 if w:
  k=sat(.3+.4*n(p.S('SurfaceImperfections014',k=1.2,i=3)))*sat(p.N[...,2]);c=mix(c,.55*k,(126,118,104));r=r+.25*k
  st=ga(np.abs((p.y+37*np.sin(p.x/210))%220-110),16)*sat(-p.N[...,2])*sat(n(p.S('SurfaceImperfections016',k=.8,i=9))*.4+.3);c=mix(c,.4*st,(112,101,84))
 return c,r,m,h,s
def zinc(p,w):
 c,r,m,h,s=metal(p,w,(176,176,172),'Metal041A',5.,2.4,.38,.06,.45,.35 if p.key.startswith(('fork','post','crown')) else .8,.8);return c,r,m,h,s
weld=enamel
def plastic(p,w,base,rough=.52,scan='Plastic012B',soilk=1.,relief=9.):
 a=n(p.S(scan,'Roughness',5,3));c=full(p,base)*(1+.02*a)[...,None];r=rough+.03*a;m=np.zeros(p.shape,'f');h=np.full(p.shape,.5,'f')+.006*a;s=p.slope('Plastic010',6,relief,4)
 if not w:return c,r,m,h,s
 q=soil(p);c=c*(1+.05*q.cloud)[...,None];rub=sat(p.crest*(.35+.5*q.cloud));hi=np.minimum(np.array(base)*1.35+18,215);c=mix(c,.4*rub,hi);r=r-.05*rub;k=sat(q.scr*(.4+.5*q.cloud));c=mix(c,.4*k,hi);h=h-.04*k;q.grime=q.grime*soilk;q.dust=q.dust*soilk*1.3;return dirt(p,q,c,r,m,h,s)
def motor(p,w):
 c,r,m,h,s=plastic(p,w,(60,62,62),.56,relief=12.)
 if w and p.key.startswith('motor'):k=step(p.z,470,545)*sat(.4+.5*n(p.S('SurfaceImperfections014',k=1.4,i=8)));c=mix(c,.5*k,(128,121,108));r=r+.2*k
 if w and p.key.startswith('actuator'):k=step(p.x,325,290)*sat(.4+.5*soil(p).film);c=mix(c,.7*k,(24,22,19));r=r-.2*k # grease at the rod end
 return c,r,m,h,s
def black(p,w):return plastic(p,w,(34,34,33),.5,relief=6.)
def cord(p,w):
 c,r,m,h,s=plastic(p,w,(148,147,140),.56,'Plastic012A',1.4,5.);return c,r,m,h,s
def rubberlike(p,w,base,kick=1.):
 a=n(p.S('Rubber002','Color',4,3)) if 'Rubber002' in sc.ROWS else n(p.S('Rubber004','Roughness',4,3));c=full(p,base)*(1+.035*a)[...,None];r=.70+.04*a;m=np.zeros(p.shape,'f');h=np.full(p.shape,.5,'f')+.01*a;s=p.slope('Rubber004',4,8,4)
 if not w:return c,r,m,h,s
 q=soil(p);c=c*(1+.06*q.cloud)[...,None];k=sat(q.scr*1.2+.8*step(spots(p,3,5,.12),0,.4))*kick;c=mix(c,.5*k,(44,42,40));r=r+.04*k;q.grime=q.grime*.9;return dirt(p,q,c,r,m,h,s)
def rubber(p,w):
 c,r,m,h,s=rubberlike(p,w,(108,111,109))
 if w and p.key.startswith('tire'): # running face: smooth, dark, with hair-fine cuts and one grit stripe
  ax=np.abs(p.v-p.t['h']/2) if p.t['grain']=='u' else np.abs(p.u-p.t['w']/2);t=step(ax,13,8)*('t' in p.key.split('/')[1]);c=mix(c,.5*t,(66,64,60));r=r-.12*t
  g=step(spots(p,6,2.2,.03),0,.4)*t;c=mix(c,.8*g,(30,29,28));h=h-.07*g
 return c,r,m,h,s
def greyrub(p,w):return rubberlike(p,w,(122,124,120))
def hub(p,w):
 c,r,m,h,s=plastic(p,w,(158,158,151),.5,relief=5.)
 if w:q=soil(p);k=sat(.5*sat(.95-p.ao)+.25+.3*q.cloud);c=mix(c,.45*k,(94,84,70));r=r+.12*k
 return c,r,m,h,s
def red(p,w):
 if p.key.startswith('number'):
  c=full(p,(140,30,28));a=n(p.S('Plastic012A','Roughness',6,3));r=.4+.03*a;m=np.zeros(p.shape,'f');h=np.full(p.shape,.5,'f');s=p.slope('Plastic010',6,3.,4)
  if p.key.endswith('n_top'):
   im=Image.new('L',(2030,480),0);d=ImageDraw.Draw(im);d.text((1015,240),'INF-04',font=font('arialbd.ttf',250),fill=255,anchor='mm');t=stamp(p,im,p.t['w'],p.t['h'])/255;c=mix(c,t,(214,209,196));h=h-.12*t;r=r+.15*t
   if w:c=mix(c,.4*t*sat(.4+.4*n(p.S('SurfaceImperfections014',k=6,i=1))),(120,104,84))
  if w:q=soil(p);k=sat(q.scr*1.1);c=mix(c,.35*k,(190,120,112));c=c*(1+.05*q.cloud)[...,None];r=r+.12*q.film;return dirt(p,q,c,r,m,h,s)
  return c,r,m,h,s
 c,r,m,h,s=plastic(p,w,(134,40,32),.52,'Plastic012A',1.,9.)
 if w:q=soil(p);x=p.u-p.t['w']/2;y=p.v-p.t['h']/2;k=np.exp(-(x/30)**2-(y/17)**2)*sat(p.N[...,2]*1.4)*(p.t['w']>50);c=mix(c,.5*k,(172,96,84));r=r-.14*k;k=sat(1.1*sat(.9-p.ao));c=mix(c,.55*k,(50,38,31))
 return c,r,m,h,s
def paperlike(p,im,w,base,rough=.38,seed=0,clear=True):
 "Printed foil sticker under a thin gloss film, scuffed and lifted at two corners."
 W,H=p.t['w'],p.t['h'];face=p.key.endswith('_top');c=stamp(p,im,W,H) if face else full(p,base);r=np.full(p.shape,rough,'f');m=np.zeros(p.shape,'f');h=np.full(p.shape,.5,'f');s=p.slope('Paper004',9,2.,95)
 if w and face:
  q=soil(p);c=c*(1+.03*q.cloud)[...,None];c=c*np.array([1.,.975,.90],'f');sc2=sat(p.S('Scratches003',k=9,i=3)*1.5)*sat(.3+.5*q.cloud);c=mix(c,.4*sc2,(178,172,158));r=r+.2*sc2
  e=np.minimum(np.minimum(p.u,W-p.u),np.minimum(p.v,H-p.v));k=np.exp(-e/1.1)*sat(.4+q.film);c=mix(c,.55*k,(96,84,66))
  for cx,cy,R in((0,H,6.),(W,0,4.5)):d=np.hypot(p.u-cx,p.v-cy)+1.3*n(p.S('SurfaceImperfections008',k=14,i=5));t=step(d,R,R-1.);c=mix(c,t,(186,178,160));r=r+.3*t;h=h-.05*t
  k=sat(p.S('Fingerprints002',k=8,i=7));r=r+.12*k*q.film;c=mix(c,.18*sat(q.film*q.speck),(120,108,88))
 return c,sat(r),m,h,s
def wordmark(col,W,H,bg,share=.62):
 a=Image.open(BR/'wordmark.png').getchannel('A');a=a.crop(a.getbbox());k=20;im=Image.new('RGB',(int(W*k),int(H*k)),bg);ww=int(W*k*share);hh=int(a.height*ww/a.width)
 if hh>H*k*.62:hh=int(H*k*.62);ww=int(a.width*hh/a.height)
 a=a.resize((ww,hh),Image.LANCZOS);im.paste(Image.new('RGB',a.size,col),((im.width-ww)//2,(im.height-hh)//2),a);return im
def foil(p,w):
 im=wordmark((214,210,198),p.t['w'],p.t['h'],(30,31,33),.6);c,r,m,h,s=paperlike(p,im,w,(150,149,145),.34);return c,r,m,h,s
def caution(p,w):
 im=Image.new('RGB',(2720,600),(33,33,34));d=ImageDraw.Draw(im);d.rectangle((0,0,2720,190),fill=(196,120,30));d.text((1360,97),'CAUTION',font=font('arialbd.ttf',150),fill=(22,20,18),anchor='mm')
 for i,t in enumerate(('KEEP HANDS CLEAR','WHEN LOWERING BED')):d.text((1360,295+i*170),t,font=font('arialbd.ttf',128),fill=(216,212,200),anchor='mm')
 return paperlike(p,im,w,(150,149,145),.36)
def push(p,w):
 im=Image.new('RGB',(920,300),(30,30,31));d=ImageDraw.Draw(im);d.text((460,150),'PUSH',font=font('arialbd.ttf',210),fill=(212,208,196),anchor='mm');return paperlike(p,im,w,(120,119,115),.36)
def tag(p,w):
 im=Image.new('RGB',(1400,600),(206,205,196));d=ImageDraw.Draw(im);lg=Image.open(LB/'stilwater-memorial-hospital.png').convert('RGBA');W_=int(30*20);H_=int(W_*lg.height/lg.width);lg=lg.resize((W_,H_),Image.LANCZOS);im.paste(lg,(40,(600-H_)//2),lg)
 d.text((680,120),'PROPERTY OF',font=font('arialbd.ttf',74),fill=(40,44,58),anchor='lm');d.text((680,215),'STILWATER MEM. HOSP.',font=font('arialbd.ttf',58),fill=(40,44,58),anchor='lm');d.text((680,470),'SMH 004417',font=font('cour.ttf',96),fill=(34,34,36),anchor='lm',stroke_width=2,stroke_fill=(34,34,36))
 g=np.random.default_rng(4417);x=684
 while x<1330:b=int(g.integers(3,10));d.rectangle((x,280,x+b,400),fill=(30,30,32));x+=b+int(g.integers(4,11))
 return paperlike(p,im,w,(200,198,188),.42)
def motorlabel(p,w):
 im=Image.new('RGB',(1520,1000),(188,187,180));a=wordmark((26,26,28),30,8,(188,187,180),.98).resize((600,160));im.paste(a,(50,40));d=ImageDraw.Draw(im);f=font('arial.ttf',62);fb=font('arialbd.ttf',62)
 for i,(a_,b_) in enumerate((('MODEL','B850-DU'),('VOLTS','120 V~  60 Hz'),('AMPS','3.2 A'),('DUTY','10% INTERMITTENT'),('SER. NO.','85-20417'))):y=290+i*112;d.text((56,y),a_,font=f,fill=(30,30,32),anchor='lm');d.text((470,y),b_,font=fb,fill=(30,30,32),anchor='lm');d.line((50,y+54,1470,y+54),fill=(80,80,80),width=4)
 d.text((56,900),'DISCONNECT POWER BEFORE SERVICING',font=font('arialbd.ttf',60),fill=(150,34,28),anchor='lm');d.rectangle((14,14,1506,986),outline=(40,40,42),width=6);return paperlike(p,im,w,(180,179,172),.40)
def oak(p,w):
 "Printed oak laminate, grain across the bed. Outer faces look away from the mattress."
 W1=p.S('Wood066','Color',2.1,1,True);W2=p.S('Wood066','Color',5.2,2,True);V=p.S('european_walnut_veneer_05','Color',3.4,3,True);a,b,v=n(W1),n(W2),n(V);t=sat(.5+.22*a+.10*b+.05*v)
 c=mix(full(p,(98,61,39)),t,(150,102,69));r=.40+.02*b;m=0*r;h=.5+.012*b+.008*v;s=.8*p.slope('Wood066',5.2,3.5,2,True)
 if not w:return c,r,m,h,s
 q=soil(p);head=p.key.startswith('head');back=np.sign(p.N[...,0])==(1 if head else -1);z0=799 if head else 642;c=c*(1+.03*q.cloud)[...,None];c=mix(c,.10+.06*sat(q.cloud),(168,142,112)) # faded by years of cleaner
 wipe=sat(.5+.5*np.sin(np.hypot(p.y+300,p.z-z0+420)/38+.7*q.cloud));r=r-.05*wipe+.08*q.film
 g=sat(p.S('Scratches003',k=2.2,i=31)*1.6)*sat(.3+.6*q.cloud);c=mix(c,.42*g,(202,168,132));r=r+.12*g;h=h-.05*g
 if back.any():
  fan=np.zeros(p.shape,'f');gg=np.random.default_rng(77+head)
  for _ in range(26 if head else 9):
   y0,zz,an,l,b_=gg.normal(330 if head else -120,150),z0+gg.uniform(90,240),gg.normal(.16,.16),gg.uniform(60,300),gg.uniform(.35,.9);u=(p.y-y0)*np.cos(an)+(p.z-zz)*np.sin(an);vv=-(p.y-y0)*np.sin(an)+(p.z-zz)*np.cos(an)+.0006*u*u;fan=np.maximum(fan,gg.uniform(.4,1.)*ga(vv,b_)*step(np.abs(u),l*.5,l*.25)*sat(.5+.7*q.film))
  c=mix(c,.8*fan*back,(216,190,158));r=r+.2*fan*back;h=h-.10*fan*back
  pale=np.exp(-((p.y-.0)/420)**2-((p.z-z0-150)/22)**2)*back*(.4+.3*q.cloud);c=mix(c,.25*sat(pale),(186,150,116))
 e=np.minimum(593-np.abs(p.y),np.minimum(np.abs(p.z-z0-70),np.abs(p.z-z0-275)));k=np.exp(-np.maximum(e,0)/9)*sat(.4+q.film);c=mix(c,.5*k,(54,38,27));r=r+.15*k
 for y0,z1 in((-395,82),(262,79),(505,268)):d=np.hypot((p.y-y0)/7.5,(p.z-z0-z1)/4.5)+.4*q.cloud;t=step(d,1.15,.9);c=mix(c,t,(176,146,108));h=h-.12*t;r=r+.35*t;c=mix(c,.6*ga(d-1.15,.16),(48,32,22))
 for y0,z1,l in((-120,232,46),(410,150,30)):t=ga(p.y-y0-.1*q.cloud*6,5)*step(z0+z1-p.z,0,6)*np.exp(-np.maximum(z0+z1-p.z,0)/l);c=mix(c,.5*t,(70,46,30));r=r-.08*t # dried drips
 k=sat(q.up+.0)*0+.24*q.film*q.speck;c=mix(c,k,(150,138,118));r=r+.2*k;return c,sat(r),m,h,s
def band(p,w):
 a=n(p.S('Plastic012A','Roughness',5,3));c=full(p,(70,46,32))*(1+.03*a)[...,None];r=.46+.03*a;m=0*r;h=.5+.006*a;s=p.slope('Plastic010',5,4.,4)
 if not w:return c,r,m,h,s
 q=soil(p);k=step(spots(p,5,3.6,.16)+.5*p.crest,0,.4);c=mix(c,.8*k,(156,126,92));h=h-.07*k;r=r+.2*k;return dirt(p,q,c,r,m,h,s)
def crease(p,seed,mm,L,ang,amp):
 "Ironed-in and slept-in creases: long, thin, slightly crooked ridges. Height in millimetres."
 g=np.random.default_rng(p.seed+seed);f=.5;H_,W_=p.shape;hh,ww=max(4,int(H_*f)),max(4,int(W_*f));a=g.standard_normal((hh,ww),dtype='f');k=p.s*f;sz=int(L*k)|1;sz=min(sz,min(hh,ww)*2-1|1,401);ker=np.zeros((sz,sz),'f');cv.line(ker,(int(sz/2-sz/2*np.cos(ang)),int(sz/2-sz/2*np.sin(ang))),(int(sz/2+sz/2*np.cos(ang)),int(sz/2+sz/2*np.sin(ang))),1.);ker/=max(1e-6,ker.sum())
 b=cv.filter2D(cv.GaussianBlur(a,(0,0),max(.6,mm*k*.6)),-1,ker,borderType=cv.BORDER_REFLECT);b=n(b);r=np.exp(-(b/.35)**2)-.35;return amp*cv.resize(cv.GaussianBlur(r,(0,0),max(.5,mm*k*.18)),(W_,H_),interpolation=cv.INTER_CUBIC)
def cloth(p,w):
 """Washed white cotton: scanned weave, thread slubs, creases, then stains, yellowing, pilling and grey hems."""
 k0=p.key.split('/')[0];pil=k0.startswith('pillow');bandp=k0=='sheet_fold';side=k0=='sheet';wall=sat((np.abs(p.y)-634)/5)*sat((818-(p.z-lift(p.x)))/12);a=n(p.S('Fabric032','Color',6,1));b=n(p.S('Fabric032','Roughness',6,1));c=full(p,(186,185,177) if pil else (187,190,190))*(1+.045*a)[...,None];r=.88+.02*b;m=np.zeros(p.shape,'f');hm=np.zeros(p.shape,'f');s=p.slope('Fabric032',6,9.,1)+.5*p.slope('cotton_jersey',11,6.,2)
 mask=sat(.45+.45*n(p.S('SurfaceImperfections008',k=.55,i=21)));mask2=sat(.4+.5*n(p.S('SurfaceImperfections008',k=.7,i=22)))
 A_=1.15 if pil else 1.;hm+=mask*crease(p,1,9,150,.25,1.5*A_)+mask2*crease(p,2,7,110,1.85,1.2*A_)+.8*crease(p,3,5,60,2.6,.8*A_)+.6*crease(p,4,4,46,.95,.6*A_)
 if not pil and not bandp: # squares the sheet was folded into at the laundry
  for x0 in(960,1290):hm+=.9*ga(p.x-x0-2*np.sin(p.y/90),2.6)-.5*ga(p.x-x0-7,5)
  for y0 in(-318,2,322):hm+=.8*ga(p.y-y0-2*np.sin(p.x/120),2.6)-.4*ga(p.y-y0-7,5)
 stitch=np.zeros(p.shape,'f')
 if pil:
  t0=np.radians(5);X,Y=p.x-1118,p.y-28;yy=-X*np.sin(t0)+Y*np.cos(t0);e=yy+318
  for o in(24,28):l=ga(e-o,1.);hm-=.8*l;stitch=np.maximum(stitch,l*(np.sin((X*np.cos(t0)+Y*np.sin(t0))*2.1)>-.2))
 if side: # loose hem: folded over twice and sewn
  zz=p.z-lift(p.x);sg=np.sign(p.y);head=p.x>1419.5;e=np.where(head,zz-748-5*np.sin(p.y/60),zz-748-9*np.sin(p.x/88+sg)-5*np.sin(p.x/37+2*sg));wl=np.maximum(wall,head*1.)
  hm+=1.6*np.sin(p.x/21+1.2*np.sin(p.x/67)+p.y/21)*step(e,70,10)*mask*wl;l=ga(e-22,1.1)*wl;hm+=.5*step(e,22,20)*wl-1.0*l;stitch=l*(np.sin((p.x+p.y*head)*2.1)>-.2)
 c=c*(1-.10*stitch)[...,None];lowp=cv.GaussianBlur(hm,(0,0),max(.6,5*p.s));valley=sat((lowp-hm)*.45);c=c*(1-.17*valley)[...,None]
 if w:
  q=soil(p);far=n(p.S('SurfaceImperfections008',k=.35,i=41));c=c*(1+.018*q.cloud+.022*far)[...,None]
  if pil:X,Y=p.x-1106,p.y-60;body=np.exp(-(X/120)**2-(Y/160)**2)*sat(p.N[...,2]*1.5)
  else:body=np.exp(-((p.x-300)/620)**2-((p.y+20)/270)**2)*sat(p.N[...,2])
  ye=sat(.26+.14*far+.85*body*(.75+.3*q.cloud));c=c*(1-(.62 if pil else .42)*ye[...,None]*np.array([.075,.115,.25],'f'));r=r-.23*sat(.22+.75*body+.22*q.cloud+.20*far) # cotton that has been lain on for years is flattened and slightly greasy, the rest stays dull
  # washed-out rims of old stains
  for x0,y0,R,t_ in(((1070,-40,52,.8),(1160,150,30,.6)) if pil else ((452,140,76,.9),(505,196,44,.8),(250,-250,108,.65),(-420,90,62,.5),(700,-330,40,.8),(660,210,56,.6),(-960,-300,84,.4),(1010,430,48,.6))):
   d=np.hypot(p.x-x0,(p.y-y0)*1.15)+.12*R*n(p.S('SurfaceImperfections008',k=2.6,i=int(R)))+.05*R*np.sin(np.arctan2(p.y-y0,p.x-x0)*5+R);up=sat(p.N[...,2]*2);c=mix(c,.60*t_*ga(d-R,2.6)*up,(148,112,66));c=mix(c,.15*t_*step(d,R,R*.55)*up,(164,134,88))
  for x0,y0,R in(() if pil else ((985,-452,6),(997,-441,3.6),(976,-463,2.6),(1330,372,4))):d=np.hypot(p.x-x0,p.y-y0)+.5*n(p.S('SurfaceImperfections008',k=9,i=3));t=step(d,R,R-1.4)*sat(p.N[...,2]*2);c=mix(c,.62*t,(104,58,42));c=mix(c,.3*ga(d-R,1.),(92,48,34)) # small old blood spots
  pl=step(spots(p,9,2.2,.05)+.6*(body-.45),0,.4)*sat(.3+body);hm+=.35*pl;c=c*(1+.02*pl)[...,None];r=r+.03*pl
  if side:k=step(e,34,4)*wl*sat(.35+.35*q.film+.3*q.cloud);c=mix(c,.36*k,(128,117,98));k=ga(zz-770,26)*sat(.1+.55*q.film)*wl*(np.abs(p.x-970)<300);c=mix(c,.36*k,(116,109,98)) # hem that has hung on the frame, gray where the rail rubs
  if bandp:k=ga(p.x-930,9)*sat(.2+.6*q.film+.2*q.cloud);c=mix(c,.24*k,(150,132,100))
  g=sat(p.crease*.5+.9*sat(.74-p.ao))*(.5+.5*q.film);c=mix(c,.34*g,(104,96,84));c=mix(c,.10*sat(q.film*q.speck),(150,140,122));li=step(q.lint,.62,.9)*.4;c=mix(c,li*.5,(120,114,106))
 h=np.clip(.5+hm*p.s/7,0,1);return c,sat(r),m,h,s
def arc(p):
 "Way across the bed over the top and down the walls, and the same way in steps of the turned end (-1 to 1)."
 zz=p.z-lift(p.x);a=np.abs(p.y);A_=np.where(zz<808,667+808-zz,np.where(a>598,598+69*np.arctan2(a-598,np.maximum(zz-808,1e-3))/(np.pi/2),a));A_=A_*np.where(p.y<0,-1,1)
 k=[667+106,667+106*.55,667+106*.25,667]+[598+69*t/6 for t in(5,4,3,2,1,0)];X=[-v for v in k]+list(np.linspace(-585,585,40))+k[::-1];return A_,np.interp(A_,X,(np.arange(len(X))+1)/(len(X)+1)*2-1),zz
def yarn(p,seed,ln,wd,turn=0.):
 "Noise drawn out along the threads: ln mm long, wd mm wide."
 g=np.random.default_rng(p.sseed+seed);a=g.standard_normal(p.shape,dtype='f');t=p.t['turned'];sx,sy=(wd,ln) if (p.t['grain']=='v')!=t else (ln,wd);return n(cv.GaussianBlur(a,(0,0),sigmaX=max(.35,sx*p.s),sigmaY=max(.35,sy*p.s)))
def wool(p,w):
 """White wool blanket: felted twill of undyed wool with a few darker natural hairs, raised nap, cream whip stitches round the cut end.
 Then years of laundry: felted, pilled, gone cream in patches, flat where people sit, gray along the rails, a few old stains."""
 k0=p.key.split('/')[0];A_,W_,zz=arc(p)
 if k0=='blanket': # far levels have a smaller or no corner fold, so the cloth under it is not left dark
  q=(p.x+1384-(803-zz)*.95);un=(zz<806)&(q>8)&(q<135)&(np.abs(p.y)>600)&(p.z>640);p.ao=np.where(un,np.maximum(p.ao,.8),p.ao);p.crease=np.where(un,0,p.crease)
 a=yarn(p,1,1.15,.36);b=yarn(p,2,.45,.4);d=yarn(p,3,4.5,1.);far=n(p.S('SurfaceImperfections008',k=.35,i=41))
 c=full(p,(213,213,208))*(1+.050*a+.045*b+.03*d+.006*far)[...,None];r=.95+.012*a;tw_=np.sin(2*np.pi*(p.su+p.sv*.62)/5.2+.9*n(p.S('SurfaceImperfections008',k=2.2,i=77)));c=c*(1+.030*tw_)[...,None];m=np.zeros(p.shape,'f');s=1.0*p.slope('Fabric036',5,8.,3)+.6*p.slope('cotton_jersey',9,7.,2);hm=.17*a+.14*b+.17*tw_
 for i,(q,t,v) in enumerate((((1.1,.36),(150,136,112),.022),((1.4,.36),(226,222,210),.05),((.9,.36),(112,100,84),.006))):f=yarn(p,20+i,*q);f=f-np.quantile(f[::5,::5],1-v);c=mix(c,.5*step(f,-.15,.35),t) # single hairs of natural brown and bright white
 fl=step(spots(p,31,2.3,.0014),0,.4);c=mix(c,.6*fl,(222,217,204));hm+=.35*fl # knots of undyed wool
 mask=sat(.45+.45*n(p.S('SurfaceImperfections008',k=.55,i=21)));mask2=sat(.4+.5*n(p.S('SurfaceImperfections008',k=.7,i=22)))
 hm+=mask*crease(p,1,34,300,.25,3.4)+mask2*crease(p,2,27,230,1.85,2.6)
 if k0=='blanket':
  for x0 in(-900,-330,250):hm+=1.1*ga(p.x-x0-3*np.sin(p.y/90),6)-.6*ga(p.x-x0-15,10)
  for y0 in(-306,12,330):hm+=1.0*ga(p.y-y0-3*np.sin(p.x/120),6)-.5*ga(p.y-y0-15,10)
  for sg in(-1,1): # drawn tight round the tucked corner
   dx,dy=p.x+1387,sg*(-p.y*1+sg*642);dd=np.hypot(dx,dy);an=np.arctan2(dy,dx+1e-3);hm+=2.*np.sin(an*17+.6*sg+dd/170)*np.exp(-((dd-160)/150)**2)
  tuck=step(zz,720,650);hm+=1.7*np.sin(p.x/27+1.3*np.sin(p.x/71)+p.y/27)*tuck*mask
 if k0=='blanket_turn': # cut end wrapped in thick yarn
  e=p.x-(598+12*np.sin(W_*4.2+2)+7*np.sin(W_*11+1)+16*W_**2);ph=(A_+.35*e)/7.6;lp=np.abs((ph%1)-.5)*2;j=int(3);l=step(lp,.80,.35)*step(e,12.5,10.5);edge_=step(e,4.5,1.5);tw=.5+.5*np.sin((A_*.6-e)*2.6);t_=np.maximum(l,edge_)
  c=c*(1-t_[...,None])+np.array((186,172,142),'f')*(.80+.32*tw)[...,None]*t_[...,None];hm+=.9*l+.5*edge_-.7*ga(e-13.5,1.8);r=r-.05*t_
 low=cv.GaussianBlur(hm,(0,0),max(.6,7*p.s));v_=sat((low-hm)*.32);hi=sat((hm-low)*.30);c=c*(1-.17*v_)[...,None]
 if w:
  q=soil(p);c=c*(1+.010*q.cloud+.012*far)[...,None];ye=sat(.14+.14*far+.12*q.cloud);c=c*(1-ye[...,None]*np.array([.02,.036,.085],'f')) # nap worn pale on the ridges
  sat_=np.exp(-((p.x+120)/420)**2-((p.y+470)/190)**2)*sat(p.N[...,2]);c=mix(c,.15*sat_*(.9+.12*q.cloud),(158,148,130));r=r-.06*sat_ # edge where people sit down
  pl=spots(p,9,2.4,.03)+.5*(sat_-.4);pl=step(pl,0,.45);hm+=.42*pl;c=c*(1+.035*pl)[...,None] # pills
  for x0,y0,R,t_,cc in((-520,180,74,.55,(150,118,74)),(-470,232,38,.5,(150,118,74)),(300,-330,58,.45,(142,118,84)),(-1010,-210,46,.4,(140,122,94)),(130,392,33,.6,(128,92,62)),(760,-160,40,.4,(146,120,82))):
   dd=np.hypot(p.x-x0,(p.y-y0)*1.15)+.14*R*n(p.S('SurfaceImperfections008',k=2.6,i=int(R)))+.05*R*np.sin(np.arctan2(p.y-y0,p.x-x0)*5+R);up=sat(p.N[...,2]*2);c=mix(c,.42*t_*ga(dd-R,3.4)*up,cc);c=mix(c,.26*t_*step(dd,R,R*.5)*up,cc) # tide lines
  dr=step(spots(p,17,4.5,.0009),0,.5)*sat(p.N[...,2]*2);c=mix(c,.5*dr,(136,116,86));hm+=.2*dr # crusted drops of food
  li=step(q.lint,.52,.86);c=mix(c,.20*li,(118,112,104));c=mix(c,.05*sat(q.film+.15*q.cloud)*sat(p.N[...,2]),(152,144,128)) # dark lint and dust show on white wool
  g=sat(p.crease*.5+.9*sat(.74-p.ao))*(.5+.5*q.film);c=mix(c,.30*g,(112,102,86))
  k=ga(zz-775,30)*sat(.15+.6*q.film)*sat(1-p.N[...,2]*1.6)*(((np.abs(p.x-675)<400)|(np.abs(p.x+607)<400))*1.);c=mix(c,.38*k,(122,115,102));r=r-.05*k # gray where the rails rub
 h=np.clip(.5+hm*p.s/7,0,1);return c,sat(r),m,h,s
def nylon(p,w):
 "Coated navy nylon of an institution mattress: tight weave, seam along the boxed side, small gathers at the cord, gray rubs."
 zz=p.z-lift(p.x);way=p.x+p.y;a=n(p.S('Fabric032','Roughness',9,1));far=n(p.S('SurfaceImperfections008',k=.5,i=41));cord=p.key.startswith('mattress_cord')
 c=full(p,(27,29,49))*(1+.05*a+.03*far)[...,None];r=.50+.03*a;m=np.zeros(p.shape,'f');s=.8*p.slope('Fabric032',9,6.,1);hm=crease(p,1,12,90,1.35,1.2)*sat(.5+.4*far)
 if not cord:
  g=step(zz,690,655);hm+=1.0*np.sin(way/7.5+1.4*np.sin(way/29))*g*sat(.55+.4*far);l=ga(zz-706,1.);hm+=.55*step(zz,706,708)-.9*l;st=l*(np.sin(way*1.9)>-.25);c=c*(1-.35*l)[...,None];c=mix(c,.55*st,(74,78,104));hm+=.35*st;hm-=1.*ga(zz-658.4,2.4)
 if w:
  q=soil(p);c=c*(1+.05*q.cloud)[...,None];ru=sat(p.S('Scratches003',k=1.4,i=66)*1.4)*sat(.3+.5*q.cloud);c=mix(c,.20*ru,(112,113,122));r=r+.10*ru
  c=mix(c,.11*sat(q.film*.6+.3*far),(98,96,98));r=r+.12*sat(q.film);cr=step(p.crest+.25*q.cloud,.35,.9);c=mix(c,.34*cr,(92,94,108)) # coating rubbed gray
  g=sat(p.crease*.6+.9*sat(.7-p.ao));c=mix(c,.30*g,(48,44,42));dr=step(spots(p,17,5,.003),0,.4);c=mix(c,.42*dr,(132,126,116));r=r+.15*dr;li=step(q.lint,.6,.9);c=mix(c,.5*li,(170,168,164))
 h=np.clip(.5+hm*p.s/7,0,1);return c,sat(r),m,h,s
def lawtag(p,w):
 im=Image.new('RGB',(1160,880),(214,211,200));d=ImageDraw.Draw(im);k=(34,34,38);f=font('arialbd.ttf',150);d.text((580,110),'ULTOR',font=f,fill=k,anchor='mm');d.line((60,205,1100,205),fill=k,width=8)
 for y,t,z in((275,'HOSPITAL MATTRESS',84),(375,'ALL NEW MATERIAL',74),(465,'POLYURETHANE FOAM  100%',68),(555,'36 x 82 x 6 IN.',74),(655,'MEETS 16 CFR 1632',68),(755,'DO NOT REMOVE THIS TAG',68)):d.text((580,y),t,font=font('arialbd.ttf',z),fill=k,anchor='mm')
 d.rectangle((24,24,1135,855),outline=(120,118,112),width=5);return paperlike(p,im,w,(200,196,184))
if __name__=='__main__':run(globals())
