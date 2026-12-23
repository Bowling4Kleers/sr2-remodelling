"""python -X utf8 paint.py [sheet names] [clean] [worn]. Ward emergency light: old off-white enamel, slightly yellowed lamp housings, bright dishes behind scratched lenses, black plate, red switch, burning charge lamp."""
from math import pi
from pathlib import Path
_s=(Path.cwd().parents[1]/'AirSupply/R1/paint.py').read_text(encoding='utf8');exec(compile(_s[:_s.rindex("if __name__")],'air_paint','exec'))
A_=lambda q,b=1:font('arialbd.ttf' if b else 'arial.ttf',int(q))
def side_(p):return 1. if p.x.mean()>0 else -1.
def hframe(p):
 "Same lamp frame as in shape.py: across, up the lens, along the beam."
 s=side_(p);u=lambda v:np.array(v,'f')/np.linalg.norm(v);n_=u([s*.57,-.82,0]);tip=.03 if s>0 else -.05;d=u([s*.49,-.5-tip,-.71+tip]);o=np.array([s*295,-168,-65],'f')+n_*33+np.array([-s*.82,-.57,0],'f')*15;X=u(np.cross((0,0,1),d));Y=np.cross(d,X)
 q=np.stack([p.x-o[0],p.y-o[1],p.z-o[2]],-1);return q@X.astype('f'),q@Y.astype('f'),q@d.astype('f')
def white(p,w):
 k0=p.key.split('/')[0];lamp=k0.startswith(('head','neck','ball','foot','tab'));c,r,m,h,s=paintc(p,w,(202,198,185) if lamp else (206,204,195))
 if lamp:s=.8*p.slope('Plastic013B',5,8.,64);r=r-.04
 else:s=s+.5*p.slope('PaintedMetal014',6,5.,61)
 x,y,z=p.x,p.y,p.z;up=sat(p.N[...,2]);dn=sat(-p.N[...,2])
 if k0=='cover' and np.abs(p.N[...,2]).mean()<.5:h=h-.10*ga(z+HZ-14.6,.5) # line over the folded lip
 if not w:return c,sat(r),m,h,s
 q=soil(p);f=cl(p,1.6,81);f2=cl(p,6.,22);ye=sat(.42+.30*f+.12*q.cloud);c=c*(1-ye[...,None]*np.array([.03,.045,.085 if not lamp else .13],'f'))
 if lamp:
  X,Y,Z=hframe(p);c,r,m,h=chipped(p,q,c,r,m,h,.55*p.crest*(.5+.45*q.cloud),-.95,2.6,(158,152,136))
  k=sat(up*1.2)*sat(.45+.5*q.film+.15*f);c=mix(c,.60*k,(134,124,106));r=r+.28*k;h=h+.02*k
  k=sat(p.crease*1.25)*sat(.55+.45*q.film);c=mix(c,.72*k,(66,57,45));r=r+.14*k
  if k0.startswith('head'):
   k=sat(np.exp(-((Z+8)/16)**2)*sat(q.hand*.9-.1)*(1-up));c=mix(c,.42*k,(112,96,74));r=r-.05*k # hands that aimed it
   a=np.arctan2(Y,X);k=np.exp(-((a-2.0 if side_(p)>0 else a-1.1)/.5)**2)*np.exp(-((Z+22)/20)**2)*sat(.4+.4*f);c=mix(c,.34*k,(150,122,78)) # heat of forty test nights
   k=ga(a-.62-.05*f2,.007)*step(np.abs(Z-.5),3.2,2.6)*(side_(p)<0);c=mix(c,.8*k,(70,60,48));h=h-.4*k
   k=arcs(p,a*52,Z+20,int(p.seed%61),16,150,30,(5,40),(.2,.9),.7);c=mix(c,.5*k,(92,86,74));h=h-.05*k
  return dirt(p,q,c,sat(r),sat(m),h,s)
 out=-y;edge=np.exp(-np.maximum(z+HZ-0,0)/5)
 c,r,m,h=chipped(p,q,c,r,m,h,1.05*p.crest*(.5+.45*q.cloud)+.26*edge*sat(.4+.5*f2)*(np.abs(p.N[...,2])<.5),-.75,3.,(140,140,134),.12)
 k=up**1.4*sat(.50+.45*q.film+.2*f-.4*step(f2,.8,1.5));c=mix(c,.72*k,(128,119,103));r=r+.34*k;h=h+.03*k;s=s*(1-.4*k)[...,None] # nobody dusts the top
 for sx in(-1,1): # warm cloud over each lamp, scuffs of the ladder below
  k=np.exp(-((x-sx*284)/52)**2-((z-34)/46)**2)*(p.N[...,1]<-.2)*sat(.55+.35*f);c=mix(c,.30*k,(158,132,88))
 wall=(np.abs(p.N[...,2])<.5);u=np.where(np.abs(p.N[...,0])>.9,y,x)
 for x0,z0,l,b,a_ in((-206,HZ,120,2.8,.34),(122,HZ,170,3.4,.30),(268,HZ,80,2.6,.3)): # dried runs from the dusty top
  t=z0-z;k=ga(x-x0-2.2*cl(p,3.,33)*sat(t/70),b)*np.exp(-t/l)*a_*wall*(p.N[...,1]<-.2);c=mix(c,k,(112,96,68));r=r+.12*k
 k=arcs(p,u,z,41,70,320,150,(10,120),(.25,1.4),1.2)*wall;c=mix(c,.26*k,(140,137,128));h=h-.03*k;r=r+.05*k
 k=arcs(p,u,z+90,43,22,320,60,(14,90),(1.,4.2),.35)*wall;c=mix(c,.34*k,(92,89,83));r=r+.05*k
 k=wall*np.exp(-np.maximum(z+HZ-15,0)/7)*(z>-HZ+13)*sat(.4+.5*q.film);c=mix(c,.42*k,(92,82,64))
 e=np.abs(x);k=(p.N[...,0]<-.9)*np.maximum(ga(np.maximum(np.abs(z+41)-69.6,np.abs(out-34)-15),1.1),ga(np.maximum(np.abs(z-59)-20.4,np.abs(out-25)-8.4),1.2))*sat(.5+.5*q.film);c=mix(c,.65*k,(74,64,50))
 k=(p.N[...,0]<-.9)*np.exp(-((z-62)/24)**2-((out-30)/17)**2)*sat(.3+.7*q.hand);c=mix(c,.42*k,(118,100,76)) # thumbs round the switch
 for sg in(-1,1):R=np.hypot(out-76,z);k=(sg*p.N[...,0]>.9)*step(np.abs(R-5.6),2.2,.6)*sat(.6+.4*f);c=mix(c,.6*k,(112,76,50));t=-z;k=(sg*p.N[...,0]>.9)*ga(out-76-.8*f,2.)*step(t,0,5)*np.exp(-np.maximum(t,0)/26)*.6;c=mix(c,k,(128,88,56))
 if dn.mean()>.5:
  k=sat(.28+.4*q.film);c=mix(c,.35*k,(104,94,76));gx=np.abs((x+104+13)%26-13);k=np.exp(-gx/3.)*(np.abs(x)<112)*np.maximum(np.exp(-np.maximum(np.abs(out-60)-15,0)/4),np.exp(-np.maximum(np.abs(out-104)-15,0)/4))*sat(.5+.5*q.film);c=mix(c,.6*k,(64,57,47))
 q.grime=q.grime*.8;return dirt(p,q,c,sat(r),sat(m),h,s)
HZ=165.
def back(p,w):
 c,r,m,h,s=paintc(p,w,(150,149,143));return mix(c,.5,(62,56,47)),sat(r+.2),m,h,s
def dish(p,w):
 "Vacuum-plated dish: facets that throw light in patches, bulb hole in the middle, a dust bank below. The far levels wear this picture alone, so the lens shine and bulb are hinted in it."
 X,Y,Z=hframe(p);R=np.hypot(X,Y);a=np.arctan2(Y,X);na,nr=20,5;i=np.floor((a+pi)/(2*pi)*na);j=np.floor(np.sqrt(sat(R/47.4))*nr);g=np.random.default_rng(7 if side_(p)>0 else 8).random((na+1,nr+1)).astype('f')
 v=g[np.clip(i,0,na).astype(int),np.clip(j,0,nr).astype(int)];t=ga(np.abs(((a+pi)/(2*pi)*na)%1-.5)-.5,.05);t2=ga(np.abs((np.sqrt(sat(R/47.4))*nr)%1-.5)-.5,.05);ed=np.maximum(t,t2)
 c=full(p,(176,184,190))*(.62+.55*v)[...,None];c=mix(c,.35*ed,(236,240,240));c=mix(c,step(R,7.6,6.2),(28,28,30));m=np.full(p.shape,.95,'f')*(1-step(R,7.6,6.2));r=.17+.10*v+.05*ed;h=.5+.05*(v-.5)-.05*ed;s=np.stack([(v-.5)*.5,(g[np.clip(i,0,na).astype(int),np.clip(nr-j,0,nr).astype(int)]-.5)*.5],-1).astype('f')
 if w:q=soil(p);k=sat(-Y/47.4)**2*sat(.5+.5*q.film);c=mix(c,.62*k,(118,108,90));m=m*(1-.7*k);r=r+.4*k;k=np.exp(-((R-10)/7)**2)*sat(.5+.4*q.cloud);c=mix(c,.45*k,(96,82,66));r=r+.2*k;k=sat(.12+.3*q.film);c=mix(c,.3*k,(120,114,102));r=r+.15*k
 return c,sat(r),sat(m),h,s
def ceramic(p,w):
 c,r,m,h,s=paintc(p,w,(168,160,142));return c,sat(r+.1),m,h,s
def bulb(p,w):
 X,Y,Z=hframe(p);c=full(p,(206,212,212));al=.10+.45*step(Z,-25.6,-28.6)+.14*(1-np.abs(p.N[...,1]));al=al+.5*ga(np.abs(X)-3.9,.5)
 if w:al=al+.16*step(Z,-14,-10);c=mix(c,.5*step(Z,-15,-10),(70,64,58))
 return c,np.full(p.shape,.07,'f'),np.zeros(p.shape,'f'),.5+.01*n(p.S('SurfaceImperfections008',k=4,i=3)),np.zeros((*p.shape,2),'f'),sat(al)
def lens(p,w):
 "Clear cover with pressed prisms: a lattice of small pillows, thick at the rim."
 X,Y,Z=hframe(p);R=np.hypot(X,Y);P=5.2;fx,fy=(X/P)%1-.5,(Y/P)%1-.5;ed=np.maximum(ga(np.abs(fx)-.5,.07),ga(np.abs(fy)-.5,.07));zone=step(R,41.5,40.5);c=full(p,(204,214,216));al=.055+.17*ed*zone+.30*ga(R-41.3,.6)+.22*step(R,42,46);r=np.full(p.shape,.07,'f');h=.5+.10*(1-4*(fx*fx+fy*fy))*zone;s=np.stack([-fx*.9*zone,-fy*.9*zone],-1).astype('f')
 if w:
  q=soil(p);f=cl(p,4.,9);k=arcs(p,X,Y,31 if side_(p)>0 else 32,40,42,42,(4,34),(.08,.26),1.4);al=al+.38*k;k=sat(p.S('Fingerprints002',k=14,i=7))*np.exp(-((X-14)/16)**2-((Y+10)/18)**2);al=al+.16*k;r=r+.25*k
  k=sat((-Y-14)/34)**1.6*sat(.55+.45*q.film+.1*f);c=mix(c,k,(136,122,96));al=al+.42*k;r=r+.35*k;k=step(R,44.4,46.8)*sat(.5+.5*q.film);c=mix(c,k,(98,84,62));al=al+.5*k;al=al+.05*sat(.5+.4*f)
  for bx,by,an in((-9,-37.4,.4),(13,-36.6,1.9)) if side_(p)<0 else ((4,-38.2,1.1),): # flies lying behind the glass
   U=(X-bx)*np.cos(an)+(Y-by)*np.sin(an);V=-(X-bx)*np.sin(an)+(Y-by)*np.cos(an);k=step(np.hypot(U/2.6,V/1.1),1.1,.9);wg=.45*step(np.hypot((U+1.2)/2.2,(np.abs(V)-1.1)/.8),1.1,.8);c=mix(c,np.maximum(k,wg),(34,29,24));al=np.maximum(al,np.maximum(.95*k,wg))
 return c,sat(r),np.zeros(p.shape,'f'),h,s,sat(al)
def black(p,w):
 c,r,m,h,s=plastic(p,w,(36,36,37),.42,relief=8.);out,z=-p.y,p.z
 if p.key.startswith('bezel') and '/f' in p.key:
  k=30;im=Image.new('L',(16*k,40*k),0);d=ImageDraw.Draw(im);d.text((8*k,28.5*k),'CHARGE',font=A_(2.3*k),fill=255,anchor='mm');t=stamp(p,im,16.,40.,np.clip(out-17,0,16),np.clip(z-39,0,40))/255;c=mix(c,t,(250,250,244))
 if w:q=soil(p);k=sat(p.crease*1.2)*sat(.5+.5*q.film);c=mix(c,.6*k,(110,101,84));r=r+.2*k;k=sat(.15+.35*q.film);c=mix(c,.25*k,(112,106,94));r=r+.1*k
 return c,sat(r),m,h,s
def red(p,w):
 c,r,m,h,s=plastic(p,w,(150,26,22),.34,relief=5.);out,z=-p.y,p.z
 if p.key.endswith('/r'):
  k=30;im=Image.new('L',(12*k,24*k),0);d=ImageDraw.Draw(im);d.text((6*k,6.4*k),'TEST',font=A_(3.4*k),fill=255,anchor='mm');t=stamp(p,im,12.,24.,np.clip(out-19,0,12),np.clip(z-52,0,24))/255*(p.N[...,0]<-.5);t=t*(1-.55*step(spots(p,5,1.4,.3),0,.5)*w);c=mix(c,.85*t,(214,206,190))
 if w:q=soil(p);k=sat(p.crease*1.2)*sat(.5+.5*q.film);c=mix(c,.7*k,(62,46,36));r=r+.2*k;k=np.exp(-((z-70)/7)**2);r=r-.12*k;c=mix(c,.12*k,(190,70,60));k=arcs(p,out-25,z-64,3,14,6,11,(2,9),(.1,.35),1.);c=mix(c,.5*k,(206,120,108));h=h-.05*k
 return c,sat(r),m,h,s
def glow(p,w):
 "Red charge lamp, burning steadily while the ward has mains, as on the photographed units."
 R=np.hypot(-p.y-25,p.z-46);e=.62+.38*np.exp(-(R/1.3)**2);c=full(p,(196,40,30));l=full(p,(255,50,30))*e[...,None]
 if w:q=soil(p);k=step(R,1.9,2.5)*.6;c=mix(c,k,(74,40,32));l=l*(1-.7*k)[...,None]
 return c,np.full(p.shape,.2,'f'),np.zeros(p.shape,'f'),.5+.01*n(p.S('SurfaceImperfections008',k=9,i=3)),np.zeros((*p.shape,2),'f'),None,np.clip(l,0,255)
def nameplate(p,w):
 "Black anodised plate, bright print, set upright like the dark strip in the game."
 k=16;L_,W2=138,29;im=Image.new('RGB',(L_*k,W2*k),(33,33,34));d=ImageDraw.Draw(im);I=(196,197,192);d.rounded_rectangle((1.*k,1.*k,(L_-1)*k,(W2-1)*k),1.6*k,outline=I,width=int(.25*k))
 lg=Image.open(LB/'green-eye-natural-future-technology.png').convert('RGBA');a=lg.getchannel('A');bb=a.getbbox() or (0,0,*lg.size);lg=lg.crop(bb);hh=17*k;ww=int(lg.width*hh/lg.height);ww=min(ww,40*k);hh=int(lg.height*ww/lg.width);lg=lg.resize((ww,hh),Image.LANCZOS);im.paste(lg.convert('RGB'),(8*k,(W2*k-hh)//2),lg.getchannel('A'));x0=8+ww/k+4
 d.text((x0*k,6.4*k),'EMERGENCY LIGHTING UNIT',font=A_(4.6*k),fill=I,anchor='lm')
 for i,(t,b) in enumerate((('INPUT','120 / 277 V AC   60 HZ   0.12 / 0.05 A'),('OUTPUT','6 V DC   27 W   90 MINUTES'),('BATTERY','SEALED LEAD-ACID   6 V 10 AH'),('LAMPS','(2)  5.4 W WEDGE BASE   MFD 04 03'))):y=(11.6+4.1*i)*k;d.text((x0*k,y),t,font=A_(2.35*k),fill=I,anchor='lm');d.text(((x0+15)*k,y),b,font=A_(2.35*k,0),fill=I,anchor='lm')
 out,z=-p.y,p.z;u=np.clip(28-z,0,L_);v=np.clip(out-19.5,0,W2);t=stamp(p,im,L_,W2,u,v);face=(np.abs(p.N[...,0])>.7)*1.;a=n(p.S('Metal009','Color',5,3));c=full(p,(33,33,34))*(1-face[...,None])+t*face[...,None];c=c*(1+.03*a)[...,None];ink=sat((t.mean(-1)-60)/120)*face;m=.55-.25*ink;r=.40+.03*a;h=.5+.01*a;s=.4*p.slope('Metal009',5,3.,3)
 if w:
  q=soil(p);f=cl(p,4.,9);k=sat(.25+.4*q.film+.2*f);c=mix(c,.34*k,(116,106,88));r=r+.14*k;m=m*(1-.4*k);k=arcs(p,out-34,z+41,11,26,14,68,(3,26),(.12,.5),1.3);c=mix(c,.75*k,(172,172,166));m=np.maximum(m,.8*k);h=h-.06*k;k=sat(p.crest)*sat(.5+.5*q.cloud);c=mix(c,.7*k,(168,168,162));m=np.maximum(m,.8*k)
  k=step(spots(p,5,3.,.05),0,.4);c=mix(c,.6*k,(96,92,84));k=step(np.hypot((out-24)/9,(z+98)/13)+.5*f,1.1,.7);c=mix(c,.5*k,(58,57,55)) # print rubbed away at the lower corner
 return c,sat(r),sat(m),h,s
def card(p,w):
 "Monthly test card, signed with a ball pen until autumn."
 k=16;W2,H2=56,82;im=Image.new('RGB',(W2*k,H2*k),(214,206,176));d=ImageDraw.Draw(im);G_=(34,82,58);d.rectangle((0,0,W2*k,15*k),fill=G_);d.text((28*k,5*k),'EMERGENCY LIGHT',font=A_(4.7*k),fill=(220,216,196),anchor='mm');d.text((28*k,10.8*k),'MONTHLY TEST RECORD',font=A_(3.3*k),fill=(220,216,196),anchor='mm');d.text((3*k,19*k),'UNIT  W-07',font=A_(3.2*k),fill=G_,anchor='lm');d.text((53*k,19*k),'YEAR  2006',font=A_(3.2*k),fill=G_,anchor='rm')
 g=np.random.default_rng(3);pen=font('segoesc.ttf',int(4.6*k));who=['RM','RM','RM','JT','RM','RM','JT','RM','RM']
 for i,t in enumerate('JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC'.split()):
  cx,cy=3+(i%2)*25.5,23+(i//2)*9.;d.rectangle((cx*k,cy*k,(cx+24.5)*k,(cy+8)*k),outline=G_,width=int(.25*k));d.text(((cx+1.2)*k,(cy+4)*k),t,font=A_(2.9*k),fill=G_,anchor='lm')
  if i<9:d.text(((cx+16.5+g.normal(0,.8))*k,(cy+3.6+g.normal(0,.5))*k),f'{who[i]} {g.integers(1,6)}',font=pen,fill=(34,44,104) if i!=3 else (30,30,34),anchor='mm')
 d.text((28*k,79.2*k),'STILWATER CORRECTIONAL  MAINTENANCE',font=A_(2.25*k),fill=G_,anchor='mm')
 return paperlike(p,im,w,(150,146,132),.30)
if __name__=='__main__':run(globals())
