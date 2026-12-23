"""python -X utf8 paint.py [sheet names] [clean] [worn]. Gurney: olive yellow enamel, maroon vinyl pad, black webbing, black plastics, bare slide tubes."""
from pathlib import Path
_s=(Path.cwd().parents[1]/'Bed/R1/paint.py').read_text(encoding='utf8');exec(compile(_s[:_s.rindex("if __name__")],'bed_paint','exec'))
OL=(139,127,55);HINGE=(-186.,466.);STR=(-560.,168.)
cl=lambda p,k,i:n(p.S('SurfaceImperfections008',k=k,i=i))
def grain(p,seed,long=60.,fine=.25):
 "Fine lines along the long way of the piece: drawn metal and sliding wear."
 a=np.random.default_rng(p.seed+seed).standard_normal(p.shape,dtype='f');sx,sy=(long,fine) if p.shape[1]>=p.shape[0] else (fine,long);return n(cv.GaussianBlur(a,(0,0),sigmaX=max(.4,min(sx*p.s,200)),sigmaY=max(.4,min(sy*p.s,200))))
def thread(c,h,d,s,p,w,col=(74,34,37)):
 "One stitched line: groove, thread every 4 mm, dirt that stays in it."
 g=ga(d,1.6);h=h-.20*g;on=step(np.abs(((s/4.)%1)-.5),.40,.30)*step(np.abs(d),.8,.4);c=mix(c,.5*g*(1.2 if w else .6),(48,26,26));c=mix(c,.85*on,col if w else (120,56,60));return c,h+.24*on
def maroon(p,w):
 a=n(p.S('Leather026','Color',7,1));b=n(p.S('Leather026','Roughness',7,1));c=full(p,(101,45,49))*(1+.035*a)[...,None];r=.45+.05*b;m=np.zeros(p.shape,'f');h=np.full(p.shape,.5,'f')+.02*a;s=p.slope('Leather026',7,10.,1)+.4*p.slope('Leather032',4,6.,2);return c,r,m,h,s
def film(p,c,r,m,h,s,cut,q,f2):
 "Top film gone: woven backing, curled dirty lip."
 wv=n(p.S('Fabric031','Color',9,5));t=full(p,(140,124,104))*(1+.13*wv)[...,None];c=c*(1-cut[...,None])+t*cut[...,None];r=r*(1-cut)+.92*cut;h=h-.16*cut+.03*cut*wv;s=s*(1-cut[...,None])+p.slope('Fabric031',9,10.,5)*cut[...,None];lip=sat(cv.GaussianBlur(cut,(0,0),1.1*p.s)*1.8-cut);c=mix(c,.5*lip,(66,34,33));return c,r,m,h,s
def vinyl(p,w):
 "Pad top."
 x,y=p.x,p.y;c,r,m,h,s=maroon(p,w);ax=np.abs(x)
 for k in HINGE:
  for d in(-13,13):c,h=thread(c,h,y-k-d,x,p,w)
 if not w:return c,sat(r),m,h,s
 q=soil(p);f1,f2=cl(p,.8,21),cl(p,1.3,22);c=c*(1+.05*q.cloud+.04*f1)[...,None]
 body=sum(ga(x-a,rx)*ga(y-b,ry)*t for a,b,rx,ry,t in((8,800,120,90,1.),(-6,240,170,170,1.),(20,-60,150,130,.6),(-24,-420,140,200,.7)));body=sat(body*sat(.7+.35*f2));c=mix(c,.30*body,(128,76,76));r=r-.13*body;s=s*(1-.55*body[...,None])
 wr=crease(p,31,1.5,34,1.2,1.)+.6*crease(p,32,1.1,20,.6,1.);h=h+.07*wr*sat(.5+.5*f2);c=c*(1+.10*np.minimum(wr,0)*sat(.5+.5*f2))[...,None]
 for k in HINGE:g=ga(y-k,9)*sat(.5+.6*q.film);c=mix(c,.6*g,(58,42,38));r=r+.12*g
 for k in STR:t=step(np.abs(y-k),40,24);c=mix(c,.22*t*sat(.5+.5*f2),(74,42,42));g=ga(np.abs(y-k)-30,5)*sat(.3+.7*q.film);c=mix(c,.42*g,(116,92,82));r=r+.08*g # dust line beside each strap
 # dried puddle rings, a pale splash of disinfectant, brown drops
 d=np.hypot(x-120,(y-20)*.9)+7*np.sin(np.arctan2(y-20,x-120)*3)+4*f2;c=mix(c,.42*ga(d-66,2.4),(150,112,96));c=mix(c,.12*step(d,66,30),(130,86,78));d=np.hypot(x+150,y+330)+5*f2;c=mix(c,.36*ga(d-38,2.),(60,32,30))
 sp=step(spots(p,17,4.,.012)+.7*ga(np.hypot(x+90,y-640),90)-.4,.0,.3);c=mix(c,.45*sp,(164,140,128));r=r+.12*sp;h=h+.03*sp
 net=sat(cl(p,4,41)-.1)*step(n(p.S('PaintedMetal014','Rust',5,42)),.7,1.7)*sat(ga(y-300,70)*step(ax,120,220)+1.0*sum(ga(np.abs(y-k)-22,18) for k in HINGE)*sat(.2+.6*f2)+.7*np.exp(-(262-ax)/16)*sat(.4+.6*f2));c=mix(c,.7*net,(150,122,108));h=h-.12*net;r=r+.1*net
 bias=1.0*ga(np.hypot((x-232)*1.6,(y-296)*.55),24)+.65*np.exp(-np.maximum(0,258-ax)/5)*sat(.25+.6*f2)+.5*ga(np.hypot(ax-244,np.minimum(np.abs(y-HINGE[0]),np.abs(y-HINGE[1]))),18);cut=step(bias+.33*spots(p,11,3.,.5)-.95,0,.12);c,r,m,h,s=film(p,c,r,m,h,s,cut,q,f2)
 # slit closed with grey cloth tape, one corner rolled up
 t=np.radians(-9);X,Y=(x+168)*np.cos(t)+(y+770)*np.sin(t),-(x+168)*np.sin(t)+(y+770)*np.cos(t);ed=np.maximum(np.abs(X)-25-.5*np.sin(Y*2.1),np.abs(Y)-60-.4*np.sin(X*3.3));on=step(ed,.35,-.35);co=step(X+Y-68,0,2);on=on*(1-co);wv=n(p.S('Fabric031','Color',10,6));tp=full(p,(124,125,122))*(1+.05*wv+.06*f1)[...,None];k=sat(q.scr*.6+.5*sat(f2-.2));tp=mix(tp,.4*k,(92,86,78));c=c*(1-on[...,None])+tp*on[...,None];r=r*(1-on)+(.52+.03*wv)*on;s=s*(1-on[...,None])+p.slope('Fabric031',10,5.,6)*on[...,None];h=h*(1-on)+(.62+.05*np.sin(Y/7+2*np.sin(X/12)))*on;glue=step(ed,7,1)*(1-on)*sat(.4+.7*q.film);c=mix(c,.55*glue,(52,42,40));k=ga(X+Y-67,1.6)*(ed<1);c=mix(c,.6*k,(176,170,158))
 q.grime=q.grime*.8;q.dust=q.dust*.7;return dirt(p,q,c,r,m,h,s)
def band(p,w):
 "Side band: zip at the head end, vent eyelets, drips."
 c,r,m,h,s=maroon(p,w);x,y,z=p.x,p.y,p.z;zz=z-930;end=np.abs(y)>940
 zp=(y>930)*(np.abs(x)<205);d=zz-34;tape=step(np.abs(d),11,10)*zp;c=mix(c,.85*tape,(58,34,36));h=h-.05*tape;th=step(np.abs(d),2.8,2.2)*zp;t=np.cos(2*np.pi*x/2.6)*np.sign(d);c=mix(c,th,(112,106,92));m=m+.5*th;h=h+.12*th*t;r=r-.06*th
 ln=(np.abs(x)>200)*(np.abs(y)<940);e=np.minimum.reduce([np.hypot(y-k,zz-28) for k in(-760,-400,20,360,640,860)]);ri=ln*step(np.abs(e-5.6),1.8,1.2);ho=ln*step(e,4.,3.4);c=mix(c,ri,(128,120,100));m=m+.8*ri;r=r-.12*ri;h=h+.12*ri;c=mix(c,ho,(14,12,12));h=h-.3*ho
 if not w:return c,sat(r),sat(m),h,s
 q=soil(p);f2=cl(p,1.3,22);c=c*(1+.05*q.cloud+.05*f2)[...,None];wr=crease(p,31,1.6,26,.4,1.);h=h+.07*wr*sat(.5+.5*f2);c=c*(1+.10*np.minimum(wr,0))[...,None];al=np.where(np.abs(x)>250,y,x);g=np.random.default_rng(5)
 for _ in range(30):a,l,b=g.uniform(-970,950),g.uniform(20,64),g.uniform(1.5,5);k=ga(al-a-.05*l*np.sin(zz/11+a),b)*step(66-zz,0,6)*step(66-zz,l+8,l);c=mix(c,.42*k*sat(.4+q.film),(158,132,120));r=r+.08*k
 k=np.exp(-np.maximum(zz,0)/11)*sat(.4+.6*q.film);c=mix(c,.5*k,(64,46,41));r=r+.12*k;bias=.75*np.exp(-np.abs(zz-60)/5)*sat(.2+.6*f2)+.6*p.crest*sat(.3+.5*f2);cut=step(bias+.33*spots(p,11,3.,.5)-.98,0,.12);c,r,m,h,s=film(p,c,r,m,h,s,cut,q,f2);return dirt(p,q,c,sat(r),sat(m),h,s)
def piping(p,w):
 c,r,m,h,s=maroon(p,w)
 if w:q=soil(p);f=cl(p,1.1,23);k=sat(p.crest*.8+.3*f);c=mix(c,.4*k,(140,88,84));cut=step(.5*f+.4*spots(p,11,3.,.4)-1.05,0,.14);c,r,m,h,s=film(p,c,r,m,h,s,cut,q,f);return dirt(p,q,c,r,m,h,s)
 return c,r,m,h,s
def padunder(p,w):
 a=n(p.S('Fabric031','Color',8,5));c=full(p,(46,42,42))*(1+.12*a)[...,None];r=.9+.02*a;m=0*a;h=.5+.05*a;s=p.slope('Fabric031',8,11.,5);return dirt(p,soil(p),c,r,m,h,s) if w else (c,r,m,h,s)
def web(p,w):
 "Woven strap 50 mm: ribs along it, box and cross stitch where it is sewn back."
 a=n(p.S('Fabric036','Color',7,5));ac=p.y-p.y.mean() if np.ptp(p.y)<90 else p.y;ac=(p.v if p.t['h']<p.t['w'] else p.u);W=min(p.t['h'],p.t['w']);ac=ac-W/2;al=p.u if p.t['h']<p.t['w'] else p.v
 rb=np.cos(2*np.pi*ac/3.6);wv=np.cos(2*np.pi*al/1.9)*np.sign(np.cos(np.pi*ac/3.6));c=full(p,(44,43,42))*(1+.10*rb+.07*wv+.05*a)[...,None];r=.82+.03*a;m=np.zeros(p.shape,'f');h=np.clip(.5+.07*rb+.05*wv,0,1);s=p.slope('Fabric036',7,7.,5)
 x=p.x;bx=(np.abs(np.abs(x)-316)<21)*(np.abs(ac)<21);b=np.minimum(21-np.abs(np.abs(x)-316),21-np.abs(ac));cr=np.minimum(np.abs(np.abs(x)-316-ac),np.abs(np.abs(x)-316+ac))*.707;ln=np.maximum(step(np.abs(b-1),.8,.4),step(cr,.8,.4))*bx*step(np.abs((((x+ac)/3.4)%1)-.5),.42,.3);c=mix(c,.85*ln,(118,112,100));h=h+.10*ln
 if w:
  q=soil(p);f=cl(p,1.,21);up=sat(p.N[...,2]);c=c*(1+.10*q.cloud)[...,None];c=mix(c,.30*up*sat(.6+.4*f),(92,86,78));e=np.exp(-(W/2-np.abs(ac))/1.3)*sat(.5+.5*f);c=mix(c,.55*e,(116,108,98));r=r+.05*e;h=h+.05*e*a
  if p.y.mean()>0:d=np.hypot((x+80)*.7,p.y-168)+3*f;c=mix(c,.6*step(d,40,24),(66,48,36));c=mix(c,.5*ga(d-34,2.5),(96,72,54));r=r+.08*step(d,40,24) # stiff brown patch
  return dirt(p,q,c,r,m,h,s)
 return c,r,m,h,s
def enamel(p,w):
 c,r,m,h,s=coat(p,w,OL,1.05);k0=p.key.split('/')[0];x,y,z=p.x,p.y,p.z
 if k0.startswith('sleeve_b'):
  sx=float(np.sign(x.mean()));a,b=np.array([0,462.,186.]),np.array([0,-290.,885.]);T=np.linalg.norm(b-a);d=(b-a)/T;e=-d if sx>0 else d;up=np.cross((sx,0,0),e);ce=a+d*(T-196);W_,H_=196.,36.
  u=(y-ce[1])*e[1]+(z-ce[2])*e[2]+W_/2;v=(y-ce[1])*up[1]+(z-ce[2])*up[2]+H_/2;im=wordmark((255,255,255),W_,H_,(0,0,0),.98).convert('L');on=(p.N[...,0]*sx>.35)*(u>0)*(u<W_)*(v>0)*(v<H_);t=stamp(p,im,W_,H_,np.clip(u,0,W_),np.clip(v,0,H_))/255*on
  if w:q=soil(p);t=t*(1-.35*step(spots(p,17,5.,.30)+.5*step(u,120,196)-.35,0,.35));gh=on*step(np.minimum(np.minimum(u,W_-u),np.minimum(v,H_-v)),0,1.5);c=mix(c,.10*gh,(176,164,92))
  c=mix(c,.92*t,(28,28,26));r=r-.05*t
 if w:
  q=soil(p);f=cl(p,1.1,90);out=np.abs(p.N[...,0])
  if k0.startswith('rail'):
   g=np.random.default_rng(p.seed+71);sc_=np.zeros(p.shape,'f');pa=sc_.copy()
   for i in range(46):y0,z0,l,b,sl=g.uniform(-960,940),g.uniform(934,968),g.uniform(30,260),g.uniform(.4,2.2),g.normal(0,.012);k=ga(z-z0-sl*(y-y0),b)*step(np.abs(y-y0),l/2,l*.3)*sat(.35+.9*q.film)*g.uniform(.4,1);sc_,pa=(np.maximum(sc_,k),pa) if i%4 else (sc_,np.maximum(pa,k))
   k=step(sc_,.25,.7)*out;c=mix(c,.85*k,(132,131,124));m=m+.6*k;h=h-.07*k;c=mix(c,.8*step(pa,.2,.6)*out,(188,186,174));r=r+.1*pa
   for y0 in(-791,-467,-260,380):k=ga(y-y0,38)*sat(p.N[...,2])*sat(.3+.8*f);c=mix(c,.45*k,(96,88,50));t=ga(np.abs(y-y0)-29,2.)*sat(p.N[...,2])*sat(.5+.6*q.film);c=mix(c,.7*t,(54,48,38))
  if k0.startswith(('corner','boss','fork','hood','tee','side_','base_tube')):k=step(z,215,60)*sat(.45+.6*f);c=mix(c,.42*k,(92,80,58));r=r+.1*k;ru=step(spots(p,71,3.,.10)+.5*p.crest,.1,.7);c=mix(c,.7*ru,(108,62,34));r=r+.2*ru
  if k0.startswith('side_'):k=sat(p.N[...,2])*ga(y-60,150)*sat(.4+.7*f);t=sat(n(p.S('Scratches003',k=1.6,i=93))*.6)*k;c=mix(c,.8*t,(150,149,142));m=m+.6*t;c=mix(c,.4*k,(84,76,54)) # feet stand here
  if k0.startswith('control_box'):k=ga(np.hypot(x,z-985),50)*sat(.5+.5*f);c=mix(c,.4*k,(92,80,44));r=r-.10*k;t=ga(np.hypot(np.abs(x)-60,z-900),30)*sat(.3+.6*f);c=mix(c,.3*t,(96,84,50))
  if k0.startswith('web'):k=sum(ga(np.hypot(y-a,z-b),16) for a,b in((28,589),(63,559)))*sat(.4+.7*q.film);c=mix(c,.7*k,(44,38,28));r=r-.08*k
  if k0.startswith('litter_frame'):k=sat(p.N[...,2]+.2)*sat(.35+.6*f);c=mix(c,.34*k,(100,90,62))
 return c,sat(r),sat(m),h,s
weld=enamel
def blackenamel(p,w):
 c,r,m,h,s=plastic(p,w,(40,40,39),.44,relief=3.)
 if w:
  q=soil(p);f=cl(p,1.1,33);k0=p.key.split('/')[0];top=sat(p.N[...,2]);hand=k0.startswith(('hoop','loop','low_bar'));bias=1.15*p.crest*(.5+.4*q.cloud)+(.8*top*sat(.25+.6*f) if hand else 0);ch=step(bias+.30*spots(p,11,4.,.5)-.92,0,.12);ch=np.maximum(ch,.9*step(spots(p,15,4.,.010),0,.35));ru=step(spots(p,14,3.2,.35),0,.4)*ch*(.4 if hand else 1);t=mix(full(p,(148,146,141)),ru,(112,64,36));c=c*(1-ch[...,None])+t*ch[...,None];r=r*(1-ch)+(.36+.3*ru)*ch;m=m+.75*ch*(1-ru);h=h-.07*ch
  if not hand:k=sat(p.N[...,2])*sat(.4+.6*f);c=mix(c,.45*k,(94,86,74));r=r+.15*k;ol=step(spots(p,25,16.,.12),0,.8);c=mix(c,.5*ol,(20,18,15));r=r-.16*ol
 return c,sat(r),sat(m),h,s
_pl=plastic
def plastic_(p,w,*a,**k_):
 if a:return _pl(p,w,*a,**k_)
 c,r,m,h,s=_pl(p,w,(45,45,44),.56,relief=11.)
 if w:
  q=soil(p);f=cl(p,1.1,33);k0=p.key.split('/')[0];c=mix(c,.20*sat(p.N[...,2])*sat(.5+.5*f),(84,77,68));k=sat(p.crest*(.5+.6*q.cloud));c=mix(c,.5*k,(118,114,106));g=np.random.default_rng(p.seed+3)
  if k0.startswith(('pod','slot','cap','socket')):
   for _ in range(16):y0,z0,l,b=g.uniform(p.y.min(),p.y.max()),g.uniform(p.z.min(),p.z.max()),g.uniform(16,120),g.uniform(.4,1.8);t=ga(p.z-z0-.02*(p.y-y0),b)*step(np.abs(p.y-y0),l/2,l*.3)*sat(.2+q.film);c=mix(c,.6*t,(138,133,124));r=r+.1*t
 return c,sat(r),m,h,s
def foam(p,w):
 a=n(p.S('Rubber002','Color',4,3)) if 'Rubber002' in sc.ROWS else n(p.S('Rubber004','Roughness',4,3));c=full(p,(38,37,36))*(1+.08*a)[...,None];r=.86+.03*a;m=np.zeros(p.shape,'f');h=np.full(p.shape,.5,'f')+.03*a;s=p.slope('Rubber004',4,16,4)
 if w:
  q=soil(p);f=cl(p,1.2,21);T=sat(p.N[...,2]+.3)*sat(.5+.5*f);c=mix(c,.40*T,(70,64,57));r=r-.22*T;s=s*(1-.5*T[...,None]);tr=step(spots(p,31,4.,.035)+.6*p.crest,0,.25);b=n(cv.GaussianBlur(np.random.default_rng(5).standard_normal(p.shape,dtype='f'),(0,0),max(.4,.35*p.s)));c=mix(c,.8*tr,(74,70,64));c=c*(1+.16*tr*b)[...,None];h=h-.22*tr+.08*tr*b;r=r+.2*tr;return dirt(p,q,c,sat(r),m,h,s)
 return c,r,m,h,s
def rubber(p,w):return rubberlike(p,w,(42,41,40))
def hose(p,w):
 c,r,m,h,s=rubberlike(p,w,(38,37,36),.6);L=max(p.t['w'],p.t['h']);W=min(p.t['w'],p.t['h']);al,ac=(p.u,p.v) if p.t['w']>=p.t['h'] else (p.v,p.u);im=Image.new('L',(2600,100),0);ImageDraw.Draw(im).text((20,50),'HYDRAULIC HOSE SAE 100R17 -4  1/4" WP 21.0 MPA  4Q05',font=font('arialbd.ttf',78),fill=255,anchor='lm');u=(al%170);t=stamp(p,im,117.,4.5,np.clip(u,0,117),np.clip(ac-W*.5+2.25,0,4.5))/255*(u<117)*(np.abs(ac-W*.5)<2.25)
 if w:t=t*step(spots(p,17,5.,.5),.6,-.4)
 return mix(c,.75*t,(150,128,62)),r,m,h,s
def tape(p,w):return _pl(p,w,(32,32,31),.5,relief=3.)
def tube(p,w):
 "Bare slide tube: straight bright and dark lines where the sleeve runs, grease ring under it."
 c,r,m,h,s=metal(p,w,(160,159,153),'Metal027',4.,2.4,.34,.06,.5,.0,.8);a=grain(p,7);b=grain(p,8,90,.9);c=c*(1+.05*a)[...,None];r=r+.03*a
 if w:
  q=soil(p);k=sat(b*.8-.35);c=mix(c,.65*k,(92,88,80));r=r+.16*k;h=h-.05*k;k=sat(-b*.8-.5);c=mix(c,.5*k,(206,205,199));r=r-.08*k
  if p.key.startswith('inner'):d=np.hypot(p.y-(462 if '_b' in p.key else -414),p.z-186);g=ga(d-184,9)*sat(.6+.5*q.cloud);c=mix(c,.85*g,(34,30,25));r=r+.05*g;m=m*(1-.7*g);g=step(d,96,40)*sat(.4+.6*q.film);c=mix(c,.5*g,(84,76,62));r=r+.15*g
 return c,sat(r),m,h,s
def alu(p,w):
 c,r,m,h,s=metal(p,w,(152,152,148),'Metal027',4.,3.,.46,.06,.6,.0,.8)
 if w:q=soil(p);k=sat(p.crest*(.6+.5*q.cloud));c=mix(c,.5*k,(192,191,186));r=r-.1*k;k=sat(.35+.5*q.film);c=mix(c,.36*k,(88,82,72));r=r+.12*k
 return c,sat(r),m,h,s
def chrome(p,w):return metal(p,w,(168,167,163),'Metal041A',6.,1.2,.24,.05,.5,.5,.6)
def litter(p,w):
 "Stamped aluminium: round holes with a rolled rim, white bloom, a brown dried puddle."
 c,r,m,h,s=metal(p,w,(150,150,145),'Metal027',4.,3.,.50,.06,.6,.0,.8);x,y=p.x,p.y;hx=np.abs((np.abs(x)-56)/112-np.round((np.abs(x)-56)/112))*112;hx=np.where(np.abs(x)>224,99,hx);hy=np.abs(y/112-np.round(y/112))*112;yr=np.round(y/112)*112;ok=(~((np.abs(x)>112)&((yr<-890)|(yr>880))))&(yr>=-918)&(yr<=905)
 for a,b in((-988,-190),(-181,461),(470,968)):ok=ok&~((y>a)&(y<b)&((yr<a+70)|(yr>=b-50)))
 d=np.where(ok,np.hypot(hx,hy),99.);ri=ga(d-21,2.);h=np.clip(h+.18*ri*(1 if p.N[...,2].mean()<0 else -1),0,1);ho=step(d,19.2,18.4);c=mix(c,ho,(26,24,24));m=m*(1-ho);r=r*(1-ho)+.9*ho
 if w:
  q=soil(p);f=cl(p,1.,21);k=ga(d-25,5.)*sat(.4+.7*f)*(1-ho);c=mix(c,.45*k,(188,187,180));r=r+.2*k;m=m*(1-.5*k);e=np.hypot(x-60,(y-210)*.8)+10*f;c=mix(c,.55*ga(e-120,5),(88,62,40));c=mix(c,.22*step(e,120,60),(110,88,64));r=r+.15*step(e,120,60);k=sat(.3+.5*q.film)*(1-ho);c=mix(c,.35*k,(94,88,78));r=r+.1*k
 return c,sat(r),sat(m),h,s
def tire(p,w):
 c,r,m,h,s=rubberlike(p,w,(42,42,41),1.2);t=np.radians(152.);ax=(np.cos(t),np.sin(t));cx,cy=340-34*np.sin(t),-414+34*np.cos(t);q0=(p.x-cx)*ax[0]+(p.y-cy)*ax[1];tr_=-(p.x-cx)*ax[1]+(p.y-cy)*ax[0];an=np.arctan2(p.z-79,tr_);rad=np.hypot(p.z-79,tr_);T=step(rad,68,72)
 b=np.sin(26*an+np.where(q0>0,0,np.pi)+.05*np.abs(q0)*2);gr=np.maximum(step(b,-.55,-.8)*step(np.abs(q0),4,6),step(np.abs(q0),2.6,1.8)*(np.sin(26*an)>-.2))*T;h=np.clip(h-.30*gr,0,1);c=mix(c,.4*gr,(24,24,23))
 if w:q=soil(p);f=cl(p,.8,21);k=T*(1-gr)*sat(.6+.4*f);c=mix(c,.36*k,(96,90,80));c=mix(c,.6*gr*sat(.5+.6*q.film),(124,115,100));r=r+.08*gr;ck=step(n(p.S('PaintedMetal014','Rust',4,42)),.9,1.9)*(1-T);c=mix(c,.5*ck,(22,21,20));h=h-.10*ck
 return c,sat(r),m,h,s
def hub(p,w):
 c,r,m,h,s=_pl(p,w,(104,104,100),.55,relief=9.);t=np.radians(152.);cx,cy=340-34*np.sin(t),-414+34*np.cos(t);tr_=-(p.x-cx)*np.sin(t)+(p.y-cy)*np.cos(t);rad=np.hypot(p.z-79,tr_)
 if w:k=step(rad,30,17)*sat(.6+.5*soil(p).cloud);hair=sat(grain(p,5,14,.12)*.7);c=mix(c,.7*k,(74,68,60));c=mix(c,.6*k*hair,(128,122,110));h=h+.1*k*hair;r=r+.2*k
 return c,sat(r),m,h,s
def blackzinc(p,w):
 c,r,m,h,s=metal(p,w,(58,57,54),'Metal041A',5.,1.4,.42,.06,.5,.6,.7)
 if w:k=sat(1.2*p.crest);c=mix(c,.7*k,(158,156,150));r=r-.08*k
 return c,sat(r),m,h,s
def zinc(p,w):
 c,r,m,h,s=metal(p,w,(158,158,152),'Metal041A',5.,2.2,.40,.06,.5,1.2,.8);return c,sat(r),m,h,s
def label(p,im,w,base,rough=.4):return paperlike(p,im,w,base,rough)
def podlabel(p,w):
 k=9;im=Image.new('RGB',(330*k,21*k),(26,26,27));d=ImageDraw.Draw(im);d.rounded_rectangle((3*k,1.6*k,327*k,19.4*k),5*k,outline=(96,94,88),width=int(.5*k));wm=wordmark((255,255,255),66,14,(0,0,0),.98).convert('L').resize((66*k,14*k));im.paste(Image.new('RGB',wm.size,(178,44,38)),(76*k,int(3.5*k)),wm);d.text((152*k,10.6*k),'POWER COT',font=font('ariblk.ttf' if Path(FONT+'ariblk.ttf').exists() else 'arialbd.ttf',int(13.4*k)),fill=(202,198,186),anchor='lm');c,r,m,h,s=label(p,im,w,(150,148,140),.36)
 if w:e=(p.u-0)+.35*p.v+2.*cl(p,3,9);o=step(e,15,12);c=mix(c,.92*o,(64,61,56));r=r+.25*o;h=h-.05*o;c=mix(c,.65*ga(e-15,1.),(170,166,154)) # end peeled away
 return c,sat(r),m,h,s
def pinch(p,w):
 a=Image.open('ref/pinch.png').convert('L');im=Image.merge('RGB',[a.point(lambda v,b=b,t=t:int(b+(t-b)*v/255)) for b,t in((26,206),(26,204),(26,192))]);return label(p,im,w,(150,146,132),.36)
def manual(p,w):
 "Blue read-the-manual sign as on the photographed caster."
 k=6;im=Image.new('RGB',(104*k,104*k),(204,202,192));d=ImageDraw.Draw(im);P=lambda *q:[((a-784)*k,(b-138)*k) for a,b in q];d.ellipse((2*k,2*k,102*k,102*k),fill=(27,58,118));W=(206,206,198);d.ellipse((807-784)*k and ((807-784)*k,(147-138)*k,(832-784)*k,(172-138)*k),fill=W);d.polygon(P((808,177),(826,175),(834,184),(840,197),(856,199),(858,206),(836,206),(829,199),(830,212),(858,212),(862,219),(840,226),(812,226),(803,218),(804,190)),fill=W);d.polygon(P((838,172),(857,178),(857,196),(842,194)),fill=W);d.polygon(P((860,178),(879,184),(874,206),(859,198)),fill=W);return label(p,im,w,(120,122,128),.36)
def serial(p,w):
 k=14;im=Image.new('RGB',(76*k,33*k),(172,171,165));d=ImageDraw.Draw(im);wm=wordmark((255,255,255),24,7,(0,0,0),.98).convert('L').resize((24*k,7*k));im.paste(Image.new('RGB',wm.size,(30,31,34)),(4*k,3*k),wm);f=lambda z:font('arialbd.ttf',int(z*k))
 d.text((72*k,6.4*k),'MODEL 6500',font=f(4.4),fill=(30,31,34),anchor='rm');d.line((4*k,12*k,72*k,12*k),fill=(40,41,44),width=4);d.text((4*k,17*k),'SERIAL NO.  070639412',font=f(4.2),fill=(30,31,34),anchor='lm');d.text((4*k,23.4*k),'SAFE WORKING LOAD  317 KG  700 LB',font=f(3.),fill=(30,31,34),anchor='lm');d.text((4*k,28.6*k),'24 V DC   MFD 2006',font=f(3.),fill=(30,31,34),anchor='lm');return label(p,im,w,(150,149,143),.34)
def rocker(p,w):
 c,r,m,h,s=_pl(p,w,(150,40,38),.45,relief=5.);W,H=p.t['w'],p.t['h'];u,v=p.u-W/2,p.v-H/2
 for x0,pl in((-8.5,0),(8.5,1)):k=step(np.maximum(np.abs(u-x0)-3.4,np.abs(v)-.8),.25,-.25);k=np.maximum(k,pl*step(np.maximum(np.abs(v)-3.4,np.abs(u-x0)-.8),.25,-.25));h=h+.2*k;c=mix(c,(.5 if w else .85)*k,(40,30,30))
 if w:k=sat(ga(np.abs(u)-8,8)*ga(v,6));c=mix(c,.35*k,(176,92,84));r=r-.12*k
 return c,r,m,h,s
def window(p,w):
 c,r,m,h,s=_pl(p,w,(96,102,92),.16,relief=0.);W,H=p.t['w'],p.t['h'];im=Image.new('L',(620,200),0);d=ImageDraw.Draw(im)
 for i in range(5):d.rectangle((60+i*46,62,94+i*46,138),outline=255,width=5)
 d.rectangle((48,48,300,152),outline=255,width=6);d.rectangle((300,80,314,120),fill=255);d.text((350,100),'0000.0',font=font('consola.ttf' if Path(FONT+'consola.ttf').exists() else 'arial.ttf',74),fill=255,anchor='lm');t=stamp(p,im,62.,20.,np.clip(p.u-(W-62)/2,0,62),np.clip(p.v-(H-20)/2,0,20))/255;c=mix(c,.20*t,(40,44,38))
 if w:q=soil(p);k=sat(q.scr*.9);c=mix(c,.4*k,(150,150,140));r=r+.2*k+.12*sat(q.film);c=mix(c,.4*np.exp(-np.minimum(np.minimum(p.u,W-p.u),np.minimum(p.v,H-p.v))/1.2),(48,42,34))
 return c,sat(r),m,h,s
def griptape(p,w):
 c,r,m,h,s=_pl(p,w,(35,35,34),.85,relief=2.);b=n(cv.GaussianBlur(np.random.default_rng(3).standard_normal(p.shape,dtype='f'),(0,0),max(.4,.28*p.s)));c=c*(1+.12*b)[...,None];h=h+.07*b;al=p.y-(p.y.min()+p.y.max())/2;an=np.arctan2(np.abs(p.x)-232,p.z-126)*16.6
 for x0 in(-22,22):k=np.maximum(step(np.maximum(np.abs(al-x0)-1.8,np.abs(an-1)-7),.3,-.3),step(np.maximum(np.abs(al-x0)-(9-(an+1)*1.),-(an+1)),.4,-.4)*(an<9));k=k*(step(spots(p,17,4.,.35),.5,-.3) if w else 1);c=mix(c,.85*k,(168,144,48));r=r-.2*k
 if w:k=sat(p.N[...,2])*sat(.4+.6*cl(p,1.,3));c=mix(c,.45*k,(104,96,82));r=r-.15*k
 return c,sat(r),m,h,s
plastic=plastic_
if __name__=='__main__':run(globals())
