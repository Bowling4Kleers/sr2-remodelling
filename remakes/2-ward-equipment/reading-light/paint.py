"""python -X utf8 paint.py [sheet names] [clean] [worn]. Wall reading light: orange-brown lacquered wood, lit white acrylic, white steel channel, two tubes, pull cords."""
import sys;from pathlib import Path
sys.path.insert(0,str(Path.cwd().parents[2]/'Office/Kit'))
from painter import *
BR=Path.cwd().parents[2]/'Office/Brand'
ga=lambda a,b:np.exp(-(a/b)**2)
font=lambda f,s:ImageFont.truetype(FONT+f,s)
_soil=soil
def soil(p):
 "This light hangs at 1.8 m: no floor dirt."
 q=_soil(p);q.grime=sat(q.grime-.22*q.low*(.4+q.film));return q
def full(p,c):return np.broadcast_to(np.array(c,'f'),(*p.shape,3)).copy()
def spots(p,seed,mm,cover):
 g=np.random.default_rng(p.seed+seed);a=n(cv.GaussianBlur(g.standard_normal(p.shape,dtype='f'),(0,0),max(.5,mm*p.s*.35)))+.35*n(cv.GaussianBlur(g.standard_normal(p.shape,dtype='f'),(0,0),max(.5,mm*p.s*.1)));return a-np.quantile(a[::7,::7],1-cover) if a.size>400 else a-9
def stamp(p,im,W,H):
 a=np.asarray(im).astype('f');f=min(1.,p.s*1.6*W/a.shape[1]);a=cv.resize(a,None,fx=f,fy=f,interpolation=cv.INTER_AREA);return cv.remap(a,np.float32(p.u/W*a.shape[1]-.5),np.float32((1-p.v/H)*a.shape[0]-.5),cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
def far(p,k,i):return n(p.S('SurfaceImperfections008',k=k,i=i))
def wood(p,w):
 "Reddish cherry-stained veneer grain under an old satin lacquer. End blocks stand upright, so their top and bottom show end grain."
 L=lambda a:a.mean(2) if a.ndim==3 else a
 end=step(np.abs(p.N[...,2]),.72,.86)*(np.abs(p.y)>814.);V=n(L(p.S('european_walnut_veneer_05','Color',3.,1,True)));F=n(L(p.S('Wood066','Color',5.2,2,True)));B=n(L(p.S('Wood066','Color',1.7,3,True)));t=sat(.50+.20*V+.09*F+.10*B)
 e=np.hypot(p.x-38,(np.abs(p.y)-790)*1.25);e=.5+.5*np.sin(e*2*np.pi/3.6+1.2*far(p,2.,40))*sat(.7+.3*F);t=t*(1-end)+sat(.28+.36*e)*end
 c=mix(full(p,(82,42,21)),t,(164,98,56));r=.44+.03*F+.10*end;m=np.zeros(p.shape,'f');h=.5+.02*V+.014*F;s=1.1*p.slope('Wood066',5.2,5.5,2,True)+.5*p.slope('european_walnut_veneer_05',3.,4.,1,True)
 end_=np.abs(p.y)>814.2;j=ga(np.abs(p.y)-814.3,.7)*(p.N[...,1]*np.sign(p.y)<.6)*(p.N[...,1]*np.sign(p.y)>-.6);c=mix(c,.75*j,(34,20,13));h=h-.12*j
 if p.t.get('w',0) and np.abs(p.y).max()>870:pass
 if not w:return c,r,m,h,s
 q=soil(p);f1,f2=far(p,.7,81),far(p,1.4,82);c=c*(1+.05*q.cloud+.09*f1)[...,None];X,Y,Z=p.x,p.y,p.z;Yd=np.abs(Y);out=X<-20
 # sun and heat: the lacquer over the lamps browned, the front face paler where the hand and cloth go
 inside=(X>-62)&(X<77)&(Yd<815)&(np.abs(Z)<92.5)&(p.N[...,0]>-.5);c=mix(c,.55*inside*sat(.55+.3*f2),(58,31,17))
 low=step(Z,-60,-93)*out;hand=sat(ga(Y+330,150)*step(Z,-40,-88)*(.55+.45*f2))*(X<20);bare=sat(p.crest*(.65+.35*f2)*1.2)*sat(.45+.55*far(p,1.,84)+.5*hand+.35*(Yd>800))
 c=mix(c,.62*bare,(204,150,100));r=r+.16*bare;c=mix(c,.40*hand,(186,128,80));r=r-.08*hand
 dull=sat(.15+.5*f1+.35*f2)*(p.N[...,0]<-.4);c=mix(c,.20*dull,(178,134,96));r=r+.13*dull
 # water once ran down from the wall above: whitened bloom with a brown rim
 for y0,wd,k in((-560,46,.9),(402,30,.75),(121,16,.5)):
  wz=wd*(.75+.45*np.sin(Z/46.+y0)**2);d=(np.abs(Y-y0-14*np.sin(Z/31.+y0)-.12*(92-Z)*np.sign(y0))+9*f2+5*far(p,3.,86))/wz;b=step(d,1.35,.15)*(X<0);rim=ga(d-1.02,.13)*(X<0)*sat(.35+.5*f2);c=mix(c,k*.30*b*sat(.55+.45*q.cloud),(196,160,126));r=r+.16*b*k;c=mix(c,.38*k*rim,(74,40,23))
 g=sat(p.S('Scratches003',k=2.6,i=31)*1.6)*sat(.25+.6*q.cloud+.5*low);c=mix(c,.55*g,(206,164,122));r=r+.14*g;h=h-.06*g;g=sat(p.S('Scratches002',k=1.6,i=32)*1.7)*sat(.1+.7*f2);c=mix(c,.42*g,(62,34,20))
 # crazed lacquer on one end block
 if Y.min()>700:k=sat((.16-np.abs(p.S('SurfaceImperfections003',k=4.,i=9)-.5))*7)*sat(.3+.5*f2)*.5;c=mix(c,.3*k,(70,38,22));h=h-.04*k
 # knocks: raw pale wood with a dark rim at the lower corners, small dents elsewhere
 co=np.maximum(ga(np.hypot(Yd-866,(Z+88)*1.2,(X+70)*.8) if False else np.sqrt((Yd-866)**2+(Z+88)**2+(X+70)**2),17)*(.75+.25*(Y>0)),.8*ga(np.sqrt((Y+866)**2+(Z-88)**2+(X+72)**2),10))
 ch=step(co+.13*spots(p,5,5.,.35)+.10*f2-.50,0,.09)*(p.N[...,0]<.5);rim=sat(cv.GaussianBlur(ch,(0,0),1.6*p.s)*2.2)*(1-ch);c=mix(c,.75*rim,(66,38,23));c=mix(c,ch,(206,164,116));c=c*(1+.12*ch*F*.5)[...,None];r=r+.3*ch;h=h-.16*ch
 de=step(spots(p,6,4.5,.006),0,.35)*(1-inside);c=mix(c,.7*de,(70,40,24));h=h-.18*de
 # a bed card was taped here: paler field, yellow tape left at its corners
 if p.key.startswith('top/') and Y.min()<310 and Y.max()>150:
  a,b=Y-226,Z-76;fr=(p.N[...,0]<-.8);pale=step(np.abs(a),43,41.5)*step(np.abs(b),14.2,13.4)*fr;c=mix(c,.16*pale,(222,170,118))
  for sx in(-1,1):tp=step(np.abs(a-sx*44)+.6*far(p,6.,51),8.5,7.8)*step(np.abs(b-1.5*sx)+.5*far(p,6.,52),7.2,6.6)*fr;c=mix(c,.55*tp*sat(.75+.25*q.cloud),(196,164,104));r=r+.12*tp;h=h+.025*tp
 up=sat(p.N[...,2]);wipe=step(np.abs(Y+240+.6*X),190,120);du=up*(Z>80)*sat(.62+.25*f2+.3*q.speck)*(1-.55*wipe);c=mix(c,.72*du,(134,125,110));r=r+.32*du;fold=sat(1.5*p.crease+1.3*sat(.86-p.ao))*sat(.5+.5*q.film);c=mix(c,.55*fold,(56,38,26))
 lint=up*(Z<0)*sat(.3+.7*q.film);c=mix(c,.5*lint,(136,126,110));r=r+.2*lint
 return c,sat(r),m,h,s
def plug(p,w):
 c,r,m,h,s=wood(p,w);return c*np.array([.80,.78,.76],'f'),r,m,h,s
def shine(p,back=False):
 "Light on the acrylic: two tubes 70 mm behind it, nothing behind the last 200 mm at either end."
 y,z=p.y,p.z;e=.52+.25*ga(z-17,24)+.25*ga(z+33,24);d=np.abs(y)-600;e=e*(.24+.76/(1+np.exp(d/42.)));return e*(1-.10*step(y,480,610))
WARM=np.array([255,241,216],'f')
def lens(p,w,back=False):
 a=n(p.S('Plastic013B','Roughness',5,3));c=full(p,(226,224,215))*(1+.006*a)[...,None];r=.34+.02*a;m=np.zeros(p.shape,'f');h=.5+.004*a;s=p.slope('Plastic013B',5,2.,3);e=shine(p);tint=full(p,WARM/255)
 if w:
  q=soil(p);f=far(p,.8,71);old=ga(p.y,520)*sat(.55+.3*f);c=mix(c,.45*old,(220,206,168));tint=mix(tint,.45*old,(.98,.88,.68));e=e*(1-.05*old)
  k=sat(ga(p.z+50,17)*(.45+.55*q.film+.25*f)+.8*ga(p.z+50,4));c=mix(c,.6*k,(140,122,94));e=e*(1-.50*k);tint=mix(tint,.6*k,(.86,.70,.46));r=r+.2*k # dust lying in the lower groove
  g=np.random.default_rng(41);bug=np.zeros(p.shape,'f')
  for _ in range(46):
   y0,z0,l,an=g.uniform(-790,790),-46.5+abs(g.normal(0,7)),g.uniform(1.1,3.0),g.uniform(0,3.1)
   if y0<p.y.min()-6 or y0>p.y.max()+6:continue
   u=(p.y-y0)*np.cos(an)+(p.z-z0)*np.sin(an);v=-(p.y-y0)*np.sin(an)+(p.z-z0)*np.cos(an);bug=np.maximum(bug,step((u/l)**2+(v/(l*.45))**2,1.,.5)*g.uniform(.55,1))
  c=mix(c,.8*bug,(52,42,32));e=e*(1-.72*bug)
  g_=sat(p.S('Scratches005',k=3.2,i=8)*1.5)*sat(.2+.6*q.cloud);c=mix(c,.4*g_,(196,190,176));r=r+.2*g_;h=h-.03*g_;e=e*(1-.07*g_)
  cr=p.y-300-(p.z+46)*.42-1.6*np.sin(p.z/5.)-.7*np.sin(p.z/1.9);k=ga(cr,.45)*step(p.z,12,6);k2=ga(p.y-300+(p.z+46)*.7+1.1*np.sin(p.z/3.),.4)*step(p.z,-22,-26);k=np.maximum(k,k2);c=mix(c,.85*k,(120,104,80));h=h-.18*k;e=e*(1-.55*k) # crack from the clip
  fing=q.hand*sat(.2+.6*f)*step(p.z,20,-20);c=mix(c,.15*fing,(150,140,120));r=r+.16*fing;e=e*(1-.05*fing)
 return c,sat(r),m,h,s,None,255*tint*e[...,None]
def lens_in(p,w):return lens(p,w)
def tube(p,w):
 y=np.abs(p.y);c=full(p,(236,235,228));z=np.zeros(p.shape,'f');d=ga(y-590,9)+.45*ga(y-570,26)*(1.35 if w else .8);c=mix(c,sat(.75*d),(92,86,82));e=1.0*(1-.62*sat(d));m=z
 if w:q=soil(p);k=sat(p.N[...,2])*sat(.4+.6*q.film);c=mix(c,.4*k,(150,142,126));e=e*(1-.15*k)
 return c,z+.22,m,z+.5+.001*n(p.S('Plastic010','Roughness',6,3)),p.slope('Plastic010',6,1.,4),None,255*np.stack([z+1,z+.96,z+.88],-1)*e[...,None]
def cap(p,w):c,r,m,h,s=metal(p,w,(176,176,172),'Metal049B',6.,2.,.34,.04,.5,.5,.7);return c,r,m,h,s,None,np.zeros((*p.shape,3),'f')
def enamel(p,w,base=(206,205,197),rough=.44):
 a=n(p.S('PaintedMetal012','Roughness',4,61));c=full(p,base)*(1+.012*a)[...,None];r=rough+.03*a;m=np.zeros(p.shape,'f');h=.5+.012*a;s=.6*p.slope('Plastic010',4,7.,64);Y=np.abs(p.y);bottom=p.N[...,2]<-.7
 if p.key.startswith('channel'):
  for y0 in(-640,40,560): # knock-outs: pressed ring held by two tabs
   R=np.hypot(p.x-57,p.y-y0);an=np.arctan2(p.x-57,p.y-y0);g=ga(R-11,.55)*(np.abs(np.sin(an))>.22)*bottom;h=h-.3*g;c=mix(c,.55*g,(82,78,70));h=h+.03*step(R,11,10)*bottom
 if not w:return c,r,m,h,s
 q=soil(p);f=far(p,.8,83);c=c*(1+.03*q.cloud+.04*f)[...,None]*np.array([1.,.985,.95],'f')
 heat=ga(p.y+90,150)*sat(.55+.35*f)*(p.key.startswith('channel'));c=mix(c,.62*heat,(158,120,74));r=r+.1*heat # ballast sits here
 k=sat(1.2*p.crease+1.2*sat(.9-p.ao)*(.4+.6*q.film)+.22*q.film);c=mix(c,.5*k,(112,100,80));r=r+.14*k;g=sat(q.scr*(.4+.5*q.cloud));c=mix(c,.5*g,(150,146,136));h=h-.04*g
 b=1.25*p.crest*(.12+.4*q.cloud+.62*step(far(p,.35,87),.1,1.4))+.3*step(Y,770,812);ch=step(b+.3*spots(p,11,3.6,.5)-.92,0,.09);ru=step(spots(p,14,3.,.5),0,.5)*ch;c=c*(1-ch[...,None])+mix(full(p,(116,114,109)),ru,(118,70,40))*ch[...,None];m=m+.6*ch*(1-ru);h=h-.1*ch;halo=sat(cv.GaussianBlur(ru,(0,0),2.4*p.s)*1.8-ch);c=mix(c,.5*halo,(140,98,62))
 hand=q.hand*ga(p.y+310,120)*sat(.5+.4*f)*bottom;c=mix(c,.5*hand,(120,106,84));r=r+.12*hand;return c,sat(r),sat(m),h,s
def white(p,w):return enamel(p,w)
def plastic(p,w,base,rough=.46,aged=(1.,.95,.80)):
 a=n(p.S('Plastic013B','Roughness',5,3));c=full(p,base)*(1+.02*a)[...,None];r=rough+.03*a;m=np.zeros(p.shape,'f');h=.5+.006*a;s=p.slope('Plastic010',6,8.,4)
 if not w:return c,r,m,h,s
 q=soil(p);c=c*(1-(1-np.array(aged,'f'))*sat(.7+.3*q.cloud)[...,None]);k=sat(1.3*p.crease+1.2*sat(.92-p.ao)+.25*q.film+.3*q.hand);c=mix(c,.55*k,(90,76,56));r=r+.1*k;k=sat(p.crest*(.4+.5*q.cloud));c=mix(c,.35*k,np.minimum(np.array(base)*1.25+18,220));return dirt(p,q,c,r,m,h,s)
def socket(p,w):
 c,r,m,h,s=plastic(p,w,(214,212,204));l=[t for t in(17.,-33.) if np.abs(p.z.mean()-t)<25];
 if l:z=p.z-l[0];g=step(np.abs(z),1.8,1.2)*(p.x<9)*step(np.abs(np.abs(p.y)-610),4.5,4.);c=mix(c,.85*g,(30,28,26));h=h-.25*g
 if w:q=soil(p);k=sat((9-p.x)/22)*sat(.5+.5*q.film);c=mix(c,.45*k,(170,132,84)) # browned by the lamp ends
 return c,r,m,h,s
def ivory(p,w):
 c,r,m,h,s=plastic(p,w,(214,208,192))
 if w:q=soil(p);k=(p.z<-200)*sat(.35+.5*q.film+.4*q.hand);c=mix(c,.45*k,(120,100,74))
 return c,r,m,h,s
def black(p,w):return plastic(p,w,(40,39,38),.5,(1,.99,.97))
def nickel(p,w):
 c,r,m,h,s=metal(p,w,(172,170,163),'Metal049B',6.,2.,.30,.04,.6,.5,.9)
 if w:q=soil(p);k=sat(.35*q.film+.5*step(spots(p,3,1.6,.12),0,.4));c=mix(c,.7*k,(136,100,54));k=step(p.z,-120,-146)*.4;c=mix(c,k,(96,84,66));r=r+.2*k
 return c,sat(r),m,h,s
def spring(p,w):return metal(p,w,(150,148,143),'Metal049B',6.,2.,.36,.05,.6,.6,1.)
def zinc(p,w):return metal(p,w,(158,157,151),'Metal041A',5.,2.4,.42,.06,.5,1.2,1.)
def cord(p,w):
 "Braided cotton: two families of strands crossing."
 u,v=(p.u,p.v) if p.t['h']>p.t['w'] else (p.v,p.u);a=np.sin((v*1.05+u*1.3)*2*np.pi/1.25);b=np.sin((v*1.05-u*1.3)*2*np.pi/1.25);k=.5+.25*(a+b);c=full(p,(206,200,184))*(.80+.26*k)[...,None];z=np.zeros(p.shape,'f');h=.5+.10*(k-.5)
 if w:q=soil(p);g=sat(step(p.z,-190,-300)*(.55+.4*q.film)+.25*q.film);c=mix(c,.62*g,(112,94,68))
 return c,z+.86,z,h.astype('f'),p.slope('Rubber004',5,3.,4)
def tag(p,w):
 W,H=p.t['w'],p.t['h'];c,r,m,h,s=plastic(p,w,(196,44,34),.42,(.92,.90,.86))
 if min(W,H)>10:
  k=16;im=Image.new('L',(24*k,12*k),0);ImageDraw.Draw(im).text((13.4*k,6*k),'PULL',font=font('arialbd.ttf',int(5.6*k)),fill=255,anchor='mm');a=np.asarray(im).astype('f')/255;u,v=(p.v,p.u) if H>W else (p.u,p.v);u=max(W,H)-u if False else u
  t=cv.remap(a,np.float32(u/24*a.shape[1]-.5),np.float32(v/12*a.shape[0]-.5),cv.INTER_LINEAR);c=mix(c,.92*t*(sat(.75+.4*n(p.S('SurfaceImperfections014',k=6,i=6))) if w else 1),(222,216,200));h=h-.16*t
 return c,r,m,h,s
def rating(p,w):
 k=20;W,H=25.2,74;im=Image.new('RGB',(H*k,int(W*k)),(214,206,184));d=ImageDraw.Draw(im);B=lambda s:font('arialbd.ttf',int(s*k));N=lambda s:font('arial.ttf',int(s*k));ink=(38,36,34);d.rounded_rectangle((k,k,(H-1)*k,(W-1)*k),k,outline=ink,width=6)
 d.text((4*k,5.*k),'ULTOR',font=B(6.4),fill=ink,anchor='lm');d.text((70*k,3.8*k),'WALL LUMINAIRE',font=B(2.7),fill=ink,anchor='rm');d.text((70*k,6.8*k),'CAT. NO. OB-248-W',font=B(2.5),fill=ink,anchor='rm');d.line((3*k,8.9*k,(H-3)*k,8.9*k),fill=ink,width=5)
 for i,a in enumerate(('120 VOLTS   60 HZ   0.6 AMP','USE TWO LAMPS 32 WATT  F32T8','DRY LOCATIONS ONLY')):d.text((4*k,(11.4+i*3.4)*k),a,font=B(2.8),fill=ink,anchor='lm')
 d.text((4*k,21.7*k),'DISCONNECT POWER BEFORE SERVICING',font=B(2.6),fill=(140,28,22),anchor='lm');im=im.rotate(90,expand=True);c=stamp(p,im,p.t['w'],p.t['h']);z=np.zeros(p.shape,'f');r=z+.62;h=.5+.003*n(p.S('Paper004','Roughness',9,9));s=p.slope('Paper004',9,2.5,95)
 if w:
  c0=c.copy();ink_=sat((150-c0.min(-1))/90);q=soil(p);e=np.minimum(np.minimum(p.u,p.t['w']-p.u),np.minimum(p.v,p.t['h']-p.v));c=c*(1+.03*q.cloud)[...,None];c=mix(c,.35*sat(.6+.4*far(p,2.,3)),(168,124,72));k=ga(np.maximum(e,0),2.2)*sat(.5+q.film);c=mix(c,.6*k,(110,78,46));t=step(np.hypot(p.u-p.t['w'],p.v)+1.2*far(p,12.,5),3.6,2.8);h=h-.05*t;k=sat(p.S('Scratches003',k=7,i=3)*1.4)*.4;c=mix(c,k,(190,180,156));k=ink_*sat(.94+.12*far(p,5.,4));c=c*(1-k[...,None])+c0*k[...,None];c=mix(c,t,(196,192,180))
 return c,sat(r),z,h,s
run(globals())
