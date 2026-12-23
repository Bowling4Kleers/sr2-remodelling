"""Finishes shared by the steel files: enamel with chips and grime, aluminium, chrome lock, name plate, typed cards, wood board."""
from painter import *
BR=Path(__file__).resolve().parents[1]/'Brand'
AT={} # set by the model: half sizes hx hy, lock, plate, pulls, scrapes, base, texts
def spots(p,seed,mm,cover):
 "Ragged spots about mm wide covering roughly `cover` of the surface."
 g=np.random.default_rng(p.seed+seed);a=n(cv.GaussianBlur(g.standard_normal(p.shape,dtype='f'),(0,0),max(.5,mm*p.s*.35)))+.35*n(cv.GaussianBlur(g.standard_normal(p.shape,dtype='f'),(0,0),max(.5,mm*p.s*.1)));return a-np.quantile(a[::7,::7],1-cover) if a.size>400 else a-9
def wood(p,w):
 """Printed reddish laminate: long grain along the board, darker cathedral bands, fine pores."""
 W1=p.S('Wood066','Color',2.1,1,True);W2=p.S('Wood066','Color',5.2,2,True);a,b=n(W1),n(W2);t=sat(.5+.21*a+.10*b)
 c=mix(np.broadcast_to(np.array([66,35,21],'f'),(*p.shape,3)).copy(),t,(124,71,43));r=.47+.02*b;m=0*r;h=.5+.012*b;s=.8*p.slope('Wood066',5.2,3.5,2,True)
 if not w:return c,r,m,h,s
 q=soil(p);wipe=sat(.5+.5*np.sin(np.hypot(p.x+520,p.y+700)/46+.6*q.cloud));r=r-.05*wipe+.05*q.film;c=c*(1-.03*q.cloud)[...,None]
 for cx,cy,R,k in((-205,-300,41,.8),(-120,-338,39,.4)):
  d=np.hypot(p.x-cx,p.y-cy);an=np.arctan2(p.y-cy,p.x-cx);e=np.exp(-((d-R)/1.1)**2)*sat(.55+.5*np.sin(an*1.+k*5)+.3*q.cloud)*k;c=mix(c,.5*e,(214,190,160));r=r+.22*e
 g=sat(p.S('Scratches003',k=2.1,i=31)*1.5)*sat(.25+.6*q.cloud);c=mix(c,.38*g,(196,158,120));r=r+.12*g;h=h-.05*g
 e=np.minimum(325-np.abs(p.x),455-np.abs(p.y));c=mix(c,.75*np.exp(-np.maximum(e,0)/1.1),(38,26,19));k=sat(np.exp(-np.maximum(e,0)/16)*(.35+q.film)+.75*step(p.y,300,455)*(.35+.8*q.film*q.speck))
 c=mix(c,.42*k,(150,140,124));r=r+.24*k
 d=np.hypot((p.x-318)/7.,(p.y+230)/3.4)+.35*q.cloud;ch=step(d,1.1,.9);c=mix(c,ch,(112,80,52));r=r+.35*ch;h=h-.10*ch # chip at the seam with raw board
 for cx,cy in((-60,60),(170,250)):d=np.hypot(p.x-cx,p.y-cy);k=np.exp(-((d-9)/1.6)**2)*.6;c=mix(c,.4*k,(120,70,42));h=h-.03*np.exp(-(d/9)**4) # pressed foot marks
 return c,r,m,h,s
def edgev(p,w):
 a=n(p.S('Plastic012A','Roughness',5,3));c=np.array([50,51,52],'f')*(1+.02*a)[...,None];r=.54+.03*a;m=0*r;h=.5+.006*a;s=p.slope('Rubber004',7,5.,4)
 if not w:return c,r,m,h,s
 q=soil(p);f=step(p.y,-440,-470)*np.exp(-(p.x/210)**2);r=r-.17*f*(.6+.4*q.cloud);c=c*(1+.12*f)[...,None]
 rub=sat(p.crest*(.35+.5*q.cloud));c=mix(c,.35*rub,(104,103,100));k=sat(q.scr*(.4+.5*q.cloud));c=mix(c,.5*k,(116,114,110));h=h-.05*k
 co=np.exp(-np.hypot(np.abs(p.x)-344,np.abs(p.y)-474)/11);nick=step(spots(p,5,3.,.3),0,.25)*sat(1.6*co);c=mix(c,.8*nick,(140,137,131));h=h-.09*nick
 cut=np.exp(-((p.y+300+.3*(p.z-866))/.55)**2)*(p.x>330)*step(np.abs(p.z-868),12,9);c=mix(c,.8*cut,(150,147,140));h=h-.12*cut
 seam=np.exp(-np.abs(np.maximum(326-np.abs(p.x),456-np.abs(p.y))+1.4)/1.3)*(p.z>880) if False else np.exp(-np.maximum(0,np.maximum(np.abs(p.x)-325,np.abs(p.y)-455))/1.2)*(p.z>881);c=mix(c,.7*seam,(34,27,21));r=r+.2*seam
 k=sat(q.up*(.15+.5*q.film*q.speck)+.35*q.film*(p.z<870));c=mix(c,.3*k,(136,128,115));r=r+.14*k
 j=np.exp(-((p.x-210)/.35)**2)*(p.y>470);c=mix(c,.8*j,(24,24,24));h=h-.1*j;return c,sat(r),m,h,s
def backer(p,w):
 a=n(p.S('Chipboard005','Color',2.4,6));c=np.array([104,84,62],'f')*(1+.13*a)[...,None];r=.84+.03*a;m=0*r;h=.5+.03*n(p.S('Chipboard005','Height',2.4,6));s=p.slope('Chipboard005',2.4,8,6)
 if w:
  q=soil(p);e=np.minimum(323-np.abs(p.x),453-np.abs(p.y));g=np.exp(-e/6)*step(q.cloud,-.2,.8);c=mix(c,.6*g,(132,92,44));r=r-.45*g;k=.35+.4*q.film;c=mix(c,.4*k,(120,112,100))
  t=np.exp(-((p.y-120-.12*p.x)/1.)**2)*(p.x>306);c=mix(c,.7*t,(48,46,46))
 return c,r,m,h,s
def years(p,q,c,r,h):
 "Marks that read from across the room: dirt climbing from the floor, dull runs from old spills, tape left behind, bright rubbed corners."
 up=np.abs(p.N[...,2])>.6;wall=~up;g=np.random.default_rng(p.seed+501);far=n(p.S('SurfaceImperfections008',k=.45,i=81))
 k=wall*np.exp(-np.maximum(0,p.z-20)/(150+55*far.clip(-1.5,1.5)))*sat(.45+.5*q.film+.2*q.cloud);c=mix(c,.56*k,(66,58,47));r=r+.12*k
 a=np.where(np.abs(p.N[...,0])>.6,p.y,p.x);wob=5*n(p.S('SurfaceImperfections008',k=.9,i=83))
 for _ in range(4):
  x0,z0,L,b=g.uniform(-.85,.85)*(AT['hy'] if np.abs(p.N[...,0]).mean()>.6 else AT['hx']),g.uniform(.45,1.)*AT['lock'][1],g.uniform(160,620),g.uniform(3,9);d=np.abs(a-x0-wob*.5);t=z0-p.z;k=wall*np.exp(-(d/b)**2)*step(t,0,30)*np.exp(-np.maximum(t,0)/L)*sat(.45+.6*q.film);c=mix(c,.42*k,(72,61,47));r=r+.08*k # runs
 if (np.abs(p.N[...,0]).mean()>.6 or p.N[...,1].mean()<-.6) and min(p.t['w'],p.t['h'])>250:
  for _ in range(3): # tape and label leftovers, square to the case
   x0,z0,W,H,t=g.uniform(-.7,.7)*(AT['hy'] if np.abs(p.N[...,0]).mean()>.6 else AT['hx']),g.uniform(.35,.95)*AT['lock'][1],g.uniform(16,60),g.uniform(9,22),g.normal(0,.05);e=np.maximum(np.abs(a-x0+t*(p.z-z0))-W,np.abs(p.z-z0-t*(a-x0))-H)+1.5*n(p.S('SurfaceImperfections008',k=9,i=85));k=step(e,1.,-1.)*sat(.25+.9*q.film+.35*q.cloud);c=mix(c,.42*k,(148,136,108));r=r+.20*k;h=h+.02*k
 return c,sat(r),h
def paintcoat(p,w,base=None):
 a=n(p.S('PaintedMetal014','Roughness',9,61));c=np.broadcast_to(np.array(base or AT['paint'],'f'),(*p.shape,3))*(1+.016*n(p.S('Metal041A','Color',6,62)))[...,None];r=.45+.02*a;m=np.zeros(p.shape,'f');h=np.full(p.shape,.5,'f');s=1.12*p.slope('Plastic010',5,6.,64)
 if not w:return c,r,m,h,s
 q=soil(p);side=np.abs(p.N[...,0])>.6;back=p.N[...,1]>.6;front=p.N[...,1]<-.6;c=c*(1+.026*q.cloud+.026*n(p.S('SurfaceImperfections008',k=.8,i=71)))[...,None];c,r,h=years(p,q,c,r,h)
 # chips: folded edges, corners of the case and drawers, base rail
 cor=np.exp(-np.maximum(0,AT['hx']-np.abs(p.x))/5.)*np.exp(-np.maximum(0,AT['hy']-np.abs(p.y))/5.);low=np.exp(-np.maximum(0,p.z-5)/26.);base_=(p.z<47)&front
 bias=np.maximum.reduce([1.25*p.crest*(.55+.35*q.cloud),.9*cor*(.5+.4*q.cloud),.55*low,.32*base_])
 e=spots(p,11,2.6,.5)*.30;big=np.maximum.reduce([.95*p.crest*sat(.5+.6*q.cloud),1.0*cor*sat(.6+.5*q.cloud),.6*low]);ch=np.maximum(step(bias+e-.95,0,.10),step(big+.34*spots(p,14,8.,.45)-1.02,0,.09));scrape=np.zeros(p.shape,'f')
 # long scrapes on the right side, a diagonal group on the lower drawer
 for y0,z0,L,sl in AT['side_scrapes']:scrape=np.maximum(scrape,np.exp(-((p.z-z0-sl*(p.y-y0)-1.2*q.cloud)/1.1)**2)*step(np.abs(p.y-y0),L*.5,L*.42)*(p.N[...,0]>.6))
 for x0,z0,L in AT['front_scrapes']:t=(p.x-x0)*.86+(p.z-z0)*.5;d=-(p.x-x0)*.5+(p.z-z0)*.86;scrape=np.maximum(scrape,np.exp(-(d/.8)**2)*step(np.abs(t),L*.5,L*.4)*(p.N[...,1]<-.6))
 scrape*=sat(.6+.5*n(p.S('Scratches003',k=3,i=77)));sr=sat(p.S('Scratches003',k=1.7,i=66)*1.4)*sat(.2+.5*q.cloud)
 c=mix(c,.5*sr,(158,160,159));h=h-.04*sr;c=mix(c,.85*scrape,(168,166,160));r=r+.08*scrape;h=h-.06*scrape
 deep=step(spots(p,12,1.6,.45),-.1,.5)*ch;tone=mix(np.broadcast_to(np.array([150,146,138],'f'),(*p.shape,3)).copy(),deep,(92,58,38));c=c*(1-ch[...,None])+tone*ch[...,None];r=r*(1-ch)+.6*ch;m=m+.55*ch*(1-deep);h=h-.09*ch
 halo=sat(cv.GaussianBlur(ch,(0,0),1.6*p.s)*1.3-ch);c=mix(c,.42*halo,(120,88,62));r=r+.1*halo
 ru=np.exp(-np.maximum(0,p.z-5)/5.)*step(spots(p,13,9,.55)+.3*q.cloud,0,.5)*(~base_|(p.z<14));c=mix(c,.85*ru,(98,62,40));r=r+.3*ru;m=m*(1-ru)
 if front.any():
  grease=0
  for z in AT['pulls']:grease=grease+np.exp(-((np.hypot((p.x-20)/105,(p.z-z)/62))**2.2))
  g=sat(grease*(.6+.35*q.cloud+.35*q.hand))*front;c=mix(c,.48*g,(78,71,60));r=r-.08*g*(1-q.film)
  f=np.zeros(p.shape,'f')
  for x0,z0,L,sl in((-150,24,60,.3),(-90,18,44,-.2),(40,27,70,.12),(170,20,50,.35),(230,30,34,-.1)):f=np.maximum(f,np.exp(-((p.z-z0-sl*(p.x-x0))/1.7)**2)*step(np.abs(p.x-x0),L*.5,L*.2))
  c=mix(c,.62*f*base_*sat(.4+.8*q.film),(36,35,35))
  j=(np.exp(-((np.abs(p.x)-281)/.5)**2))*(p.z<46);c=mix(c,.7*j,(40,39,38))
  dent=sum(np.exp(-((p.x-a_)/13)**2-((p.z-b_)/9)**2) for a_,b_ in AT['dents'])*front;h=h-.16*dent
 if side.any():h=h-side*(.22*np.exp(-((p.y+190)/26)**2-((p.z-560)/18)**2)+.15*np.exp(-((p.y-240)/17)**2-((p.z-230)/22)**2))
 if back.any():
  lap=(p.x-268);e=np.exp(-(lap/.7)**2)*back;c=mix(c,.7*e,(66,64,60));h=h-.14*e+.05*step(lap,0,1.)*back
  z=(p.z-50)%100-50;wd=np.exp(-((np.hypot(lap+9,z)-3.2)/.8)**2)*back;h=h-.09*wd;c=c*(1-.10*wd)[...,None]
 q.film=q.film*.6;q.grime=q.grime*(.55+.45*sat(p.crease+1.4*sat(.8-p.ao)+q.low));st=sat(n(p.S('Smear003',k=1.2,i=81)) if 'Smear003' in sc.ROWS else q.cloud)*.10*(~front);c=mix(c,st,(108,101,90))
 return dirt(p,q,c,r,m,h,s)
def enamel(p,w):return paintcoat(p,w)
enamelb=enamel
def alu(p,w):
 c,r,m,h,s=metal(p,w,(176,177,176),'Metal009',5.,2.2,.36,.04,.35,.0,.7)
 if w:
  q=soil(p);g=sat(step(p.S('Fingerprints002',k=8,i=7),.2,.8));grip=('pull' in p.key)*step(np.abs(p.x),46,20);r=r-.13*grip+.03*g;c=c*(1+.07*grip)[...,None];k=sat(1.15*sat(.80-p.ao)+.6*p.crease);c=mix(c,.6*k,(54,48,41));r=r+.25*k;m=m*(1-.6*k)
 return c,r,m,h,s
def chrome(p,w):
 c,r,m,h,s=metal(p,w,(196,197,198),'Metal049B',8,1.2,.14,.03,.18,.25,.3);x,z=p.x-AT['lock'][0],p.z-AT['lock'][1]
 if 'plug' in p.key: # stamped number above the slot, key scratches around it
  im=np.zeros((240,480),'uint8');I_=Image.fromarray(im);ImageDraw.Draw(I_).text((240,120),'173E',font=ImageFont.truetype(FONT+'arialbd.ttf',150),fill=255,anchor='mm');u=np.float32((x-4.7)/2.4*240+240);v=np.float32(120-(z-3.4)/1.2*120);t=cv.remap(cv.GaussianBlur(np.array(I_).astype('f')/255,(0,0),9),u,v,cv.INTER_LINEAR,borderValue=0);h=h-.22*t;c=c*(1-.35*t)[...,None];r=r+.15*t
  if w:
   an=np.arctan2(z,x);d=np.hypot(x,z);k=sat(np.exp(-((d-4.6)/2.2)**2)*step(n(p.S('Scratches003',k=20,i=5)),.6,1.6));c=c*(1-.12*k)[...,None];r=r+.2*k
 if w:q=soil(p);k=step(spots(p,3,.35,.02),0,.3);c=mix(c,.7*k,(96,66,44));r=r+.3*k;m=m*(1-.5*k);k=sat(1.1*sat(.75-p.ao));c=mix(c,.6*k,(48,43,37));r=r+.3*k
 return c,r,m,h,s
def steel(p,w):return metal(p,w,(150,148,144),'Metal049B',5,2,.42,.05,.4,.9,.5)
def rust(p,w):
 a=p.S('Rust003','Color',2.2,7);t=n(a);c=np.array([96,84,74],'f')*(1+.10*t)[...,None];r=.74+.04*t;m=0*r+.1;h=.5+.02*t;s=p.slope('Rust003',2.2,5,7)
 e=np.minimum(300-np.abs(p.x),435-np.abs(p.y));k=sat(np.exp(-e/70)*1.1+.35*t);c=mix(c,.7*k,(110,66,38));c=mix(c,.6*np.exp(-e/14)*sat(.6+.4*t),(126,127,126));bead=np.exp(-((np.abs(p.x)-60)/2.2)**2);h=h+.12*bead;return c,r,m,h,s
def plate(p,w):
 "Name plate pressed into the top rail: raised frame lines and wordmark on dark ground."
 if AT.get('name'): # another Stilwater maker, set as plain text because its logo in the game is only a few dozen pixels
  I_=Image.new('L',(2400,400));ImageDraw.Draw(I_).text((1200,200),AT['name'],font=ImageFont.truetype(FONT+'arialbd.ttf',210),fill=255,anchor='mm');a=np.asarray(I_).astype('f')/255
 else:a=np.asarray(Image.open(BR/'wordmark.png').getchannel('A')).astype('f')/255
 ys,xs=np.where(a>.5);a=a[ys.min():ys.max()+1,xs.min():xs.max()+1];H,W_=a.shape;hh=min(7.2,31.*H/W_);k=H/hh;x,z=p.x,p.z-AT['plate'];f=max(.05,1/(p.s*k)*1.0)
 small_=cv.resize(a,None,fx=min(1,max(.02,p.s*2/k)),fy=min(1,max(.02,p.s*2/k)),interpolation=cv.INTER_AREA);sx=small_.shape[1]/(W_/k);sy=small_.shape[0]/hh
 t=cv.remap(small_,np.float32((x+W_/k/2)*sx),np.float32((hh/2-z)*sy),cv.INTER_LINEAR,borderValue=0);d=np.minimum(18-np.abs(x),5.7-np.abs(z));fr_=np.exp(-((d-.2)/.35)**2);up=np.maximum(t,fr_);print('plate',W_/k,'mm wide')
 c,r,m,h,s=metal(p,w,(172,172,170),'Metal009',6,2,.36,.04,.35,.0,.6);c=mix(c,(1-up)*.86,(74,75,75));r=r+.18*(1-up);m=m*(.25+.75*up);h=h-.1+.34*up
 if w:q=soil(p);k=(1-up)*(.25+.5*q.film);c=mix(c,.5*k,(52,46,39))
 return c,r,m,h,s
def paper(p,w):
 "Typed card, slightly tilted, brown at the rim."
 q_=12;W1,H1=90,44;im=Image.new('RGB',(W1*q_,H1*q_),(218,205,174));d=ImageDraw.Draw(im);o=ImageFont.truetype(FONT+'cour.ttf',int(5.2*q_*1.5));lines=AT['cards'][int(''.join(k for k in p.key.split('_card')[0] if k.isdigit()))];up=len(lines)>1;g=np.random.default_rng(p.seed)
 for i,t in enumerate(lines):
  L=(len(t)-1)*5.6*q_;x0=W1*q_/2-L/2;y0=H1*q_/2+(i-(len(lines)-1)/2)*8.4*q_
  for j,ch in enumerate(t):v=int(g.integers(30,46));d.text((x0+j*5.6*q_,y0+g.normal(0,2.2)),ch,font=o,fill=(v,v,v+8),anchor='mm',stroke_width=1,stroke_fill=(v,v,v+8))
 im=im.rotate(1.1 if up else -.8,resample=Image.BICUBIC,fillcolor=(218,205,174));a=cv.GaussianBlur(np.asarray(im).astype('f'),(0,0),max(.5,q_/p.s*.42));c=cv.remap(a,np.float32((p.x+45)*q_),np.float32((22-(p.z-p.z[p.on].mean()))*q_),cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
 b=n(p.S('Paper004','Color',9,95));c=c*(1+.015*b)[...,None];r=.82+.02*b;m=0*r;h=.5+.008*b;s=p.slope('Paper004',9,6,95)
 if w:
  q=soil(p);z=p.z-p.z[p.on].mean();e=np.minimum(44.5-np.abs(p.x),21.5-np.abs(z));c=c*(1-(.07+.20*np.exp(-np.maximum(e,0)/3.2))[...,None]*np.array([.4,.75,1.3],'f'));k=sat(G(p.x,z,30,-13,11,8)*(.5+q.hand));c=mix(c,.36*k,(118,106,88));k=step(q.speck*q.film,.45,.8);c=mix(c,.4*k,(120,100,74))
 return c,r,m,h,s
