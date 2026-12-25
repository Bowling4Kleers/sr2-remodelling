"""Cell toilet: old white glaze, yellowed low down, with lime, rust runs and a brown ring in the bowl, a scratched black plastic seat and dull chrome. See guide/paint.md."""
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
def folds(p,H):
 "Relief of a height field in millimetres."
 gy,gx=np.gradient(cv.GaussianBlur(H.astype('f'),(0,0),.8));return np.stack([-gx,gy],-1)*p.s
def way(P,y,z):
 "Distance to a line through the points."
 d=np.full(y.shape,1e9,'f')
 for a,b in zip(P,P[1:]):a,b=np.array(a,float),np.array(b,float);v=b-a;t=np.clip(((y-a[0])*v[0]+(z-a[1])*v[1])/(v@v),0,1);d=np.minimum(d,np.hypot(y-a[0]-t*v[0],z-a[1]-t*v[1]))
 return d
_t=np.linspace(0,1,24);TRAP=[(40+150*t+0*t,150+(255*np.sin(np.pi*min(t*1.0,1)*.62))*1.) for t in _t]+[(190+62*np.sin(np.pi*t),390*0+388-300*t) for t in np.linspace(.06,1,20)]
_L=[]
def logo():
 if not _L:im=Image.new('L',(1280,260),0);f=font('arialbd.ttf',220);q=f.getbbox('ULTOR');g=Image.new('L',(q[2]-q[0]+8,q[3]-q[1]+8),0);ImageDraw.Draw(g).text((4-q[0],4-q[1]),'ULTOR',fill=255,font=f);im.paste(g.resize((1160,200),Image.LANCZOS),(60,30));_L.append(np.asarray(im,'f'))
 return _L[0]
def china(p,w):
 k=p.key.split('/')[0];inner=p.key.split('/')[-1].startswith('in');G0,G1,G2,G3,G4=G_(p);a=n(p.S('SurfaceImperfections008',k=4.,i=11));c=full(p,(203,201,192))*(1+.008*a)[...,None];r=.17+.012*a;m=np.zeros(p.shape,'f');h=.6+.01*G4;s=p.slope('Plastic010',2.2,1.5,12);H=.10*soft(71,(p.x+p.y)/34,p.z/34) # the glaze is never quite even
 if k=='bowl' and not inner:
  side_=step(np.abs(p.N[...,0]),.45,.8)*step(p.z,60,110)*step(405-p.z,0,40);H=H+11*side_*ga(way(TRAP,p.y,p.z),34.)
 s=s+folds(p,H)
 if not w:return c,r,m,h,s
 p.ao=np.maximum(p.ao,.45);q=soil(p);low=step(230-p.z,0,220)*(k=='bowl');c=mix(c,.32*step(.6*G0+.6*G1,-.3,1.5),(188,180,160));c=mix(c,.30*low*step(G1+.5*G2+.6,-.6,1.4),(170,152,116));r=r+.05*step(.6*G1+.7*G2,-.2,1.5)
 if inner:
  an=np.arctan2(p.x,p.y+40);run=step(soft(83,an*7.,p.z/900+3)+.45*soft(84,an*22,p.z/300),.35,1.7)*step(395-p.z,0,26);dp=step(330-p.z,0,55);c=mix(c,.42*run*(1-.4*dp),(168,128,82));r=r+.20*run
  c=mix(c,.42*dp*step(G1+.6*G2+.8,-.6,1.4),(150,122,82));ring_=ga(p.z-(281+2.5*G2),4.2+1.2*G3*0);c=mix(c,.78*ring_*step(G2+.6*G3+1.1,-.4,1.1),(96,68,40));r=r+.30*ring_;c=mix(c,.55*step(282-p.z,0,6),(128,102,66));under=step(p.z,384,390)*step(409-p.z,0,6);c=mix(c,.45*under*step(G2+.5*G3+.4,-.4,1.2),(116,88,56));r=r+.12*dp
 else:
  if k=='bowl':
   seam=ga(p.x,1.1)*step(-p.y,150,200)*step(p.z,20,40);h=h+.02*seam;c=mix(c,.12*seam,(150,144,130))
   cw=8.5+2.*soft(91,(p.x+p.y)/16,p.z*0)+.8*G3;ck=step(cw-p.z,-.7,.7);c=mix(c,.94*ck,(150,142,124));mo=ck*step(.7*G2+.6*G3,.25,1.2);c=mix(c,.8*mo,(44,40,34));r=r+.5*ck;h=h+.05*ck
   sp=step(soft(92,(p.x+p.y)/11,p.z/11)+.5*G1,1.35,1.75)*step(200-p.z,0,150);c=mix(c,.45*sp,(140,112,66));r=r+.12*sp
   run=step(soft(93,(p.x*.8+p.y)/13,p.z/330)+.3*G1,.95,2.1)*step(p.z,60,110)*step(415-p.z,0,10);c=mix(c,.36*run,(166,140,98));r=r+.14*run
   sh=step(130-p.z,0,80)*step(soft(94,(p.x+p.y)/40,p.z/5)+.4*G2,.9,1.7);c=mix(c,.28*sh,(66,62,57));r=r+.10*sh # shoe marks
   for sx in(-1,1):d=np.hypot((p.y-118)/1.5,np.maximum(p.z-14,0))+np.where(p.x*sx>0,0,500.);u=ga(np.maximum(d-13,0),13)*step(G2+.6*G3+(.9 if sx<0 else .0),-.3,1.2);c=mix(c,.62*u,(128,76,40));r=r+.25*u
  if k=='tank':
   run=step(p.y*-1.,-275,-262)*ga(p.x-(214+3*soft(95,p.z/50,p.z*0)),5.5+4*step(740-p.z,0,200))*step(752-p.z,0,12)*np.exp(-np.maximum(752-p.z,0)/130);c=mix(c,.62*run*step(G3*.3+1.,.3,1.),(140,96,56));r=r+.2*run
   lk=step(soft(96,(p.x+p.y)/12,p.z/260)+.3*G1,1.1,2.2);c=mix(c,.24*lk,(170,154,122));c=mix(c,.35*step(500-p.z,0,40)*step(G1+G2,-.2,1.6),(160,140,104));r=r+.1*lk
   L=np.abs(soft(97,p.x/70,p.z/70)+.25*soft(98,p.x/16,p.z/16));cr=step(.028-L,0,.02)*ga(np.hypot(p.x+205,p.z-560),75);c=mix(c,.7*cr,(92,76,58)) # hairline crack at a lower corner
  if k=='lid':
   d=np.hypot(np.hypot(p.x+262,p.y-262),(p.z-848)*1.3)-9-2.6*G3;ch=step(-d,-.8,.8);c=mix(c,.95*ch,(176,164,140));r=r+.55*ch;h=h-.25*ch;c=mix(c,.4*ga(d,1.4),(84,74,60));dst=step(p.N[...,2],.5,.9)*step(.6*G1+.5*G2+.5,-.4,1.2);r=r+.16*dst;c=mix(c,.24*dst,(158,150,134))
   for x,y,R in((-120,330,36),(95,350,36)):t=ga(np.hypot(p.x-x,p.y-y)-R,1.7)*step(p.N[...,2],.5,.9)*step(G2+.8,-.6,1.1);c=mix(c,.4*t,(134,104,70));r=r+.12*t # cup rings
 if k=='bowl' and not inner: # maker's print under the glaze, behind the seat
  v=cv.remap(logo(),np.float32((p.x+32)*20),np.float32((245.5-p.y)*20),cv.INTER_LINEAR,borderValue=0)/255*step(p.z,417,419)*step(p.N[...,2],.6,.9)*(1-.6*step(p.x,14,30)*step(G3,-.6,.6));c=mix(c,.8*v,(70,84,104))
 crz=step(.016-np.abs(soft(99,(p.x+p.y)/15,p.z/15+p.y/40)),0,.012)*step(G1,.1,1.4);c=mix(c,.16*crz,(140,124,98));sc_=step(q.scr,.5,.95);c=mix(c,.16*sc_,(150,144,132));r=r+.08*sc_
 c,r,m,h,s=dirt(p,q,c,sat(np.clip(r,.08,.95)),m,h,s,grime=(96,80,56),dust=(166,158,142))
 if k=='bowl': # the inner edge of the rim: both pieces that meet there run to one tone
  g_=(np.abs(p.x)/222)**2.15+(np.abs(p.y+128)/np.where(p.y<-128,248.,294.))**2.15;e_=step(p.z,404,414) if inner else step(p.z,417,419)*step(p.N[...,2],.6,.9)*step(1.26-g_,0,.16);p.ao=p.ao*(1-e_)+.95*e_;c=mix(c,.97*e_,(190,186,172));r=r*(1-.85*e_)+.24*.85*e_
 return c,r,m,h,s
def water(p,w):
 a=n(p.S('SurfaceImperfections008',k=4.,i=11));d=np.hypot(p.x/64,(p.y+2)/50);t=step(1.06-d+.02*a,0,.16);e=np.hypot(p.x/101,(p.y+32)/99) if 0 else np.hypot(p.x,p.y+32)/100;c=full(p,(150,140,106))*(1+.01*a)[...,None];c=mix(c,.5*step(.95-e,0,.6),(112,102,74));c=mix(c,.93*t,(26,24,18));c=mix(c,.5*ga(d-.98,.07),(92,72,44));r=.05+.004*a;m=np.zeros(p.shape,'f');h=.5+.01*a;s=folds(p,.22*soft(61,p.x/34,p.y/34))
 return c,r,m,h,s
def seat(p,w):
 k=p.key.split('/')[0]
 if k in('seat','hinge'):return black(p,w,k)
 k=p.key.split('/')[0];a=sc1(p,'Plastic012A','Roughness',3.,7);G0,G1,G2,G3,G4=G_(p);c=full(p,(196,193,182))*(1+.012*a)[...,None];r=.36+.035*a;m=np.zeros(p.shape,'f');h=.5+.02*a;s=p.slope('Plastic010',4,3.,64)
 if not w:return c,r,m,h,s
 p.ao=np.maximum(p.ao,.45);q=soil(p);up=step(p.N[...,2],.4,.85);c=mix(c,.34*step(.6*G0+.6*G1,-.4,1.5),(184,172,142))
 sc_=step(q.scr,.4,.9);c=mix(c,.26*sc_,(140,130,112));r=r+.10*sc_;k_=step(p.crease+.8*step(.85-p.ao,0,.4),.15,1.);c=mix(c,.36*k_,(112,92,62))
 return dirt(p,q,c,sat(np.clip(r,.16,.95)),m,h,s,grime=(92,76,54),dust=(162,153,136))
def black(p,w,k):
 "Black moulded plastic of the seat: soft shine, a brownish black as in the game, gray scratches and edges rubbed dull."
 a=sc1(p,'Plastic012A','Roughness',3.,7);G0,G1,G2,G3,G4=G_(p);c=full(p,(28,26,24))*(1+.03*a)[...,None];r=.33+.035*a;m=np.zeros(p.shape,'f');h=.5+.02*a;s=p.slope('Plastic010',4,3.,64)
 if not w:return c,r,m,h,s
 p.ao=np.maximum(p.ao,.45);q=soil(p);up=step(p.N[...,2],.4,.85);hz=step(.6*G0+.6*G1,-.4,1.5);c=mix(c,.28*hz,(44,41,36));r=r+.05*hz
 if k=='seat':
  sit=up*ga(np.abs(p.x)-205,60)*ga(p.y+130,170);r=r-.10*sit*step(G2+.8,-.5,1.);inn=step(-(np.hypot(p.x/150,(p.y+140)/170)-1.12),-.12,.12);c=mix(c,.30*inn*step(G1+.5*G2+.7,-.5,1.2),(66,58,44));r=r+.10*inn
  d=np.hypot((p.x+196)/1.5,p.y+262)-3.4;c=mix(c,.92*step(-d,-1,.8)*up,(17,15,13));c=mix(c,.55*ga(d-1.5,2.4)*up,(92,76,58));r=r+.25*ga(d-1.,3.)*up;h=h-.12*step(-d,-.8,.8)*up # a cigarette went out here
  g=np.random.default_rng(8);sc=np.zeros(p.shape,'f')
  for i in range(34):x,y=g.choice([-1,1])*g.uniform(150,268),g.uniform(-370,60);t=g.normal(.2,.7);l=g.uniform(12,60);dx,dy=p.x-x,p.y-y;v=dx*np.cos(t)+dy*np.sin(t);sc=np.maximum(sc,ga(-dx*np.sin(t)+dy*np.cos(t)+.004*v*v*g.normal(0,1),.45)*step(l-np.abs(v),0,8)*g.uniform(.3,.9))
  c=mix(c,.36*sc*up,(92,88,81));h=h-.05*sc*up;r=r+.12*sc*up
 sc_=step(q.scr,.4,.9);c=mix(c,.20*sc_,(78,75,69));r=r+.10*sc_;e_=step(p.crest+.25*G2+.2*G3,.35,1.1);c=mix(c,.36*e_,(74,70,64));r=r+.08*e_;k_=step(p.crease+.8*step(.85-p.ao,0,.4),.15,1.);c=mix(c,.36*k_,(54,47,36));r=r+.14*k_
 return dirt(p,q,c,sat(np.clip(r,.18,.95)),m,h,s,grime=(44,38,30),dust=(74,70,62))
def chrome(p,w):
 a=sc1(p,'Metal055A','Roughness',2.6,12);G0,G1,G2,G3,G4=G_(p);k=p.key.split('/')[0];c=full(p,(178,180,180))*(1+.02*a)[...,None];r=.17+.03*a;m=np.ones(p.shape,'f');h=.5+.02*a;s=p.slope('Metal055A',2.6,1.4,12)
 if not w:return c,r,m,h,s
 p.ao=np.maximum(p.ao,.45);q=soil(p);hz=step(.7*G1+.6*G2+.3,-.3,1.4);c=mix(c,.3*hz,(140,138,130));r=r+.13*hz
 if k=='handle':b=ga(p.x-172,11)*step(G2+.5*G3+.6,-.4,.9);c=mix(c,.8*b,(172,134,76));r=r+.10*b # worn to the brass
 sp=step(.5*G2+.9*G4,1.15,1.7);c=mix(c,.7*sp,(84,66,50));r=r+.3*sp;m=m*(1-.8*sp);lm=step(p.crease+.7*step(.85-p.ao,0,.4)+.25*G3,.3,1.);c=mix(c,.6*lm,(150,156,138));r=r+.35*lm;m=m*(1-.85*lm)
 return dirt(p,q,c,sat(np.clip(r,.1,.95)),sat(m),h,s,grime=(66,58,46),dust=(150,144,130))
def hose(p,w):
 v,u=p.gu,p.gv;a,b=np.sin((u+v)*2.2),np.sin((u-v)*2.2);H=.16*(np.abs(a)+np.abs(b));t=.5*(np.abs(a)+np.abs(b));c=full(p,(150,151,149))*(.62+.5*t)[...,None];G0,G1,G2,G3,G4=G_(p);r=.36+.1*(1-t)+.02*G4;m=np.full(p.shape,.9,'f');h=.5+.05*t;s=folds(p,H)
 if w:k=step(.7*G2+.7*G3,.7,1.6);c=mix(c,.6*k,(108,78,52));r=r+.25*k;m=m*(1-.7*k);return dirt(p,soil(p),c,sat(r),sat(m),h,s,grime=(56,50,42),dust=(140,134,120))
 return c,r,m,h,s
def rust(p,w):
 G0,G1,G2,G3,G4=G_(p);a=sc1(p,'Metal041A','Roughness',1.5,4);R=rusted(p,G2,G3,G4);c=R*(1+.05*a)[...,None];r=.78+.05*a;m=np.full(p.shape,.15,'f');h=.5+.04*G4;s=p.slope('Rust004',4.,14.,4)
 if w:k=step(p.crest+.4*G3,.6,1.2);c=mix(c,.4*k,(150,120,76));r=r-.15*k;return dirt(p,soil(p),c,sat(r),m,h,s,grime=(40,30,22),dust=(130,112,90))
 return c,r,m,h,s
def rubber(p,w):
 a=sc1(p,'Rubber004','Roughness',4,91);c=full(p,(48,47,45))*(1+.05*a)[...,None];r=.78+.04*a;m=np.zeros(p.shape,'f');h=.5+.02*a;s=p.slope('Rubber004',4,6,91)
 return dirt(p,soil(p),c,sat(r),m,h,s,grime=(70,58,42),dust=(120,112,98)) if w else (c,r,m,h,s)
if __name__=='__main__':run(globals())
