"""python -X utf8 paint.py [sheet names] [clean] [worn]. Blood centrifuge: dirty light grey-green enamel, pale front plate with dark timer face, black tray, vent mesh over the rotor, printed rear foil."""
from math import pi
from pathlib import Path
_s=(Path.cwd().parents[1]/'BenchScale/R1/paint.py').read_text(encoding='utf8');exec(compile(_s[:_s.rindex("if __name__")],'scale_paint','exec'))
def _sl(a,b):a,b=np.array(a),np.array(b);l=np.linalg.norm(b-a);return (a+b)/2,(b-a)/l
MU,TU=_sl((135.,96.),(111.,148.))
def slope(p):return -(p.x-40.),(p.y-MU[0])*TU[0]+(p.z-MU[1])*TU[1]
def paper(p,c,r,m,h,s,im,W_,H_,X,Y,on,w,seed,rough=.45,age=(150,132,92)):
 "Paper label glued flat: print, own yellowing, dirt line, one torn corner."
 c,r,m,h,s,t,e=lab(p,c,r,m,h,s,im,W_,H_,X,Y,on,rough)
 if w:q=soil(p);f=cl(p,6.,seed);c=mix(c,.16*t,(196,176,122));k=t*(ga(e+.5,.9)+.25)*sat(.4+.5*q.film);c=mix(c,.42*k,age);k=ga(e-.25,.45)*on;c=mix(c,.55*k,(62,56,46));k=step(-(X*np.sign(.5-seed%2)+Y)+(W_+H_)/2-3.4+.7*f,.3,-.3)*t;c=mix(c,.9*k,(172,167,150));r=r+.2*k
 return c,r,m,h,s
def enamel(p,w):
 c,r,m,h,s=paintc(p,w,(163,166,155));x,y,z=p.x,p.y,p.z;N=p.N
 b1=n(p.S('SurfaceImperfections016',k=2.4,i=5));c=c*(1+.03*b1)[...,None]
 grey=np.maximum((z>154.9)*(x>-51)*(x<163)*(y<81),step(y,108.4,109.4)*(z>93))*1.;c=c*(grey[...,None]+(1-grey[...,None])*np.array([.565,.59,1.04],'f')) # violet housing, lid and front hood stay grey as in the game
 lid=(z>154.9)*(x>-51)*(x<163)*(y<81);sm=ga(x+168.4,.35)*(N[...,1]<-.8);h=h-.10*sm;c=mix(c,.5*sm,(84,86,80)) # lapped seam at the back corner
 jt=ga(y-109.2,.35)*(np.abs(N[...,0])>.8)*(z>70);h=h-.08*jt;c=mix(c,.4*jt,(96,98,90)) # welded hood
 if not w:return c,sat(r),m,h,s
 q=soil(p);f=cl(p,1.1,81);f2=cl(p,3.,22);f8=cl(p,8.,23);up=step(N[...,2],.8,.95);bk=step(-N[...,1],.7,.95);sd=step(np.abs(N[...,0]),.7,.95);fr=step(N[...,1],.6,.9)
 c=c*(1+.07*f+.04*q.cloud)[...,None];c=c*(1-sat(.35+.4*f)[...,None]*np.array([-.01,.01,.06],'f'))
 # the game's dark soft band along every edge
 d=np.minimum.reduce([np.where(np.abs(N[...,0])<.7,175-np.abs(x),99.),np.where(np.abs(N[...,1])<.5,np.minimum(y+136,np.where(z>150,99-y,110-y)),99.),np.where(np.abs(N[...,2])<.7,np.minimum(z-26,154-z),99.)])
 dl=np.minimum(105-np.abs(x-56),103-np.abs(y+24));d=np.where(lid,np.where(up>.5,dl,99.),d);k=np.exp(-np.maximum(d,0)/(5+3.5*sat(.5+f2)))*sat(.45+.5*q.film+.35*f2);c=mix(c,.52*k,(70,69,60));r=r+.10*k
 c,r,m,h=chipped(p,q,c,r,m,h,1.0*p.crest*(.55+.5*q.cloud)+.55*ga(z-96,2.2)*fr*sat(.3+.7*f2)+.45*np.exp(-np.maximum(d,0)/1.4)*sat(.2+.6*f2),-.30,2.2,(134,136,128))
 k=arcs(p,x,y,5,90,170,130,(14,120),(.15,.7),.5)*up;c=mix(c,.5*k,(110,111,102));h=h-.03*k;r=r+.07*k
 k=arcs(p,x+y,z-90,9,70,250,62,(10,90),(.15,.8),.12)*(1-up);c=mix(c,.5*k,(74,74,68));k=arcs(p,x+y,z-90,19,30,250,60,(10,90),(.3,1.6),.05)*(1-up);c=mix(c,.45*k,(194,195,186))
 # wiped in curved strokes, two brown drops on the fixed half, a dried run down the left end
 w_=np.sin(np.hypot(x+40,y+260)/5.2+1.2*f)*up;c=c*(1+.022*w_*sat(.4+.5*f2))[...,None];r=r+.05*w_*sat(.4+.5*f2)
 for a,b,R in((-112,-62,4.2),(-101,-77,2.6),(-128,18,3.)):e=np.hypot(x-a,y-b)+.5*f8;c=mix(c,(.55*step(e,R,R-.8)+.35*ga(e-R,.5))*up*(1-lid),(96,54,34));r=r-.1*step(e,R,R-.8)*up*(1-lid)
 for a,l,b in((-40,64,2.2),(-22,36,1.4),(36,52,1.8)):t=154-z;k=np.exp(-((y-a-.8*np.sin(z*.15+a))/(b*(1+.3*np.sin(z*.24))))**2)*step(t,l+3,l-4)*(N[...,0]>.7);c=mix(c,.42*k,(112,96,64));k=ga(t-l,2.)*np.exp(-((y-a)/(b*1.3))**2)*(N[...,0]>.7);c=mix(c,.6*k,(66,54,38))
 g=up*lid*ga(np.hypot(x-56,y+24)-31.5,3.)*sat(.5+.5*q.film);c=mix(c,.55*g,(92,87,72));r=r+.1*g # dust round the vent
 k=up*sat(.25+.5*q.film)*(.6+.5*(1-lid));c=mix(c,.30*k,(150,145,128));r=r+.12*k
 k=up*(1-lid)*(ga(np.maximum(np.abs(x-56)-105,np.abs(y+24)-103),3.2))*sat(.6+.5*q.film);c=mix(c,.65*k,(62,57,46)) # crumbs in the corner beside the lid
 hand=(ga(np.hypot(x-56,(y-62)*1.6),44)*up*lid+.7*fr*ga(np.hypot(x+11,z-120),46))*sat(.4+.5*q.film+.3*f2);c=mix(c,.36*hand,(98,90,74));r=r-.05*hand
 k=np.exp(-np.maximum(z-26,0)/7)*(1-up)*sat(.4+.5*q.film);c=mix(c,.45*k,(62,57,47));k=ga(z-26.5,.9)*(1-up);c=mix(c,.7*k,(40,37,31))
 k=(.8*sm+.6*jt)*sat(.5+.5*q.film);c=mix(c,.5*k,(60,54,42));k=sat(p.crease)*.8;c=mix(c,.65*k,(54,51,42));r=r+.12*k;return c,sat(r),sat(m),h,s
def black(p,w):
 c,r,m,h,s=plastic(p,w,(40,40,40),.52,relief=11.)
 if w:q=soil(p);k=sat(.2+.45*q.film);c=mix(c,.34*k,(118,112,98));r=r+.1*k;k=sat(p.crest*(.7+.5*q.cloud));c=mix(c,.55*k,(128,126,118));k=arcs(p,p.x+p.y,p.z-16,15,40,220,10,(6,60),(.15,.9),.1);c=mix(c,.5*k,(134,131,122));k=sat(p.crease)*.7;c=mix(c,.5*k,(112,105,90))
 return c,sat(r),m,h,s
def under(p,w):
 c,r,m,h,s=plastic(p,0,(38,38,38),.55,'Plastic013B',relief=14.);X,Y=p.x,p.y;im=Image.new('RGB',(1400,560),(196,196,190));d=ImageDraw.Draw(im);d.text((50,80),'BLUE2',font=font('ariblk.ttf',96),fill=(24,24,26),anchor='lm');d.text((1350,80),'Model  CB-24',font=A_(64),fill=(24,24,26),anchor='rm')
 for i,t in enumerate(('BLOOD CENTRIFUGE     SERIAL NO. 0361884','120 VOLTS AC ~     1.8 AMPS     60 Hz','DO NOT REMOVE BOTTOM COVER WITHOUT','FIRST DISCONNECTING POWER CORD.')):d.text((50,200+i*92),t,font=A_(56,i<2),fill=(24,24,26),anchor='lm')
 on=(p.N[...,2]<-.7)*1.;c,r,m,h,s,t,e=lab(p,c,r,m,h,s,im,70.,28.,X-104 if 0 else -(X+112),Y+14,on,.3,.4)
 if w:q=soil(p);f2=cl(p,2.,22);k=sat(.35+.45*q.film+.2*f2)*(1-.5*t);c=mix(c,.45*k,(120,113,98));r=r+.12*k;k=arcs(p,X,Y,15,46,170,120,(20,160),(.4,2.2),.6)*(1-t);c=mix(c,.4*k,(138,134,124));k=ga(e-.3,.7)*on;c=mix(c,.5*k,(110,103,88));k=arcs(p,X+112,Y+14,16,16,34,12,(5,30),(.1,.35),.6)*t;c=mix(c,.6*k,(120,119,112))
 return c,sat(r),m,h,s
def gasket(p,w):return rubberlike(p,w,(40,40,39))
def steel(p,w):
 "Bar bent from sheet: enamel left at the ends, bare and bright where it is held."
 c,r,m,h,s=metal(p,w,(150,149,144),'Metal055A',5.,2.4,.40,.06,.5,.1,1.)
 q=soil(p);X=p.x-56;f2=cl(p,3.,22);f8=cl(p,8.,23);pt=step(np.abs(X)+10*f2+5*f8,60,74);e=full(p,(158,161,150));a=n(p.S('PaintedMetal014','Roughness',6,61));c=c*(1-pt[...,None])+e*(1+.02*a)[...,None]*pt[...,None];r=r*(1-pt)+(.48+.04*a)*pt;m=m*(1-pt);h=h+.05*pt
 if w:
  k=ga(np.abs(X)+10*f2+5*f8-67,3.);c=mix(c,.5*k,(116,114,104));bias=.9*p.crest*(.5+.5*q.cloud)*pt;c2,r2,m2,h2=chipped(p,q,c,r,m,h,bias,-.3,2.,(134,136,128));c=c*(1-pt[...,None])+c2*pt[...,None];r=r*(1-pt)+r2*pt;m=m*(1-pt)+m2*pt;h=h*(1-pt)+h2*pt
  k=arcs(p,X,p.y+p.z,15,60,104,14,(4,40),(.1,.5),.3);c=mix(c,.4*k,(98,96,88));k=sat(.2+.45*q.film);c=mix(c,.36*k*(.6+.4*pt),(104,97,80));r=r+.1*k;k=sat(p.crease)*.9;c=mix(c,.65*k,(56,50,39));m=m*(1-.5*k)
 return c,sat(r),sat(m),h,s
def dial(p,c,r,h,u,v,on):
 "Dark square timer face with white marks."
 W_=56.;k=22;im=Image.new('RGB',(int(W_*k),int(52*k)),(57,64,68));d=ImageDraw.Draw(im);cx,cy=28*k,27*k;WH=(222,222,214);d.rectangle((k*.5,k*.5,W_*k-k*.5,52*k-k*.5),outline=(150,152,146),width=6)
 for i in range(16):
  a=pi/2-i*2*pi/17;L_=(19.4,22.) if i in(0,3,5,6,9,12,15) else(20.1,21.6);d.line((cx+L_[0]*k*np.cos(a),cy-L_[0]*k*np.sin(a),cx+L_[1]*k*np.cos(a),cy-L_[1]*k*np.sin(a)),fill=WH,width=15 if i in(0,3,5,6,9,12,15) else 7)
  if i<1:d.ellipse((cx-20.3*k,cy-20.3*k,cx+20.3*k,cy+20.3*k),outline=WH,width=7)
  if i in(0,3,5,6,9,12,15):d.text((cx+24.1*k*np.cos(a),cy-24.1*k*np.sin(a)),str(i),font=A_(int(3.5*k)),fill=WH,anchor='mm')
 d.text((54.4*k,49.6*k),'Timer: Minutes',font=A_(int(2.1*k)),fill=WH,anchor='rm');d.text((49.5*k,11.8*k),'ON',font=A_(int(2.1*k)),fill=WH,anchor='mm')
 X,Y=u-53,v-1;t=step(np.maximum(np.abs(X)-28,np.abs(Y+0)-26),.1,-.1)*on;q=stamp(p,im,W_,52.,np.clip(X+28,0,W_),np.clip(Y+26,0,52));return c*(1-t[...,None])+q*t[...,None],r*(1-t)+.42*t,h+.02*t,t
def plate(p,w):
 a=n(p.S('Plastic010','Roughness',6,3)) if 0 else n(p.S('SurfaceImperfections014',k=3.,i=3));c=full(p,(186,188,176))*(1+.02*a)[...,None];r=.42+.04*a;m=np.zeros(p.shape,'f');h=np.full(p.shape,.5,'f');s=p.slope('Plastic013B',6,4.,4);u,v=slope(p);on=step(p.N[...,1],.5,.7)
 im,d,P,f=sheet_im(220,54,18);d.text(P(-99,-17.2),'BLOOD CENTRIFUGE',font=font('ariblk.ttf',int(5.*18)),fill=255,anchor='lm');d.text(P(-39,-17.2),'CB-24',font=f(4.6),fill=255,anchor='lm');d.line((*P(-102,-13.2),*P(18,-13.2)),fill=255,width=7);d.text(P(-99,-22.1),'CLOSE AND LATCH LID BEFORE STARTING TIMER',font=f(2.5),fill=255,anchor='lm')
 c=mix(c,.92*lay(p,im,220,54,u,v)*on,(40,42,44))
 lg=Image.open(LB/'blue2-science-technology.png').convert('RGB');lg=lg.crop((3,3,lg.width-5,lg.height-4)).resize((1500,520),Image.LANCZOS);e=np.maximum(np.abs(u+80)-23.,np.abs(v-6)-8.);t=step(e,.12,-.12)*on;q_=stamp(p,lg,46.,16.,np.clip(u+103,0,46),np.clip(v+2,0,16));c=c*(1-t[...,None])+q_*t[...,None];r=r-.08*t
 e=np.maximum(np.abs(u)-107.8,np.abs(v)-24.6);k=ga(e,.5)*on;c=mix(c,.85*k,(58,62,66)) # printed dark border as in the game
 c,r,h,t=dial(p,c,r,h,u,v,on)
 if w:
  q=soil(p);f2=cl(p,3.,22);far=cl(p,1.2,81);c=c*(1+.05*far)[...,None];c=mix(c,.10*sat(.5+.5*f2)*(1-t),(186,168,118));k=sat(.15+.45*q.film);c=mix(c,.34*k,(122,115,96));r=r+.12*k
  R=np.hypot(u-51,v+1);k=(ga(R-20.6,1.3)+.35*ga(R-23,2.))*sat(.5+.5*f2)*on;c=mix(c,.55*k,(116,118,112));r=r-.08*k;k=ga(R-18.2,.7)*on;c=mix(c,.6*k,(34,32,27)) # rubbed by fingers, dirt under the knob
  k=arcs(p,u,v,15,56,106,26,(5,46),(.1,.4),.7)*on;c=mix(c,.55*k,(134,133,122));h=h-.05*k;k=arcs(p,u,v,16,10,106,26,(5,30),(.1,.35),.7)*on;c=mix(c,.7*k,(70,70,66))
  k=ga(np.maximum(np.abs(u)-110,np.abs(v)-26.6)+.8,1.6)*on*sat(.4+.6*q.film);c=mix(c,.6*k,(66,60,48));k=sat(p.crest*(.8+.5*q.cloud));c=mix(c,.6*k,(150,150,144));k=sat(p.crease)*.8;c=mix(c,.6*k,(52,48,39))
  for a,b in((-105,-21.6),(105,-21.6),(-105,21.6),(105,21.6)):k=ga(np.hypot(u-a,v-b)-3.2,.8)*on;c=mix(c,.6*k,(74,58,40))
 return c,sat(r),m,h,s
def platelow(p,w):
 a=n(p.S('SurfaceImperfections014',k=3.,i=3));c=full(p,(78,82,80))*(1+.03*a)[...,None];r=.48+.04*a;m=np.zeros(p.shape,'f');h=np.full(p.shape,.5,'f');s=p.slope('Plastic013B',6,5.,4)
 if w:q=soil(p);X=p.x-40;k=arcs(p,X,p.z-85,15,40,106,14,(5,50),(.12,.6),.3);c=mix(c,.5*k,(134,134,126));k=sat(.2+.5*q.film);c=mix(c,.36*k,(120,114,98));r=r+.12*k;k=sat(p.crest*(.8+.5*q.cloud));c=mix(c,.6*k,(148,148,140));k=ga(p.z-94,2.)*sat(.4+.6*q.cloud);c=mix(c,.4*k,(140,140,132));k=sat(p.crease)*.8;c=mix(c,.6*k,(46,43,35))
 return c,sat(r),m,h,s
def knob(p,w):
 c,r,m,h,s=plastic(p,w,(34,34,36),.44,relief=6.);u,v=slope(p);X,Y=u-51,v+1;R=np.hypot(X,Y);a=np.arctan2(Y,X);z=(p.y-MU[0])*-TU[1]*-1+(p.z-MU[1])*TU[0]*-1;side=step(np.abs((p.N[...,1]*TU[0]+p.N[...,2]*TU[1]))*0+np.abs(R-12.8),.5,.3);k=np.cos(a*120);h=h+.12*k*side;c=c*(1+.10*k*side)[...,None] # fine knurl round the grip
 k=step(np.abs(X*np.cos(.0)),.42,.3)*(Y>13.8)*(R<17.6);c=mix(c,.9*k,(214,214,206)) # white pointer line on the skirt
 if w:q=soil(p);k=sat(p.crease)*.9;c=mix(c,.6*k,(110,102,84));k=sat(p.crest*(.8+.4*q.cloud));c=mix(c,.4*k,(98,96,90));r=r-.1*k
 return c,sat(r),m,h,s
def button(p,w):
 c,r,m,h,s=plastic(p,w,(196,194,184),.40,relief=4.)
 if w:R=np.hypot(p.x+11,(p.y-MU[0])*TU[0]+(p.z-MU[1])*TU[1]+1);k=step(R,4.,6.6);c=mix(c,.5*k,(110,98,74));c=mix(c,.25*sat(cl(p,8.,23)),(140,124,96))
 return c,sat(r),m,h,s
def white(p,w):
 c=full(p,(208,208,200));r=np.full(p.shape,.5,'f')
 if w:c=mix(c,.35*sat(.4+.5*cl(p,8.,23)),(130,124,108))
 return c,r,np.zeros(p.shape,'f'),np.full(p.shape,.5,'f'),np.zeros((*p.shape,2),'f')
def lens(p,w):
 "Neon behind faceted red plastic, not lit: the machine stands still."
 u,v=slope(p);X,Y=u-72.5,v-19.;a=np.arctan2(Y,X);R=np.hypot(X,Y);c=full(p,(118,20,16));c=c*(1+.28*np.sign(np.sin(a*6))*(R>1.2))[...,None];c=mix(c,.7*ga(R,1.1),(196,70,52));r=np.full(p.shape,.14,'f')
 if w:q=soil(p);k=sat(.2+.5*q.film);c=mix(c,.35*k,(120,102,84));r=r+.22*k;k=sat(p.crease);c=mix(c,.7*k,(44,36,28))
 return c,sat(r),np.zeros(p.shape,'f'),np.full(p.shape,.5,'f'),np.zeros((*p.shape,2),'f')
def ring(p,w):
 c,r,m,h,s=metal(p,w,(166,165,160),'Metal041A',5.,1.6,.32,.05,.4,.2,.8)
 if w:q=soil(p);k=sat(.2+.5*q.film);c=mix(c,.4*k,(112,104,86));m=m*(1-.4*k);r=r+.12*k;k=sat(p.crease)*.9;c=mix(c,.7*k,(50,45,35))
 return c,sat(r),sat(m),h,s
def mesh(p,w):
 "Crossed wires over the rotor hub, dust felt in the openings."
 X,Y=p.x-56,p.y+24;g=2.9;a=(X+Y)/np.sqrt(2);b=(X-Y)/np.sqrt(2);da=np.abs((a/g+.5)%1-.5)*g;db=np.abs((b/g+.5)%1-.5)*g;ov=(np.floor(a/g+.5)+np.floor(b/g+.5))%2;wa,wb=step(da,.42,.34),step(db,.42,.34);wi=np.maximum(wa,wb);ht=np.maximum(wa*(np.sqrt(np.maximum(0,1-(da/.44)**2))*.6+.4*ov),wb*(np.sqrt(np.maximum(0,1-(db/.44)**2))*.6+.4*(1-ov)))
 R=np.hypot(X,Y);c=full(p,(30,28,25));hub=step(R,11.5,11.);c=mix(c,hub,(104,99,88));c=mix(c,ga(R-11.4,.5),(20,18,16))
 for t in(.4,2.5,4.6):k=step(np.hypot(X-7*np.cos(t),Y-7*np.sin(t)),1.6,1.3);c=mix(c,k,(16,14,12))
 c=mix(c,step(R,2.6,2.3),(26,22,18));c=mix(c,.7*ga(np.sin(np.arctan2(Y,X)*12),.35)*(R>12.5),(82,80,74));m=np.zeros(p.shape,'f');r=np.full(p.shape,.75,'f')
 if w:f=cl(p,3.,22);k=hub*sat(.3+.7*f);c=mix(c,.6*k,(78,44,28));k=sat(.35+.5*f+.6*ga(np.hypot(X-10,Y+8),9));c=mix(c,.55*k,(116,111,101))
 c=c*(1-wi[...,None])+full(p,(150,148,140))*(.55+.5*ht)[...,None]*wi[...,None];m=wi*.85;r=r*(1-wi)+.42*wi
 if w:f=cl(p,3.,22);k=wi*sat(.3+.5*f);c=mix(c,.5*k,(106,96,76));m=m*(1-.5*k);k=(1-wi)*step(np.minimum(da,db),.42,.9)*0+ga(np.minimum(da,db)-.5,.2)*sat(.4+.5*f);c=mix(c,.45*k,(138,132,120))
 h=.18+.34*ht*wi;return c,sat(r),sat(m),h.astype('f'),np.zeros((*p.shape,2),'f')
def meshfar(p,w):R=np.hypot(p.x-56,p.y+24);c=full(p,(74,71,64));c=mix(c,step(R,18,19),(140,137,128));k=step(R,18,19);return c,np.full(p.shape,.5,'f'),.6*k.astype('f'),np.full(p.shape,.5,'f'),np.zeros((*p.shape,2),'f')
def latchwin(p,w):
 c,r,m,h,s=plastic(p,w,(52,20,24),.22,relief=3.)
 if w:k=arcs(p,p.x-56,p.z-160,15,30,24,4,(2,16),(.1,.35),1.2);c=mix(c,.6*k,(140,128,120));q=soil(p);k=sat(.3+.5*q.film);c=mix(c,.35*k,(110,98,86));r=r+.2*k
 return c,sat(r),m,h,s
def flat_paper(im,W_,H_,X,Y,seed,rough=.42):
 def f(p,w):
  c=stamp(p,im,W_,H_,np.clip(X(p)+W_/2,0,W_),np.clip(Y(p)+H_/2,0,H_));c=c*(1+.02*n(p.S('Paper001','Color',5,3)))[...,None];r=np.full(p.shape,rough,'f');h=np.full(p.shape,.5,'f');e=np.maximum(np.abs(X(p))-W_/2,np.abs(Y(p))-H_/2)
  if w:
   q=soil(p);g=cl(p,6.,seed);g2=cl(p,2.,22);c=mix(c,.15+.0*g,(196,176,122));k=(np.exp(e/2.2)+.25)*sat(.4+.5*q.film);c=mix(c,.42*k,(128,112,80));k=step(X(p)+Y(p)-(W_+H_)/2+3.4+.7*g,-.3,.3);c=mix(c,.9*k,(166,162,146));r=r+.2*k
   k=arcs(p,X(p),Y(p),seed,14,W_/2,H_/2,(4,W_*.5),(.1,.35),.6);c=mix(c,.65*k,(176,172,158));h=h-.05*k;k=ga(np.hypot(X(p)+W_*.22,Y(p)+H_*.16)-5.4,.7)*sat(.4+.6*g2);c=mix(c,.45*k,(124,92,56))
  return c,sat(r),np.zeros(p.shape,'f'),h,.5*p.slope('Paper001',5,3.,4)
 return f
def _caution():
 im=Image.new('RGB',(1560,630),(214,212,203));d=ImageDraw.Draw(im);R=(168,34,30);d.text((780,92),'CAUTION',font=A_(120),fill=R,anchor='mm')
 for i,t in enumerate(('Possible Casualty Hazard','Secure Rotating Head Cover','Before Operating Centrifuge')):d.text((780,246+i*136),t,font=A_(96),fill=R,anchor='mm')
 return im
_t=np.radians(2);_cx=lambda p:-((p.x-58)*np.cos(_t)+(p.y-44)*np.sin(_t));_cy=lambda p:-(-(p.x-58)*np.sin(_t)+(p.y-44)*np.cos(_t))
caution=flat_paper(_caution(),52.,21.,_cx,_cy,33)
def _service():
 im=Image.new('RGB',(780,990),(208,206,196));d=ImageDraw.Draw(im);R=(122,20,24);d.rectangle((0,0,780,190),fill=R);d.text((390,96),'CHECKED',font=A_(116),fill=(214,208,196),anchor='mm');d.rectangle((8,8,772,982),outline=R,width=16)
 for i,(t,v) in enumerate((('SPEED','11 700'),('TIMER','5 min ok'),('DATE','2-9-05'),('DUE','2-06'),('BY','R. Moss'))):
  y=276+i*148;d.text((40,y),t,font=A_(58),fill=R,anchor='lm');d.line((262,y+44,740,y+44),fill=R,width=5);d.text((286,y),v,font=font('segoesc.ttf',84),fill=(26,30,74),anchor='lm')
 return im
_r=np.radians(-2.5);_a=lambda p:slope(p)[0]-158;_b=lambda p:slope(p)[1]-3
service=flat_paper(_service(),26.,33.,lambda p:_a(p)*np.cos(_r)+_b(p)*np.sin(_r),lambda p:-_a(p)*np.sin(_r)+_b(p)*np.cos(_r),34)
def _rear():
 k=16;im=Image.new('RGB',(118*k,64*k),(202,201,190));d=ImageDraw.Draw(im);B=(28,28,28);d.rounded_rectangle((k,k,117*k,63*k),radius=2*k,outline=(70,74,82),width=int(.7*k))
 for i,t in enumerate(('DO NOT USE','EXPLOSIVE','SUBSTANCES IN','CENTRIFUGE')):d.text((8*k,(11+i*10.4)*k),t,font=font('ariblk.ttf',int(8.4*k)),fill=B,anchor='lm')
 d.text((8*k,53.4*k),'120 V AC ~  1.8 A  60 Hz     DISCONNECT CORD BEFORE SERVICE',font=A_(int(2.9*k)),fill=B,anchor='lm');d.text((8*k,58.4*k),'BLUE2 SCIENCE-TECHNOLOGY  MODEL CB-24     SERIAL NO. 0361884',font=A_(int(2.9*k)),fill=B,anchor='lm')
 # warning triangle: rounded black edge, yellow field
 cx,cy,R=97.5*k,33*k,14.*k;T=lambda r:[(cx+r*np.sin(a),cy-r*np.cos(a)) for a in(0,2*pi/3,4*pi/3)]
 def rt(r,c_,e):q=T(r);d.polygon(q,fill=c_);d.line(q+[q[0],q[1]],fill=c_,width=int(2*e),joint='curve');[d.ellipse((x-e,y-e,x+e,y+e),fill=c_) for x,y in q]
 rt(R,B,1.6*k);rt(R-2.*k,(214,178,34),.7*k);d.polygon([(cx-1.35*k,cy-6.4*k),(cx+1.35*k,cy-6.4*k),(cx+.75*k,cy+2.4*k),(cx-.75*k,cy+2.4*k)],fill=B);d.ellipse((cx-1.3*k,cy+3.6*k,cx+1.3*k,cy+6.2*k),fill=B);return im
_foil=flat_paper(_rear(),106.,64.,lambda p:p.x+113,lambda p:p.z-62,35,.36)
def foil(p,w):
 c,r,m,h,s=_foil(p,w)
 if w:q=soil(p);k=np.exp(-np.maximum(p.z-30,0)/8)*sat(.4+.5*q.film);c=mix(c,.4*k,(92,84,68));k=ga(p.z-26-34*sat(.4+.3*cl(p,1.5,22)),2.)*(p.x<-130);c=mix(c,.35*k,(120,92,56))
 return c,sat(r),m,h,s
window=latchwin
if __name__=='__main__':run(globals())
