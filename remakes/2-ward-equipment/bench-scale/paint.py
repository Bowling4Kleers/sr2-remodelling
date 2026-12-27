"""python -X utf8 paint.py [sheet names] [clean] [worn]. Bench scale: warm dark grey case, charcoal rubber panel, brushed platform, blue-green tube display."""
from math import pi
from pathlib import Path
_s=(Path.cwd().parents[1]/'Electrosurgery/R1/paint.py').read_text(encoding='utf8');exec(compile(_s[:_s.rindex("if __name__")],'esu_paint','exec'))
SL_=np.hypot(65.,51.);DS=np.array([-65.,0,51.])/SL_;SO=np.array([142.5,0,78.5])
def slope(p):return p.y,(p.x-SO[0])*DS[0]+(p.z-SO[2])*DS[2]
def lab(p,c,r,m,h,s,im,W_,H_,X,Y,on,rough,metal_=0.):
 "Flat label laid into the paint."
 e=np.maximum(np.abs(X)-W_/2,np.abs(Y)-H_/2);t=step(e,.1,-.1)*on;q=stamp(p,im,W_,H_,np.clip(X+W_/2,0,W_),np.clip(Y+H_/2,0,H_));c=c*(1-t[...,None])+q*t[...,None];r=r*(1-t)+rough*t;m=m*(1-t)+metal_*t;s=s*(1-.8*t)[...,None];h=h+.05*t;return c,r,m,h,s,t,e
A_=lambda q,b=1:font('arialbd.ttf' if b else 'arial.ttf',q)
def mould(p,w,col,relief=10.):
 c,r,m,h,s=plastic(p,0,col,.50,'Plastic013B',relief=relief);b1=n(p.S('SurfaceImperfections016',k=2.4,i=5));c=c*(1+.02*b1)[...,None];return c,r+.03*b1,m,h,s
def case(p,w):
 c,r,m,h,s=mould(p,w,(100,98,92));x,y,z=p.x,p.y,p.z;N=p.N;lo=z<52.;c=np.where((lo&(np.abs(N[...,2])<.99))[...,None],c*np.array([.86,.865,.87],'f'),c);up=step(N[...,2],.8,.95);rr_=step(-N[...,0],.8,.95);sd=step(np.abs(N[...,1]),.7,.9)
 # words over the sockets in the rear bay, black foil plate, small fuse sticker, service sticker
 X,Z=-y,z-38.;bay=(x>-172)*(x<-168)*rr_*lo
 im,d,P,f=sheet_im(250,24,26);d.text(P(-34.4,9.4),'DATA I/O',font=f(2.9),fill=255,anchor='mm');d.text(P(-13.6,9.4),'GM',font=f(2.9),fill=255,anchor='mm');a=lay(p,im,250,24,X,Z)*bay;c=mix(c,.9*a,(24,24,23))
 im=Image.new('RGB',(1500,460),(24,25,27));d=ImageDraw.Draw(im);K_=(196,196,190);d.rounded_rectangle((14,14,1486,446),radius=24,outline=K_,width=6);d.text((60,84),'ULTOR',font=A_(110),fill=K_,anchor='lm');d.text((60,196),'TYPE PM30-K',font=A_(74),fill=K_,anchor='lm');d.text((60,286),'SNR K83924',font=A_(74),fill=K_,anchor='lm');d.text((60,376),'MADE IN SWITZERLAND',font=A_(46,0),fill=K_,anchor='lm')
 for i,t in enumerate(('100/115 V~   100 mA','200/230 V~    70 mA','50 - 60 Hz','MAX 32 kg   d = 1 g')):d.text((1440,90+i*92),t,font=A_(56,0),fill=K_,anchor='rm')
 c,r,m,h,s,t1,e1=lab(p,c,r,m,h,s,im,60.,18.4,X+91,Z-.2,bay,.32,.25)
 im=Image.new('RGB',(400,120),(178,178,172));ImageDraw.Draw(im).text((200,62),'T200mA/250V',font=A_(56),fill=(36,36,36),anchor='mm');
 im=Image.new('RGB',(960,600),(86,146,82));d=ImageDraw.Draw(im);d.rectangle((0,0,960,140),fill=(32,60,40));d.text((480,72),'CALIBRATED',font=A_(98),fill=(206,214,196),anchor='mm')
 for i,(t,v) in enumerate((('DATE','03-14-05'),('DUE','03-06'),('BY','D. Kerr'))):y0=226+i*124;d.text((50,y0),t,font=A_(60),fill=(22,44,28),anchor='lm');d.line((230,y0+44,910,y0+44),fill=(44,86,48),width=4);d.text((280,y0+2),v,font=font('segoesc.ttf',88),fill=(24,28,66),anchor='lm')
 th=np.radians(-1.6);X2,Y2=x-62,z-79;X2,Y2=X2*np.cos(th)+Y2*np.sin(th),-X2*np.sin(th)+Y2*np.cos(th);c,r,m,h,s,t3,e3=lab(p,c,r,m,h,s,im,46.,28.,X2,Y2,(N[...,1]<-.7)*1.,.34)
 if not w:return c,sat(r),m,h,s
 lb=sat(t1+t3);q=soil(p);far=cl(p,1.2,81);f2=cl(p,3.,22);f8=cl(p,8.,23);c=c*(1+.05*q.cloud+.05*far)[...,None]
 ye=ga(x-112,12)*(z>98)+.35*up;c=c*(1-(ye*sat(.6+.3*far))[...,None]*np.array([-.05,.0,.10],'f')) # daylight has yellowed the ridge
 k=sat(p.crest*(.5+.5*q.cloud+.3*f2))*(1-lb);c=mix(c,.55*k,(142,139,130));r=r-.08*k # polished, paler edges
 k=arcs(p,x,z-60,9,60,180,50,(12,120),(.15,.8),.09)*sd*(1-lb);c=mix(c,.55*k,(150,147,138));h=h-.03*k;k=arcs(p,x,z-32,19,26,180,14,(20,140),(.4,2.4),.03)*sd;c=mix(c,.6*k,(140,136,126));r=r+.06*k;k=arcs(p,y,z-78,11,34,155,24,(10,110),(.15,.8),.1)*rr_;c=mix(c,.5*k,(148,145,136));h=h-.03*k
 g=np.random.default_rng(12) # dried drips below the platform
 for x0,s_,l,b in((-128,1,34,1.6),(-96,-1,46,1.2),(-22,1,28,2.),(34,-1,40,1.5),(88,1,22,1.2)):
  t=104-z;w_=b*(1+.35*np.sin(z*.3+x0));k=np.exp(-((x-x0-.6*np.sin(z*.14))/w_)**2)*(N[...,1]*s_>.7)*step(t,0,2)*step(t,l+2,l-3);e_=np.exp(-((x-x0-.6*np.sin(z*.14))/(w_*1.3))**2)*ga(t-l,2.)*(N[...,1]*s_>.7);c=mix(c,.42*k*(1-lb),(150,134,104));c=mix(c,.7*e_*(1-lb),(58,48,36));r=r-.1*k
 k=np.exp(-np.maximum(z-Z0_,0)/9)*(1-up)*sat(.4+.5*q.film);c=mix(c,.42*k,(58,52,43));r=r+.1*k
 k=ga(z-51.,1.5)*(1-up)*sat(.6+.4*q.film);c=mix(c,.62*k,(44,40,33)) # seam
 hand=(ga(np.hypot(np.abs(y)-150,x+165),34))*(z<104)*sat(.4+.5*q.film+.3*f2);c=mix(c,.4*hand,(60,52,42));r=r-.06*hand
 dk=up*(z>100);k=dk*sat(.42+.45*q.film);c=mix(c,.5*k,(140,133,116));r=r+.2*k;ed=np.minimum(np.minimum(np.abs(x+160),np.abs(x-97)),np.abs(np.abs(y)-137));k=dk*np.exp(-ed/2.4)*sat(.5+.5*q.film);c=mix(c,.5*k,(72,64,50))
 k=bay*sat(.4+.5*q.film)*step(Z,2,-11);c=mix(c,.45*k*(1-.6*lb),(140,133,117));r=r+.15*k;k=bay*np.exp(-(12-np.abs(Z))/1.6)*sat(.6+.4*q.film);c=mix(c,.5*k,(56,51,42))
 k=t3*(ga(e3+.4,.8)+.25)*sat(.4+.5*q.film);c=mix(c,.4*k,(120,110,80));d_=np.hypot(X2-23,Y2-14)+1.*f8;k=step(d_,5.4,4.6)*t3;c=mix(c,.85*k,(176,170,150));r=r+.25*k;k=ga(e3-.3,.5)*(N[...,1]<-.7);c=mix(c,.5*k,(60,54,44))
 k=t1*sat(arcs(p,X+91,Z,7,14,30,9,(4,24),(.1,.3),.9));c=mix(c,.7*k,(150,150,144));k=sat(p.crease)*.7*(1-lb);c=mix(c,.55*k,(52,47,38));r=r+.1*k;return c,sat(r),sat(m),h,s
Z0_=23.
def panel(p,w):
 a=n(p.S('Rubber004','Roughness',5,3));c=full(p,(52,54,57))*(1+.03*a)[...,None];r=.58+.04*a;m=np.zeros(p.shape,'f');h=np.full(p.shape,.5,'f')+.008*a;s=p.slope('Rubber004',7,9.,4);u,v=slope(p);on=step(p.N[...,0],.45,.55)*(p.x<176)*(p.N[...,2]>.3);k0=p.key.split('/')[0]
 if k0=='panel':
  im,d,P,f=sheet_im(300,74,18);d.text(P(-104,-25.6),'ULTOR',font=font('ariblk.ttf',int(5.6*18)),fill=255,anchor='lm');d.text(P(-70,-25.6),'PM30-K',font=f(5.4),fill=255,anchor='lm')
  for i in range(7):d.line((*P(-80+i*.9,-28.4),*P(-76.8+i*.9,-22.8)),fill=255,width=4) if i<0 else None
  d.text(P(112,-25.6),'MAX 32000 g   d = 1 g',font=f(2.9),fill=255,anchor='rm');d.text(P(-131,2.2),'LEVEL',font=f(2.3),fill=255,anchor='mm')
  a=lay(p,im,300,74,u,v)*on
 elif k0=='key_bar':
  im,d,P,f=sheet_im(280,12,22);d.text(P(0,0),'ON  /  RE-ZERO',font=f(3.6),fill=255,anchor='mm');d.text(P(-112,0),'OFF',font=f(3.4),fill=255,anchor='mm');d.text(P(112,0),'PRINT',font=f(3.4),fill=255,anchor='mm')
  for X in(-92,-20,20,92):d.line((*P(X,-2.2),*P(X,2.2)),fill=255,width=6)
  a=lay(p,im,280,12,p.y,p.z-36.4)*(p.N[...,0]>.8)
 else:a=np.zeros(p.shape,'f')
 if w:
  a=a*(1-.3*step(spots(p,17,1.3,.16),0,.4))
  if k0=='key_bar':a=a*(1-.35*ga(p.y-8,16)*sat(.6+.4*cl(p,6.,9)))
 c=mix(c,.88*a,(208,208,200));h=h+.012*a
 if w:
  q=soil(p);f2=cl(p,4.,22);far=cl(p,1.4,81);c=c*(1+.06*far)[...,None];k=sat(.12+.40*q.film);c=mix(c,.36*k,(128,122,108));r=r+.1*k;k=sat(p.crest*(.6+.5*q.cloud));c=mix(c,.45*k,(112,111,106))
  if k0=='key_bar':
   for y0,b,t in((8,30,1.),(-112,14,.7),(110,14,.5)):k=t*ga(p.y-y0,b)*sat(p.N[...,0]*.6+p.N[...,2]*.7);r=r-.24*k;s=s*(1-.6*k)[...,None];c=mix(c,.35*k,(74,70,62))
   k=step(p.z,34,30)*sat(.4+.5*q.film);c=mix(c,.4*k,(92,84,68))
  else:
   k=arcs(p,u,v,15,60,148,36,(5,50),(.1,.4),.7)*on;c=mix(c,.5*k,(124,123,117));h=h-.04*k
   e=np.maximum(np.abs(u-4)-109,np.abs(v-5)-22);k=ga(e-.6,.9)*on*sat(.5+.5*q.film);c=mix(c,.6*k,(136,129,112));k=ga(np.maximum(np.abs(u)-150,np.abs(v)-37)+.6,1.)*on*sat(.4+.5*q.film);c=mix(c,.5*k,(132,125,109))
   d=np.maximum(np.abs(u-132)-10,np.abs(v-9)-14)+.5*f2;k=step(d,.7,-.7)*on*(k0=='panel');c=mix(c,.4*k,(150,141,116));r=r+.12*k;c=mix(c,.45*ga(d,.7)*on*(k0=='panel'),(104,95,74)) # where an older sticker was
  k=sat(p.crease)*.7;c=mix(c,.55*k,(126,119,104));r=r+.1*k
 return c,sat(r),m,h,s
def level(p,w):
 u,v=slope(p);R=np.hypot(u+131,v-14);b=np.hypot(u+129.6,v-14.7);c=full(p,(116,121,108));c=mix(c,step(b,2.7,2.5),(158,164,148));c=mix(c,.8*ga(b-2.6,.22),(58,62,52));c=mix(c,.9*ga(R-3.4,.22),(24,24,20));c=mix(c,.8*step(R,6.2,7.4),(38,40,35));c=mix(c,.8*ga(np.hypot(u+130.3,v-15.5),.5),(240,244,214));r=np.full(p.shape,.12,'f')
 if w:q=soil(p);k=sat(.2+.5*q.film);c=mix(c,.3*k,(120,112,92));r=r+.25*k
 return c,sat(r),np.zeros(p.shape,'f'),np.full(p.shape,.5,'f'),np.zeros((*p.shape,2),'f')
def stainless(p,w):
 c,r,m,h,s=metal(p,0,(188,187,182),'Metal009',5.,2.2,.46,.03,.3,0.,.8);x,y,z=p.x,p.y,p.z
 if not w:return c,r,m,h,s
 q=soil(p);up=step(p.N[...,2],.8,.95);far=cl(p,.9,81);f2=cl(p,3.,22);X=x+31
 k=arcs(p,X,y,3,170,126,134,(8,120),(.12,.45),1.4)*up;c=c*(1+.10*k)[...,None];r=r+.10*k;h=h-.03*k;k=arcs(p,X,y,5,26,126,134,(30,170),(1.2,5.),.3)*up;r=r+.08*k;c=mix(c,.10*k,(132,130,122))
 k=ga(np.hypot((x+34)/86,(y-6)/92),1.)*sat(.5+.4*far)*up;r=r+.10*k;c=c*(1-.06*k)[...,None] # middle of the pan is rubbed dull
 for X0,Y0,R,t in((-118,-88,31,.9),(-92,-62,31,.5),(48,92,22,.6)):dx,dy=x-X0,y-Y0;an=np.arctan2(dy,dx);d=np.hypot(dx,dy)+.5*np.sin(3*an+X0);k=t*(ga(d-R,.9)+.4*ga(d-R+2,.4))*sat(.5+.6*np.sin(an+X0)+.35*f2)*up;c=mix(c,.4*k,(124,106,80));m=m*(1-.35*k);r=r+.25*k;k=t*step(d,R,R-1)*up;c=mix(c,.05*k,(140,126,102));r=r+.06*k
 e=np.minimum(np.minimum(x+160,97-x),137-np.abs(y));k=np.exp(-np.maximum(e,0)/6)*sat(.35+.5*q.film)*up;c=mix(c,.28*k,(112,104,88));m=m*(1-.2*k);r=r+.12*k;k=ga(x+15.4,2.2)*up*sat(.4+.5*q.film);c=mix(c,.25*k,(110,102,86));m=m*(1-.2*k)
 k=(1-up)*sat(.3+.5*q.film);c=mix(c,.2*k,(104,96,80));r=r+.1*k;k=sat(p.S('Fingerprints002',k=16,i=7))*ga(np.hypot(x-60,np.abs(y)-112),40)*up;r=r+.22*k;c=mix(c,.12*k,(120,114,100));k=sat(p.crest*(.6+.5*q.cloud));c=c*(1+.12*k)[...,None];r=r-.06*k;return c,sat(r),sat(m),h,s
def pandark(p,w):c,r,m,h,s=metal(p,w,(96,95,91),'Metal041A',4.,1.6,.5,.05,.4,0.,.5);return c,sat(r),sat(m),h,s
def alu(p,w):
 c,r,m,h,s=metal(p,w,(142,142,138),'Metal041A',4.,1.6,.52,.05,.4,0.,.4)
 if w:q=soil(p);k=sat(.4+.4*q.film);c=mix(c,.45*k,(112,106,92));m=m*(1-.5*k);r=r+.15*k
 return c,sat(r),sat(m),h,s
def under(p,w):
 c,r,m,h,s=mould(p,w,(84,83,79));X,Y=p.y,p.x
 im=Image.new('RGB',(1200,760),(188,187,178));d=ImageDraw.Draw(im)
 for i,t in enumerate(('CAUTION','BALANCE CONTAINS NO PARTS','THE USER CAN REPAIR.','DISCONNECT THE MAINS LEAD','BEFORE OPENING THE HOUSING.','DO NOT CARRY BY THE PLATFORM.')):d.text((600,90+i*116),t,font=A_(92 if i==0 else 64),fill=(40,42,44),anchor='mm')
 c,r,m,h,s,t,e=lab(p,c,r,m,h,s,im,60.,38.,X-64,Y+30,(p.N[...,2]<-.7)*1.,.4)
 if w:
  q=soil(p);f2=cl(p,2.,22);k=sat(.35+.45*q.film+.2*f2)*(1-.5*t);c=mix(c,.40*k,(122,114,98));r=r+.15*k;k=arcs(p,p.x,p.y,15,40,170,150,(20,160),(.4,2.4),.6)*(1-t);c=mix(c,.45*k,(136,132,122))
  for a_,b_,R_ in((-134.5,-114.5,18.),(-134.5,114.5,18.),(122.5,-112,16.),(122.5,112,16.)):d_=np.hypot(p.x-a_,p.y-b_);k=ga(d_-R_,2.)*sat(.5+.5*q.film);c=mix(c,.5*k,(54,49,40))
  k=ga(e,.6)+.3*t*sat(q.film);c=mix(c,.5*sat(k),(104,94,72));k=sat(p.crease)*.7;c=mix(c,.5*k,(52,47,39))
 return c,sat(r),m,h,s
def footgrey(p,w):
 c,r,m,h,s=mould(p,w,(74,73,70))
 if w:q=soil(p);k=sat(.35+.45*q.film);c=mix(c,.38*k,(122,114,99));r=r+.12*k;k=sat(p.crest*(.6+.5*q.cloud));c=mix(c,.45*k,(132,129,121));k=step(p.z,8,1)*sat(.4+.4*q.film);c=mix(c,.3*k,(58,53,45))
 return c,sat(r),m,h,s
def footpale(p,w):
 c,r,m,h,s=mould(p,w,(150,147,138))
 if w:q=soil(p);k=sat(.35+.45*q.film);c=mix(c,.45*k,(104,95,78));r=r+.1*k;k=sat(p.crease)*.8;c=mix(c,.6*k,(48,43,35))
 return c,sat(r),m,h,s
def strip(p,w):
 c,r,m,h,s=mould(p,w,(168,168,160))
 if w:q=soil(p);c=mix(c,.4*sat(.3+.6*q.film),(98,92,78))
 return c,sat(r),m,h,s
def black(p,w):
 c,r,m,h,s=plastic(p,w,(36,36,37),.48,relief=8.)
 if p.key.startswith('fuse_plate'):im=Image.new('RGB',(400,120),(188,188,182));ImageDraw.Draw(im).text((200,62),'T 200 mA',font=A_(84),fill=(30,30,30),anchor='mm');c,r,m,h,s,t2,e2=lab(p,c,r,m,h,s,im,15.4,3.9,-p.y-70,p.z-28.6,np.ones(p.shape,'f'),.36,.4)
 if w:
  q=soil(p);k0=p.key.split('/')[0];k=sat(p.N[...,2])*sat(.5+.5*q.film);c=mix(c,.45*k,(132,125,110));r=r+.12*k;k=sat(p.crest*(.7+.5*q.cloud));c=mix(c,.5*k,(120,118,111));k=sat(p.crease)*.7;c=mix(c,.5*k,(112,105,90))
  if k0=='inlet':k=.5*arcs(p,p.y+103,p.z-38,9,40,20,11,(3,13),(.1,.2),1.)*(p.N[...,0]<-.6);c=mix(c,.65*k,(146,144,136));h=h-.05*k
 return c,sat(r),m,h,s
def approval(p,w):
 "Dark aluminium plate with silver print round the seal."
 X,Z=-(p.x+85),p.z-69;im=Image.new('RGB',(2240,600),(52,55,57));d=ImageDraw.Draw(im);K_=(196,197,190);k=20;T=lambda x,y,t,q=52,a='lm',b=1:d.text(((x+56)*k,(15-y)*k),t,font=A_(q,b),fill=K_,anchor=a)
 T(-53,11,'BALANCE  ULTOR  TYPE PM30-K',58);T(53,11,'NOT FOR DIRECT SALE',48,'rm',0);T(-53,3.6,'Max  32000 g',50);T(-53,-1.2,'Min  50 g',50);T(-53,-6.,'e = 1 g   d = 1 g',50);T(53,3.6,'CLASS  II',50,'rm');T(53,-1.2,'No. 86.106.627',48,'rm',0);T(53,-6.,'+10 / +30 C',48,'rm',0);T(0,-11.6,'SEAL VOID IF REMOVED',44,'mm',0)
 d.rounded_rectangle(((56-22)*k,(15-9.4)*k,(56+22)*k,(15+9.4)*k),radius=9*k,fill=(34,36,38),outline=K_,width=5)
 c=stamp(p,im,112.,30.,np.clip(X+56,0,112),np.clip(Z+15,0,30));a=n(p.S('Metal041A','Color',5,62));c=c*(1+.02*a)[...,None];r=.40+.03*a;m=np.full(p.shape,.35,'f');h=np.full(p.shape,.5,'f');s=p.slope('Metal041A',6,2.,4)
 if w:q=soil(p);k=arcs(p,X,Z,7,40,56,15,(4,40),(.1,.35),.6);c=mix(c,.6*k,(162,162,155));k=sat(.2+.45*q.film);c=mix(c,.35*k,(112,104,86));r=r+.15*k;k=sat(p.crest*(.9+.5*q.cloud));c=mix(c,.7*k,(168,168,162));m=m+.3*k;k=ga(np.maximum(np.abs(X)-21,np.abs(Z)-8.6),2.)*sat(.5+.5*q.film);c=mix(c,.5*k,(44,40,32));k=sat(p.crease)*.8;c=mix(c,.6*k,(46,41,33))
 return c,sat(r),sat(m),h,s
def lead(p,w):
 c,r,m,h,s=metal(p,w,(128,128,126),'Metal041A',4.,3.,.55,.08,.5,0.,.5);X,Z=-(p.x+85),p.z-69;im,d,P,f=sheet_im(21,12.6,60);d.ellipse((*P(-5.2,5.2),*P(5.2,-5.2)),outline=255,width=26);d.text(P(0,0),'86',font=font('arialbd.ttf',int(6.*60)),fill=255,anchor='mm');a=lay(p,im,21,12.6,X,Z)*(p.N[...,1]>.8);a=cv.GaussianBlur(a.astype('f'),(0,0),max(.4,.10*p.s));h=h-.30*a;c=mix(c,.45*a,(66,65,62)) # pressed-in stamp
 if w:q=soil(p);k=arcs(p,X,Z,9,30,10,6,(2,9),(.1,.4),1.4);c=mix(c,.5*k,(176,176,172));h=h-.08*k;k=sat(p.crease)*.9;c=mix(c,.7*k,(48,43,35));m=m*(1-.5*k)
 return c,sat(r),sat(m)*.85,h,s
def nickel(p,w):
 c,r,m,h,s=metal(p,w,(168,163,150),'Metal041A',5.,1.8,.34,.05,.4,.2,.6)
 if w:q=soil(p);k=sat(p.crease)*.9;c=mix(c,.7*k,(50,44,34));m=m*(1-.5*k)
 return c,sat(r),sat(m),h,s
def gold(p,w):c,r,m,h,s=metal(p,0,(150,122,62),'Metal041A',5.,1.4,.35,.04,.2,0.,.4);return c*.95,sat(r),m,h,s
def window(p,w):
 "Vacuum tube behind a smoked pane: lit number, unit, two status boxes, ring of bars, faint sleeping segments."
 W_,H_=207.,33.;k=16;im=Image.new('RGB',(int(W_*k),int(H_*k)),(4,9,8));d=ImageDraw.Draw(im);G=(74,255,150);O_=(7,20,16)
 for i in range(7):seg(d,(62+11.4*i)*k,9.6*k,6.4*k,13.4*k,{6:'0'}.get(i,' '),G,O_)
 d.text(((62+11.4*7+3)*k,19.5*k),'g',font=font('arialbd.ttf',int(9*k)),fill=G,anchor='lm')
 for j,t in enumerate(('~','\u25BE')):d.rounded_rectangle(((40+j*9.)*k,5.4*k,(47.4+j*9.)*k,10.4*k),radius=.8*k,outline=G,width=int(.55*k));d.line([((41.6+j*9)*k,8.6*k),((43.+j*9)*k,7.*k),((44.4+j*9)*k,8.6*k),((45.8+j*9)*k,7.*k)] if j==0 else [((43.7+j*9)*k,6.6*k),((43.7+j*9)*k,9.2*k)],fill=G,width=int(.6*k))
 cx,cy=172*k,16.5*k
 for i in range(24):a=pi/2-i*2*pi/24;on=i<1;d.line((cx+8.6*k*np.cos(a),cy-8.6*k*np.sin(a),cx+11.8*k*np.cos(a),cy-11.8*k*np.sin(a)),fill=G if on else (14,40,37),width=int(.9*k))
 b=np.asarray(im).astype('f');b=cv.addWeighted(b,1.,cv.GaussianBlur(b,(0,0),1.1*k),.5,0);u,v=slope(p);e=stamp(p,Image.fromarray(np.uint8(np.clip(b,0,255))),W_,H_,np.clip(u-4+W_/2,0,W_),np.clip(v-5+H_/2,0,H_));gr=.90+.10*np.cos(2*pi*u/.9);e=e*gr[...,None];c=full(p,(9,13,12));q0=lit(p,w,c,e.copy(),.09,.42)
 if w:
  c,r,m,h,s,_,e=q0;X,Y=u-4,v-5;k=arcs(p,X,Y,5,40,100,15,(4,44),(.08,.22),.35);c=mix(c,.22*k,(96,102,98));e=e*(1-.2*k)[...,None];r=r+.12*k;k=sat(p.S('Fingerprints002',k=14,i=7))*(ga(np.hypot(X-60,Y+4),24)+ga(np.hypot(X+66,Y-2),18));r=r+.3*k;c=mix(c,.06*k,(90,92,86));g=sat(.45+.34*n(p.S('SurfaceImperfections014',k=2.2,i=3))+.2*cl(p,3.,22))*(.2+.8*ga(np.maximum(np.abs(X)-W_/2,np.abs(Y)-H_/2),5.));r=r+.22*g;c=mix(c,.05*g,(96,98,90));e=e*(1-.12*g)[...,None];q0=(c,sat(r),m,h,s,None,e)
 return q0
if __name__=='__main__':run(globals())
