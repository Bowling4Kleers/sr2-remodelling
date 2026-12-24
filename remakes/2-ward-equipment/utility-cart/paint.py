"""python -X utf8 paint.py [sheet names] [clean] [worn]. Utility cart: worn sheet steel, light grey legs, off-white strips, blue-grey grips and tires, black rods, zinc casters."""
from pathlib import Path
_s=(Path.cwd().parents[1]/'Bed/R1/paint.py').read_text(encoding='utf8');exec(compile(_s[:_s.rindex("if __name__")],'bed_paint','exec'))
LEG=((-363,-256),(363,-260),(363,256),(-363,260));TURN=(-31,64,171,12)
cl=lambda p,k,i:n(p.S('SurfaceImperfections008',k=k,i=i))
def arcs(p,x,y,seed,n_,W_,H_,L,b,ang=.5):
 "Marks left by things pushed across a flat face: long, bent, each its own weight."
 g=np.random.default_rng(seed);k=np.zeros(p.shape,'f')
 for _ in range(n_):
  x0,y0,l,w,an,cu,t=g.uniform(-W_,W_),g.uniform(-H_,H_),g.uniform(*L),g.uniform(*b),g.normal(0,ang),g.normal(0,.0012),g.uniform(.3,1.);u=(x-x0)*np.cos(an)+(y-y0)*np.sin(an);v=-(x-x0)*np.sin(an)+(y-y0)*np.cos(an)-cu*u*u;k=np.maximum(k,t*ga(v,w)*step(np.abs(u),l*.5,l*.3))
 return k*sat(.45+.4*cl(p,2.2,seed))
def steel(p,w):
 "Rolled sheet, grain along the cart. Top: trays, cups, instruments. Below: boxes and boots."
 c,r,m,h,s=metal(p,w,(140,142,140),'Metal009',5.,2.4,.36,.05,.35,0.,.9);x,y,z=p.x,p.y,p.z;up=sat(p.N[...,2]);top=z.mean()>600
 if not w:return c,r,m,h,s
 q=soil(p);far=cl(p,.5,81);f2=cl(p,1.3,22);fl=step(up,.6,.9);e=np.minimum(438-np.abs(x),312-np.abs(y))
 k=arcs(p,x,y,3 if top else 13,110,430,300,(30,320),(.25,.8))*fl;c=c*(1+.16*k)[...,None];r=r+.10*k;h=h-.03*k
 k=arcs(p,x,y,5 if top else 15,24 if top else 60,420,290,(30,220),(.8,3.4),.7)*fl;c=mix(c,(.35 if top else .55)*k,(70,69,65));m=m*(1-.3*k);r=r+.12*k
 dull=sat(.30+.32*far+.3*q.film)*fl;c=mix(c,(.28 if top else .42)*dull,(124,121,112));r=r+.17*dull;m=m*(1-.25*dull)
 rm=np.exp(-np.maximum(np.abs(e-(22 if top else 58))-6,0)/9)*sat(.35+.6*q.film+.2*q.cloud)*fl;c=mix(c,.42*rm,(82,70,52));m=m*(1-.45*rm);r=r+.2*rm # line under the strips the cloth does not reach
 k=np.exp(-np.maximum(e,0)/40)*sat(.2+.5*q.film+.25*far)*fl;c=mix(c,.26*k,(104,95,80));m=m*(1-.3*k)
 if top:
  for X,Y,R,t in((-210,-90,38,.8),(-168,-66,38,.5),(240,120,44,.6)):
   dx,dy=x-X,y-Y;an=np.arctan2(dy,dx);d=np.hypot(dx,dy)+.7*np.sin(3*an+X)+.4*np.sin(7*an);k=t*ga(d-R,1.5)*sat(.55+.6*np.sin(an+X)+.35*np.sin(3*an))*fl;c=mix(c,.85*k,(92,72,48));m=m*(1-.7*k);r=r+.25*k
  d=np.hypot((x-90)/110,(y+120)/62)+.10*far+.05*q.cloud;k=ga(d-1,.032)*fl;c=mix(c,.72*k,(96,62,40));m=m*(1-.6*k);k=step(d,1.,.9)*fl;c=mix(c,.16*k,(120,92,66));r=r+.1*k
 else:
  for X,Y,W2,H2 in((-150,60,150,110),(190,-70,120,140)):d=np.maximum(np.abs(x-X)-W2,np.abs(y-Y)-H2)+3*f2;k=ga(d,2.6)*sat(.4+.6*q.cloud)*fl;c=mix(c,.6*k,(76,68,56));m=m*(1-.5*k);r=r+.1*k;k=step(d,2,-6)*fl;c=c*(1+.05*k)[...,None] # rims of cartons that stood here in the wet
  ru=step(spots(p,21,4.,.03)+1.1*np.exp(-np.maximum(e,0)/14)-.7,0,.6)*sat(.4+.6*q.film)*fl;c=mix(c,.8*ru,(112,68,38));m=m*(1-.9*ru);r=r+.35*ru
 for X,Y in LEG if not top else ((-421,-295),(421,-295),(421,295),(-421,295)):d=np.maximum(np.abs(x-X),np.abs(y-Y));k=np.exp(-np.maximum(d-17,0)/5)*fl*sat(.5+.5*q.film);c=mix(c,.75*k,(66,55,41));m=m*(1-.7*k);r=r+.25*k
 ed=(1-fl)*sat(.4+.5*f2);k=arcs(p,x+y,z-(1010 if top else 330),7,60,440,10,(8,90),(.5,1.6),.05)*(1-fl);c=mix(c,.55*k,(66,66,64));k=sat(p.crest*(.5+.5*q.cloud));c=c*(1+.12*k)[...,None];r=r-.08*k
 return c,sat(r),sat(m),h,s
def under(p,w):
 c,r,m,h,s=metal(p,w,(124,126,123),'Metal041A',4.,2.,.48,.05,.4,.7,.5);x,y=p.x,p.y
 if p.key.startswith('hat'):
  for q_ in(-23.5,23.5):
   d=np.hypot(((x+420)%92)-46,np.abs(np.abs(y)-120)-23.5);h=h-.07*step(d,3.2,1.6);c=mix(c,.4*ga(d-3.2,.9),(96,92,84))
 if w:q=soil(p);k=sat(.38+.4*q.film+.2*q.cloud);c=mix(c,.42*k,(94,88,77));m=m*(1-.5*k);r=r+.18*k
 return c,sat(r),sat(m),h,s
def chipped(p,q,c,r,m,h,bias,rust,mm=3.6,prime=(148,147,141)):
 ch=step(bias+.30*spots(p,11,mm,.5)-.90,0,.10);ch=np.maximum(ch,.9*step(spots(p,15,mm,.006)-.6*(1-sat(.2+q.cloud)),0,.35));deep=step(spots(p,12,mm*.6,.5),-.1,.5)*ch;ru=step(spots(p,14,mm*.8,.35)+rust,0,.5)*deep
 t=full(p,prime);t=mix(t,deep,(122,119,113));t=mix(t,ru,(108,64,38));c=c*(1-ch[...,None])+t*ch[...,None];r=r*(1-ch)+.58*ch;m=m+.55*ch*deep*(1-ru);h=h-.09*ch;halo=sat(cv.GaussianBlur(ru,(0,0),2.2*p.s)*1.7-ch);return mix(c,.45*halo,(128,86,54)),r+.1*halo,sat(m),h
def paintc(p,w,base):
 a=n(p.S('PaintedMetal014','Roughness',6,61));c=full(p,base)*(1+.012*n(p.S('Metal041A','Color',5,62))+.008*a)[...,None];r=.46+.035*a;m=np.zeros(p.shape,'f');h=np.full(p.shape,.5,'f')+.004*a;s=1.*p.slope('Plastic010',4,7.,64);return c,r,m,h,s
def enamel(p,w):
 c,r,m,h,s=paintc(p,w,(156,158,153));k0=p.key.split('/')[0];x,y,z=p.x,p.y,p.z
 if k0=='leg1': # stock number sprayed through a stencil, reading upward on the outer face
  k=20;im=Image.new('L',(60*k,16*k),0);d=ImageDraw.Draw(im);d.text((30*k,8.4*k),'INF 12',font=font('arialbd.ttf',int(15*k)),fill=255,anchor='mm')
  for X in(9.2,21.6,33.6,44.8):d.rectangle(((X)*k,0,(X+.9)*k,16*k),fill=0)
  on=(p.N[...,1]<-.6);t=stamp(p,im,60.,16.,np.clip(z-450,0,60),np.clip(8-(x-363)*-1.*-1. if False else 8+(x-363)*-1.,0,16))/255*on*(z>450)*(z<510)*(np.abs(x-363)<8)
  if w:t=t*(1-.9*step(spots(p,17,4.,.28),0,.35))
  c=mix(c,.85*t,(34,36,40))
 if not w:return c,r,m,h,s
 q=soil(p);far=cl(p,.5,81);f2=cl(p,1.3,22);c=c*(1+.03*q.cloud+.03*far)[...,None];c=c*(1-sat(.4+.4*far)[...,None]*np.array([.01,.025,.07],'f'))
 if k0.startswith('leg'):
  bed=ga(z-575,95);k=arcs(p,z,x+y-(x+y).mean(),7+int(k0[3]),60,1000,40,(10,110),(.6,2.4),.04)*sat(.25+bed+step(z,300,120));c=mix(c,.7*k,(52,51,49));r=r-.04*k
  c,r,m,h=chipped(p,q,c,r,m,h,1.25*p.crest*(.5+.4*q.cloud)+.45*bed*sat(.3+.5*f2)+.40*step(z,190,105),-.25+.9*step(z,170,105))
  k=(np.exp(-np.maximum(np.abs(z-338)-4,0)/7)+np.exp(-np.maximum(1010-z,0)/9))*sat(.5+.5*q.film);c=mix(c,.65*sat(k),(70,60,46));r=r+.15*sat(k);k=step(z,300,110)*sat(.35+.6*q.film);c=mix(c,.42*k,(96,86,70));r=r+.12*k
  t=step(np.abs(z-(720 if k0=='leg0' else 860 if k0=='leg2' else -99)),17,15.5)*sat(.6+.4*q.cloud);c=mix(c,.4*t,(150,134,100));r=r+.2*t;k=ga(np.abs(z-(720 if k0=='leg0' else 860 if k0=='leg2' else -99))-16,1.);c=mix(c,.55*k,(88,76,58)) # glue where a tag was taped on
 else:c,r,m,h=chipped(p,q,c,r,m,h,1.1*p.crest*(.5+.4*q.cloud),.1)
 return (lambda a:(a[0],sat(a[1]),sat(a[2]),a[3],a[4]))(dirt(p,q,c,r,m,h,s))
def offwhite(p,w):
 k0=p.key.split('/')[0];c,r,m,h,s=paintc(p,w,(24,72,158) if k0.startswith(('rail','low_rail')) else (178,179,175));x,y,z=p.x,p.y,p.z
 if not w:return c,r,m,h,s
 q=soil(p);far=cl(p,.5,81);f2=cl(p,1.3,22);c=c*(1+.025*q.cloud+.03*far)[...,None];ye=sat(.35+.35*far+.4*step(y,100,300));c=c*(1-ye[...,None]*np.array([.012,.045,.13],'f'))
 al=np.where(np.abs(p.N[...,1])>.6,x,y);hit=ga(x-150,120)*step(y,-300,-314) if k0=='rail1' else 0*x
 k=arcs(p,al,z-(1084 if z.mean()>800 else 406),9,70,440,22,(10,130),(.5,1.8),.03);c=mix(c,.62*k,(74,72,68));r=r+.05*k
 upe=step(p.N[...,2],.2,.8);c,r,m,h=chipped(p,q,c,r,m,h,1.35*p.crest*(.5+.45*q.cloud)+.45*upe*sat(.3+.6*f2)+.7*hit*sat(.4+.5*f2),-.2)
 k=sat(p.crease*.8)*sat(.4+.6*q.film);c=mix(c,.5*k,(92,82,64));return (lambda a:(a[0],sat(a[1]),sat(a[2]),a[3],a[4]))(dirt(p,q,c,r,m,h,s))
def grip(p,w):
 "Moulded black bar: palms polish the middle, grey skin of dirt toward the ends, mould line below."
 c,r,m,h,s=plastic(p,w,(34,34,38),.50,relief=9.);y,z=p.y,p.z;ml=ga(p.x-np.sign(p.x.mean())*535.5,.6)*(p.N[...,2]<-.5);h=h+.12*ml
 if w:
  q=soil(p);f=cl(p,1.1,33);k=ga(y,105)*sat(.6+.4*f)*sat(p.N[...,2]+.5);r=r-.17*k;s=s*(1-.7*k)[...,None];c=mix(c,.18*k,(66,66,70));k=ga(np.abs(y)-140,38)*sat(.4+.7*q.film);c=mix(c,.45*k,(94,90,80));r=r+.12*k;k=sat(p.crest*(.5+.6*q.cloud));c=mix(c,.45*k,(108,108,110));g=np.random.default_rng(p.seed+5)
  for _ in range(16):y0,z0,l,b=g.uniform(-185,185),g.uniform(1070,1099),g.uniform(4,26),g.uniform(.5,1.8);t=ga(z-z0-.3*(y-y0)*g.normal(),b)*step(np.abs(y-y0),l/2,l*.3);c=mix(c,.6*t,(142,148,148));h=h-.05*t;r=r+.1*t
 return c,sat(r),m,h,s
def rod(p,w):
 c,r,m,h,s=plastic(p,w,(80,113,121),.46,relief=4.)
 if w:q=soil(p);f=cl(p,1.3,22);bd=ga(np.abs(p.x)-470,28)*sat(p.N[...,2]+.6);c,r,m,h=chipped(p,q,c,r,m,h,1.0*p.crest*(.5+.4*q.cloud)+.62*bd*sat(.4+.6*f),.1,3.,(120,118,112));k=sat(p.N[...,2])*sat(.3+.5*q.film);c=mix(c,.35*k,(104,96,83));r=r+.1*k
 return c,sat(r),sat(m),h,s
def black(p,w):
 c,r,m,h,s=plastic(p,w,(40,40,39),.52,relief=7.)
 if w:q=soil(p);k=sat(p.N[...,2])*sat(.5+.5*q.film);c=mix(c,.42*k,(114,105,91));k=sat(p.crest*(.8+.5*q.cloud));c=mix(c,.5*k,(120,117,110))
 return c,sat(r),m,h,s
def zinc(p,w):
 c,r,m,h,s=metal(p,w,(154,154,149),'Metal041A',5.,2.2,.40,.06,.5,1.2,.8)
 if w and p.z.mean()<120:
  q=soil(p);k=sat(.25+.5*q.film);c=mix(c,.35*k,(92,84,71));m=m*(1-.4*k);r=r+.14*k
  if p.key.startswith('race'):k=ga(p.z-92,2.4)*sat(.6+.5*q.cloud);c=mix(c,.85*k,(38,33,27));m=m*(1-.7*k)
 return c,sat(r),sat(m),h,s
def tread(p,w):
 "Black tire on a paler hub, hair wound round the axle."
 i=int(np.argmin([np.hypot(p.x.mean()-a,p.y.mean()-b) for a,b in LEG]));X,Y=LEG[i];t=np.radians(TURN[i]);u=(p.x-X)*np.cos(t)+(p.y-Y)*np.sin(t)+24;R=np.hypot(u,p.z-40);hb=step(R,27.6,26.8);c,r,m,h,s=rubberlike(p,w,(40,40,43),1.1);c2,r2,m2,h2,s2=plastic(p,w,(120,128,131),.5,relief=8.);c=c*(1-hb[...,None])+c2*hb[...,None];r=r*(1-hb)+r2*hb;h=h*(1-hb)+h2*hb-.12*ga(R-27.2,.7);s=s*(1-hb[...,None])+s2*hb[...,None];T=step(R,38,39.4)
 if w:
  q=soil(p);f=cl(p,.9,21);k=T*sat(.55+.4*f);c=mix(c,.48*k,(74,69,61));r=r+.05*k;k=step(R,21,11)*sat(.65+.4*q.cloud);b=n(cv.GaussianBlur(np.random.default_rng(4).standard_normal(p.shape,dtype='f'),(0,0),sigmaX=max(.4,.3*p.s),sigmaY=max(.5,3*p.s)));c=mix(c,.7*k,(72,65,56));c=mix(c,.5*k*sat(b),(128,121,108));r=r+.2*k;h=h+.08*k*b;k=hb*sat(.3+.5*q.film);c=mix(c,.4*k,(98,91,78));k=arcs(p,p.z*3,u*3,5,14,120,120,(20,90),(1.,3.),1.)*(1-hb)*(1-T);c=mix(c,.6*k,(40,40,39))
 return c,sat(r),m,h,s
def name(p,w):
 k=24;W_,H_=52,15;im=Image.new('RGB',(W_*k,H_*k),(28,52,96));d=ImageDraw.Draw(im);d.rounded_rectangle((.7*k,.7*k,(W_-.7)*k,(H_-.7)*k),1.2*k,outline=(196,196,188),width=int(.35*k));lg=Image.open(LB.parent/'cut/rhombus.png').convert('RGBA');a=lg.getchannel('A');a=a.crop(a.getbbox());hh=int(10.6*k);ww=int(a.width*hh/a.height);a=a.resize((ww,hh),Image.LANCZOS);im.paste(Image.new('RGB',a.size,(204,203,194)),(int(3.4*k),int((H_*k-hh)/2)),a);d.text((3.4*k+ww+(W_*k-3.4*k-ww)/2-1.*k,H_*k/2),'RHOMBUS',font=font('arialbd.ttf',int(6.2*k)),fill=(204,203,194),anchor='mm')
 return paperlike(p,im,w,(150,149,143),.32)
if __name__=='__main__':run(globals())
