"""Louvered ceiling light with iron cross blades: hard white moulded plastic, slightly yellow with age, bright reflector warmed round the lamps, tubes grey at the ends. See guide/paint.md."""
from painter import *
ga=lambda a,b:np.exp(-(a/b)**2)
def full(p,c):return np.broadcast_to(np.array(c,'f'),(*p.shape,3)).copy()
def grain(p,seed,mm):
 "Soft random patches of about mm size, laid out by real position so they run on from piece to piece."
 g=np.random.default_rng(seed);o=np.zeros(p.shape,'f')
 for ax in range(3):
  t=cv.GaussianBlur(g.standard_normal((512,512),dtype='f'),(0,0),1.1);t/=t.std();a,b=[(p.y,p.z),(p.x,p.z),(p.x,p.y)][ax];o+=np.abs(p.N[...,ax])*cv.remap(t,np.float32((a/mm*2+256)%510),np.float32((b/mm*2+256)%510),cv.INTER_LINEAR)
 return o
def rusted(p,G2,G3,G4):c=full(p,(88,63,49))*(1+.08*G3+.05*G4)[...,None];c=mix(c,.4*step(G2+.5*G4,.2,1.6),(124,83,55));return mix(c,.4*step(-G2+.6*G3,.3,1.6),(58,45,39))
def sc1(p,name,kind,k,i):
 a=p.S(name,kind,k,i);return n(a.mean(2) if a.ndim==3 else a)
def G_(p):return [grain(p,i,k) for i,k in((3,300),(5,95),(6,32),(7,11),(8,3.8))]
def brushed(p,w,tone,rough,k=5.,deg=.9):
 a=p.S('Metal009','Color',k,11,True);a=a.mean(2) if a.ndim==3 else a;a=n(a) if False else np.clip((a-a[p.on].mean())/(a[p.on].std()+1e-6),-3,3);b=sc1(p,'Metal055A','Roughness',2.6,12)
 return full(p,tone)*(1+.022*a)[...,None],rough+.015*a+.025*b,np.ones(p.shape,'f'),.55+.01*a,p.slope('Metal009',k,deg,11,True)
def soft(seed,u,v):
 t=cv.GaussianBlur(np.random.default_rng(seed).standard_normal((512,512),dtype='f'),(0,0),1.1);t/=t.std();return cv.remap(t,np.float32((u*2+256)%510),np.float32((v*2+256)%510),cv.INTER_LINEAR)
def lamp_light(p):
 "How much light of the tubes reaches a place: strong beside them, less toward the rim."
 d=np.hypot(np.maximum(np.abs(p.y+2)-22,0),p.z-58);ends=step(1010-np.abs(p.x),0,130);return ends*np.clip(46/(d+28),0,1)**1.25
def clean(p):
 "Smooth plastic wipes clean: dirt stays in the corners only, no film on the open faces."
 q=soil(p);q.grime=.55*step(q.grime,.35,1.3);q.dust=.25*sat(p.N[...,2]);return q
def plastic(p,w,rgb):
 "Hard white moulded plastic: even color, satin skin with a very fine moulded grain, a little yellow with age, hairline scratches. Nothing chips or rusts."
 a=sc1(p,'Plastic012A','Roughness',3.,61);G0,G1,G2,G3,G4=G_(p);c=full(p,rgb)*(1+.006*a)[...,None];r=.27+.015*a;m=np.zeros(p.shape,'f');h=.6+.01*a;s=p.slope('Plastic010',2.4,1.3,64)
 if not w:return c,r,m,h,s
 p.ao=np.maximum(p.ao,.6);q=clean(p);c=mix(c,.10+.02*np.clip(G0,-1,1),(220,208,170)) # even yellowing, no patches
 c=mix(c,.22*sat(p.crest),(232,230,222));r=r-.05*sat(p.crest) # rubbed edges shine
 k=step(q.scr,.5,.95);c=mix(c,.14*k,(176,172,160));r=r+.07*k
 return c,r,m,h,s
def white(p,w):
 c,r,m,h,s=plastic(p,w,(224,223,216))
 if not w:return c,r,m,h,s
 G0,G1,G2,G3,G4=G_(p);q=clean(p);side=step(1-np.abs(p.N[...,2]),.4,.8);face=step(-p.N[...,2],.6,.95)
 for sx in(-1046,1046):
  for sy in(-150,150):d=np.hypot(p.x-sx,p.y-sy);c=mix(c,.30*ga(np.maximum(d-5,0),2.2)*face,(120,112,96));k=ga(np.abs(d-9),4.)*face*step(G3,-.2,1.);c=mix(c,.25*k,(240,239,234)) # dirt round the screw, stress white beyond it
 c=mix(c,.22*side*step(p.z,132,146),(150,142,124));r=r+.10*side*step(p.z,132,146) # thin dust line at the ceiling
 g=np.random.default_rng(4)
 for i in range(5):x,sy=g.uniform(-900,900),g.choice([-1,1]);d=np.hypot((p.x-x)/1.7,p.y-sy*228);k=ga(d,17)*face*step(q.hand,.25,.7);c=mix(c,.20*k,(140,130,112));r=r-.06*k # fingers of the last lamp change
 for i in range(9): # short scuffs from ladders and poles
  x,z,l,t_=g.uniform(-1000,1000),g.uniform(20,120),g.uniform(12,55),g.normal(0,.25);u=(p.x-x)*np.cos(t_)+(p.z-z)*np.sin(t_);v=-(p.x-x)*np.sin(t_)+(p.z-z)*np.cos(t_);k=side*(np.sign(p.y)==g.choice([-1,1]))*step(np.abs(p.N[...,1]),.5,.9)*ga(v,1.3)*step(np.abs(u),l/2,l/2-6)*step(G4+.6,-.4,.6);c=mix(c,.45*k,(118,116,112));r=r+.12*k
 up=step(p.N[...,2],.6,.95);c=mix(c,.30*up,(168,161,144));r=r+.22*up
 return dirt(p,q,c,sat(np.clip(r,.2,.95)),m,h,s,grime=(126,116,94),dust=(176,169,152))
def inner(p,w):
 c,r,m,h,s=plastic(p,w,(226,225,219));L=lamp_light(p)
 if w:
  G0,G1,G2,G3,G4=G_(p);q=clean(p);k=p.key.split('/')[0];hot=ga(p.y+2,75)*step(p.z,95,134);c=mix(c,.34*hot,(214,196,150))
  for x in(-960.,0.,960.):c=mix(c,.42*ga(np.hypot((p.x-x)/1.3,p.y+2),58)*step(p.z,90,130)*.6,(188,160,112)) # browned by the hot tube ends
  bal=np.maximum(np.abs(p.x-356.5)-147,np.abs(p.y+35)-90);c=mix(c,.42*ga(np.maximum(bal,0),26)*step(p.z,118,134)*.5,(196,174,130))
  fl=step(-p.N[...,2],.3,.8)*step(p.z,125,135);sp=step(soft(57,p.x/5.,p.y/5.),2.1,2.5)*fl;c=mix(c,.75*sp,(58,48,38)) # flies
  if k=='cover':
   for sx in(-1,1):
    for j in(-1,1):
     t=np.maximum(np.abs(p.x-356.5-sx*108)-20,np.abs(p.y+100+j*7)-1.9);v=step(-t,-.4,.5)*step(-p.N[...,2],.6,.95);c=mix(c,.96*v,(20,19,18));h=h-.3*v;r=r+.3*v
  p.ao=np.maximum(p.ao,.55);c,r,m,h,s=dirt(p,q,c,sat(np.clip(r,.2,.95)),m,h,s,grime=(132,120,94),dust=(176,169,150))
 g=np.array([238,240,218],'f')*(.34*L)[...,None]*(c/212.);return c,r,m,h,s,None,g
def blade(p,w):
 "Bare iron strip: dark gray, rolled along its length, edges rubbed bright, a little brown rust toward the ends."
 c,r,m,h,s=brushed(p,w,(122,125,128),.40,5.,.35);L=lamp_light(p)
 if w:
  G0,G1,G2,G3,G4=G_(p);q=clean(p);q.grime=.35*q.grime;c=c*(1+.05*G2+.035*G3)[...,None];r=r+.03*G3;e=sat(p.crest);c=mix(c,.55*e,(178,180,182));r=r-.08*e
  k=.6*step(G3+.6*G4+.9*step(np.abs(p.y),95,150),1.6,2.4);R=rusted(p,G2,G3,G4);c=c*(1-k)[...,None]+R*k[...,None];r=r+.28*k;m=m*(1-.85*k);h=h+.02*k
  up=step(p.N[...,2],.5,.95);c=mix(c,.35*up,(124,122,118));m=m*(1-.4*up);r=r+.2*up
  p.ao=np.maximum(p.ao,.55);c,r,m,h,s=dirt(p,q,c,sat(np.clip(r,.2,.95)),m,h,s,grime=(74,72,70),dust=(140,132,116))
 g=np.array([238,240,218],'f')*(.20*L*(1-.5*step(12-p.z,0,9)))[...,None]*(c/212.);return c,r,m,h,s,None,g
_T=[]
def words():
 if not _T:
  im=Image.new('L',(1300,330),0);d=ImageDraw.Draw(im)
  for t,y,z in(('ULTOR',8,150),('RAPID START  F30T12',168,68),('COOL WHITE  30W',246,68)):
   f=font('arialbd.ttf' if z>100 else 'arial.ttf',z);d.text((10,y),t,fill=255,font=f)
  _T.append(np.asarray(im,'f')/255)
 return _T[0]
def tube(p,w):
 a=np.abs(p.x)-24.;e=np.minimum(a,937-a);cap=step(17.6-e,-.4,.4);G0,G1,G2,G3,G4=G_(p);q=soil(p);c=full(p,(226,228,220))*(1+.008*G2)[...,None];r=.20+.02*G3;m=np.zeros(p.shape,'f');h=.6-.02*cap;s=p.slope('Plastic010',3.,1.2,64)
 b=sc1(p,'Metal041A','Roughness',2.,4);c=mix(c,cap,(158,160,158));c=c*(1+.05*b*cap)[...,None];r=r+(.18+.05*b)*cap;m=m+.9*cap;glow=np.ones(p.shape,'f')*(1-cap)
 band=np.exp(-np.maximum(e-17,0)/26.);burnt=band*(1-cap)
 if w:
  far=step(a,460,480);k=sat(burnt*(.75+.45*far)*(1+.12*G2));c=mix(c,.80*k,(74,70,66));glow=glow*(1-.80*k);ring_=ga(e-46-2*G2,4.)*(1-cap);c=mix(c,.4*ring_,(128,108,84));glow=glow*(1-.25*ring_)
  up=step(p.N[...,2],.2,.9);c=mix(c,.42*up*(1-cap)*step(G2+.8,-.5,1.),(140,132,114));glow=glow*(1-.25*up);k2=cap*step(G3+.6*G4,.8,1.5);c=mix(c,.6*k2,(120,96,66));r=r+.3*k2;m=m-.6*k2
 # maker's print, turned to the side
 an=np.degrees(np.arctan2(-(p.z-58),p.y-19.5));v=cv.remap(words(),np.float32((131-a)*20),np.float32((an-28)*19*np.pi/180*20),cv.INTER_LINEAR,borderValue=0)*(1-cap)*step(a,64,66)*step(134-a,0,2);c=mix(c,.8*v,(92,94,98));glow=glow*(1-.6*v)
 return c,sat(np.clip(r,.12,.9)),sat(m),h,s,None,np.array([246,250,236],'f')*glow[...,None]
def holder(p,w):
 a=sc1(p,'Plastic012A','Roughness',3.,7);G0,G1,G2,G3,G4=G_(p);c=full(p,(196,190,168))*(1+.02*a)[...,None];r=.42+.04*a;m=np.zeros(p.shape,'f');h=.5+.02*a;s=p.slope('Plastic010',4,3.,64);L=lamp_light(p)
 if w:
  q=soil(p);k=step(p.z,44,70)*step(G2+.8,-.6,1.1);c=mix(c,.40*k,(160,126,78));c=mix(c,.35*step(p.crease+.7*step(.85-p.ao,0,.4),.1,.9),(110,86,56));sc_=step(q.scr,.45,.9);c=mix(c,.3*sc_,(140,124,96));p.ao=np.maximum(p.ao,.5);c,r,m,h,s=dirt(p,q,c,sat(r),m,h,s,grime=(98,82,58),dust=(150,140,120))
 return c,r,m,h,s,None,np.array([238,232,200],'f')*(.12*L)[...,None]
def screw(p,w):
 a=sc1(p,'Metal041A','Roughness',1.5,4);G0,G1,G2,G3,G4=G_(p);x=p.x-p.x[p.on].mean();y=p.y-p.y[p.on].mean();slot=step(np.abs(x*.8+y*.6),.95,.6)*step(4.2-np.hypot(x,y),0,.4);c=full(p,(196,194,184))*(1+.03*a)[...,None];r=.42+.05*a;m=np.zeros(p.shape,'f');h=.5+.02*a-.3*slot;c=c*(1-.7*slot)[...,None];s=p.slope('Metal041A',1.5,4.,4)
 if w:k=.6*step(.7*G3+.8*G4+.6*p.crest,1.,1.8);R=rusted(p,G2,G3,G4);c=c*(1-.85*k)[...,None]+R*.85*k[...,None];r=r+.3*k;return dirt(p,soil(p),c,sat(r),m,h,s,grime=(70,54,36),dust=(140,130,112))
 return c,r,m,h,s
if __name__=='__main__':run(globals())
