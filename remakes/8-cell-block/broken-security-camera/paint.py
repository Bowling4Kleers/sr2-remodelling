"""Smashed box camera: warm grey hammered paint scraped to steel at the dents and corners, black crackle plastic front and rear with a label frame, black anodised lens rubbed to brass-grey on its ribs, green circuit board in the break, crazed broken glass. See guide/paint.md."""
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
 gy,gx=np.gradient(cv.GaussianBlur(H.astype('f'),(0,0),.7));return np.stack([-gx,gy],-1)*p.s
SL,CL_=np.sin(np.radians(8.6)),np.cos(np.radians(8.6));LS,LC=np.sin(np.radians(25)),np.cos(np.radians(25))
def loc(p):
 "Place in the housing: across, forward, up from its middle."
 y,z=p.y-59,p.z-122;return p.x,-CL_*y-SL*z,-SL*y+CL_*z
def far(p):
 "Place on the lens: distance along its axis, radius, angle."
 x,y,z=p.x+2,p.y+77,p.z-102;h=-LC*y-LS*z;u=-LS*y+LC*z;return h,np.hypot(x,u),np.arctan2(u,x)
def case(p,w):
 G0,G1,G2,G3,G4=G_(p);X,V,W_=loc(p);side=step(np.abs(p.N[...,0]),.6,.9);tb=step(np.abs(p.N[...,2]),.6,.9);g=soft(3,p.u/3.2,p.v/3.2)
 # sunk side field, slots across top and bottom, seam of the lower tray
 fx=np.maximum(np.abs(V)-130,np.abs(W_+1)-38);rr=np.hypot(np.maximum(np.abs(V)-121,0),np.maximum(np.abs(W_+1)-29,0))-9;fld=np.where((np.abs(V)>121)&(np.abs(W_+1)>29),rr,fx);inn=side*step(fld,.7,-.7)
 v0=V-62.;sl=np.maximum(np.abs((v0+35.2)%6.4-3.2)-1.7,np.maximum(np.abs(v0)-35.2,np.abs(X)-39));slot=tb*step(sl,.35,-.35)*step(np.abs(p.N[...,0]),.4,.2)
 H=.02*g-1.1*inn-1.2*slot;seam=side*ga(W_+43.5,.45);H=H-.5*seam
 c=full(p,(128,128,124))*(1+.022*g)[...,None];c=mix(c,.75*inn,(98,98,97));r=.50+.03*g;m=np.zeros(p.shape,'f');h=.6+.02*g-.2*slot;c=mix(c,slot,(14,14,14));r=r+.4*slot;c=mix(c,.6*seam,(40,40,38));s=folds(p,H)
 if not w:return c,r,m,h,s
 p.ao=np.maximum(p.ao,.4);q=soil(p);c=mix(c,.30*step(.7*G0+.7*G1,-.4,1.4),(110,106,94));c=mix(c,.22*step(-G1+.5*G2,.1,1.6),(143,143,138))
 # blows: the dent on the left, the rear lower left and the front upper right corner
 hit=1.25*ga(np.hypot(V+15,(W_+4)*1.15),24)*(X<-40)+1.0*ga(np.hypot(V+135,np.hypot(W_+45,(X+60)*.6)),32)+1.3*ga(np.hypot(V-140,np.hypot(W_-46,X-60)),26)
 e=.55*G3+.45*soft(8,p.u/7,p.v/7)+.3*soft(9,p.u/2.6,p.v/2.6)+hit+.95*p.crest+.25*G2;bare=step(e,1.36,1.46);rim=sat(cv.GaussianBlur(bare,(0,0),max(1.,.5*p.s))*1.8)*(1-bare)
 c=mix(c,.95*bare,(122,120,116));m=m+.9*bare;r=r-.10*bare;h=h-.08*bare;c=mix(c,.4*rim,(176,174,166));rst=bare*step(soft(10,p.u/5,p.v/5)+.4*G3,.25,1.);c=mix(c,.8*rst,(106,70,46));m=m*(1-.85*rst);r=r+.32*rst
 halo=sat(cv.GaussianBlur(rst,(0,0),max(1.,2.4*p.s))*1.5)*(1-bare);c=mix(c,.30*halo,(128,96,66))
 # long scrapes where something struck it
 g_=np.random.default_rng(6);sc=np.zeros(p.shape,'f')
 for i in range(16):v1=-15+g_.normal(0,26);w1=-4+g_.normal(0,16);t=-.5+g_.normal(0,.22);l=g_.uniform(8,32);a,b=V-v1,W_-w1;sc=np.maximum(sc,ga(-a*np.sin(t)+b*np.cos(t),.35)*step(l-np.abs(a*np.cos(t)+b*np.sin(t)),0,5))
 sc=sc*(X<-40)*side;c=mix(c,.75*sc,(178,176,170));m=m+.6*sc;r=r-.12*sc;s=s+folds(p,-.12*bare-.12*sc)
 # torn hole in the middle of the dent, lips pushed inward
 a=np.arctan2(W_+4,V+15);hr=np.hypot(V+15,W_+4)-6.5-1.6*np.sin(3*a+1)-1.1*np.sin(5*a);hole=(X<-40)*side*step(hr,.5,-.3);lip=(X<-40)*side*ga(hr-1.6,1.5);c=mix(c,.8*lip,(140,137,130));m=m+.7*lip;c=mix(c,hole,(10,10,10));m=m*(1-hole);r=r*(1-hole)+.95*hole;s=s+folds(p,-1.8*hole-.8*lip)
 run=side*step(soft(12,V/5,W_/70)+.4*G2,1.,2.);c=mix(c,.28*run,(96,84,64));dst=step(p.N[...,2],.5,.9)*step(G1+.6*G2+.8,-.3,1.4);c=mix(c,.38*dst,(138,130,112));r=r+.12*dst
 return dirt(p,q,c,sat(np.clip(r,.25,.95)),sat(m),h,s,grime=(52,46,38),dust=(142,134,116))
def dark(p,w):
 G0,G1,G2,G3,G4=G_(p);X,V,W_=loc(p);g=soft(14,p.u/1.5,p.v/1.5);k=p.key.split('/')[0];rear=k=='rear';c=full(p,(41,41,42))*(1+.05*g)[...,None];r=.58+.05*g;m=np.zeros(p.shape,'f');h=.5+.03*g;H=.03*g
 if rear:
  x=-X;fr=np.maximum(np.abs(x)-52,np.abs(W_-29)-10.5);H=H-.35*step(fr,.4,-.4)+.35*ga(fr-1,.8);sl=np.maximum(np.abs(x)-33,np.abs(W_+30)-2.6);so=step(sl,.4,-.4);H=H-.9*so;c=mix(c,.8*so,(12,12,12))
  t=text(x,W_-29);c=mix(c,(.93 if not w else .93-.5*step(G4+.8*G3,1.1,1.9))*t,(206,203,190));r=r-.05*t
 s=folds(p,H)
 if not w:return c,r,m,h,s
 p.ao=np.maximum(p.ao,.35);q=soil(p);c=mix(c,.30*step(G1+.6*G2,.0,1.6),(62,59,53));r=r+.08*step(G1,.2,1.4)
 if k=='front':
  d=np.hypot(X,W_);t=np.arctan2(W_,X);e=np.maximum(-X-62,-W_-43);b=ga(np.maximum(np.minimum(np.abs(np.hypot(X+44,W_+24)-25),40),0),3.)*(X<-15)*(W_<4);c=mix(c,.55*b*step(G4+.7*G3+.6,-.2,1.),(120,118,112));g_=np.random.default_rng(4);H2=np.zeros(p.shape,'f')
  for a0,x0,w0,l in((2.5,-44,-2,44),(2.05,-24,20,30),(-1.95,-40,-42,12),(2.9,-60,-8,16),(1.0,18,26,28)):
   u_=(X-x0)*np.cos(a0)+(W_-w0)*np.sin(a0);v_=-(X-x0)*np.sin(a0)+(W_-w0)*np.cos(a0)+1.6*np.sin(u_/4.)+.8*np.sin(u_/1.7);k_=ga(v_,.38)*(u_>0)*step(l-u_,0,6);H2=H2-.7*k_;c=mix(c,.9*k_,(9,9,9));c=mix(c,.4*ga(v_-1.,.5)*(u_>0)*step(l-u_,0,6),(104,103,99))
  s=s+folds(p,H2)
 e=p.crest*.9+.5*G3+.4*G4;wr=step(e,.95,1.5);c=mix(c,.45*wr,(94,92,87));sc_=step(q.scr,.42,.9);c=mix(c,.4*sc_,(100,98,92))
 return dirt(p,q,c,sat(np.clip(r,.3,.95)),m,h,s,grime=(46,41,34),dust=(134,126,110))
def text(x,y):
 "SEC CAMERA on the rear label, as on the old picture."
 W,Hh=1000,200;i=Image.new('L',(W,Hh));d=ImageDraw.Draw(i);f=font('arialbd.ttf',118);t='SEC CAMERA';b=d.textbbox((0,0),t,font=f);d.text(((W-b[2]-b[0])/2,(Hh-b[3]-b[1])/2),t,255,font=f);a=np.array(i,'f')/255
 return cv.remap(a,np.float32(x*9.6+W/2),np.float32(-y*9.6+Hh/2),cv.INTER_LINEAR,borderValue=0)
def lens(p,w):
 h_,R,t=far(p);G0,G1,G2,G3,G4=G_(p);g=soft(16,p.u/1.6,p.v/1.6);k=p.key.split('/')[0];inside=(k=='hood')*step(-(p.N[...,1]*-LC+p.N[...,2]*-LS),.2,-.2)*0
 rib=((h_>16.4)*(h_<40.6)+(h_>57.2)*(h_<69.6))*(k=='barrel');n_=np.where(h_<50,44,56);tooth=np.clip(np.sin(t*n_)*2.2,-1,1);H=.03*g+.42*rib*tooth
 c=full(p,(33,33,35))*(1+.04*g)[...,None];r=.42+.04*g+.1*rib;m=np.full(p.shape,.25,'f');h=.55+.02*g
 inn=(k=='hood')*(p.v*0+1.)*step((p.N[...,1]*-LC+p.N[...,2]*-LS),.25,.55)
 if k=='hood':stepc=np.sin(h_*1.15);H=H+.16*inn*np.clip(stepc*3,-1,1);r=r+.4*inn;c=mix(c,.7*inn,(17,17,18));m=m*(1-inn)
 if k=='barrel':
  for s_,a0 in(('3',1.9),('5',1.55),('8',1.2),('15',.85),('30',.5)):
   i=Image.new('L',(120,120));d=ImageDraw.Draw(i);f=font('arialbd.ttf',84);b=d.textbbox((0,0),s_,font=f);d.text(((120-b[2]-b[0])/2,(120-b[3]-b[1])/2),s_,255,font=f);A_=np.array(i,'f')/255
   T=cv.remap(A_,np.float32(60-(t-a0)*33.4*15),np.float32(60-(h_-48.8)*15),cv.INTER_LINEAR,borderValue=0);c=mix(c,.85*T,(196,194,184))
 s=folds(p,H)
 if not w:return c,r,m,h,s
 p.ao=np.maximum(p.ao,.35);q=soil(p);e=1.0*p.crest+.5*G3+.35*G4+.45*rib*(tooth>.3)+.25*G2;wr=step(e,1.05,1.5)*(1-.8*inn);c=mix(c,.75*wr,(132,126,114));m=m+.6*wr;r=r-.08*wr
 lip=step(h_,114,118.5)*(k=='hood');b=lip*step(G3+.5*G4+.9*ga(np.angle(np.exp(1j*(t+2.0-np.pi*2))),.6),.4,1.2);c=mix(c,.8*b,(144,140,130));m=m+.65*b;r=r-.1*b
 sc_=step(q.scr,.40,.9);c=mix(c,.45*sc_*(1-inn),(120,117,110));up=step(p.N[...,2],.4,.9)*(1-inn*.4)*step(G1+.7*G2+.7,-.3,1.3);c=mix(c,.36*up,(126,118,102));r=r+.25*up;m=m*(1-.6*up)
 return dirt(p,q,c,sat(np.clip(r,.2,.96)),sat(m),h,s,grime=(38,34,29),dust=(134,126,110))
def glass(p,w):
 h_,R,t=far(p);G0,G1,G2,G3,G4=G_(p);c=full(p,(30,36,42));c=mix(c,.5*step(np.sin(t*2+1.),0,1),(46,34,62));c=mix(c,.35*step(np.cos(t-2.),.2,1),(74,82,88));r=np.full(p.shape,.10,'f');m=np.full(p.shape,.1,'f');h=np.full(p.shape,.5,'f');H=np.zeros(p.shape,'f')
 if not w:return c,r,m,h,folds(p,H)
 g_=np.random.default_rng(9);k=np.zeros(p.shape,'f')
 for i in range(17):a0=g_.uniform(0,6.28);d=np.angle(np.exp(1j*(t-a0-.05*np.sin(R/2.+i))))*R;k=np.maximum(k,ga(d,.16)*step(R,g_.uniform(8,18),g_.uniform(19,22)))
 for r0 in(17.,23.5,28.):k=np.maximum(k,ga(R-r0-1.1*np.sin(t*7+r0)-.5*np.sin(t*17),.15)*step(np.sin(t*3+r0),-.1,.3))
 c=mix(c,.8*k,(168,178,176));r=r+.5*k;H=H-.3*k;c=mix(c,.35*step(G4+.5*G3,.6,1.8),(104,102,94));r=r+.25*step(G3+.5*G4,.1,1.6);return c,sat(r),m,h,folds(p,H)
def board(p,w):
 X,V,W_=loc(p);u,v=X,W_;g=soft(18,p.u/2,p.v/2);c=full(p,(34,74,48))*(1+.05*g)[...,None];r=.42+.03*g;m=np.zeros(p.shape,'f');H=np.zeros(p.shape,'f')
 tr=step(np.abs(u%3.4-1.7),.45,.3)*(np.sin(np.floor(u/3.4)*2.1+np.floor(v/9)*1.7)>-.2);c=mix(c,.7*tr,(62,112,70));rng=np.random.default_rng(2)
 for i in range(34):
  x0,y0=rng.uniform(-60,30),rng.uniform(-44,30);a,b=[(6,2.2),(2.2,5),(4.5,4.5),(9,3.2)][rng.integers(4)];q=np.maximum(np.abs(u-x0)-a/2,np.abs(v-y0)-b/2);o=step(q,.2,-.2);col=[(24,24,25),(168,142,98),(150,60,40),(178,176,168)][rng.integers(4)];c=mix(c,o,col);H=H+1.3*o*step(q,0,-.5);j=step(q,1.3,1.)*step(np.abs((u if a>b else v)%2.2-1.1),.45,.25)*(1-o);c=mix(c,.9*j,(176,174,166));m=m*(1-o)+.8*j
 if w:G0,G1,G2,G3,G4=G_(p);d=step(G2+.6*G3+.6,-.2,1.4);c=mix(c,.4*d,(92,86,74));r=r+.3*d;c=c*.8
 return c,sat(r),sat(m),np.full(p.shape,.5,'f'),folds(p,H)
def steel(p,w):
 c,r,m,h,s=brushed(p,w,(150,148,142),.38)
 if not w:return c,r,m,h,s
 G0,G1,G2,G3,G4=G_(p);q=soil(p);rst=step(.6*G3+.6*G4+.5*(1-p.ao)+.3*G2,.55,1.2);c=mix(c,.75*rst,(108,74,50));m=m*(1-.8*rst);r=r+.3*rst;return dirt(p,q,c,sat(r),sat(m),h,s,grime=(46,40,33),dust=(134,126,110))
def post(p,w):
 G0,G1,G2,G3,G4=G_(p);g=soft(20,p.u/2.6,p.v/2.6);c=full(p,(104,104,102))*(1+.02*g)[...,None];r=.52+.03*g;m=np.zeros(p.shape,'f');h=.6+.02*g;s=folds(p,.02*g)
 if not w:return c,r,m,h,s
 p.ao=np.maximum(p.ao,.4);q=soil(p);c=mix(c,.3*step(.7*G0+.7*G1,-.3,1.5),(100,96,86));e=1.*p.crest+.55*G3+.4*G4+.3*G2;b=step(e,1.3,1.42);c=mix(c,.9*b,(134,132,126));m=m+.85*b;r=r-.08*b;ru=b*step(G4+.5*G2,.0,.9);c=mix(c,.8*ru,(108,72,48));m=m*(1-.85*ru);r=r+.3*ru
 cut=ga((p.z-262)-(p.x+p.y)*.6+38,3.)*step(-p.y+54,-6,10)*step(G4+.4*G3+.7,-.1,.8);c=mix(c,.7*cut,(176,173,166));m=m+.7*cut;run=step(soft(22,p.u/6,p.z/110)+.4*G1,1.,2.);c=mix(c,.3*run,(92,78,58));s=s-0*s+folds(p,.02*g-.10*b)
 return dirt(p,q,c,sat(np.clip(r,.25,.95)),sat(m),h,s,grime=(50,44,36),dust=(140,132,114))
def lamp(p,w):
 c,r,m,h,s=steel(p,w)
 front=p.key.startswith('lamp');X,V,W_=loc(p);R=np.hypot(X-57,W_+32) if front else np.hypot(X-36,W_-4);l=step(R,5.7,5.3);c=mix(c,l,(92,18,16));r=r*(1-l)+.16*l;m=m*(1-l);return c,sat(r),sat(m),h,s*(1-l)[...,None]
def cable(p,w,col):
 g=soft(24,p.u/3,p.v/3);c=full(p,col)*(1+.05*g)[...,None];r=.45+.04*g;m=np.zeros(p.shape,'f');X,V,W_=loc(p);v=p.v if p.v.max()>p.u.max() else p.u;e=step(v,v.max()-7,v.max()-6.4);c=mix(c,e,(172,104,62));m=m+.9*e;r=r-.1*e
 if w:G0,G1,G2,G3,G4=G_(p);c=mix(c,.3*step(G3,.0,1.5),(110,102,88))
 return c,sat(r),m,np.full(p.shape,.5,'f'),folds(p,.02*g)
def red(p,w):return cable(p,w,(142,34,28))
def black(p,w):return cable(p,w,(30,30,31))
if __name__=='__main__':run(globals())
