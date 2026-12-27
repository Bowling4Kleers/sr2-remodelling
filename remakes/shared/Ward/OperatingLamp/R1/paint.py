"""python -X utf8 paint.py [sheet names] [clean] [worn]. Operating lamp: light enamel head, dark column and arm, silver rail, cream lamp rings, lit bowls behind pressed glass."""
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
def chips(p,q,c,r,m,h,bias,mm=3.4,rusty=.5):
 "Paint broken off: grey primer rim, bare steel, brown where water stood, stain around it."
 ch=step(bias+.32*spots(p,11,mm,.5)-.95,0,.09);deep=step(spots(p,12,mm*.7,.6),-.2,.5)*ch;ru=step(spots(p,14,mm,.4)+rusty-.5,0,.5)*deep
 t=full(p,(150,150,146));t=mix(t,deep,(112,108,102));t=mix(t,ru,(106,62,36));c=c*(1-ch[...,None])+t*ch[...,None];r=r*(1-ch)+.6*ch;m=m+.6*ch*deep*(1-ru);h=h-.10*ch
 halo=sat(cv.GaussianBlur(ru,(0,0),2.4*p.s)*1.8-ch);return mix(c,.5*halo,(132,88,54)),r+.1*halo,m,h
def plastic(p,w,base,rough=.52,scan='Plastic012A',soilk=1.,relief=11.,k_=5):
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

def marks(p,seed,n_,L0,L1,b0,b1,tilt=.4):
 L,S=max(p.t['w'],p.t['h']),min(p.t['w'],p.t['h']);u,v=(p.u,p.v) if p.t['w']>=p.t['h'] else (p.v,p.u);g=np.random.default_rng(p.seed+seed);k=np.zeros(p.shape,'f')
 for _ in range(n_):x0,y0,l,b,sl,t=g.uniform(0,L),g.uniform(0,S),g.uniform(L0,L1),g.uniform(b0,b1),g.normal(0,tilt),g.uniform(.35,1.);a=(u-x0)*np.cos(sl)+(v-y0)*np.sin(sl);d=-(u-x0)*np.sin(sl)+(v-y0)*np.cos(sl);k=np.maximum(k,t*ga(d,b)*step(np.abs(a),l*.5,l*.2))
 return k*sat(.4+.35*n(p.S('SurfaceImperfections008',k=2.4,i=seed)))
def zinc(p,w):return metal(p,w,(164,164,159),'Metal041A',5.,2.4,.40,.06,.5,1.1,.8)

LG=Path('HOME/Desktop/coding brah/PrisonNext/Library')
TI=np.radians(33.06);ST,CT=np.sin(TI),np.cos(TI);N_=lambda p,v:p.N@np.array(v,'f')
OUT=(0,-ST,CT)
def hd(p):"Place on the head: across, up the slope, out of the back.";x,y,z=p.x-1612,p.y+387,p.z-2014.5;return x,y*CT+z*ST,-y*ST+z*CT
LAMPS=[(431.,45.*k) for k in range(8)]+[(233.,68.),(233.,160.),(233.,-107.),(233.,-22.)]
def near(a,b):return np.min(np.stack([np.hypot(a-r*np.cos(np.radians(t)),b-r*np.sin(np.radians(t))) for r,t in LAMPS]),0)
def runs(p,seed,x,top,n_,L0,L1):
 "Thin runs that water left, straight down the world from a line at height `top`."
 g=np.random.default_rng(seed);k=np.zeros(p.shape,'f')
 for _ in range(n_):x0,l,b=g.uniform(x.min(),x.max()+1),g.uniform(L0,L1),g.uniform(.6,2.2);d=top-p.z;k=np.maximum(k,g.uniform(.3,1)*ga(x-x0-.8*np.sin(d*.05+x0),b)*step(d,-1,1)*sat(1-d/l))
 return k
def enamel(p,w,base=(186,187,183)):
 "Light grey stove enamel: fine orange peel, chips to dark steel, wipe streaks, dust on what faces up."
 a=n(p.S('PaintedMetal014','Roughness',5,61));b=n(cv.GaussianBlur(p.rng.standard_normal(p.shape,dtype='f'),(0,0),.9*p.s));c=full(p,base)*(1+.010*a)[...,None];r=.34+.03*a;m=np.zeros(p.shape,'f');h=.5+.010*b;s=.45*p.slope('Plastic010',5,6.,64);k0=p.key.split('/')[0]
 if k0=='joint': # maker print along the joint, half rubbed off
  im=Image.new('L',(92*20,13*20),0);ImageDraw.Draw(im).text((46*20,6.5*20),'Blue2 Science-Technology',font=ImageFont.truetype(FONT+'ariali.ttf',int(7.4*20)),fill=255,anchor='mm');an=np.arctan2(p.y+387,p.x-903.5);u=np.angle(np.exp(1j*(an+2.05)))*52;f=min(1.,p.s*2/20);A_=cv.resize(np.asarray(im).astype('f')/255,None,fx=f,fy=f,interpolation=cv.INTER_AREA);H_,W_=A_.shape;pr=cv.remap(A_,np.float32((p.z-2013+46)/92*W_-.5),np.float32((u+6.5)/13*H_-.5),cv.INTER_LINEAR)
  if w:pr=pr*sat(1.35-.9*sat(n(p.S('SurfaceImperfections008',k=6,i=5))*.6+.35))
  c=mix(c,.95*pr,(58,104,158))
 if not w:return c,r,m,h,s
 q=soil(p);far=n(p.S('SurfaceImperfections008',k=.6,i=81));c=c*(1+.03*q.cloud+.022*far)[...,None];c=c*(1-sat(.45+.4*far)[...,None]*np.array([.008,.028,.075],'f'))
 edge=np.zeros(p.shape,'f');A_,B_,C_=hd(p)
 if k0 in('shell','back') or k0.startswith('dome'):
  R=np.hypot(A_,B_);an=np.arctan2(B_,A_)
  if k0=='shell':
   low=sat(-B_/630);edge=.30*ga(C_+118,5)+.22*ga(C_-98,7)
   band=sat(n(p.S('SurfaceImperfections013',k=1.1,i=12)))*sat(.35+.5*q.cloud);c=mix(c,.16*band,(150,144,128));r=r+.12*band
   hand=np.exp(-((C_+88)/26)**2)*sat(.25+.8*q.hand+.35*q.film)*sat(.35+.65*low);c=mix(c,.40*hand,(116,102,80));r=r-.06*hand
   seam=ga(C_+58.8,2.4)*sat(.5+.7*q.film);c=mix(c,.62*seam,(70,62,50));dr=ga(C_+68,8)*sat(q.cloud-.1)*sat(.4+q.film);c=mix(c,.30*dr,(110,96,74))
   k=marks(p,41,34,30,170,.4,1.8,.10);c=mix(c,.42*k,(122,122,118));r=r+.08*k # rail and trolleys knock along the side
   glue=step(np.maximum(np.abs((an-2.2+np.pi)%(2*np.pi)-np.pi)*630-34,np.abs(C_+20)-15)+2.2*q.cloud,1.5,-1);c=mix(c,.38*glue*(.5+.5*q.film),(170,150,104));r=r+.25*glue
  else:
   du=sat(.50+.35*q.film*q.speck*2+.3*q.lint);swipe=step(np.abs(np.hypot(A_-210,B_+640)-560+18*q.cloud),62,36)*sat(.7+.4*q.cloud);du=du*(1-.78*swipe);c=mix(c,.58*du,(147,139,124));r=r+.30*du
   nr=near(A_,B_) if k0=='back' else None
   if nr is not None:k=ga(nr-91,5)*sat(.5+.8*q.film);c=mix(c,.55*k,(84,76,62))
   else:k=ga(n(p.ao)*0+p.v,1)*0
   heat=np.exp(-(near(A_,B_)/60)**2)*(k0!='back');c=mix(c,.24*heat*sat(.6+.4*q.cloud),(166,140,92))
 if k0=='tube':
  an=np.arctan2(p.y+387,p.x-903.5);k=np.zeros(p.shape,'f');g=np.random.default_rng(12)
  for _ in range(40):a0,z0,l,bb=g.uniform(-3.14,3.14),g.uniform(2120,3130),g.uniform(20,150),g.uniform(.25,1.1);k=np.maximum(k,g.uniform(.25,1.)*ga(np.angle(np.exp(1j*(an-a0)))*35.5-.02*(p.z-z0),bb)*step(np.abs(p.z-z0),l*.5,l*.2))
  L_=ga(np.angle(np.exp(1j*(an+2.4)))*35.5-.03*(p.z-2600),.7)*step(np.abs(p.z-2600),61,56);k=np.maximum(k,L_);c=mix(c,.75*k,(112,112,110));h=h-.05*k;r=r+.12*k
  line=ga(p.z-2990,.5);c=mix(c,.85*line,(60,60,62));h=h-.10*line
  for z0,t in((2128,.8),(2141,.5),(3120,.7)):q1=t*ga(p.z-z0-1.1*np.sin(an+z0),1.6)*sat(.6+.4*q.cloud);c=mix(c,.6*q1,(104,102,98));r=r+.1*q1
  hand=np.exp(-((p.z-2190)/110)**2)*sat(.3+.7*q.hand+.3*q.film);c=mix(c,.36*hand,(120,106,84));r=r-.04*hand;gr=step(p.z,3118,3140)*sat(.4+q.film);c=mix(c,.7*gr,(44,38,30));r=r-.05*gr
 if k0 in('joint','bearing'):
  for z0 in((1952.8,2073.4) if k0=='joint' else (3314.8,)):k=ga(p.z-z0,1.6)*sat(.55+q.film);c=mix(c,.72*k,(52,46,38));k=ga(p.z-z0+7,5)*sat(q.cloud)*sat(.3+q.film);c=mix(c,.4*k,(86,74,56))
  edge=.22*(ga(p.z-1934,6)+ga(p.z-2092,5)) if k0=='joint' else .2*ga(p.z-3152,5);k=marks(p,33,12,8,40,.4,1.6,.8);c=mix(c,.6*k,(104,104,102));h=h-.04*k
 c,r,m,h=chips(p,q,c,r,m,h,1.15*p.crest*(.45+.5*q.cloud)+edge*(1.1+.8*q.cloud)-.16+.14*sat(q.cloud),3.4,.35)
 pt=step(spots(p,21,2.4,.0022)-.9*(1-sat(.35+.9*q.cloud+.5*far)),0,.3);c=mix(c,.7*pt,(98,94,88));h=h-.08*pt;return dirt(p,q,c,sat(r),m,h,s)
def back(p,w):return enamel(p,w,(144,152,152))
def panel(p,w):
 "Sunk front: same enamel, yellowed round the lamps, wiped in curves, dried splashes."
 c,r,m,h,s=enamel(p,0,(189,189,184));A_,B_,C_=hd(p);R=np.hypot(A_,B_);an=np.arctan2(B_,A_)
 lines=np.min(np.stack([np.abs(A_*np.sin(t)-B_*np.cos(t)) for t in np.radians([22.5,67.5,112.5,157.5])]),0);k=ga(lines,1.5)*step(R,96,104)*step(R,560,552);h=h+.16*k # raised press lines
 if not w:return c,r,m,h,s
 q=soil(p);far=n(p.S('SurfaceImperfections008',k=.6,i=81));c=c*(1+.028*q.cloud+.02*far)[...,None];nr=near(A_,B_);heat=np.exp(-np.maximum(nr-76,0)/24)*sat(.6+.35*q.cloud);c=mix(c,.36*heat,(196,164,104));k=ga(nr-77,2.6)*sat(.5+.7*q.film);c=mix(c,.62*k,(84,70,50));r=r+.1*k
 wipe=sat(np.sin((np.hypot(A_+300,B_-900)+9*far)*.105)*.5+.35*n(p.S('SurfaceImperfections013',k=1.3,i=12)))*sat(.4+.6*q.film);c=mix(c,.15*wipe,(146,140,124));r=r+.17*wipe
 g=np.random.default_rng(5);sp=np.zeros(p.shape,'f')
 for x0,y0,sd in((-120,-330,60),(260,-170,45),(60,120,50)):
  for _ in range(26):x1,y1,rr_=x0+g.normal(0,sd),y0+g.normal(0,sd),abs(g.normal(0,1.5))+.5;sp=np.maximum(sp,step(np.hypot((A_-x1)*.8,(B_-y1)),rr_+.3,rr_-.3)*g.uniform(.4,1))
 c=mix(c,.72*sp,(112,74,52));r=r+.12*sp;h=h+.03*sp # old dried drops, brown
 k=marks(p,41,30,12,90,.3,1.2,1.2);c=mix(c,.5*k,(116,116,112));h=h-.04*k;rim=ga(R-582,3.)*sat(.5+.7*q.film);c=mix(c,.6*rim,(74,66,54));rim=step(R,535,582)*sat(-B_/500)*sat(.3+.8*q.hand+.3*q.film);c=mix(c,.34*rim,(118,102,78))
 hb=ga(R-88,3)*sat(.5+.7*q.film);c=mix(c,.55*hb,(80,70,54));c,r,m,h=chips(p,q,c,r,m,h,.9*p.crest*(.4+.5*q.cloud)+.34*ga(R-583,5)*sat(q.cloud+.1)+.26*sum(ga(np.hypot(A_-566*np.cos(np.radians(22.5+45*i)),B_+566*np.sin(np.radians(22.5+45*i))),8) for i in range(8)),3.,.5);return dirt(p,q,c,sat(r),m,h,s)
def iron(p,w):
 "Dark brown-grey machine paint on the column and arm: rubbed ribs, dust on top, grease from the gaps."
 a=n(p.S('PaintedMetal014','Roughness',5,61));c=full(p,(70,66,62))*(1+.05*a+.03*n(p.S('Metal041A','Color',4,62)))[...,None];r=.52+.05*a;m=np.zeros(p.shape,'f');h=.5+.010*a;s=1.5*p.slope('PaintedMetal014',5,8.,64);k0=p.key.split('/')[0]
 if k0.startswith('collar'):
  an=np.arctan2(p.y-314,p.x+833);an=an if k0!='collar3' else an+np.arctan2(701,1736.5);j=np.minimum(np.abs(np.angle(np.exp(1j*(an-np.pi/2)))),np.abs(np.angle(np.exp(1j*(an+np.pi/2)))))*112;k=ga(j,.55);h=h-.30*k;c=c*(1-.6*k)[...,None] # joint of the two half shells
 if not w:return c,r,m,h,s
 q=soil(p);far=n(p.S('SurfaceImperfections008',k=.6,i=81));c=c*(1+.06*q.cloud+.05*far)[...,None];up=sat(p.N[...,2]);edge=np.zeros(p.shape,'f')
 if k0.startswith('collar'):
  z0=(2481,2703,2921,3142)[int(k0[6])];zz=p.z-z0;edge=.36*(ga(zz-13,3.5)+ga(zz-195,3.5));rng=ga(zz-190,12)*sat(.4+.5*q.cloud);c=mix(c,.4*rng,(120,117,110))
  for t,l in((3,10),(205,4)):k=ga(zz-t,l*.7)*sat(.4+q.film);c=mix(c,.72*k,(32,27,21));r=r-.16*k
  k=runs(p,int(k0[6])+3,an*112,z0+208,15,30,130)*sat(.5+.6*q.film);c=mix(c,.62*k,(34,28,22));r=r-.12*k
  j=ga(j,3)*sat(.4+q.film);c=mix(c,.5*j,(36,31,25))
  if k0=='collar3':k=step(np.abs(np.sin(zz*.9+3*q.cloud)),.5,.95)*ga(zz-20,11);c=mix(c,.45*k,(138,134,126));m=m+.3*k;r=r-.1*k
 if k0=='arm':
  D_=np.array([.9288,-.3750]);al=(p.x+833)*D_[0]+(p.y-314)*D_[1]
  for z0,x0,l in((3236,700,520),(3290,1250,360)):k=ga(p.z-z0-.02*(al-x0),1.6)*step(np.abs(al-x0),l*.5,l*.42)*sat(.55+.5*q.cloud);c=mix(c,.7*k,(134,130,122));h=h-.05*k;m=m+.4*k # two long rubs
  k=runs(p,8,al,3326,30,20,110)*sat(.4+.6*q.film);c=mix(c,.30*k,(112,104,90));edge=.12*ga(al-1000,900);wz=np.exp(-np.maximum(al-104,0)/16);c=mix(c,.5*wz*sat(.5+.5*q.cloud),(92,70,50));r=r+.1*wz
 if k0.startswith('weld'):rp=np.sin(p.v*1.25+.8*n(p.S('SurfaceImperfections008',k=3,i=7)));h=h+.05*rp;c=c*(1+.02*rp)[...,None]
 b_=1.3*p.crest*(.5+.5*q.cloud)+edge*(.9+.6*q.cloud)+.34*spots(p,11,3.,.5)-.86;ch=step(b_,0,.1);ch=np.maximum(ch,step(spots(p,15,2.2,.004),0,.3));ru=step(spots(p,14,3.,.4),0,.5)*ch;c=mix(c,ch,(142,139,132));c=mix(c,.8*ru,(112,68,40));r=r*(1-ch)+.45*ch;m=sat(m+.8*ch*(1-ru));h=h-.09*ch
 k=marks(p,31,14,10,70,.4,1.6);c=mix(c,.5*k,(124,120,112));r=r+.05*k;d=up*sat(.55+.35*q.film+.4*q.lint);c=mix(c,.78*d,(142,134,118));r=r+.3*d;m=m*(1-.8*d);return dirt(p,q,c,sat(r),sat(m),h,s)
def bare(p,w):
 c,r,m,h,s=metal(p,w,(118,113,106),'Metal041A',4.,2.4,.42,.06,.6,1.1,.8);h=h+.02*np.sin(p.z*5)
 if w:q=soil(p);k=sat(.6+.6*q.film);c=mix(c,.8*k,(38,31,23));r=r-.08*k;m=m*(1-.6*k)
 return c,sat(r),m,h,s
def bolt(p,w):
 c,r,m,h,s=metal(p,w,(150,148,141),'Metal041A',5.,2.4,.42,.06,.6,1.1,.8)
 if p.key.startswith('bolt') and p.key.split('/')[0].endswith('b'):k=1-.9*sat(p.crest*1.2)*w;c=mix(c,.95*k,(122,42,38));m=m*(1-.95*k);r=r+.08*k # joint bolts keep the game's dark red
 if w:q=soil(p);k=sat(.35+.6*q.cloud+.9*p.crease);c=mix(c,.42*k,(92,66,44));r=r+.15*k;m=m*(1-.4*k);k=sat(p.crest*1.2)*sat(.5+.5*q.cloud);c=mix(c,.5*k,(186,184,176))
 return c,sat(r),m,h,s
def black(p,w):
 c,r,m,h,s=plastic(p,w,(42,42,42),.56,relief=11.);k0=p.key.split('/')[0]
 if w and k0.startswith('drum'):
  q=soil(p);k=marks(p,31,16,8,60,.4,1.8,.9);c=mix(c,.55*k,(120,117,110));h=h-.04*k;k=step(spots(p,9,3.,.02)+.6*p.crest-.25,0,.3);c=mix(c,.6*k,(104,101,95));h=h-.08*k;k=sat(p.N[...,2])*sat(.4+.5*q.film+.3*q.lint);c=mix(c,.55*k,(132,124,110));r=r+.2*k
  x=np.abs(np.abs(p.x-1612)-(638.8 if k0=='drum0' else 652.4));k=ga(x,1.8)*(k0!='knob')*sat(.5+q.film);c=mix(c,.5*k,(96,86,70))
 return c,sat(r),m,h,s
def foot(p,w):
 c,r,m,h,s=plastic(p,w,(44,44,44),.6,relief=11.)
 if w:q=soil(p);k=sat(p.crest*1.3)*sat(.5+.5*q.cloud);c=mix(c,.4*k,(98,96,91));r=r-.16*k;k=sat(1.2*sat(.8-p.ao))*sat(.4+.8*q.film);c=mix(c,.6*k,(116,106,90))
 return c,sat(r),m,h,s
def silver(p,w):
 "Brushed aluminium rail, polished by hands below, scraped on the outside."
 c,r,m,h,s=metal(p,w,(168,169,170),'Metal009',4.,2.2,.40,.05,.35,.0,.9)
 if not w:return c,r,m,h,s
 q=soil(p);A_,B_,C_=hd(p);an=np.degrees(np.arctan2(B_,A_));out=sat(np.hypot(A_,B_)-664)
 grip=sum(np.exp(-(((an-a0+180)%360-180)/13)**2) for a0 in(-78,-128,-38));sh=grip*sat(.6+.4*q.cloud);c=c*(1+.10*sh)[...,None];r=r-.16*sh;k=grip*sat(.15+.8*q.hand+.3*q.film);c=mix(c,.28*k,(112,100,80));r=r+.1*k
 k=marks(p,41,46,16,150,.3,1.5,.12);c=mix(c,.55*k,(116,116,114));h=h-.05*k;r=r+.1*k;big=sum(ga(((an-a0+180)%360-180)*11.7-.3*(C_-c0),1.4)*step(np.abs(C_-c0),15,9) for a0,c0 in((-101,8),(-64,-12),(32,4),(-150,-4)));c=mix(c,.7*sat(big),(98,97,94));h=h-.12*sat(big)
 ft=np.min(np.stack([np.abs((an-(22.5+45*i)+180)%360-180) for i in range(8)]),0)*11.7;k=ga(ft-31,4)*sat(.5+q.film);c=mix(c,.5*k,(72,66,56));lip=ga(np.abs(C_)-38,2)*sat(.4+.7*q.film);c=mix(c,.45*lip,(84,78,66));up=sat(N_(p,(0,0,1))-.3)*sat(.4+.6*q.film);c=mix(c,.42*up,(138,130,116));r=r+.2*up;return c,sat(r),m*(1-.4*up),h,s
def cream(p,w,base=(214,208,190),br=1.):
 c,r,m,h,s=plastic(p,0,base,.5,'Plastic013B',1.,8.)
 if w:
  q=soil(p);k0=p.key.split('/')[0];R=np.hypot(p.u-p.u.max()/2,p.v-p.v.max()/2);heat=sat(1.-p.ao)*.6+.35*sat(.5+.5*q.cloud);c=mix(c,br*.55*sat(heat),(178,142,88));k=sat(1.4*sat(.93-p.ao)+.35*q.film+.8*p.crease);c=mix(c,br*.5*k,(108,88,60));r=r+.1*k
  k=marks(p,23,7,5,24,.12,.28,1.2);c=mix(c,br*.8*k,(74,56,36));h=h-.12*k;k=sat(p.crest)*sat(.4+.5*q.cloud);c=mix(c,.3*k,(228,222,206))
 return c,sat(r),m,h,s
def cream_new(p,w):return cream(p,w,(226,224,214),.4)
def grip(p,w):
 c,r,m,h,s=cream(p,0)
 if w:
  q=soil(p);t=-hd(p)[2];hold=step(t,80,96)*step(t,150,140);k=hold*sat(.35+.6*q.hand+.35*q.film);c=mix(c,.40*k,(140,116,82));r=r-.12*hold*sat(.6+.4*q.cloud);k=sat(ga(t-50,2.4)+ga(t-58,4))*sat(.5+q.film);c=mix(c,.6*k,(92,76,54));k=marks(p,23,14,5,30,.2,.6,1.);c=mix(c,.5*k,(120,104,80));h=h-.05*k
 return c,sat(r),m,h,s
def white(p,w):
 c,r,m,h,s=plastic(p,0,(214,211,200),.5,'Plastic013B',1.,5.)
 if w:q=soil(p);c=mix(c,.45*sat(.6+.4*q.cloud),(196,164,112))
 return c,sat(r),m,h,s,None,np.stack([.50*c[...,0],.45*c[...,1],.40*c[...,2]],-1)*(.5 if 'B' in p.key.split('/')[0][-3:] else 1)
def clip(p,w):return white(p,w)[:6]+(np.zeros((*p.shape,3),'f'),)
POW=lambda p:.42 if p.key.split('/')[0].rstrip('0123456789').endswith('B') else 1.
def polar(p):u=p.u-p.u.max()/2 if 0 else p.u-p.t['w']/2;v=p.v-p.t['h']/2;return np.hypot(u,v),np.arctan2(v,u)
def mirror(p,w):
 "Facet bowl: bright at the bulb, dark three-leg shadow, brown heat ring."
 c,r,m,h,s=metal(p,w,(205,205,204),'Metal049B',5.,1.,.14,.02,.1,0.,.2)
 # f: 1 at the rim, 0 at the bulb, measured along the wall over all three pieces (wall 48.5 mm, bottom 20.4 mm from radius 34.2 to 17.2)
 if p.t['w']/max(1,p.t['h'])>1.6:a=p.u/p.t['w']*2*np.pi;f=sat(1-p.v/68.9)
 else:R,a=polar(p);f=np.ones(p.shape,'f') if p.t['w']>90 else sat((R-17.2)/17.*20.4/68.9)
 fac=.5+.5*np.sign(np.sin(a*12))*np.sign(np.sin(f*22));shade=1-.3*np.max(np.stack([np.exp(-(np.angle(np.exp(1j*(a-t)))/.10)**2) for t in(1.4,3.5,5.6)]),0);e=(.42+.58*np.exp(-(f/.55)**2)+.05*fac)*shade
 h=h+.05*fac;c=mix(c,.45*np.exp(-(f/.28)**2)*w,(150,104,60));e=np.stack([255*e,240*e,218*e],-1)*POW(p);return c,sat(r+.08*(1-POW(p))),m,h,s,None,e
def bulb(p,w):c=full(p,(236,232,220));z=np.zeros(p.shape,'f');return c,z+.12,z,z+.5+.001*n(p.S('Plastic010','Roughness',6,3)),p.slope('Plastic010',6,1.,4),None,np.stack([z+255,z+244,z+222],-1)*POW(p)
def lit(p,w):
 "Far stand-in: the whole lamp seen through its lens."
 R,a=polar(p);R=R/(p.t['w']/2)*(56 if p.t['w']<125 else 74);e=(.50+.5*np.exp(-(R/20)**2)+.10*np.cos(R*2.1))*(1-.22*np.max(np.stack([np.exp(-(np.angle(np.exp(1j*(a-t)))/.12)**2) for t in(.4,2.5,4.6)]),0)*(R>12))*step(R,57,54);c=full(p,(206,204,206));c=mix(c,step(R,55,57),(204,194,170));z=np.zeros(p.shape,'f')
 return c,z+.3,z,z+.5+.001*n(p.S('Plastic010','Roughness',6,3)),p.slope('Plastic010',6,1.,4),None,np.stack([244*e,236*e,246*e],-1)*POW(p)
def lens(p,w):
 "Pressed glass: rings 3 mm apart cut into small prisms, clear middle, dust that lies inside at the lower edge."
 R,a=polar(p);c=full(p,(222,222,236));ring=.5+.5*np.cos(R*2*np.pi/4.2);pr=.5+.5*np.cos(a*np.round(np.maximum(R,6)*2*np.pi/4./6)*6);out=step(R,7,9);t=(.55*ring+.45*pr)*out;h=.5+.20*(t-.5)*out;z=np.zeros(p.shape,'f');o=.24+.16*t;r=z+.08+.05*t;f=np.exp(-(R/24)**2);e=(.34+.36*f+.40*t)*POW(p);rim=step(R,54.5,56);o=o+.45*rim;e=e*(1-.6*rim)
 if w:
  q=soil(p);v=p.v-p.t['h']/2;d=step(R,34,56)*sat(.35+.6*q.film)+.25*sat(q.speck*q.film);o=o+.34*d;c=mix(c,.6*d,(176,160,130));r=r+.35*d;e=e*(1-.38*d);k=sat(q.hand*1.2)*(.8 if 'C' in p.key.split('/')[0] else .4);o=o+.14*k;r=r+.22*k
  k=ga((R-55)*.5,1.6)*step(np.abs(a-.9),.05,.03)*(POW(p)<1);o=o+.3*k
 return c,sat(r),z,h.astype('f'),p.slope('Plastic010',5,1.,4),sat(o),np.stack([232*e,226*e,250*e],-1)
def small_label(p,im,w,base,rough,met=0.):
 c=stamp(p,im,p.t['w'],p.t['h']);z=np.zeros(p.shape,'f');r=z+rough;h=.5+.002*n(p.S('Paper004','Roughness',9,9));s=p.slope('Paper004',9,2.,95)
 if w:q=soil(p);k=sat(p.S('Scratches003',k=7,i=3)*1.5)*sat(.35+.5*q.cloud);c=mix(c,.5*k,(150,146,134));r=r+.2*k;e=np.minimum(np.minimum(p.u,p.t['w']-p.u),np.minimum(p.v,p.t['h']-p.v));k=ga(np.maximum(e,0),1.2)*sat(.4+q.film);c=mix(c,.6*k,(96,78,52));k=sat(.35*q.film+.3*q.lint);c=mix(c,.45*k,(136,126,108));r=r+.2*k
 return c,sat(r),z+met,h,s
FT=lambda f,s:ImageFont.truetype(FONT+f,int(s))
def plate(p,w):
 if not p.key.endswith('_top'):return metal(p,w,(176,176,172),'Metal009',5.,1.6,.38,.05,.3,.0,.6)
 k=40;W,H=int(p.t['w']*k),int(p.t['h']*k);im=Image.new('RGB',(W,H),(178,178,173));d=ImageDraw.Draw(im);ink=(34,34,36);t=lambda s,x,y,h_,f='arialbd.ttf',a='lm':d.text((x*k,y*k),s,font=FT(f,h_*1.39*k),fill=ink,anchor=a)
 a=Image.open(LG/'brands/logos/blue2-science-technology.png').convert('L');t('Blue2 Science-Technology',W/k/2,5,2.6,a='mm');d.line((3*k,8.2*k,W-3*k,8.2*k),fill=ink,width=8);t('OPERATING LAMP  TYPE H-12',W/k/2,11.6,2.1,a='mm');t('MAX 24V 40W  x12',W/k/2,16.4,3.,a='mm');t('24 V ~  50/60 Hz  20 A',W/k/2,21.2,1.9,'arial.ttf','mm');t('No. 10467   1996',W/k/2,25.2,1.9,'arial.ttf','mm');t('REPLACE LAMPS WITH POWER OFF. ALLOW TO COOL.',W/k/2,29.4,1.35,'arialbd.ttf','mm')
 return small_label(p,im,w,(178,178,173),.42,.55)
def sticker(p,w):
 k=40;W,H=int(p.t['w']*k),int(p.t['h']*k);im=Image.new('RGB',(W,H),(236,190,28));d=ImageDraw.Draw(im);X=lambda x,y:((x+13)*k,(12-y)*k);d.line([X(*q) for q in((-11,-9.8),(11,-9.8),(0,9.6),(-11,-9.8),(11,-9.8))],fill=(18,18,18),width=int(1.5*k),joint='curve')
 d.polygon([X(*q) for q in((.9,4.6),(-2.6,-2.3),(-.3,-1.7),(-1.3,-5.2),(-2.3,-4.9),(-.6,-8.),(1.2,-5.2),(.2,-5.4),(2.6,.5),(.2,-.1),(2.4,4.6))],fill=(18,18,18));return small_label(p,im,w,(236,190,28),.24)
def scale(p,w):
 "Blue printed film of the light switch: two white arcs round the knob, small and big sun."
 bl=(62,104,152)
 if not p.key.endswith('_top'):return plastic(p,w,bl,.5,relief=6.)
 k=50;W,H=int(p.t['w']*k),int(p.t['h']*k);im=Image.new('RGB',(W,H),bl);d=ImageDraw.Draw(im);wh=(222,226,226);cx,cy=W/2,H/2
 for a0,a1 in((150,235),(305,390)):R=12.4*k;d.arc((cx-R,cy-R,cx+R,cy+R),a0,a1,fill=wh,width=int(1.3*k))
 for x,r in((-22,1.),(22,1.7)):
  X,Y=cx+x*k,cy+10*k;d.ellipse((X-r*k*.6,Y-r*k*.6,X+r*k*.6,Y+r*k*.6),fill=wh)
  for j in range(8):a=j*np.pi/4;d.line((X+r*k*.9*np.cos(a),Y+r*k*.9*np.sin(a),X+r*k*1.45*np.cos(a),Y+r*k*1.45*np.sin(a)),fill=wh,width=int(.32*k))
 d.text((cx,H-3.*k),'LIGHT',font=FT('arialbd.ttf',2.6*1.39*k),fill=wh,anchor='mm')
 return small_label(p,im,w,bl,.38)
def knobw(p,w):
 c,r,m,h,s=plastic(p,w,(212,211,204),.46,'Plastic013B',1.,5.);u,v=p.u-p.t['w']/2,p.v-p.t['h']/2
 if p.t['w']<20 and abs(p.t['w']-p.t['h'])<3:c=mix(c,.85*ga(v,.7)*step(u,1,1.6),(60,62,66))
 return c,sat(r),m,h,s
def mesh(p,w):
 "Black plug pierced with rows of small holes, dust in them."
 c,r,m,h,s=black(p,w);u,v=p.u-p.t['w']/2,p.v-p.t['h']/2
 if abs(p.t['w']-p.t['h'])<3:
  k=1-step(np.hypot((u+1.3*(np.round(v/2.25)%2))%2.6-1.3,v-2.25*np.round(v/2.25)),.62,.82);k=k*step(-np.hypot(u,v),-12.8,-12.4);c=mix(c,.85*k,(10,10,10));h=h-.2*k
  if w:q=soil(p);k=k*sat(q.lint*.9+.4*q.film-.2);c=mix(c,.6*k,(116,108,94))
 return c,r,m,h,s
def cap(p,w):return plastic(p,w,(126,132,136),.5,relief=9.)
def brass(p,w):
 "Yellow passivated steel."
 c,r,m,h,s=metal(p,w,(176,160,96),'Metal041A',5.,2.4,.38,.06,.4,.6,.8);return c,r,m,h,s
def cable(p,w):
 c,r,m,h,s=plastic(p,0,(166,158,146),.55,'Plastic013B',1.,6.)
 if w:q=soil(p);k=sat(.45*q.film+.35*q.hand+1.2*sat(.85-p.ao));c=mix(c,.5*k,(92,80,62));k=sat(p.N[...,2])*sat(.4+.5*q.film);c=mix(c,.35*k,(134,126,110));r=r+.12*k;k=sat(q.scr*(.4+.5*q.cloud));c=mix(c,.4*k,(120,112,98))
 return c,sat(r),m,h,s
def behind_glass(fn):
 "The bake takes the clear lamp glass for a lid and turns everything behind it black. These parts get the shade of an open bowl instead."
 def own(p,w):
  if p.key.startswith(('bowl','legs','cap','hold','bulb')):p.ao=np.maximum(p.ao,.66)
  return fn(p,w)
 return own
mirror,bulb,white=behind_glass(mirror),behind_glass(bulb),behind_glass(white)
run(globals())
