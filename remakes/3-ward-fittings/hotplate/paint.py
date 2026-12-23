"""python -X utf8 paint.py [sheet names] [clean] [worn]. Hotplate of the drug kitchen: charcoal enamel browned round two turned cast plates, tinted chrome rings, boiled-over crust, black pan, knobs, lamps, labels."""
from math import pi
from pathlib import Path
_s=(Path.cwd().parents[1]/'AirSupply/R1/paint.py').read_text(encoding='utf8');exec(compile(_s[:_s.rindex("if __name__")],'air_paint','exec'))
cl=lambda p,k,i:n(p.S('SurfaceImperfections008',k=k,i=i))
A_=lambda v:np.asarray(v,'f')
CX=(-143.,143.);BODY=(80,83,85);INK=(24,24,24);WHITE=(214,212,204);SILVER=(178,177,170);f_=lambda name,s:font(name,int(s));B='arialbd.ttf';KZ=41.
def near(p):"Distance from the nearer plate's middle, its side and angle.";i=(p.x>0).astype('f');d=p.x-(CX[0]+(CX[1]-CX[0])*i);return np.hypot(d,p.y),i,np.degrees(np.arctan2(p.y,d)),d
def cells(p,size,seed):
 "Hammer finish: distance to the nearest of many scattered middles, 0 in a dimple and 1 at the vein round it."
 g=np.random.default_rng(seed).random((64,64,3)).astype('f');u,v=p.gu/size,p.gv/size;i,j=np.floor(u).astype(int),np.floor(v).astype(int);a=np.full(p.shape,9.,'f');b=a.copy();t=np.zeros(p.shape,'f')
 for di in(-1,0,1):
  for dj in(-1,0,1):
   q=g[(i+di)%64,(j+dj)%64];d=np.hypot(u-i-di-.1-.8*q[...,0],v-j-dj-.1-.8*q[...,1]);k=d<a;b=np.where(k,a,np.minimum(b,d));t=np.where(k,q[...,2],t);a=np.minimum(a,d)
 return np.exp(-(b-a)*3.4),t
def enamel(p,w,base=BODY,calm=1.):
 "Grey hammer-finish enamel baked on steel, the mottled gray of the game."
 v,t=cells(p,4.2,5);v2=cv.GaussianBlur(np.ascontiguousarray(v.astype('f')),(0,0),1.1*p.s);a=n(p.S('PaintedMetal014','Roughness',5,61));c=full(p,base)*(1+calm*(.10*(t-.5)-.15*v2+.02*a))[...,None];r=.34+.10*v2+.03*a;m=np.full(p.shape,.18,'f');h=np.full(p.shape,.5,'f')-.10*calm*v2+.01*a;s=.4*p.slope('Plastic010',4,3.,64)
 if not w:return c,r,m,h,s
 q=soil(p);x,y,z=p.x,p.y,p.z;n1=cl(p,.7,71);n2=cl(p,2.4,72);top=sat((p.N[...,2]-.5)*4)*step(z,66,68);R,i,a_,d=near(p);c=c*(1+.04*q.cloud+.03*n1)[...,None];r=r+.04*n1
 # heat: a faint straw tint close to each plate, grey dust burnt on under the skirt
 k=np.exp(-np.maximum(R-119,0)/(9+5*i))*top*sat(.6+.25*n1+.25*n2);c=mix(c,.42*k,(112,102,86));r=r+.16*k;k=np.exp(-np.maximum(R-116,0)/3.2)*top*(R>112);c=mix(c,.6*k,(38,33,28));r=r+.2*k
 # cooked-on grease where a cloth does not reach: rear corners and between the plates
 g=sat(step(y,60,140)*.55+ga(x,24)*step(np.abs(y),40,110)*.6+step(np.abs(x),246,284)*.35)*top;k=step(g+.36*n2+.30*n1-.72,0,.40);c=mix(c,.55*k,(66,54,40));r=r-.06*k;h=h+.06*k
 k=step(spots(p,31,2.6,.035),0,.4)*top;c=mix(c,.7*k,(52,40,28));r=r-.08*k;h=h+.08*k;k=step(spots(p,32,1.3,.06),0,.4)*top;c=mix(c,.45*k,(146,136,118));h=h+.03*k
 fr=(1-top)*step(-p.N[...,1],.3,.6);k=np.zeros(p.shape,'f')
 for X,L,W in((-98,24,2.6),(60,31,3.2),(208,17,2.2)):k=np.maximum(k,ga(x-X-1.2*np.sin(z/5),W*(.6+.4*step(z,68-L,68)))*step(z,69-L-2,69-L+2))
 k=k*fr*sat(.6+.4*n1);c=mix(c,.5*k,(66,52,38));r=r-.08*k;h=h+.05*k
 # sliding pans and cloths
 k=arcs(p,x,y,51,30,560,280,(20,120),(.2,.8),.35)*top;c=mix(c,.5*k,(150,150,146));h=h-.03*k;r=r+.05*k;k=arcs(p,x,y,57,5,480,240,(16,50),(.8,1.8),.5)*top;c=mix(c,.6*k,(150,149,144));m=m+.4*k;h=h-.06*k
 ed=p.crest*(.36+.5*n2)+.5*step(np.abs(x)+np.abs(y),408,434)*sat(.4+.6*n1)*step(z,60,68);c,r,m,h=chipped(p,q,c,r,m,h,ed,.18,2.6,(150,148,142));k=sat(p.crease)*.8;c=mix(c,.6*k,(46,40,33));r=r+.15*k
 k=(1-top)*np.exp(-np.maximum(z-20,0)/6)*sat(.45+q.film);c=mix(c,.42*k,(84,76,64));r=r+.2*k;return dirt(p,q,c,sat(r),sat(m),h,s)
shell=enamel
def dialart(k=26):
 "Printed heat scale round the knob: OFF on top, clockwise LO to HI."
 W,H=41,44;im=Image.new('RGBA',(W*k,H*k),(0,0,0,0));d=ImageDraw.Draw(im);d.rounded_rectangle((0,0,W*k-1,H*k-1),3.2*k,fill=WHITE+(255,));d.rounded_rectangle((1.*k,1.*k,(W-1)*k,(H-1)*k),2.6*k,outline=INK+(255,),width=int(.55*k));cx,cy=20.5,23.9 # knob middle
 d.text((cx*k,3.6*k),'HEAT CONTROL',font=f_(B,2.7*k),fill=INK+(255,),anchor='mm')
 for i in range(12):
  a=np.radians(90-30*i);r0,r1=14.4,15.5
  if i in(1,3,5,6,7,9,11):d.line((*((cx+r0*np.cos(a))*k,(cy-r0*np.sin(a))*k),*((cx+r1*np.cos(a))*k,(cy-r1*np.sin(a))*k)),fill=INK+(255,),width=int(.45*k))
 for i,t in((0,'OFF'),(2,'HI'),(4,'MED'),(7.6,'WARM'),(10,'LO')):
  a=np.radians(90-30*i);q=17.;x,y=cx+q*np.cos(a),cy-q*np.sin(a)*(1. if i else .98);d.text((min(max(x,4.4),W-4.4)*k,y*k),t,font=f_(B,2.5*k),fill=INK+(255,),anchor='mm')
 return im
def badgeart(k=24):
 im=Image.new('RGBA',(64*k,26*k),(0,0,0,0));d=ImageDraw.Draw(im);d.ellipse((0,0,64*k-1,26*k-1),fill=INK+(255,));d.ellipse((2.6*k,2.4*k,61.4*k,23.6*k),fill=WHITE+(255,));d.text((32*k,13.2*k),'ULTOR',font=f_(B,13*k),fill=INK+(255,),anchor='mm');return im
def lay(p,art,W,H,u,v,w,on,seed=3):
 "Lays a sticker or print: its color, its alpha, worn film and rubbed edge."
 on=on*(u>0)*(u<W)*(v>0)*(v<H);A=np.asarray(stamp(p,art.convert('RGB'),W,H,np.clip(u,0,W),np.clip(v,0,H)),'f');al=stamp(p,art.getchannel('A'),W,H,np.clip(u,0,W),np.clip(v,0,H))/255*on
 if w:q=soil(p);n1=cl(p,3.,seed);A=A*np.array([1.,.97,.89],'f')*(1+.03*q.cloud)[...,None];k=sat(p.S('Scratches003',k=9,i=seed)*1.5)*sat(.35+.4*n1);A=mix(A,.35*k,(120,118,110));al=al*(1-step(spots(p,seed+20,1.,.004),0,.3))
 return A,al
def panel(p,w):
 c,r,m,h,s=enamel(p,w);x,z=p.x,p.z;W=np.array
 for art,ww,hh,X,Z in((dialart(),41.,44.,-146.,KZ+1.9),(dialart(),41.,44.,136.,KZ+1.9),(badgeart(),64.,26.,-4.,43.)):
  A,al=lay(p,art,ww,hh,x-X+ww/2,z-Z+hh/2,w,1.,3+int(X>0));lift=cv.GaussianBlur(np.ascontiguousarray(al.astype('f')),(0,0),.25*p.s);c=c*(1-al[...,None])+A*al[...,None];r=r*(1-al)+(.30+(.05*cl(p,3.,4) if w else 0))*al;m=m*(1-al);h=h*(1-lift)+(.56)*lift;s=s*(1-.85*al)[...,None] if getattr(s,'ndim',2)==3 else s
  if w:k=ga(al-.5,.22)*(al>.03)*(al<.97);c=mix(c,.6*k,(60,52,42))
 k=24;im=Image.new('L',(16*k,44*k),0);d=ImageDraw.Draw(im);d.text((8*k,4.6*k),'ON',font=f_(B,4*k),fill=255,anchor='mm');d.text((8*k,39.4*k),'OFF',font=f_(B,4*k),fill=255,anchor='mm');u,v=x-232+8,z-KZ+22;T=stamp(p,im,16.,44.,np.clip(u,0,16),np.clip(v,0,44))/255*(u>0)*(u<16)*(v>0)*(v<44)
 if w:T=T*sat(.75+.35*cl(p,2.4,9))
 c=mix(c,.95*T,(222,220,212));h=h+.03*T
 for X in(-196.,184.):R=np.hypot(x-X,z-KZ);c=mix(c,step(R,5.5,5.3),(168,166,160));c=mix(c,step(R,4.1,3.9),(150,20,16)) # the lamps as paint, seen only from far away
 if w: # thumbs round the knobs
  for X in(-146.,136.):k=ga(np.hypot(x-X,z-KZ)-19,5.)*sat(p.S('Fingerprints002',k=8,i=7)+.25);c=mix(c,.22*k,(104,92,74));r=r+.12*k
 return c,sat(r),sat(m),h,s
def under(p,w):
 c,r,m,h,s=enamel(p,False,(74,75,76),.5);r=r+.1;x,y=p.x,p.y;S=np.zeros(p.shape,'f')
 for j in range(4): # four rows of five vent slots
  for i in range(5):S=np.maximum(S,step(np.hypot(np.maximum(np.abs(x-(-150+i*75))-13,0),y-(-60+j*40)),2.4,1.8))
 h=h-.7*S;c=c*(1-.84*S)[...,None];r=r+.2*S;b=sat(cv.GaussianBlur(S,(0,0),1.1*p.s)*2.4-S);m=m*(1-S)
 if w:
  q=soil(p);n1=cl(p,1.2,33);c=c*(1+.05*n1)[...,None];k=b*sat(.35+.6*n1);c=mix(c,.6*k,(112,78,52));r=r+.2*k;R,i,a,d=near(p);k=step(R+8*n1,112,60)*.4;c=mix(c,k,(40,37,33));r=r+.12*k # soot under each plate
  k=arcs(p,x,y,9,26,560,280,(10,90),(.3,1.4),.6);c=mix(c,.55*k,(140,138,132));m=m+.3*k;h=h-.05*k;k=sat(.2+.5*q.film);c=mix(c,.3*k,(108,98,82));r=r+.1*k;k=step(spots(p,14,2.2,.02),0,.4);c=mix(c,.6*k,(104,66,42));r=r+.15*k
 A,al=lay(p,ratingart(),70.,28.,-(x-186)+35,y+34+14,w,1.,5);c=c*(1-al[...,None])+A*al[...,None];r=r*(1-al)+.30*al;m=m*(1-al)+.25*al;h=h*(1-al)+.55*al
 return c,sat(r),sat(m),h,s
def iron(p,w):
 "Turned face of a cast plate: fine rings, a bright band where pans slide, a worn red dot in the sunk middle, a little rust at the rim."
 R,i,a,d=near(p);face=step(p.N[...,2],.7,.95);c=full(p,(60,60,60))*(1+.06*n(p.S('Metal055A','Color',4,5)))[...,None];r=.52+.05*n(p.S('Metal055A','Roughness',4,6));m=np.full(p.shape,.45,'f');h=np.full(p.shape,.5,'f')
 g=np.sin(2*pi*R/1.5)*face*step(R,31,33)*step(R,113,112);h=h+.07*g+.02*n(p.S('Metal055A','Roughness',3,8));c=c*(1+.07*g+.03*n(np.sin(R*1.9)+np.sin(R*.83+1)))[...,None];s=.4*p.slope('Metal055A',2,7.,12)
 dot=step(R,14.6,14.)*face;f=dot*(sat(.75+.35*cl(p,1.8,16))*(1-.45*step(R+3*cl(p,2.,17),8,3)*i) if w else 1.);c=mix(c,.85*f,(142,44,36));r=r-.06*f;m=m*(1-f)
 if w:
  q=soil(p);n1=cl(p,.8,41);n2=cl(p,2.2,42);c=c*(1+.06*n1)[...,None];k=ga(R-78-4*n2,14)*face*sat(.5+.45*n1);c=mix(c,.36*k,(112,111,108));r=r-.12*k;m=m+.2*k;k=ga(R-50,7)*face*sat(.4+.5*n2);c=mix(c,.4*k,(38,37,37));r=r+.08*k # the dark ring of the game
  k=step(R+5*n2+4*n1,110,120)*.7;c=mix(c,.42*sat(k),(104,78,58));r=r+.16*sat(k);m=m*(1-.4*sat(k));k=arcs(p,d,p.y,61,40,190,190,(8,60),(.2,.8),1.4)*face;c=mix(c,.5*k,(150,148,143));r=r-.08*k;h=h-.03*k
  t=np.hypot((d-52)*.8,p.y-52)+6*n2+3.*n1;k=step(t,21,16)*i;e=ga(t-17,1.8)*i;c=mix(c,.42*k*sat(.6+.35*n1),(132,125,112));c=mix(c,.5*e,(168,160,144));r=r+.2*k;m=m*(1-k);h=h+.03*k+.07*e # dried ring of something boiled over
  k=step(spots(p,71,1.7,.03),0,.4)*face;c=mix(c,.55*k,(128,120,104));r=r+.15*k;m=m*(1-.6*k);h=h+.05*k
 return c,sat(r),sat(m),h,s
def skirt(p,w):
 c,r,m,h,s=metal(p,w,(186,184,178),'Metal041A',5.,1.4,.22,.05,.4,.25,.6);R,i,a,d=near(p);t=sat(.5+.35*np.sin(np.radians(a*2+40+90*i)));k=ga(p.z-80.6,2.4);c=mix(c,.34*k*t,(178,146,98));k=ga(p.z-78.,1.2)*t;c=mix(c,.22*k,(120,116,138)) # heat colours
 if w:
  q=soil(p);n1=cl(p,.7,21);n2=cl(p,2.,22);k=step(np.sin(np.radians(a*17)+3*n2)+.7*n1,.9,1.4);c=mix(c,.55*k,(82,62,42));r=r+.15*k;m=m*(1-.6*k);h=h+.05*k;k=step(p.z,74.4,71.);c=mix(c,.72*k*sat(.7+.3*n1),(52,44,36));r=r+.3*k;m=m*(1-.7*k);k=sat(.2+.35*q.film);c=mix(c,.2*k,(120,106,84));r=r+.1*k
 return c,sat(r),sat(m),h,s
def knob(p,w):
 "Black phenolic knob with a white pointer line on its bar."
 X=-146. if p.x.mean()<0 else 136.;u,v=p.x-X,p.z-KZ;c,r,m,h,s=plastic(p,w,(27,27,28),.34,'Plastic012B',1.,6.);k0=p.key.split('/')[0]
 if k0.startswith('grip'):T=step(np.abs(u),.75,.6)*step(-p.N[...,1],.5,.9)*step(v,1.6,1.9);T=np.maximum(T,step(np.abs(u),.75,.6)*step(p.N[...,2],.7,.9)*(p.z>KZ+8));T=T*(sat(.75+.4*cl(p,2.,9)) if w else 1);c=mix(c,.95*T,(222,220,212))
 if w:q=soil(p);n1=cl(p,1.5,21);k=sat(p.crest*1.1)*sat(.5+.5*n1);c=mix(c,.4*k,(88,86,83));r=r+.05*k;k=sat(p.crease*1.2)*sat(.6+.4*q.film);c=mix(c,.7*k,(92,80,62));r=r+.2*k;k=sat(p.S('Fingerprints002',k=8,i=7));r=r+.14*k;c=mix(c,.10*k,(120,112,98))
 return c,sat(r),m,h,s
def lens(p,w):
 c=full(p,(128,16,14));r=np.full(p.shape,.14,'f');m=np.zeros(p.shape,'f');h=np.full(p.shape,.5,'f');s=None
 X=-196. if p.x.mean()<0 else 184.;R=np.hypot(p.x-X,p.z-KZ);c=c*(1+.5*ga(R,1.5)-.25*step(R,2.6,4))[...,None];s=p.slope('Plastic010',4,1.,8)
 if w:n1=cl(p,3.,11);r=r+.10*sat(.4+.5*n1);k=step(R,3.,4.1);c=mix(c,.6*k,(58,30,24));r=r+.2*k;c=mix(c,.14*sat(.4+.5*n1),(150,110,98))
 return c,sat(r),m,h,s
def bezel(p,w):
 c,r,m,h,s=plastic(p,w,(28,28,29),.42,'Plastic012B',1.,8.)
 return c,r,m,h,s
def rocker(p,w):
 c,r,m,h,s=plastic(p,w,(138,20,16),.24,'Plastic012B',.6,8.);v=p.z-KZ;k=np.exp(-((v/10.4)**2)*2.);c=c*(1+.18*k)[...,None]
 if w:n1=cl(p,2.4,12);k=sat(ga(v+6,3.5)*(.5+.5*n1));r=r+.12*k;c=mix(c,.22*k,(168,96,84))
 return c,sat(r),m,h,s
def chrome(p,w):return metal(p,w,(180,178,172),'Metal041A',5.,1.6,.24,.05,.4,.4,.7)
def rubber(p,w):
 c,r,m,h,s=rubberlike(p,w,(38,37,40),1.)
 if w:n1=cl(p,1.4,8);k=step(-p.N[...,2],.8,.97)*sat(.5+.5*n1);c=mix(c,.4*k,(98,90,78));k=np.exp(-np.maximum(p.z,0)/3.2)*(1-step(-p.N[...,2],.8,.97))*sat(.6+.5*n1);c=mix(c,.6*k,(92,72,50))
 return c,sat(r),m,h,s
def bushing(p,w):
 c,r,m,h,s=plastic(p,w,(30,30,31),.5,'Plastic012B',1.,8.);y=p.y-149;k=ga(((y-5)%3.2)-1.6,.5)*step(y,4.5,5.2)*step(y,15,14.4);return c*(1-.35*k)[...,None],r,m,h-.4*k,s
def zinc(p,w):return metal(p,w,(148,146,138),'Metal041A',5.,2.2,.42,.06,.5,1.6,1.2)
def ratingart(k=24):
 im=Image.new('RGBA',(70*k,28*k),(188,188,182,255));d=ImageDraw.Draw(im);T=lambda x,y,t,s,a='lm',f=B:d.text((x*k,y*k),t,font=f_(f,s*k),fill=INK+(255,),anchor=a);d.rounded_rectangle((.9*k,.9*k,69.1*k,27.1*k),1.*k,outline=INK+(255,),width=int(.25*k))
 T(3,5,'ULTOR',5.4);T(67,4.6,'COMMERCIAL HOT PLATE',2.6,'rm');d.line((3*k,8.6*k,67*k,8.6*k),fill=INK+(255,),width=int(.25*k));T(3,11.4,'MODEL  DR-2',2.6);T(36,11.4,'SER. NO.  06 03187',2.6)
 for i,(x,t) in enumerate(((3,'120 V~'),(18,'60 Hz'),(31,'1650 W'),(48,'13.8 A'))):T(x,16.2,t,3.2)
 T(3,20.6,'FOR INDOOR COUNTERTOP USE ONLY. DO NOT IMMERSE IN WATER.',1.75,f='arial.ttf');T(3,23.8,'DISCONNECT FROM OUTLET BEFORE CLEANING. LET PLATES COOL FIRST.',1.75,f='arial.ttf');return im
if __name__=='__main__':run(globals())
