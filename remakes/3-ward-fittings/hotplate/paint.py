"""python -X utf8 paint.py [sheet names] [clean] [worn]. Hotplate of the drug kitchen: charcoal enamel browned round two turned cast plates, tinted chrome rings, boiled-over crust, black pan, knobs, lamps, labels."""
from math import pi
from pathlib import Path
_s=(Path.cwd().parents[1]/'AirSupply/R1/paint.py').read_text(encoding='utf8');exec(compile(_s[:_s.rindex("if __name__")],'air_paint','exec'))
cl=lambda p,k,i:n(p.S('SurfaceImperfections008',k=k,i=i))
A_=lambda v:np.asarray(v,'f')
CX=(-143.,143.);BODY=(80,83,85);INK=(24,24,24);WHITE=(214,212,204);SILVER=(178,177,170);f_=lambda name,s:font(name,int(s));B='arialbd.ttf';KZ=35.;KN=(-46.,212.)
def near(p):"Distance from the nearer plate's middle, its side and angle.";i=(p.x>0).astype('f');d=p.x-(CX[0]+(CX[1]-CX[0])*i);return np.hypot(d,p.y),i,np.degrees(np.arctan2(p.y,d)),d
def cells(p,size,seed):
 "Hammer finish: distance to the nearest of many scattered middles, 0 in a dimple and 1 at the vein round it."
 g=np.random.default_rng(seed).random((64,64,3)).astype('f');u,v=p.gu/size,p.gv/size;i,j=np.floor(u).astype(int),np.floor(v).astype(int);a=np.full(p.shape,9.,'f');b=a.copy();t=np.zeros(p.shape,'f')
 for di in(-1,0,1):
  for dj in(-1,0,1):
   q=g[(i+di)%64,(j+dj)%64];d=np.hypot(u-i-di-.1-.8*q[...,0],v-j-dj-.1-.8*q[...,1]);k=d<a;b=np.where(k,a,np.minimum(b,d));t=np.where(k,q[...,2],t);a=np.minimum(a,d)
 return np.exp(-(b-a)*3.4),t
def enamel(p,w,base=BODY,calm=.35):
 "Grey hammer-finish enamel baked on steel, the mottled gray of the game."
 v,t=cells(p,4.2,5);v2=cv.GaussianBlur(np.ascontiguousarray(v.astype('f')),(0,0),1.1*p.s);a=n(p.S('PaintedMetal014','Roughness',5,61));c=full(p,base)*(1+calm*(.10*(t-.5)-.15*v2+.02*a))[...,None];r=.34+.10*v2+.03*a;m=np.full(p.shape,.18,'f');h=np.full(p.shape,.5,'f')-.10*calm*v2+.01*a;s=.4*p.slope('Plastic010',4,3.,64)
 if not w:return c,r,m,h,s
 q=soil(p);x,y,z=p.x,p.y,p.z;n1=cl(p,.7,71);n2=cl(p,2.4,72);top=sat((p.N[...,2]-.5)*4)*step(z,59,60.5);R,i,a_,d=near(p);c=c*(1+.04*q.cloud+.03*n1)[...,None];r=r+.04*n1
 # heat: a faint straw tint close to each plate, grey dust burnt on under the skirt
 k=np.exp(-np.maximum(R-127,0)/(9+5*i))*top*sat(.6+.25*n1+.25*n2);c=mix(c,.42*k,(112,102,86));r=r+.16*k;k=np.exp(-np.maximum(R-118.6,0)/2.4)*top*(R>112);c=mix(c,.6*k,(38,33,28));r=r+.2*k
 # cooked-on grease where a cloth does not reach: rear corners and between the plates
 g=sat(step(y,60,140)*.55+ga(x,24)*step(np.abs(y),40,110)*.6+step(np.abs(x),246,284)*.35)*top;k=step(g+.36*n2+.30*n1-.72,0,.40);c=mix(c,.55*k,(66,54,40));r=r-.06*k;h=h+.06*k
 k=step(spots(p,31,2.6,.035),0,.4)*top;c=mix(c,.7*k,(52,40,28));r=r-.08*k;h=h+.08*k;k=step(spots(p,32,1.3,.022),0,.4)*top;c=mix(c,.45*k,(146,136,118));h=h+.03*k
 fr=(1-top)*step(-p.N[...,1],.3,.6);k=np.zeros(p.shape,'f')
 for X,L,W in((-98,24,2.6),(60,31,3.2),(208,17,2.2)):k=np.maximum(k,ga(x-X-1.2*np.sin(z/5),W*(.6+.4*step(z,60-L,60)))*step(z,61-L-2,61-L+2))
 k=k*fr*sat(.6+.4*n1);c=mix(c,.5*k,(66,52,38));r=r-.08*k;h=h+.05*k
 # sliding pans and cloths
 k=arcs(p,x,y,51,30,560,280,(20,120),(.2,.8),.35)*top;c=mix(c,.5*k,(150,150,146));h=h-.03*k;r=r+.05*k;k=arcs(p,x,y,57,5,480,240,(16,50),(.8,1.8),.5)*top;c=mix(c,.6*k,(150,149,144));m=m+.4*k;h=h-.06*k
 ed=p.crest*(.36+.5*n2)+.5*step(np.abs(x)+np.abs(y),408,434)*sat(.4+.6*n1)*step(z,50,60);c,r,m,h=chipped(p,q,c,r,m,h,ed,.18,2.6,(150,148,142));k=sat(p.crease)*.8;c=mix(c,.6*k,(46,40,33));r=r+.15*k
 k=(1-top)*np.exp(-np.maximum(z-33,0)/5)*sat(.45+q.film);c=mix(c,.42*k,(84,76,64));r=r+.2*k;return dirt(p,q,c,sat(r),sat(m),h,s)
shell=enamel
def badgeart(k=24):
 im=Image.new('RGBA',(64*k,26*k),(0,0,0,0));d=ImageDraw.Draw(im);d.ellipse((0,0,64*k-1,26*k-1),fill=INK+(255,));d.ellipse((2.6*k,2.4*k,61.4*k,23.6*k),fill=WHITE+(255,));d.text((32*k,13.2*k),'ULTOR',font=f_(B,13*k),fill=INK+(255,),anchor='mm');return im
def lay(p,art,W,H,u,v,w,on,seed=3):
 "Lays a sticker or print: its color, its alpha, worn film and rubbed edge."
 on=on*(u>0)*(u<W)*(v>0)*(v<H);A=np.asarray(stamp(p,art.convert('RGB'),W,H,np.clip(u,0,W),np.clip(v,0,H)),'f');al=stamp(p,art.getchannel('A'),W,H,np.clip(u,0,W),np.clip(v,0,H))/255*on
 if w:q=soil(p);n1=cl(p,3.,seed);A=A*np.array([1.,.97,.89],'f')*(1+.03*q.cloud)[...,None];k=sat(p.S('Scratches003',k=9,i=seed)*1.5)*sat(.35+.4*n1);A=mix(A,.35*k,(120,118,110));al=al*(1-step(spots(p,seed+20,1.,.004),0,.3))
 return A,al
def badge(p,w):
 "Oval name plate on the rim, dark edge and light field."
 c,r,m,h,s=metal(p,w,(40,40,41),'Metal041A',5.,1.4,.32,.04,.3,.1,.4);A,al=lay(p,badgeart(),42.,16.4,p.x+222+21,p.z-44+8.2,w,step(-p.N[...,1],.5,.8),3);c=c*(1-al[...,None])+A*al[...,None];m=m*(1-al);r=r*(1-al)+.34*al
 if w:k=sat(p.crease);c=mix(c,.6*k,(52,46,38))
 return c,sat(r),sat(m),h,s
def hotart(k=30):
 im=Image.new('RGBA',(50*k,11*k),(206,203,194,255));d=ImageDraw.Draw(im);d.text((25*k,5.6*k),'CAUTION HOT',font=f_(B,6.6*k),fill=(150,8,8,255),anchor='mm');return im
def sticker(p,w,art,W,H,u,v,seed):
 A,al=lay(p,art,W,H,u,v,w,1.,seed);r=np.full(p.shape,.36,'f');m=np.zeros(p.shape,'f');h=np.full(p.shape,.5,'f')
 if w:q=soil(p);n1=cl(p,1.4,seed);e=np.minimum(np.minimum(u,W-u),np.minimum(v,H-v));k=np.exp(-np.maximum(e,0)/.8)*sat(.4+.6*n1);A=mix(A,.55*k,(96,84,64));k=sat(.2+.45*q.film);A=mix(A,.22*k,(140,126,98));r=r+.12*k+.05*n1
 return A,sat(r),m,h,p.slope('Plastic010',4,.6,9)
def hotlabel(p,w):return sticker(p,w,hotart(),50.,11.,p.x+25,p.y+116+5.5,41)
def rating(p,w):return sticker(p,w,ratingart(),66.,46.,p.x+33,-(p.y+20)+23,43)
def under(p,w):
 "Black enamel of the pan, sooted and browned below the plates."
 c,r,m,h,s=enamel(p,False,(66,70,71),.6);r=r+.04;m=np.full(p.shape,.4,'f');x,y=p.x,p.y
 if w:
  q=soil(p);n1=cl(p,1.2,33);c=c*(1+.05*n1)[...,None];R,i,a,d=near(p);k=step(R+8*n1,112,60)*.35;c=mix(c,k,(30,27,24));r=r+.12*k;k=sat(p.crease)*sat(.5+.6*n1);c=mix(c,.7*k,(98,72,48));r=r+.2*k
  k=arcs(p,x,y,9,26,560,280,(10,90),(.3,1.4),.6);c=mix(c,.5*k,(116,114,108));m=m+.3*k;h=h-.05*k;k=sat(.2+.5*q.film);c=mix(c,.3*k,(96,87,72));r=r+.1*k;k=step(spots(p,14,2.2,.02),0,.4);c=mix(c,.6*k,(104,66,42));r=r+.15*k;ed=p.crest*(.3+.5*n1);c,r,m,h=chipped(p,q,c,r,m,h,ed,.18,2.6,(140,137,130))
 return c,sat(r),sat(m),h,s
def iron(p,w):
 "Turned face of a cast plate: fine rings, a bright band where pans slide, a worn red dot in the sunk middle, a little rust at the rim."
 R,i,a,d=near(p);face=step(p.N[...,2],.7,.95);c=full(p,(60,60,60))*(1+.06*n(p.S('Metal055A','Color',4,5)))[...,None];r=.52+.05*n(p.S('Metal055A','Roughness',4,6));m=np.full(p.shape,.32,'f');h=np.full(p.shape,.5,'f')
 g=np.sin(2*pi*R/1.5)*face*step(R,33,34)*step(R,107,106);h=h+.07*g+.02*n(p.S('Metal055A','Roughness',3,8));c=c*(1+.07*g+.03*n(np.sin(R*1.9)+np.sin(R*.83+1)))[...,None];s=.4*p.slope('Metal055A',2,7.,12)
 k=step(R,24.6,23.6)*face;c=c*(1-.10*k)[...,None];r=r-.08*k # smooth sunk middle
 if w:
  q=soil(p);n1=cl(p,.8,41);n2=cl(p,2.2,42);c=c*(1+.06*n1)[...,None];k=ga(R-74-4*n2,14)*face*sat(.5+.45*n1);c=mix(c,.24*k,(104,103,100));r=r-.12*k;m=m+.15*k;k=ga(R-50,7)*face*sat(.4+.5*n2);c=mix(c,.4*k,(38,37,37));r=r+.08*k # the dark ring of the game
  k=step(R+4*n2+3*n1,101,111)*.7;c=mix(c,.42*sat(k),(104,78,58));r=r+.16*sat(k);m=m*(1-.4*sat(k));k=arcs(p,d,p.y,61,40,190,190,(8,60),(.2,.8),1.4)*face;c=mix(c,.5*k,(150,148,143));r=r-.08*k;h=h-.03*k
  t=np.hypot((d-52)*.8,p.y-52)+6*n2+3.*n1;k=step(t,21,16)*i;e=ga(t-17,1.8)*i;c=mix(c,.42*k*sat(.6+.35*n1),(132,125,112));c=mix(c,.5*e,(168,160,144));r=r+.2*k;m=m*(1-k);h=h+.03*k+.07*e # dried ring of something boiled over
  k=step(spots(p,71,1.7,.03),0,.4)*face;c=mix(c,.55*k,(128,120,104));r=r+.15*k;m=m*(1-.6*k);h=h+.05*k
 return c,sat(r),sat(m),h,s
def skirt(p,w):
 "Polished stainless spill ring: straw and blue heat colors by the plate, spots of burnt food at the foot."
 c,r,m,h,s=metal(p,w,(172,172,170),'Metal049B',4.,1.,.13,.03,.2,.1,.3);R,i,a,d=near(p);t=sat(.5+.35*np.sin(np.radians(a*2+40+90*i)));k=ga(p.z-75.,2.);c=mix(c,.3*k*t,(170,138,90));k=ga(p.z-71.5,1.)*t;c=mix(c,.14*k,(112,110,134))
 if w:
  q=soil(p);n1=cl(p,.7,21);n2=cl(p,2.,22);k=step(np.sin(np.radians(a*17)+3*n2)+.7*n1,1.35,1.7);c=mix(c,.6*k,(74,54,36));r=r+.22*k;m=m*(1-.6*k);h=h+.05*k;k=step(p.z,65.6,64.)*sat(.6+.4*n1);c=mix(c,.6*k,(50,43,35));r=r+.3*k;m=m*(1-.7*k);k=sat(.1+.28*q.film);c=mix(c,.10*k,(120,106,84));r=r+.05*k
 return c,sat(r),sat(m),h,s
def scaleart(k=26):
 "Strip round the skirt of the knob: a dot for off, then 1 to 11."
 im=Image.new('L',(int(113.1*k),int(6*k)),0);d=ImageDraw.Draw(im)
 for i in range(12):
  x=(i*30+15)*18*pi/180*k
  if i:d.text((x,3*k),str(i),font=f_(B,4.6*k),fill=255,anchor='mm')
  else:d.ellipse((x-.9*k,2.1*k,x+.9*k,3.9*k),fill=255)
 return im
def knob(p,w):
 "Black phenolic knob, white scale printed on its sloping skirt."
 X=KN[0] if p.x.mean()<100 else KN[1];u,v,d=p.x-X,p.z-KZ,-(p.y+149);c,r,m,h,s=plastic(p,w,(27,27,28),.34,'Plastic012B',1.,6.);k0=p.key.split('/')[0]
 if k0.startswith('knob'):
  a=(np.degrees(np.arctan2(v,u))-90+15)%360;T=stamp(p,scaleart(),113.1,6.,a*18*pi/180,np.clip(10.2-d,0,6.))/255*(d>4.3)*(d<10.1)*(np.hypot(u,v)>17.);T=T*(sat(.8+.4*cl(p,2.,9)) if w else 1);c=mix(c,.95*T,(222,220,212))
 if w:q=soil(p);n1=cl(p,1.5,21);k=sat(p.crest*1.1)*sat(.5+.5*n1);c=mix(c,.4*k,(88,86,83));r=r+.05*k;k=sat(p.crease*1.2)*sat(.6+.4*q.film);c=mix(c,.7*k,(92,80,62));r=r+.2*k;k=sat(p.S('Fingerprints002',k=8,i=7));r=r+.14*k;c=mix(c,.10*k,(120,112,98))
 return c,sat(r),m,h,s
def lens(p,w):
 "Red window of the signal lamp, dark, ribbed on its inner side."
 X=KN[0]+40 if p.x.mean()<100 else KN[1]+40;u=p.x-X;v=p.z-26.2;c=full(p,(106,12,11));c=c*(1+.16*np.sin(2*pi*u/2.2)-.22*step(np.abs(v),3.5,5.5))[...,None];r=np.full(p.shape,.16,'f');m=np.zeros(p.shape,'f');h=np.full(p.shape,.5,'f');s=p.slope('Plastic010',4,1.,8)
 if w:n1=cl(p,3.,11);r=r+.10*sat(.4+.5*n1);k=sat(p.crease*1.2);c=mix(c,.6*k,(58,30,24));r=r+.2*k;c=mix(c,.14*sat(.4+.5*n1),(150,110,98))
 return c,sat(r),m,h,s
def bezel(p,w):
 c,r,m,h,s=plastic(p,w,(28,28,29),.42,'Plastic012B',1.,8.);X=KN[0] if p.x.mean()<100 else KN[1];T=step(np.abs(p.x-X),.7,.55)*(p.z-KZ>12.6)*(p.z-KZ<16.6)*step(-p.N[...,1],.5,.8);c=mix(c,.95*T,(222,220,212)) # mark the scale is read at
 if w:k=sat(p.crease*1.2);c=mix(c,.6*k,(86,76,60));r=r+.15*k
 return c,sat(r),m,h,s
def nut(p,w):return metal(p,w,(190,164,108),'Metal041A',5.,2.,.40,.05,.4,.8,.8)
def pad(p,w):
 c,r,m,h,s=rubberlike(p,w,(150,148,142),1.)
 if w:n1=cl(p,1.4,8);k=step(-p.N[...,2],.8,.97)*sat(.5+.5*n1);c=mix(c,.5*k,(84,76,64))
 return c,sat(r),m,h,s
def chrome(p,w):return metal(p,w,(180,178,172),'Metal041A',5.,1.6,.24,.05,.4,.4,.7)
def rubber(p,w):
 c,r,m,h,s=rubberlike(p,w,(38,37,40),1.)
 if w:n1=cl(p,1.4,8);k=step(-p.N[...,2],.8,.97)*sat(.5+.5*n1);c=mix(c,.4*k,(98,90,78));k=np.exp(-np.maximum(p.z,0)/3.2)*(1-step(-p.N[...,2],.8,.97))*sat(.6+.5*n1);c=mix(c,.6*k,(92,72,50))
 return c,sat(r),m,h,s
def bushing(p,w):
 c,r,m,h,s=plastic(p,w,(30,30,31),.5,'Plastic012B',1.,8.);y=p.y-138;k=ga(p.y-162.8,.4)*0;return c*(1-.35*k)[...,None],r,m,h-.4*k,s
def zinc(p,w):return metal(p,w,(148,146,138),'Metal041A',5.,2.2,.42,.06,.5,1.6,1.2)
def ratingart(k=26):
 im=Image.new('RGBA',(66*k,46*k),(214,212,204,255));d=ImageDraw.Draw(im);T=lambda x,y,t,s,a='mm',f=B:d.text((x*k,y*k),t,font=f_(f,s*k),fill=INK+(255,),anchor=a)
 T(33,4.6,'COMMERCIAL COOKING APPLIANCE',3.4);T(4,10.4,'MODEL: DR-2',3.,'lm');T(62,10.4,'HOT PLATE',3.,'rm');T(62,15,'1650 WATTS  13.8 A',3.,'rm');T(62,19.6,'120V 60HZ AC',3.,'rm');T(4,15,'SER. 06 03187',2.8,'lm')
 d.ellipse((5*k,19*k,25*k,31*k),outline=INK+(255,),width=int(.6*k));T(15,25,'ULTOR',4.6);T(62,26.4,'ULTOR CORP.',3.,'rm')
 T(33,37.4,'FOR INDOOR COUNTERTOP USE ONLY',2.5,f='arial.ttf');T(33,41.2,'DISCONNECT FROM OUTLET BEFORE CLEANING',2.5,f='arial.ttf');return im
if __name__=='__main__':run(globals())
