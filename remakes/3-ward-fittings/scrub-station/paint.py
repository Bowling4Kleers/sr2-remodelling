"""python -X utf8 paint.py [sheet names] [clean] [worn]. Scrub station, every part with its own finish: white laminate panels, satin steel tub, blue grained vinyl guards, dark wood laminate doors, chrome taps, olive sensor plates with a lit red window, brushed steel dispenser, black bolts."""
from math import pi
from pathlib import Path
BASE=True;TOPZ=1510.;PROP='';TAPES={};PULLS=[];DENTS=[]
_s=(Path.cwd().parents[1]/'casework_paint.py').read_text(encoding='utf8');exec(compile(_s,'case_paint','exec'))
TAPX=(-437.,437.);# drains stand under the taps
def solid(p,mm,seed):
 "Even noise placed in space (mm = size of a grain), so a stretched sheet does not smear it."
 from scipy.ndimage import map_coordinates as mc
 g=np.random.default_rng(900+seed).standard_normal((48,48,48)).astype('f');q=[np.broadcast_to(np.asarray(a,'f'),p.shape).ravel()/mm for a in(p.x,p.y,p.z)]
 return mc(g,q,order=1,mode='grid-wrap').reshape(p.shape).astype('f')*1.5
def runs(u,z,seed,W_,n_,ztop,L,b=(1.2,3.5)):
 "Water that ran down and dried: a thin line with a darker rim and a blunt foot."
 g=np.random.default_rng(seed);k=np.zeros(u.shape,'f')
 for _ in range(n_):
  X,l,wd,t,z0=g.uniform(-W_,W_),g.uniform(*L),g.uniform(*b),g.uniform(.35,1.),ztop-g.uniform(0,60);a=g.uniform(0,6);d=u-X-2.2*np.sin(z/37+a)-1.1*np.sin(z/13+2*a)
  if np.abs(d).min()>12:continue
  k=np.maximum(k,t*(ga(np.abs(d)-wd,.7)+.35*step(np.abs(d),wd,wd*.4))*step(z,z0-l,z0-l+6)*step(z,z0,z0-8))
 return k
def drops(p,seed,mm,cover):
 "Dried drops: a rim of lime round a nearly clean middle."
 a=spots(p,seed,mm,cover);return sat(ga(a-.05,.16)+.25*step(a,0,.3))
def way(p,X):
 "Which way of the piece (u or v) runs along the world coordinate X."
 g=lambda a:(np.abs(np.diff(a,axis=1)).mean()+1e-9)/(np.abs(np.diff(a,axis=0)).mean()+1e-9);return 'u' if (g(X)>1)==(g(p.u)>1) else 'v'
def brushed(p,w,base,rough,X,seed=0,lines=.05,swing=.035):
 "Satin sheet, ground along the world coordinate X: hair-thin lines, no clouds in the color."
 a=drawn(p,way(p,X),30.,seed);f=cl(p,.6,31+seed);b=cl(p,1.6,41+seed);c=full(p,base)*(1+lines*a+.012*b)[...,None];r=rough+.030*a+swing*f+.6*swing*b;h=np.full(p.shape,.5,'f')+.02*a
 return c,r,np.full(p.shape,.96,'f'),h,.35*p.slope('Metal055A',2.6,1.2,12)
def plated(p,w,base,rough,seed=0,lime=.5):
 "Chrome on a cast or drawn part: even and deep, dull only where water dries and hands go."
 b=cl(p,2.2,51+seed);v=n(p.S('Metal055A','Roughness',2.6,12));c=full(p,base)*(1+.02*b)[...,None];r=rough+.018*v+.022*b;m=np.ones(p.shape,'f');h=np.full(p.shape,.5,'f');s=.25*p.slope('Metal055A',2.6,1.2,12)
 if w:
  q=soil(p);k=sat(q.hand*1.2+.12*b)*.5;r=r+.10*k;c=mix(c,.08*k,(150,142,128))
  k=drops(p,5+seed,1.6,.018)*lime;c=mix(c,.22*k,(222,220,210));r=r+.16*k;m=m*(1-.15*k) # dried drops
  k=sat(1.02-p.ao)*sat(.5+.5*b);c=mix(c,.6*k,(150,142,124));r=r+.35*k;m=m*(1-.5*k) # lime in the joints
 return c,sat(r),m,h,s
def laminate(p,w):
 "Matte white high-pressure laminate: a very fine suede skin."
 a=n(p.S('Plastic013B','Roughness',11,3));b=cl(p,.7,21);c=full(p,(203,202,197))*(1+.005*a+.008*b)[...,None];r=.47+.05*a+.045*b;m=np.zeros(p.shape,'f');h=np.full(p.shape,.5,'f')+.006*a;s=p.slope('Plastic013B',11,11.5,4)
 if not w:return c,r,m,h,s
 x,y,z,N_=p.x,p.y,p.z,p.N;q=soil(p);k0,pc=p.key.split('/')[0],p.key.split('/')[-1];f1,f2=cl(p,1.,22),cl(p,2.3,23);side=step(np.abs(N_[...,0]),.6,.9);u=x*(1-side)+y*side;wet=k0=='back' or pc=='inner'
 k=sat(.40+.35*b);c=mix(c,.16*k,(186,178,154)) # years of hands and cleaning
 k=arcs(p,u,z,61,14,900,700,(200,560),(12,36),.5);r=r+.06*k;c=mix(c,.10*k,(178,172,156)) # cloth
 if wet:
  g=np.zeros(p.shape,'f')
  for X in TAPX:g=np.maximum(g,np.exp(-((x-X)/290)**2)*np.exp(-np.maximum(z-560,0)/420))
  if k0!='back':g=np.full(p.shape,.35,'f')*np.exp(-np.maximum(z-560,0)/260)
  k=drops(p,5,3.2,.03)*sat(.04+.9*g);c=mix(c,.40*k,(170,164,148));r=r+.16*k # splashes dried on white
  k=runs(u,z,71,880,34,1160,(120,540),(.6,1.6))*sat(.06+.8*g);c=mix(c,.30*sat(k),(162,152,130));r=r+.10*sat(k)
  k=np.exp(-np.maximum(z-564,0)/14)*sat(.40+.6*f2);c=mix(c,.52*k,(126,112,86));r=r+.15*k # scum above the sealant
  if k0=='back':
   for X in TAPX:
    d=np.hypot(x-X,z-1167.5);k=np.exp(-np.maximum(d-30,0)/6)*sat(.45+.6*f2);c=mix(c,.55*k,(128,116,92));r=r+.12*k
    k=np.exp(-((x-X-5*np.sin(z/60))/10)**2)*step(z,1142,1120)*np.exp(-(1142-z)/210)*sat(.45+.6*f1);c=mix(c,.40*k,(150,132,98));r=r+.10*k # drip below the flange
   k=np.exp(-((x-2)/20)**2)*step(z,1190,1172)*np.exp(-(1190-z)/190)*sat(.5+.5*f2);c=mix(c,.42*k,(206,168,160));r=r-.10*k # soap
   k=np.exp(-np.maximum(1434-z,0)/5)*(z>1380)*sat(.4+.6*f2);c=mix(c,.45*k,(110,102,88))
   for i,X in enumerate((-259.5,645.5)):
    e=np.maximum(np.abs(x-X)-97,np.abs(z-1333.5)-59.5);k=np.exp(-np.maximum(e,0)/4)*sat(.35+.6*f2);c=mix(c,.38*k,(120,112,96))
 else:
  k=np.exp(-np.maximum(z,0)/55)*sat(.55+.5*f2);c=mix(c,.50*k,(118,104,84));r=r+.14*k;k=ga(z-(84+9*f1),4.)*sat(.3+.7*f2);c=mix(c,.34*k,(132,118,94)) # mop water
  k=arcs(p,u,z-130,41,22,330 if side.max()>.5 else 880,110,(20,120),(.8,2.6),.12);c=mix(c,.50*k,(74,70,66));r=r+.05*k # shoes and trolleys
 k=arcs(p,u,z,81,26,900,760,(10,120),(.25,.7),.9);c=mix(c,.30*k,(168,162,150));h=h-.05*k
 k=step(1.1*p.crest+.35*f2-.72,0,.16);c=mix(c,.75*k,(150,128,98));r=r+.15*k;h=h-.10*k # edge band worn to the board
 q.grime=q.grime*.5;q.dust=q.dust*.4;q.film=np.full(p.shape,.3,'f');return dirt(p,q,c,sat(r),m,h,s)
def steel(p,w):
 k0=p.key.split('/')[0];x,y,z=p.x,p.y,p.z;tub=k0[:3] in('tro','tub')
 c,r,m,h,s=brushed(p,w,(196,195,191),.34,x if k0[:7]!='tub_end' else y,0,.06 if tub else .010)
 if not w:return c,sat(r),m,h,s
 q=soil(p);f1,f2=cl(p,1.,21),cl(p,2.3,22)
 if tub:
  for X in TAPX:
   d=np.hypot(x-X,(y-69)*1.05)+7*f1;k=np.exp(-np.maximum(d-37,0)/38)*sat(.40+.55*f2)*(z<548);c=mix(c,.40*k,(134,122,98));r=r+.16*k;m=m*(1-.35*k) # tea-colored film round the drain
   k=ga(d-118,4.)*sat(.3+.6*f2)*(z<548);c=mix(c,.32*k,(210,207,196));r=r+.16*k;m=m*(1-.3*k) # rim a puddle left
   g=np.exp(-((x-X)/260)**2);k=drops(p,5,3.,.045)*sat(.06+.9*g);c=mix(c,.42*k,(222,220,210));r=r+.22*k;m=m*(1-.4*k);h=h+.03*k
  k=ga(z-(572+3*f1),2.2)*sat(.2+.7*f2)*(y<0);c=mix(c,.40*k,(206,202,190));r=r+.16*k;m=m*(1-.3*k) # height the water stands at
  e=XI_-np.abs(x);k=np.exp(-np.maximum(e,0)/8)*sat(.4+.6*f2);c=mix(c,.40*k,(138,116,84));r=r+.16*k;m=m*(1-.4*k)
  k=(np.exp(-((y+134)/14)**2)+np.exp(-((y-280)/8)**2))*sat(.3+.6*f2)*(z<552);c=mix(c,.34*k,(126,114,90));r=r+.14*k;m=m*(1-.3*k)
  k=arcs(p,x,y+z*.7-300,51,120,880,420,(12,150),(.2,.6),1.2);c=mix(c,.28*k,(226,226,222));r=r+.05*k;h=h-.05*k # scouring
 else:
  k=runs(x,z,73,860,8,885,(40,170),(.6,1.6));c=mix(c,.22*sat(k),(214,210,200));r=r+.16*sat(k);m=m*(1-.3*sat(k))
  k=np.exp(-np.maximum(870-z,0)/14)*sat(.35+.6*f2)*(z<870);c=mix(c,.40*k,(120,108,88));r=r+.16*k;m=m*(1-.4*k) # dirt under the guard
  k=np.exp(-np.maximum(z-533,0)/6)*sat(.4+.6*f2);c=mix(c,.42*k,(124,108,84));r=r+.18*k;m=m*(1-.4*k)
  for X in TAPX:k=np.exp(-((x-X)/150)**2-((z-650)/90)**2);r=r+.05*k*sat(.5+.6*f1);c=mix(c,.10*k*sat(.5+.6*f1),(150,144,132)) # knees
  k=arcs(p,x,z-650,81,26,860,180,(10,140),(.2,.8),.7);c=mix(c,.34*k,(224,224,220));r=r+.05*k;h=h-.05*k
 k=sat(p.crest)*sat(.4+.5*f2);c=mix(c,.25*k,(216,216,212));r=r-.05*k;q.grime=q.grime*.5;q.dust=q.dust*.35;q.film=np.full(p.shape,.3 if tub else .03,'f');q.grime=q.grime*(1. if tub else .2);return dirt(p,q,c,sat(r),sat(m),h,s)
XI_=873.8
def blue(p,w):
 "Vinyl cover, colored through, molded leather grain."
 a=n(p.S('Leather032','Roughness',7,3));b=cl(p,1.,21);c=full(p,(25,72,196))*(1+.012*a+.012*b)[...,None];r=.43+.03*a+.03*b;m=np.zeros(p.shape,'f');h=np.full(p.shape,.5,'f')+.01*a;s=p.slope('Leather032',7,13.,4);x,y,z=p.x,p.y,p.z
 if not w:return c,r,m,h,s
 q=soil(p);f2=cl(p,2.4,22);top=p.key.startswith('top');up=step(p.N[...,2],.4,.9);k=sat(.35+.4*b);c=mix(c,.10*k,(104,126,176));r=r+.04*k
 if not top:
  g=sat(sum(np.exp(-((x-X)/230)**2) for X in TAPX));k=g*sat(.5+.4*b);c=mix(c,.22*k,(112,142,200));r=r-.09*k;s=s*(1-.45*k[...,None]) # bellies and forearms polish it
  k=arcs(p,x,z-896,52,14,870,18,(20,90),(1.,2.6),.05);c=mix(c,.55*k,(36,42,60));r=r+.06*k # trolley bumps
  k=arcs(p,x,y+z-600,51,60,870,40,(8,110),(.25,.9),.35);c=mix(c,.45*k,(138,164,214));h=h-.06*k
  k=drops(p,5,4.,.04)*sat(.3+g);c=mix(c,.36*k,(188,200,218));r=r+.14*k
 else:
  k=up*sat(.5+.4*f2);c=mix(c,.50*k,(138,134,124));r=r+.22*k # dust on the ledge nobody wipes
  k=arcs(p,x,z-1466,53,26,880,40,(8,60),(.25,.7),.6);c=mix(c,.36*k,(134,160,208));h=h-.05*k
 k=step(1.2*p.crest+.3*f2-.85,0,.2);c=mix(c,.4*k,(120,148,206));q.grime=q.grime*.6;q.dust=q.dust*.4;q.film=np.full(p.shape,.3,'f');return dirt(p,q,c,sat(r),m,h,s)
def sealant(p,w):
 a=n(p.S('Rubber004','Roughness',7,3));c=full(p,(204,201,190))*(1+.012*a)[...,None];r=.38+.035*a;h=np.full(p.shape,.5,'f')+.02*a;s=p.slope('Rubber004',6,5.,3);m=np.zeros(p.shape,'f')
 if w:f=cl(p,2.,22);k=sat(.30+.5*f);c=mix(c,.42*k,(140,122,90));r=r+.10*k;k=step(spots(p,5,2.4,.05)+.35*sat(f)-.2,0,.4);c=mix(c,.75*k,(46,46,40));r=r+.12*k # mold
 return c,sat(r),m,h,s
def drain(p,w):
 if p.key.startswith('drain'):
  c,r,m,h,s=plated(p,w,(176,176,172),.20,1,.4)
 else:
  c,r,m,h,s=brushed(p,w,(176,175,171),.27,p.x,2,.05,.03);X_=TAPX[0] if p.x.mean()<0 else TAPX[1];h=h-.9*(np.hypot(p.x-X_,p.y-69)/25.)**2-.10*sat(p.crest)
  if w:f=cl(p,5.,23);k=sat(.15+.5*f);c=mix(c,.26*k,(126,112,84));r=r+.14*k;m=m*(1-.25*k)
 if w:
  X=TAPX[0] if p.x.mean()<0 else TAPX[1];d=np.hypot(p.x-X,p.y-69);k=ga(d-25.6,.8)+.7*step(d,34.8,36.4);k=k*sat(.4+.5*cl(p,4.,24));c=mix(c,.6*k,(96,84,62));r=r+.3*k;m=m*(1-.6*k) # dirt in the ring joint
 return c,sat(r),sat(m),h,s
def pipe(p,w):
 c,r,m,h,s=dark(p,w);return c*1.1,sat(r),m,h,s
def chrome(p,w):
 k0=p.key.split('/')[0][:-1];x,y,z=p.x,p.y,p.z
 if k0=='handle':c,r,m,h,s=plated(p,w,(170,170,169),.12,3,.45)
 elif k0 in('spout','aerator'):c,r,m,h,s=plated(p,w,(164,164,163),.10,4,.5)
 else:c,r,m,h,s=plated(p,w,(168,168,167),.085,5,.4)
 if w:
  f=cl(p,4.,25)
  if k0=='aerator':k=np.exp(-np.maximum(p.z-p.z.min(),0)/4)*sat(.5+.5*f);c=mix(c,.7*k,(204,199,182));r=r+.4*k;m=m*(1-.7*k) # lime at the outlet
  if k0=='flange':k=np.exp(-np.maximum(285-y,0)/2.)*sat(.5+.5*f);c=mix(c,.6*k,(196,190,172));r=r+.35*k;m=m*(1-.6*k)
  if k0=='handle':k=sat(p.crest*.9-.25)*sat(.2+.6*f);c=mix(c,.35*k,(186,160,112));r=r+.06*k # brass showing where hands turn it
 return c,sat(r),sat(m),h,s
def index(p,w):
 "Molded button, cold water blue."
 b=cl(p,8.,21);c=full(p,(68,108,190))*(1+.03*b)[...,None];r=.24+.05*b+.02*n(p.S('Plastic013B','Roughness',9,3));m=np.zeros(p.shape,'f');h=np.full(p.shape,.5,'f');s=p.slope('Plastic013B',9,2.,4)
 if w:k=step(spots(p,6,.7,.006),0,.4)+.5*sat(1.-p.ao);c=mix(c,.6*sat(k),(150,146,136));r=r+.2*sat(k)
 return c,sat(r),m,h,s
def olive(p,w):
 "Baked enamel plate, olive gray like the game's."
 a=n(p.S('PaintedMetal014','Roughness',9,61));b=cl(p,1.6,21);c=full(p,(116,113,103))*(1+.008*a+.012*b)[...,None];r=.38+.03*a+.03*b;m=np.zeros(p.shape,'f');h=np.full(p.shape,.5,'f')+.006*a;s=p.slope('Plastic013B',10,8.5,64)
 i=0 if p.x.mean()<200 else 1;x,z=p.x-(-259.5,645.5)[i],p.z-1333.5;face=step(-p.N[...,1],.95,.99)
 k=26;im=Image.new('L',(184*k,109*k),0);d=ImageDraw.Draw(im);P=lambda X,Z:((X+92)*k,(54.5-Z)*k)
 bd=Image.new('L',im.size,0);ImageDraw.Draw(bd).rounded_rectangle((12*k,11*k,46*k,25*k),2*k,fill=255);L=wordmark((255,255,255),46,11,(0,0,0),.95).convert('L');L=L.crop(L.point(lambda v:255*(v>90)).getbbox()).resize((25*k,9*k));im.paste(L,(int(16.5*k),int(13.5*k)))
 at=(np.clip(x+92,0,184),np.clip(z+54.5,0,109));t=stamp(p,im,184.,109.,*at)/255*face;g=stamp(p,bd,184.,109.,*at)/255*face
 if w:g=g*(1-.5*step(spots(p,17,1.,.006),0,.4))
 c=mix(c,.96*g,(21,21,22));c=mix(c,.97*t,(236,235,228));r=r+.02*t-.04*g
 if w:
  q=soil(p);f2=cl(p,4.,22);k=sat(.30+.4*b);c=mix(c,.14*k,(92,86,70));r=r+.05*k
  k=np.exp(-((x-30)/34)**2-((z+22)/22)**2)*sat(q.hand*1.2+.2*f2);c=mix(c,.22*k,(150,142,124));r=r-.07*k
  t=step(1.15*p.crest+.4*f2-.80,0,.12);c=mix(c,.85*t,(150,148,140));r=r-.05*t;m=m+.7*t;h=h-.05*t # enamel gone on the folded rim
  k=runs(x,z,31+i,90,3,40,(30,80),(.5,1.1));c=mix(c,.24*sat(k),(170,166,152));r=r+.08*sat(k)
  for Z in(44,-44):k=np.exp(-np.maximum(np.hypot(x,z-Z)-4,0)/1.4)*face*sat(.5+.4*f2);c=mix(c,.6*k,(56,50,40))
  q.grime=q.grime*.5;q.dust=q.dust*.5;q.film=np.full(p.shape,.3,'f');return dirt(p,q,c,sat(r),sat(m),h,s)
 return c,sat(r),m,h,s
def redglass(p,w):
 "Smoked red acrylic with the lamp behind it, brightest in the middle."
 i=0 if p.x.mean()<200 else 1;x,z=p.x-(-259.5,645.5)[i]-30,p.z-1333.5+6;d=np.hypot(x/23,z/13);rib=np.sin(p.u*2*pi/1.6);v=.45+.55*np.exp(-(d/.75)**2);f=cl(p,3.,21)
 c=full(p,(122,17,20))*(.78+.22*v+.04*rib)[...,None];r=.22+.075*f;m=np.zeros(p.shape,'f');h=np.full(p.shape,.5,'f')+.02*rib;s=p.slope('Plastic013B',8,1.6,4);lt=np.stack([186*v,14*v**1.6,11*v**1.6],-1)*(.92+.08*rib)[...,None]
 if w:
  e=np.minimum(22.7-np.abs(x),12.2-np.abs(z));k=np.exp(-np.maximum(e,0)/1.)*sat(.6+.4*f);c=mix(c,.6*k,(58,34,28));lt=lt*(1-.6*k[...,None]);k=sat(p.S('Scratches003',k=9,i=3)*1.2);c=mix(c,.22*k,(214,124,110));r=r+.12*k
 return c,sat(r),m,h,s,None,np.clip(lt,0,255)
def zinc(p,w):
 c,r,m,h,s=metal(p,False,(196,195,190),'Metal041A',4.,.4,.30,.02,.05,0.,.2)
 if w:k=sat(1.-p.ao)*sat(.6+.4*cl(p,8.,21));c=mix(c,.6*k,(64,56,44));r=r+.25*k;m=m*(1-.5*k)
 return c,sat(r),sat(m),h,s
def satin(p,w):
 "Dispenser: stainless ground up and down."
 x,z=p.x-2,p.z-1291.5;c,r,m,h,s=brushed(p,w,(182,178,173),.31,p.z,7,.07,.03)
 if not w:return c,sat(r),m,h,s
 q=soil(p);f=cl(p,3.,21);face=step(-p.N[...,1],.7,.95)*(p.y<230)
 k=np.exp(-(x/30)**2-((z+66)/30)**2)*sat(q.hand*1.3+.25*f)*face;c=mix(c,.20*k,(140,130,114));r=r+.12*k # palms round the button
 k=np.exp(-((x+.5*np.sin(z/7))/5.5)**2)*step(z,-88,-92)*face;c=mix(c,.5*k,(212,150,152));r=r-.06*k;m=m*(1-.6*k)
 k=drops(p,5,1.6,.008);c=mix(c,.18*k,(216,214,205));r=r+.10*k;m=m*(1-.1*k)
 k=step(p.N[...,2],.5,.9)*sat(.4+.4*f);c=mix(c,.42*k,(146,140,126));r=r+.25*k;m=m*(1-.5*k) # dust on the lid
 k=arcs(p,x,z,81,9,60,100,(8,50),(.15,.4),.9);c=mix(c,.3*k,(214,212,206));r=r+.04*k
 q.grime=q.grime*.55;q.dust=q.dust*.3;q.film=np.full(p.shape,.12,'f');return dirt(p,q,c,sat(r),sat(m),h,s)
def black(p,w):
 k0=p.key.split('/')[0]
 if k0[:4]=='soap': # smooth molded plastic of the valve
  b=cl(p,5.,21);a=n(p.S('Plastic013B','Roughness',11,3));c=full(p,(36,35,36))*(1+.02*a+.03*b)[...,None];r=.31+.03*a+.04*b;m=np.zeros(p.shape,'f');h=np.full(p.shape,.5,'f');s=p.slope('Plastic013B',11,4.,4)
  if w:
   k=sat(p.crest)*sat(.4+.4*b);c=mix(c,.4*k,(92,90,88));r=r-.06*k;k=step(p.N[...,2],.5,.9)*sat(.35+.4*b);c=mix(c,.4*k,(120,114,104));r=r+.2*k
   if k0=='soap_spout':k=sat(.45+.4*b);c=mix(c,.7*k,(204,140,144));r=r-.05*k
   if k0=='soap_button':k=np.exp(-((p.x-2)/11)**2-((p.z-1211.8)/9)**2)*step(-p.N[...,1],.8,.95);r=r-.09*k;c=mix(c,.12*k,(80,76,72)) # polished by palms
  return c,sat(r),m,h,s
 # bolts: flat black finish over brass, dark gray and speckled like the game's
 b=cl(p,5.,21);a=n(p.S('Plastic013B','Roughness',10,3));c=full(p,(60,60,59))*(1+.02*a+.03*b)[...,None];r=.46+.03*a+.03*b;m=np.zeros(p.shape,'f');h=np.full(p.shape,.5,'f')+.01*a;s=p.slope('Plastic013B',10,8.5,4)
 if k0[:-1]=='strike': # two flush cross head screws 12.3 mm either side of the slot, their rims a fine dark ring
  X=np.abs(p.x-(-438.5 if p.x.mean()<0 else 436.5))-12.3;Y=p.y+165.35;d=np.hypot(X,Y);f_=step(-p.N[...,2],.6,.9);k=ga(d-3.3,.22)*f_;c=mix(c,.7*k,(18,18,18));h=h-.12*k;q=np.maximum((np.abs(X+Y)<.62)*(np.abs(X-Y)<2.4),(np.abs(X-Y)<.62)*(np.abs(X+Y)<2.4))*f_;c=mix(c,.8*q,(16,16,16));h=h-.25*q
 if w:
  rub={'bolt_knob':1.,'bolt_rod':.8}.get(k0[:-1],.30);f=solid(p,5.,31);t=step(1.2*rub*p.crest+.10*f-.66,0,.3)*.7 # finish thinned at the edges
  if k0[:-1]=='bolt_rod':t=np.maximum(t,.22*sat(.5+.25*drawn(p,way(p,p.z),30.,3)+.3*f)*step(-p.N[...,1],.7,.95)) # the rod slides in the channel
  c=mix(c,.7*t,(150,132,98));r=r*(1-t)+.32*t;m=m+.9*t;h=h-.04*t;k=sat(.8-p.ao)*sat(.5+.2*b);c=mix(c,.30*k,(72,67,60));r=r+.1*k;m=m*(1-.5*k)
 return c,sat(r),sat(m),h,s
def soap(p,w):
 "Sight glass: one clear cap over a dark hole, rim lighter than the middle, soap behind it."
 z=p.z-1245.5;d=np.hypot(p.x-2.,z);f=cl(p,8.,21);t=step(z,2.2,1.4)*step(d,6.4,5.6);c=full(p,(84,82,83));c=mix(c,.7*step(d,9.,9.7),(38,36,38));c=mix(c,.6*ga(d-7.2,.5),(44,42,44));c=mix(c,step(d,6.6,5.8),(56,52,54));c=mix(c,t,(78,54,60));c=mix(c,.5*ga(z-1.9,.35)*step(d,6.2,5.8),(132,104,108));r=.30+.03*f;h=np.full(p.shape,.5,'f');s=p.slope('Plastic013B',8,1.6,4);m=np.zeros(p.shape,'f')
 if w:k=sat(p.S('Scratches003',k=9,i=3)*1.2);c=mix(c,.25*k,(176,164,156));r=r+.12*k;k=sat(1.05-p.ao)*.5;c=mix(c,k,(60,52,46))
 return c,sat(r),m,h,s
def wood(p,w):
 "Dark walnut laminate, grain sideways like the game's, printed and lightly pressed."
 g=n(p.S('Wood066','Color',1.6,3,True));g2=n(p.S('Wood066','Color',3.6,4,True));b=n(p.S('Leather032','Roughness',12,3));f1,f2=cl(p,1.,21),cl(p,2.4,22);c=full(p,(70,46,34))*(1+.15*g+.09*g2)[...,None];r=.42+.028*b+.02*g2+.02*f1;m=np.zeros(p.shape,'f');h=np.full(p.shape,.5,'f')+.02*g2+.008*b;s=1.1*p.slope('Wood066',3.6,7.,4,True)+.5*p.slope('Leather032',12,5.,3)
 if not w:return c,r,m,h,s
 x,z=p.x,p.z;q=soil(p);face=step(-p.N[...,1],.7,.95);L=np.where(x<0,-862,12);R=np.where(x<0,-15,859);e=np.minimum(np.minimum(x-L,R-x),np.minimum(z-12,523-z))
 k=np.exp(-np.maximum(z-12,0)/(46+14*f1))*sat(.55+.5*f2)*face;c=mix(c,.45*k,(54,42,33));r=r+.18*k;k=ga(z-(78+10*f1),5.)*sat(.4+.6*f2)*face;c=mix(c,.20*k,(142,122,98));r=r+.12*k # tide of the mop
 k=arcs(p,x,z-110,41,30,860,110,(30,190),(.8,3.),.12)*face;c=mix(c,.55*k,(28,24,22));r=r+.08*k;k=arcs(p,x,z-400,42,18,860,110,(40,260),(6,16),.2)*face;c=mix(c,.18*k,(128,106,88));r=r+.10*k
 k=arcs(p,x,z-260,43,60,860,250,(10,150),(.2,.7),.7)*face;c=mix(c,.45*k,(142,114,90));h=h-.06*k
 for X in(-438.5,436.5):k=np.exp(-((x-X)/55)**2-((z-440)/70)**2)*face*sat(.5+.5*f2);c=mix(c,.36*k,(40,30,25));r=r-.09*k # hands at the bolt
 bias=.62*np.exp(-np.maximum(e,0)/2.2)*sat(.75*f2)+.8*np.exp(-np.hypot(np.minimum(x-L,R-x),z-12)/13)*sat(.35+.5*f2);t=step(bias+.10*spots(p,11,4.,.3)-.64,0,.12)*face;wd=n(p.S('Rubber004','Color',2.4,7));c=c*(1-t[...,None])+(np.array((156,126,90),'f')*(1+.12*wd)[...,None])*t[...,None];r=r+.25*t;h=h-.16*t # laminate chipped to the board
 k=sat(cv.GaussianBlur(t,(0,0),1.2*p.s)*1.7-t);c=mix(c,.4*k,(38,28,22));q.grime=q.grime*.6;q.dust=q.dust*.4;q.film=np.full(p.shape,.3,'f');return dirt(p,q,c,sat(r),m,h,s)
def blackzinc(p,w):
 c,r,m,h,s=metal(p,False,(74,73,71),'Metal041A',4.,.4,.40,.03,.05,0.,.2)
 if w:k=sat(p.crest)*.6;c=mix(c,.6*k,(150,134,108));r=r-.06*k;k=sat(1.-p.ao)*.5;c=mix(c,k,(52,46,38));r=r+.2*k;m=m*(1-.5*k)
 return c,sat(r),sat(m),h,s
exec(compile((Path.cwd().parents[1]/'partpaint.py').read_text(encoding='utf8'),'partpaint','exec'))
@own('tub',['tub_end*'])
def _(p,w,o): # ends stand upright beside the water: a bit duller than the floor
 return tuned(o,.97,.36,.38,1.)
@own('front apron',['skirt'])
def _(p,w,o): # wiped sheet with an even satin skin: marks stay in the color, the metal itself has no clouds
 c,r,m,h,s=tuned(o,1.,.36,.35,.45,.6);return c,r,np.median(m)+(m-np.median(m))*.3,h,s
@own('front apron',['frame'])
def _(p,w,o): # cabinet face behind the doors, never cleaned
 c,r,m,h,s=tuned(o,.86,.36,.44,1.)
 if w:k=sat(.35+.4*cl(p,1.6,29));c=mix(c,.26*k,(108,98,80));r=sat(r+.10*k);m=m*(1-.25*k)
 return c,r,m,h,s
@own('top edge guard')
def _(p,w,o):return tuned(o,1.,.45,.47,1.) # out of reach: keeps its dull skin
if __name__=='__main__':run(globals())
