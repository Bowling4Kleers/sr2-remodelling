"""python -X utf8 paint.py [sheet names] [clean] [worn]. Accordion partition: linen-embossed vinyl, aluminium posts, satin chrome pull. Each bay (A03, A04, A05) gets its own stains and scuffs."""
from pathlib import Path
_s=(Path.cwd().parents[1]/'PartitionTrack/R1/paint.py').read_text(encoding='utf8');exec(compile(_s[:_s.rindex('run(globals())')],'track_paint.py','exec'))
BAY={'PartitionA03':0,'PartitionA04':1,'PartitionA05':2}[Path.cwd().parent.name];SHIFT=(-759.,578.,352.)[BAY];X0=-1217.+SHIFT
def stamp(p,im,W,H,u=None,v=None):
 "Printed picture W x H mm laid on a flat piece, sampled softly."
 a=np.asarray(im).astype('f');f=min(1.,p.s*1.6*W/a.shape[1]);a=cv.resize(a,None,fx=f,fy=f,interpolation=cv.INTER_AREA);u=p.u if u is None else u;v=p.v if v is None else v;return cv.remap(a,np.float32(u/W*a.shape[1]-.5),np.float32((1-v/H)*a.shape[0]-.5),cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
def reach(p,x0,z0,rx,rz):return np.exp(-((p.x-x0)/rx)**2-((p.z-z0)/rz)**2)
def vinyl(p,w):
 "Heavy wall vinyl with a coarse linen emboss, pale grey white; folds rubbed smooth, foot end mopped for years."
 p.seed+=977*BAY;p.sseed+=977*BAY;s_=-1 if p.key.startswith('skin0') else 1
 a=n(p.S('Fabric032','Color',6.5,1));b=n(p.S('Leather032','Roughness',3.,2));c=full(p,(197,203,199))*(1+.030*a+.012*b)[...,None];r=.56+.04*b;m=np.zeros(p.shape,'f');h=.5+.016*a
 s=p.slope('Fabric032',6.5,20.,1)+.6*p.slope('Leather032',3.,11.,2);out=sat((np.abs(p.y)-33)/7);inn=sat((20-np.abs(p.y))/9)
 sag=.05*np.sin(p.x*.011+1.3*BAY+s_)*np.exp(-((p.z-2360)/160)**2);h=h+sag # slack between the trolleys
 e=p.z-12;hem=ga(e-26,1.3);h=h-.14*hem+.05*step(e,26,23);st=hem*(np.sin(p.x*1.9)>-.1);c=c*(1-.10*hem)[...,None];c=mix(c,.35*st,(150,148,138));hem=ga(p.z-2322,1.1);st=hem*(np.sin(p.x*1.9)>-.1);h=h-.10*hem;c=c*(1-.08*hem)[...,None];c=mix(c,.3*st,(150,148,138)) # turned hem with its stitches; the row that holds the sweep strip
 if s_>0:k=ga(p.x-SHIFT-337,1.2);c=c*(1-.28*k)[...,None];h=h-.12*k;h=h+.03*step(p.x-SHIFT,337,343)*step(p.x-SHIFT,372,364) # butt seam between two rolls
 for x_,y_ in((-1005,1705),(-829,1705),(-652,1705)): # pairs of press studs, as photographed
  for dz in(0,17):q_=np.hypot(p.x-SHIFT-x_,p.z-y_-dz);k=step(q_,5.2,4.);c=mix(c,.85*k,(206,206,198));h=h+.10*k;c=mix(c,.4*ga(q_-5.4,1.),(120,114,100))
 if not w:return under(p,c,r,m,h,s)
 q=soil(p);f=far(p,.4,31);g2=far(p,.13,32);c=c*(1+.010*q.cloud+.009*f+.008*g2)[...,None];r=r+.045*np.clip(f,-1.6,1.6)+.05*np.clip(g2,-1.6,1.6)+.05*step(p.z,420,60) # wiped smooth in places, dull where cleaner dried
 ye=sat(.16+.05*g2+.04*f+.10*step(p.z,1200,2300));c=c*(1-ye[...,None]*np.array([.018,.05,.15],'f')) # yellowed, more toward the top
 k=inn*sat(.55+.30*q.film+.08*f);c=mix(c,.36*k,(126,125,119));r=r+.08*k # dust and soot lying in the inner folds
 k=out*sat(.55+.25*q.cloud);c=mix(c,.30*k,(210,213,208));r=r-.12*k;s=s*(1-.30*k)[...,None] # emboss polished flat on the outer folds
 k=out*step(spots(p,41,7,.10),0,.4)*sat(.6+.5*f);c=mix(c,.22*k,(132,129,120));h=h-.03*k
 g=np.random.default_rng(50+BAY*7+(s_>0))
 # hands: the first folds behind the pull, waist to shoulder
 k=reach(p,X0+150,1190,170,240)*sat(.45+.45*q.film+.35*f)*(.55+.45*out);c=mix(c,.24*k,(124,116,102));r=r-.06*k
 for _ in range(7):
  x,z=X0+g.uniform(60,430),g.uniform(950,1500);d=np.exp(-(((p.x-x)/g.uniform(16,34))**2+((p.z-z)/g.uniform(34,70))**2))*sat(.35+.7*q.film);c=mix(c,.17*d,(118,110,96))
 # shoes, mop and wheels along the foot
 k=step(p.z,175+30*f,40)*sat(.42+.45*q.film+.25*f);c=mix(c,.30*k,(116,112,103));r=r+.06*k
 t=ga(p.z-(96+7*f+3*np.sin(p.x*.02)),3.2)*sat(.5+.5*q.cloud);c=mix(c,.20*t,(124,117,103))
 for _ in range(34):
  x,z,L=g.uniform(X0,930),abs(g.normal(0,75))+24,g.uniform(18,110);u=(p.x-x)*np.cos(.12)+(p.z-z)*np.sin(g.normal(0,.25));k=ga(p.z-z-.0012*(p.x-x)**2-g.normal(0,.1)*(p.x-x),g.uniform(1.2,3.6))*step(np.abs(u),L*.5,L*.2)*sat(.35+.8*q.film);c=mix(c,.72*k,(50,48,46));r=r-.08*k
 # bed rails and trolleys: dark level rubs only where the folds stand out
 for zc,cn in((930,7),(742,9),(1015,5),(560,5)):
  for _ in range(cn):
   x,z,L=g.uniform(X0+250,900),zc+g.normal(0,14),g.uniform(120,620);k=ga(p.z-z-g.normal(0,.012)*(p.x-x),g.uniform(1.4,4.))*step(np.abs(p.x-x),L*.5,L*.42)*sat(out*1.4-.2)*sat(.35+.75*q.film);c=mix(c,.70*k,(74,71,67));r=r-.07*k
 # drops of iodine that ran, wiped once
 xi=X0+(560,820,1090)[BAY]
 if s_==(-1,1,-1)[BAY]:
  for dx,z,L,R in((0,630,150,7),(26,618,92,5.5),(-34,652,66,4.6),(64,600,34,3.4)):
   d=np.hypot(p.x-xi-dx,p.z-z);k=step(d+.8*f,R,R-2.4)+ga(p.x-xi-dx-1.2*np.sin(p.z*.05),1.9)*step(p.z,z,z-3)*step(p.z,z-L-6,z-L+8);k=sat(k)*(.72+.28*sat(p.z*0+q.cloud));c=mix(c,.40*k,(138,92,56));r=r-.05*k
  k=np.exp(-((p.x-xi-60)/95)**2-((p.z-628-.10*(p.x-xi))/20)**2)*sat(.3+.7*q.film);c=mix(c,.10*k,(160,132,104))
 # brown water from the ceiling, down the inner folds
 for _ in range(4):
  x,L=g.uniform(X0+300,880),g.uniform(260,900);k=ga(p.x-x-4*np.sin(p.z*.006+x),5.+2*f)*np.exp(-np.maximum(2392-p.z,0)/L)*sat(.45+.5*q.cloud);c=mix(c,.09*k,(148,136,114))
 # a split mended with white cloth tape
 xt,zt=X0+(1390,640,1010)[BAY],(860,1130,700)[BAY]
 if s_==(1,-1,1)[BAY]:
  d=np.maximum(np.abs((p.x-xt)*.998+(p.z-zt)*.05)-21,np.abs((p.z-zt)-.05*(p.x-xt))-105)+1.1*far(p,5.,9);k=step(d,1.,-1.);tn=n(p.S('Fabric030','Color',5,5));c=mix(c,.94*k,(196,194,184));c=c*(1+.03*tn*k)[...,None];h=h+.05*k;r=r*(1-k)+.8*k;c=mix(c,.55*k*sat(.15+.6*q.film),(128,118,98));c=mix(c,.6*ga(d,2.2)*sat(.4+.5*q.film),(92,84,70))
 k=q.scr*sat(.3+.6*q.cloud);c=mix(c,.25*k,(212,210,200));h=h-.02*k
 for _ in range(5): # stiff vinyl cracks on worn folds
  x,z=g.uniform(X0+200,900),g.uniform(300,2100);k=out*ga(p.z-z-2*np.sin(p.x*.4),.8)*step(np.abs(p.x-x),26,10);c=mix(c,.6*k,(84,76,62));h=h-.08*k
 q.dust=q.dust*.5;return under(p,*dirt(p,q,c,sat(r),m,h,s))
def under(p,c,r,m,h,s):
 "What lies on the skin near by, sweep strip and clamp strips, is only its colour far away."
 k=step(p.x-SHIFT,-1187.,-1189.);c=mix(c,k,(196,197,195));r=r*(1-k)+.4*k;k=step(p.z,2350.,2352.5);return mix(c,k,(44,44,42)),r*(1-k)+.68*k,m,h,s
def inside(p,w):
 "Dark hollow between the skins; the lowest hinge row and rods show faintly."
 c=full(p,(38,37,35));u=(p.x-SHIFT)/123.;k=step(np.abs((u%1)-.5),.40,.36)*step(np.abs(p.y),30,26);c=mix(c,.55*k,(92,91,87));e=np.hypot(((u%1)-.5)*123,p.y);c=mix(c,.7*step(e,6,4.5),(24,23,22));c=mix(c,.5*sat(.3+.6*far(p,2.,3)),(70,65,57));m=.4*k;return c,np.full(p.shape,.8,'f'),m,np.full(p.shape,.5,'f')+.05*k,p.slope('Metal041A',4,2.,3)
def sweep(p,w):
 "Three thin layers of soft black vinyl, whitened where they brush the track."
 a=n(p.S('Rubber004','Roughness',4,3));z=p.z;c=full(p,(40,40,39))*(1+.05*a)[...,None];r=.62+.05*a;h=.5+.01*a
 for z_ in(2371,2386):k=ga(z-z_-1.5*np.sin(p.x*.02+z_),1.);c=c*(1-.35*k)[...,None];h=h-.07*k+.04*ga(z-z_-3,2)
 if w:q=soil(p);k=step(z,2392,2400)*sat(.5+.5*q.film)+.5*q.scr*sat(.4+.5*q.cloud);c=mix(c,.42*sat(k),(150,147,138));r=r+.15*sat(k);k=sat(.35+.5*q.film)*step(z,2362,2353);c=mix(c,.5*k,(108,101,88))
 return c,sat(r),np.zeros(p.shape,'f'),h,p.slope('Rubber004',4,6.,3)
def alu(p,w):
 "Satin aluminium, lines along the length; handled near the pull, knocked at bed height."
 c,r,m,h,s=metal(p,w,(198,199,197),'Metal041A',4.,2.0,.36,.03,.12,.0,.8);k0=p.key.split('/')[0]
 if k0=='lead':
  for i in range(8):d=np.hypot(p.x-X0-12.5,p.z-1880-60*i)*(np.abs(p.N[...,1])>.7)+99*(np.abs(p.N[...,1])<=.7);k=step(d,4.9,4.1);c=mix(c,.92*k,(18,18,18));m=m*(1-k);h=h-.12*k;r=r+.3*k # air holes
 if not w:return c,r,m,h,s
 q=soil(p);f=far(p,.5,8);g=np.random.default_rng(71+BAY);k=np.exp(-((p.z-1200)/190)**2)*sat(.35+.5*q.hand+.3*f)*(p.x<X0+30);r=r+.16*k;c=mix(c,.16*k,(120,112,98))
 side=(p.N[...,1]*np.sign(p.y+.01)>.7)|(p.N[...,0]<-.7)
 for _ in range(26):x,z,L=g.uniform(-22,22),g.uniform(20,1900)**1.0,g.uniform(25,220);t=np.where(np.abs(p.N[...,1])>.7,p.x-X0-19,p.y);k=ga(t-x-.004*(p.z-z),.55)*step(np.abs(p.z-z),L*.5,L*.2)*side*sat(.4+.6*q.cloud);c=mix(c,.6*k,(206,206,202));r=r-.05*k;h=h-.05*k
 for z in(560,610,688,744):z=z+g.normal(0,14);k=np.exp(-((p.z-z)/7)**2)*sat(p.crest*2);h=h-.35*k;c=mix(c,.5*k,(98,95,90)) # dents at bed height
 for z in(1478,1512):k=step(np.maximum(np.abs(p.z-z)-9.5,np.abs(p.x-X0-20)-17)+1.*far(p,5.,7),.7,-.7)*(p.N[...,1]<-.7);c=mix(c,.5*k*sat(.4+.5*q.film),(138,130,110));r=r+.25*k;m=m*(1-.6*k) # tape left behind
 k=step(p.z,140,14)*sat(.4+.5*q.film);c=mix(c,.55*k,(96,88,74));r=r+.15*k;m=m*(1-.5*k);k=sat(1.2*p.crease)*sat(.5+.5*q.film);c=mix(c,.65*k,(46,42,36));m=m*(1-.6*k)
 q.grime=q.grime*.25;q.dust=q.dust*.4;return dirt(p,q,c,sat(r),m,h,s) # metal() has laid the first dirt already
def chrome(p,w):
 "Satin chromed zinc, warm metal showing on the gripped side."
 c,r,m,h,s=metal(p,w,(202,203,201),'Metal009',5.,1.2,.24,.03,.10,.0,.5)
 if w:q=soil(p);k=sat(np.abs(p.y)-64)*0+step(np.abs(p.y),60,72)*sat(.35+.5*q.cloud+.4*p.crest)*(p.key.startswith('pull_grip'));c=mix(c,.22*k,(172,158,130));r=r+.08*k;k=sat(1.4*sat(.85-p.ao)+p.crease)*sat(.4+.6*q.film);c=mix(c,.7*k,(52,46,38));r=r+.25*k;m=m*(1-.6*k);k=q.scr*sat(.4+.5*q.cloud);c=mix(c,.4*k,(212,212,208))
 return c,sat(r),m,h,s
def seal(p,w):
 a=n(p.S('Rubber004','Roughness',5,4));c=full(p,(98,99,97))*(1+.05*a)[...,None];r=.66+.04*a;h=.5+.01*a
 if w:q=soil(p);k=sat(.3+.5*q.film+.3*q.cloud);c=mix(c,.35*k,(74,69,60));t=step(np.abs(p.z-(74+30*BAY))-30+4*far(p,3.,5),2,-2);c=mix(c,.8*t,(36,34,31));h=h-.3*t;k=step(p.z,120,20)*sat(.4+.5*q.film);c=mix(c,.5*k,(84,76,62)) # torn near the floor
 return c,sat(r),np.zeros(p.shape,'f'),h,p.slope('Rubber004',5,6.,4)
def nylon(p,w):
 c=full(p,(196,194,184));R=np.hypot(p.x-np.round((p.x-X0-9)/24)*24-X0-9,p.z-2413.4);c=mix(c,step(R,4.2,3.4),(60,59,57));return mix(c,.3*np.ones(p.shape,'f')*(1 if w else 0),(120,112,98)),np.full(p.shape,.5,'f'),np.zeros(p.shape,'f'),np.full(p.shape,.5,'f'),p.slope('Plastic010',4,2.,4)
def foil(p,w):
 "Maker's foil: grey letters on silver, reading upward."
 k=30;W,H=40.,16.;im=Image.new('RGB',(int(W*k),int(H*k)),(172,172,168));d=ImageDraw.Draw(im);ink=(44,46,50);a=Image.open(BR/'wordmark.png').getchannel('A');a=a.crop(a.getbbox());hh=int(6.4*k);a=a.resize((int(a.width*hh/a.height),hh),Image.LANCZOS)
 F_=ImageFont.truetype(FONT+'arialbd.ttf',int(5.2*k));tw=d.textlength('800M',font=F_);x0=int((W*k-a.width-tw-2.4*k)/2);im.paste(Image.new('RGB',a.size,ink),(x0,int(2.6*k)),a);d.text((x0+a.width+2.4*k,5.9*k),'800M',font=F_,fill=ink,anchor='lm')
 d.text((W*k/2,12.4*k),'FOLDING PARTITION',font=ImageFont.truetype(FONT+'arial.ttf',int(2.7*k)),fill=ink,anchor='mm');d.rectangle((k*.7,k*.7,(W-.7)*k,(H-.7)*k),outline=ink,width=10)
 u=p.z-(1650-W/2);v=(X0+13.4+H/2)-p.x;face=p.N[...,1]<-.6;t=stamp(p,im,W,H,np.float32(u),np.float32(H-(H-v)));g=(1-t.mean(-1)/172.);c,r,m,h,s=metal(p,w,(172,172,168),'Metal009',6.,1.,.34,.05,.3,.0,.6);c=mix(c,.92*sat(g*1.35)*face,ink);m=m*(1-.7*sat(g)*face)
 if w:q=soil(p);e=np.minimum(np.minimum(u,W-u),np.minimum(v,H-v));k_=ga(np.maximum(e,0),1.4)*sat(.4+q.film);c=mix(c,.6*k_,(64,56,44));k_=sat(q.scr*1.3)*sat(.4+.5*q.cloud);c=mix(c,.45*k_,(208,206,198));t_=step(np.hypot(u-W,v-H),4.,2.8);c=mix(c,.7*t_,(120,116,106));h=h+.05*t_;c=mix(c,.25*sat(q.film),(106,98,82))
 return c,sat(r),m,h,s
run(globals())
