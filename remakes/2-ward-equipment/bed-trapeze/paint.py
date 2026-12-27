"""python -X utf8 paint.py [sheet names] [clean] [worn]. Bed trapeze: cream enamel, weld beads, zinc, chain wire, grey rubber, cast wing knob, two stickers."""
import sys;from pathlib import Path
sys.path.insert(0,str(Path.cwd().parents[2]/'Office/Kit'))
from painter import *
BR=Path.cwd().parents[2]/'Office/Brand';font=lambda f,s:ImageFont.truetype(FONT+f,s)
ga=lambda a,b:np.exp(-(a/b)**2)
def full(p,c):return np.broadcast_to(np.array(c,'f'),(*p.shape,3)).copy()
def spots(p,seed,mm,cover):
 g=np.random.default_rng(p.seed+seed);a=n(cv.GaussianBlur(g.standard_normal(p.shape,dtype='f'),(0,0),max(.5,mm*p.s*.35)))+.35*n(cv.GaussianBlur(g.standard_normal(p.shape,dtype='f'),(0,0),max(.5,mm*p.s*.1)));return a-np.quantile(a[::7,::7],1-cover) if a.size>400 else a-9
def chips(p,q,c,r,m,h,bias,mm=3.4,rusty=.5):
 "Paint broken off: grey primer rim, bare steel, brown where water stood, stain around it."
 ch=step(bias+.32*spots(p,11,mm,.5)-.95,0,.09);deep=step(spots(p,12,mm*.7,.6),-.2,.5)*ch;ru=step(spots(p,14,mm,.4)+rusty-.5,0,.5)*deep
 t=full(p,(150,150,146));t=mix(t,deep,(112,108,102));t=mix(t,ru,(106,62,36));c=c*(1-ch[...,None])+t*ch[...,None];r=r*(1-ch)+.6*ch;m=m+.6*ch*deep*(1-ru);h=h-.10*ch
 halo=sat(cv.GaussianBlur(ru,(0,0),2.4*p.s)*1.8-ch);return mix(c,.5*halo,(132,88,54)),r+.1*halo,m,h
PX,PY=1426.5,466.;SX,SY=-.70711,-.70711
def along_boom(p):return (p.x-PX)*SX+(p.y-PY)*SY
def cream(p,w):
 "Baked cream-grey enamel over steel."
 a=n(p.S('PaintedMetal012','Roughness',4,61));c=full(p,(186,183,168))*(1+.014*a+.012*n(p.S('SurfaceImperfections008',k=.8,i=6)))[...,None];r=.34+.035*a;m=np.zeros(p.shape,'f');h=.5+.012*a;s=.75*p.slope('Plastic010',4,7.,64);k0=p.key.split('/')[0];big=n(p.S('SurfaceImperfections008',k=.35,i=81))
 if k0=='lower':ang=np.arctan2(p.y-PY,p.x-PX);h=h+.05*ga(np.angle(np.exp(1j*(ang-.4)))*16,1.) # seam of the welded tube
 if not w:return c,r,m,h,s
 q=soil(p);up=sat(p.N[...,2]);c=c*(1+.035*q.cloud+.035*big)[...,None]*np.array([1.,.985,.94],'f');bias=1.2*p.crest*(.25+.45*q.cloud+.35*step(big,0,1.3))-.06;bare=np.zeros(p.shape,'f')
 k=sat(1.2*p.crease+1.2*sat(.9-p.ao)*(.4+.6*q.film)+.22*q.film);c=mix(c,.55*k,(104,90,68));r=r+.12*k
 g=sat(p.S('Scratches003',k=2.4,i=66)*1.5)*sat(.25+.5*q.cloud);c=mix(c,.4*g,(140,134,118));h=h-.03*g
 S=along_boom(p)
 if k0=='grip':
  z0=float(p.z.min()) if p.z.size else 0;lo=step(p.z,GZ+34,GZ+12);hold=lo*step(np.abs(S-HOOKS),88,40)*sat(.42+.55*q.cloud+.5*q.film+.35*big);c=mix(c,.6*sat(lo*1.1)*sat(.4+q.hand),(110,92,66));r=r-.10*lo
  bare=np.maximum(bare,step(hold,.5,.78)) # hands have worn the lower bar down to the steel
  side=.45*step(p.z,GZ+130,GZ+60)*sat(.2+.7*q.film)*(1-lo);c=mix(c,.5*side,(126,110,84))
 if k0=='crossbar':k=sat(.3+.6*q.film+.4*q.cloud);c=mix(c,.4*k,(118,100,74));bare=np.maximum(bare,step(k*step(p.N[...,2],-.3,.5),.72,1.))
 if k0=='eye':bare=np.maximum(bare,step(p.crest+.25*q.cloud,.35,.7))
 if k0=='upper':
  slide=step(np.abs(S-745),66,40)*sat(.35+.7*q.film+.3*q.cloud);streak=n(cv.GaussianBlur(np.random.default_rng(p.seed+4).standard_normal(p.shape,dtype='f'),(0,0),1.2*p.s));bare=np.maximum(bare,step(slide*(p.z>1990)*sat(.55+.45*streak),.52,.85));c=mix(c,.4*slide*(p.z>1990),(120,112,96)) # track of the carriage
  for s0 in(742,771,803):k=ga(S-s0-1.5*np.sin(p.z*.3),.9)*(p.z>1990)*sat(.3+q.film);c=mix(c,.75*k,(60,55,48));h=h-.05*k
  dust=step(up,.35,.95)*(p.z>1500)*sat(.35+.45*q.film+.25*big);c=mix(c,.5*dust,(138,131,117));r=r+.3*dust
 if k0=='brace':dust=step(up,.2,.9)*sat(.4+.45*q.film);c=mix(c,.5*dust,(136,129,115));r=r+.3*dust
 if k0=='lower':
  for z0 in(1188,1203,1118,1131,1057):k=ga(p.z-z0-1.2*np.sin(3*np.arctan2(p.y-PY,p.x-PX)),.8)*sat(.25+.6*q.film+.3*q.cloud);c=mix(c,.7*k,(74,68,58));h=h-.05*k
  k=step(np.abs(p.z-1290),26,8)*sat(.1+.6*q.film);bare=np.maximum(bare,step(k*sat(.5+.5*n(p.S('Scratches002',k=2,i=4))),.5,.8));lo=step(p.z,1010,986);bias=bias+.45*lo
 if k0=='flare':bias=bias+.42*step(p.z,1378,1369)+.25*step(p.z,1452,1462)
 if 'plate' in k0:
  sg=np.sign(PY-p.y);wn=np.hypot(np.abs(p.y-PY)-85,p.z-(1258 if k0[0]=='u' else 1110));k=ga(wn-13,4.5)*(p.N[...,0]<-.5)*sat(.35+.7*q.film);bare=np.maximum(bare,.8*step(k,.5,.9));c=mix(c,.5*ga(wn-16,6)*sat(.3+q.film),(128,100,66)) # ring rubbed by the wing nut
  t=PY-85-p.y if False else np.minimum(np.abs(p.y-PY+85),np.abs(p.y-PY-85));dr=ga(t-1.4*np.sin(p.z/7.),2.4)*step(p.z,(1246 if k0[0]=='u' else 1098),(1238 if k0[0]=='u' else 1090))*(p.N[...,0]<-.5)*sat(.3+.6*big);c=mix(c,.5*dr,(140,98,58));r=r+.1*dr # rust water below the nuts
  if k0[0]=='u':
   u=(PY-p.y)+66;v=p.z-1219;K=14;im=Image.new('L',(46*K,26*K),0);ImageDraw.Draw(im).text((23*K,13*K),'BED 2',font=font('segoepr.ttf',int(11*K)),fill=255,anchor='mm');t_=np.asarray(im.rotate(3)).astype('f')/255;t_=cv.remap(t_,np.float32((u+23)*K),np.float32((13-v)*K),cv.INTER_LINEAR,borderValue=0)*(p.N[...,0]<-.5);c=mix(c,.88*t_*sat(.8+.35*q.film),(38,40,52)) # marker pen
 if k0.startswith('knuckle') or 'knuckle' in k0:c=mix(c,.5*sat(.3+q.film),(112,88,58))
 if k0 in('carriage',):bias=bias+.18*step(p.z,1962,1948)
 c,r,m,h=chips(p,q,c,r,m,h,bias,3.4,.5)
 bare=sat(bare)*(1-m);st=n(p.S('Metal041A','Color',5,62));rim=sat(cv.GaussianBlur(np.float32(bare),(0,0),max(.6,.9*p.s))*1.7-1.35*bare);c=mix(c,.75*rim,(118,84,54));c=c*(1-bare[...,None])+np.array((150,147,140),'f')*(1+.05*st)[...,None]*bare[...,None];m=m+.85*bare;r=r*(1-bare)+(.33+.05*st)*bare;h=h-.06*bare
 q.dust=q.dust*.8;return dirt(p,q,c,r,m,h,s)
def weld(p,w):
 "Weld bead under the enamel: ripples, some paint cracked off."
 c,r,m,h,s=cream(p,0);t=p.v if p.t['h']>p.t['w'] else p.u;h=h+.05*np.sin(t*2*np.pi/2.3)
 if w:q=soil(p);k=sat(.35+.5*q.film+.4*q.cloud);c=mix(c,.5*k,(118,98,70));c,r,m,h=chips(p,q,c,r,m,h,.35+.3*q.cloud,2.4,.8);return dirt(p,q,c,r,m,h,s)
 return c,r,m,h,s
def wire(p,w):
 "Bright zinc chain wire, dark and polished where the links rub, white bloom inside the bends."
 c,r,m,h,s=metal(p,w,(208,208,205),'Metal041A',6.,2.,.33,.05,.3,.12,.7)
 if w:
  q=soil(p);k=sat(.7*sat(.7-p.ao)+.35*p.crease+.15*q.film);c=mix(c,.5*k,(74,68,58));r=r+.16*k;b=step(spots(p,5,2.,.2),0,.5)*(1-k);c=mix(c,.25*b,(204,203,197));m=m*(1-.12*b);r=r+.13*b;ru=step(spots(p,9,2.6,.12),0,.5);c=mix(c,.4*ru,(122,86,56));m=m*(1-.35*ru);r=r+.15*ru
 return c,r,m,h,s
def zinc(p,w):
 c,r,m,h,s=metal(p,w,(192,192,188),'Metal041A',5.,2.4,.30,.06,.35,.3,.6)
 if w:k=step(spots(p,5,2.4,.18),0,.5);c=mix(c,.25*k,(204,203,197));r=r+.13*k;m=m*(1-.12*k)
 return c,r,m,h,s
def rubber(p,w):
 a=n(p.S('Rubber004','Roughness',4,3));c=full(p,(106,105,101))*(1+.04*a)[...,None];r=.52+.05*a;m=np.zeros(p.shape,'f');h=np.full(p.shape,.5,'f')+.006*a;s=.5*p.slope('Rubber004',5,8,4)
 if not w:return c,r,m,h,s
 q=soil(p);k=sat(.35*q.film+.7*p.crease+1.1*sat(.9-p.ao)+q.scr*.8);c=mix(c,.5*k,(66,60,51));e=sat(p.crest*(.5+.6*q.cloud));c=mix(c,.5*e,(150,147,139));cr=step(n(p.S('Scratches005',k=3,i=6)),1.1,2.2)*sat(.3+p.crest);c=mix(c,.3*cr,(60,57,52));h=h-.04*cr
 if p.key.startswith('cap'):S=along_boom(p);an=np.arctan2(p.z-2028,(p.x-PX)*-SY+(p.y-PY)*SX);d=np.angle(np.exp(1j*(an-1.1)))*18-.12*(S-912);k=ga(d,.4)*step(S,905,902)*step(S,886,889);c=mix(c,.9*k,(34,32,29));h=h-.35*k;pl=step(S,936,940)*sat(.3+.7*q.film);c=mix(c,.55*pl,(176,172,162)) # split in the rim; plaster on the end
 return dirt(p,q,c,r,m,h,s)
def alu(p,w):
 c,r,m,h,s=metal(p,w,(198,198,195),'Metal027',6.,3.,.31,.05,.5,.0,.4)
 if w:q=soil(p);k=sat(p.crest*(.5+.6*q.cloud));c=mix(c,.5*k,(196,195,190));r=r-.12*k
 return c,r,m,h,s
def paperlabel(p,w,im,W,H,wear):
 t=np.asarray(im).astype('f');k=im.width/W;u=np.clip(p.u,0,W);v=np.clip(p.v,0,H);f=min(1.,p.s*1.6/k);t=cv.resize(t,None,fx=f,fy=f,interpolation=cv.INTER_AREA);c=cv.remap(t,np.float32(u/W*t.shape[1]-.5),np.float32(v/H*t.shape[0]-.5),cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE);z=np.zeros(p.shape,'f');r=z+.27+.02*n(p.S('Fingerprints002','Roughness',3,4) if False else p.S('SurfaceImperfections014',k=4,i=5));h=z+.5;m=z;s=.4*p.slope('Plastic010',6,3.,7)
 if w:
  q=soil(p);e=np.minimum(np.minimum(u,W-u),np.minimum(v,H-v));c=c*(1+.03*q.cloud)[...,None]*np.array([1,.97,.88],'f');c=mix(c,.6*ga(np.maximum(e,0),.8)*sat(.5+q.film),(78,68,52));sc=sat(p.S('Scratches005',k=3,i=12)*1.6)*sat(.35+.6*q.cloud);c=mix(c,.7*sc,(188,182,166));h=h-.04*sc;r=r+.14*sat(.4+q.film)
  g,rr_,_,_,_=cream(p,0);k=step(wear(u,v)+1.3*n(p.S('SurfaceImperfections008',k=7,i=31)),1.,-.6);c=c*(1-k[...,None])+(g*.93+np.array([14,8,-6],'f'))*k[...,None];r=r*(1-k)+.66*k;h=h-.06*k
 return c,sat(r),m,h,s
def load(p,w):
 K=30;im=Image.new('RGB',(28*K,80*K),(214,210,196));d=ImageDraw.Draw(im);d.rectangle((0,0,28*K,17*K),fill=(196,150,34));d.text((14*K,8.6*K),'CAUTION',font=font('arialbd.ttf',int(5.2*K)),fill=(24,24,24),anchor='mm')
 for y,t,f,s_ in((26,'MAX','arialbd.ttf',6.4),(35.4,'250 LB','arialbd.ttf',7.4),(47,'CHECK','arialbd.ttf',5.2),(54,'CLAMPS','arialbd.ttf',5.2),(61,'BEFORE','arialbd.ttf',5.2),(68,'USE','arialbd.ttf',5.2)):d.text((14*K,y*K),t,font=font(f,int(s_*K)),fill=(28,28,28),anchor='mm')
 d.line((3*K,41.4*K,25*K,41.4*K),fill=(28,28,28),width=int(.6*K));d.rectangle((.8*K,17.8*K,27.2*K,79.2*K),outline=(28,28,28),width=int(.45*K))
 return paperlabel(p,w,im,28,80,lambda u,v:np.minimum(np.hypot(u-28,v-80)-9,np.hypot((u-2),(v-60)*.6)-4))
def maker(p,w):
 K=30;im=Image.new('RGB',(20*K,60*K),(40,50,62));a=Image.open(BR/'wordmark.png').getchannel('A');a=a.crop(a.getbbox());ww=int(46*K);hh=int(a.height*ww/a.width);a=a.resize((ww,hh),Image.LANCZOS).rotate(90,expand=True);im.paste(Image.new('RGB',a.size,(204,203,196)),((im.width-a.width)//2,(im.height-a.height)//2),a);ImageDraw.Draw(im).rectangle((.8*K,.8*K,19.2*K,59.2*K),outline=(204,203,196),width=int(.4*K))
 return paperlabel(p,w,im,20,60,lambda u,v:np.hypot((u-19)*1.2,(v-4)*.8)-7)
GZ=1536.;HOOKS=700.
run(globals())
