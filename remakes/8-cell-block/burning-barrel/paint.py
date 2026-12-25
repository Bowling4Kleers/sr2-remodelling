"""Trash fire: boards charred in blocks with ash on top and scorched brown where the wood is still sound, cold charcoal near the middle (nothing glows: the game brings its own fire); charcoal grey burnt film, dull all over; burnt newspaper, pizza box and cans; grey ash bed with dead coals. See guide/paint.md."""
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

import zlib
BURN=dict(post=(1.,.9,.35),wide=(.5,1.,.8),longa=(.9,1.,.4),longb=(.35,.8,1.),lean=(1.,.9,.8))
def heat(p):
 "1 in the ash in the middle of the heap, 0 at 330 mm from there."
 return step(np.sqrt((p.x+12)**2+(p.y-40)**2+(1.2*(p.z-600))**2),330,60)
def blocks(u,v,seed,a,b):
 "Char breaks into blocks across the grain: distance to the nearest crack 0..1 and a random number per block."
 A_=u/a+.35*soft(seed,u/30,v/40);i=np.floor(A_);g=np.random.default_rng(seed).random(4096).astype('f');B_=v/b*(.7+.6*g[(i.astype(int)*7+13)%4096])+g[(i.astype(int)*31+5)%4096]+.30*soft(seed+1,u/9,v/16);j=np.floor(B_);fa,fb=A_-i,B_-j
 return np.minimum(np.minimum(fa,1-fa)*a,np.minimum(fb,1-fb)*b),g[(i.astype(int)*131+j.astype(int)*17)%4096]
def cells(x,y,seed,a):
 "Irregular broken pieces about a mm wide: distance to the nearest gap in mm and a random number per piece."
 X,Y=x/a+500,y/a+500;i,j=np.floor(X).astype(int),np.floor(Y).astype(int);g=np.random.default_rng(seed).random((3,65536)).astype('f');b1=np.full(x.shape,9.,'f');b2=b1.copy();rn=np.zeros(x.shape,'f')
 for di in(-1,0,1):
  for dj in(-1,0,1):
   k=((i+di)*7919+(j+dj)*104729)%65536;d=np.hypot(X-(i+di+.1+.8*g[0][k]),Y-(j+dj+.1+.8*g[1][k])).astype('f');n1=d<b1;b2=np.where(n1,b1,np.minimum(b2,d));rn=np.where(n1,g[2][k],rn);b1=np.where(n1,d,b1)
 return (b2-b1)*a*.6,rn
def crumple(x,y,seed,a):
 "Film crushed and opened again: flat facets that meet in straight sharp ridges."
 g=np.random.default_rng(seed);H=np.zeros(x.shape,'f')
 for i in range(7):
  t=g.uniform(0,np.pi);l=a*g.uniform(.7,1.9);q=(x*np.cos(t)+y*np.sin(t))/l+g.uniform(0,9)+.45*soft(seed+20+i,x/a/2.2,y/a/2.2);H+=(np.abs(q%1-.5)*2-.5)*l*.045*step(soft(seed+40+i,x/a/3,y/a/3),-.6,.8)
 return H
def wood(p,w):
 k=p.key.split('/')[0];sd=zlib.crc32(k.encode())%900+40;u,v=p.u,p.v;L=max(float(v.max()),1.);G0,G1,G2,G3,G4=G_(p);t=v/L;b=np.interp(t,[0,.5,1],BURN.get(k,(1,1,1))).astype('f')
 q=u/7.5+1.3*soft(sd,u/60,v/420)+.5*soft(sd+1,u/25,v/150);late=(q%1)**2.4*(1-step(q%1,.92,1.));fib=n(p.S('Wood051','Color',2.2,3));fine=soft(sd+5,u/1.7,v/60)
 c=full(p,(124,98,72))*(1+.09*fib+.05*fine)[...,None];c=mix(c,.5*late,(84,60,41));r=.68+.04*fib;m=np.zeros(p.shape,'f');h=.62+.04*late+.02*fine;s=p.slope('Wood051',2.2,12.,3)+folds(p,.16*late+.06*fine)
 d,rn=blocks(u,v,sd+9,13.,17.);d2,r2=blocks(u+300,v+200,sd+19,5.5,7.5)
 e=1.9*(b-.52)+.40*G1+.34*G2+.18*G3+.10*G4+.35*p.crest;ch=step(e,.10,.34);deep=step(e,.45,1.0)
 scor=step(e,-.55,.12);c=mix(c,.80*scor,(74,49,32));c=mix(c,.75*step(e,-.12,.14),(42,28,20))
 crk=step(d,1.9,.3);ck2=step(d2,1.,.15);col=full(p,(34,32,31))*(1+.30*(rn-.5)+.08*G4+.10*fine)[...,None];sheen=step(rn,.55,.95);c=mix(c,ch,col);c=mix(c,.30*ch*sheen,(72,72,74));c=mix(c,.9*ch*np.maximum(crk*(.35+.65*deep),.45*ck2),(8,7,7))
 H=ch*(-2.4*crk*(.35+.65*deep)-.6*ck2+.9*(rn-.5)*deep+.35*np.sqrt(np.clip(d,0,5)))-.8*step(e,.02,.16);s=s*(1-.8*ch)[...,None]+folds(p,H);h=h*(1-ch)+ch*(.55-.22*crk-.08*ck2+.1*(rn-.5));r=r*(1-ch)+ch*(.78-.22*sheen+.12*crk)
 glow=np.zeros((*p.shape,3),'f')
 if not w:return c,r,m,h,s,None,glow
 p.ao=np.maximum(p.ao,.40);ash=ch*step(p.N[...,2],.25,.9)*step(.7*G2+.5*G3+.3*G4+.7*(rn-.5),.35,1.3);c=mix(c,.62*ash,(142,138,132));r=r+.12*ash;gr=ch*step(-G2+.6*G3,.8,1.7);c=mix(c,.4*gr,(104,101,98))
 E_=heat(p)*ch*step(G2+.5*G3+1.2*heat(p),.75,1.6)*np.maximum(step(d,3.2,.4),.55*step(d2,1.4,.2))*(1-.7*ash);glow=E_[...,None]*np.array([255,88,20],'f');c=mix(c,.45*E_,(66,42,33))
 return c,sat(np.clip(r,.4,.97)),m,sat(h),s,None,glow
def end(p,w):
 k,nm=p.key.split('/')[:2];b=BURN.get(k,(1,1,1))[0 if nm=='ea' else 2];G0,G1,G2,G3,G4=G_(p);R=np.hypot(p.u+38,p.v+55)+2.*soft(81,p.u/40,p.v/40);q=R/5.2;late=(q%1)**2.2;ray=soft(82,np.arctan2(p.v+55,p.u+38)*90,R/40)
 c=full(p,(130,105,79))*(1+.05*ray+.05*G4)[...,None];c=mix(c,.55*late,(90,66,46));H=.14*late+.05*ray;ed=np.minimum(np.minimum(p.u,p.u.max()-p.u),np.minimum(p.v,p.v.max()-p.v));e=2.2*(b-.55)+step(ed,16,2)*1.1+.35*G2+.25*G3;ch=step(e,.35,.75);c=mix(c,.8*step(e,-.2,.4),(68,46,31));d,rn=blocks(p.u,p.v,71,10,10);cr=step(d,1.6,.2);c=mix(c,ch,full(p,(33,31,30))*(1+.35*(rn-.5))[...,None]);c=mix(c,.85*ch*cr,(8,7,7));H=H*(1-ch)-1.8*ch*cr
 r=.8+.03*G4-.1*ch*rn;s=folds(p,H);g=np.zeros((*p.shape,3),'f')
 if w:p.ao=np.maximum(p.ao,.4)
 return c,sat(r),np.zeros(p.shape,'f'),.55+.05*late-.2*ch*cr,s,None,g
def flakes(p,seed,mm):
 "Curled scales of burnt sheet: height and crack."
 a=soft(seed,p.u/mm,p.v/mm);f=a*2.2+.4*soft(seed+1,p.u/mm*3,p.v/mm*3);i=f%1;return i,step(np.minimum(i,1-i),.10,.02)
def paper(p,w):
 G0,G1,G2,G3,G4=G_(p);u,v=p.u,p.v;L=float(v.max());x=u+3*soft(51,u/70,v/90);y=v+3*soft(52,u/90,v/60)
 c=full(p,(172,165,148))*(1+.02*G4)[...,None];r=.88+.02*G4;h=.6+.01*G4;H=1.1*soft(53,u/16,v/150)+.7*soft(54,u/50,v/26)+.12*soft(55,u/3,v/3);s=folds(p,H)
 # columns of small print, headlines and one grey picture per sheet
 cx=(x+400)%50;ci=np.floor((x+400)/50);ln=(y%4.);rn=np.random.default_rng(5).random(4096).astype('f');li=np.floor(y/4.);wd=rn[((ci*57+li*13+np.floor(cx/2.3)*7)%4096).astype(int)];tx=step(cx,3,4)*step(cx,47,46)*step(ln,.9,1.3)*step(ln,3.2,2.8)*(wd>.18)*(rn[((ci*91+np.floor(li/19))%4096).astype(int)]>.12);c=mix(c,.52*tx,(62,60,58))
 hd=(np.floor(y/76)+ci)%4==0;hy=(y%76);big=hd*step(hy,6,7)*step(hy,18,17)*(rn[((np.floor(x/6.5)*17+ci*5)%4096).astype(int)]>.22)*step(x%6.5,1.,1.6)*step(cx,3,4)*step(cx,47,46);c=np.where((hd*(hy<24))[...,None],full(p,(172,165,148)),c);c=mix(c,.8*big,(40,39,38))
 pic=((np.floor(y/152)+2*ci)%5==2)*step(cx,3,4)*step(cx,47,46)*step(y%152,40,41)*step(y%152,112,111);c=mix(c,pic,full(p,(112,109,102))*(1+.28*soft(56,x/16,y/16))[...,None])
 fl,ck=flakes(p,57,11)
 if not w:return c,r,np.zeros(p.shape,'f'),h,s,None,np.zeros((*p.shape,3),'f')
 p.ao=np.maximum(p.ao,.4);t=v/L;e=step(t,.52,1.02)*1.9+step(t,.10,0.)*.9-.52+.42*G1+.35*G2+.16*G3+.10*G4;c=mix(c,.35,(140,126,98));c=mix(c,.55*step(e,-.75,-.05),(150,108,58));c=mix(c,.85*step(e,-.2,.12),(78,46,26));ch=step(e,.08,.26);c=mix(c,ch,full(p,(36,35,35))*(1+.35*(fl-.5))[...,None]);c=mix(c,.85*ch*ck,(9,9,9));gy=ch*step(e+.4*G3,.95,1.7);c=mix(c,.72*gy,(134,131,127));c=mix(c,.5*ch*(1-gy)*tx,(66,66,68))
 s=s+folds(p,ch*(1.4*fl-1.2*ck));h=h-.08*ch*ck;r=r-.12*ch*(1-gy);return c,sat(r),np.zeros(p.shape,'f'),h,s,None,np.zeros((*p.shape,3),'f')
def roll(p,w):
 nm=p.key.split('/')[1];U_,V_=p.u-p.u.max()/2,(p.v-p.v.max()/2)*1.18;R=np.hypot(U_,V_);t=np.arctan2(V_,U_);q=(R+t/(2*np.pi)*5.4+.9*soft(61,U_/16,V_/16))/5.4;f=q%1;G0,G1,G2,G3,G4=G_(p);wall=step(f,.0,.12)*step(f,.52,.40);c=mix(full(p,(30,27,24)),wall,full(p,(158,149,128))*(1+.05*G4)[...,None]);b=1. if nm=='eb' else .35;e=b+.5*G2+.3*G3;c=mix(c,.95*step(e,.3,.8),full(p,(31,29,28))*(1+.5*wall)[...,None]);H=2.4*wall
 if w:p.ao=np.maximum(p.ao,.4)
 return c,full(p,(1,1,1))[...,0]*.9,np.zeros(p.shape,'f'),.3+.35*wall,folds(p,H),None,np.zeros((*p.shape,3),'f')
O_=np.array([-469.,-19,640]);un=lambda a:np.array(a,float)/np.linalg.norm(a);E1,E2=un((349,455,0)),un((421,-323,-220))
_L=[]
def script():
 "Red border line and script lettering of the lid, 2 pixels per mm."
 S=1148;i=Image.new('L',(S,S));d=ImageDraw.Draw(i);d.rectangle((26,26,S-26,S-26),outline=255,width=13);d.rectangle((50,50,S-50,S-50),outline=255,width=3);f=font('segoescb.ttf',150)
 for t,x,y in(("Mic's",130,190),('Pizza',210,350)):d.text((x,y),t,255,font=f)
 d.line((190,560,560,540),fill=255,width=9);return np.array(i,'f')/255
def card(p,w,lid):
 G0,G1,G2,G3,G4=G_(p);q=np.stack([p.x,p.y,p.z],-1)-O_;a,b=q@E1,q@E2;flat=np.abs(p.N[...,2])>.6
 if lid and not _L:_L.append(script())
 c=full(p,(176,170,156) if lid else (126,106,82))*(1+.03*G4)[...,None];flute=np.sin(a/3.6*np.pi)*(~flat)*0+np.sin((a-b)/3.3*np.pi)*(~flat);r=.84+.03*G4;h=.6+.02*G4+.05*flute;H=.12*np.sin(b/3.4*np.pi)*flat*.5+.6*soft(63,a/60,b/60)+.25*flute;s=folds(p,H)
 if lid:
  v=cv.remap(_L[0],np.float32(a*2),np.float32(b*2),cv.INTER_LINEAR,borderValue=0)*(p.N[...,2]>.5)*step(G4+.5*G3,2.2,1.2);c=mix(c,.88*v,(150,38,32))
 edge=np.minimum(574-250*(1-np.clip(b/574,0,1))**1.3-a,574-300*np.clip(a/574,0,1)**1.2-b)
 if not w:return c,r,np.zeros(p.shape,'f'),h,s,None,np.zeros((*p.shape,3),'f')
 p.ao=np.maximum(p.ao,.4);so=soil(p)
 for x,y,R in((150,300,60),(300,130,75),(90,130,40)):
  if lid:z=np.hypot(a-x,b-y)+9*G2;c=mix(c,.42*step(R-z,0,8),(126,100,62));c=mix(c,.3*ga(z-R,4),(92,68,40))
 e=edge-24*G1-30*G2-13*G3-6*G4;c=mix(c,.6*step(e,190,60),(142,98,52));c=mix(c,.88*step(e,84,38),(74,43,25));ch=step(e,46,30);fl,ck=flakes(p,65,13);c=mix(c,ch,full(p,(32,31,31))*(1+.4*(fl-.5))[...,None]);c=mix(c,.85*ch*ck,(9,9,9));gy=step(e+8*G3,6,-14);c=mix(c,.6*gy,(128,125,120));spot=step(G2+.7*G3+.3*G4,1.35,1.8);c=mix(c,.8*spot,(58,38,26));smk=step(.8*G0+.6*G2,.1,1.5);c=mix(c,.38*smk,(74,66,56))
 s=s+folds(p,ch*(1.3*fl-1.1*ck));r=r-.10*ch*(1-gy);g=np.zeros((*p.shape,3),'f');c,r,m,h,s=dirt(p,so,c,sat(r),np.zeros(p.shape,'f'),h-.06*ch*ck,s,grime=(40,34,28),dust=(120,115,106));return c,r,m,h,s,None,g
def board(p,w):return card(p,w,False)
def lid(p,w):return card(p,w,True)
def bag(p,w):
 G0,G1,G2,G3,G4=G_(p);X,Y=p.x+12,p.y-40;R=np.hypot(X,Y);t=np.arctan2(Y,X);z=p.z-312
 R_=R+.7*np.maximum(296-z,0);U_,V_=R_*np.cos(t),R_*np.sin(t);H=.95*crumple(U_,V_,131,70)+.65*crumple(U_+300,V_,171,27)+.35*crumple(U_,V_+300,211,11)
 for i,(k,a,o) in enumerate(((23,1.9,1.2),(61,.9,2.7))):
  q=t*k/np.pi/2+o+.30*soft(90+i,X/160,Y/160);H=H+a*(1-2*np.abs((q%1)-.5)*2)*step(soft(98+i,X/90,Y/90),-1.,.8)
 c=full(p,(56,56,58))*(1+.03*np.clip(H,-3,3)+.04*G3+.03*G4)[...,None];r=.90+.015*G4+.02*G2;m=np.zeros(p.shape,'f');h=.5+.02*np.clip(H,-3,3);s=folds(p,H)
 if not w:return c,r,m,h,s,None,np.zeros((*p.shape,3),'f')
 p.ao=np.maximum(p.ao,.35);so=soil(p);d=R-205+22*G2+30*G1+9*G3
 c=mix(c,.30*step(G0+.6*G1,-.2,1.6),(47,46,47));soot=step(d+40*G0,210,20);c=mix(c,.70*soot,(33,32,31));r=r+.03*soot;ml=step(d,62,20);bub=soft(104,X/5,Y/5);c=mix(c,.95*ml,full(p,(28,26,25))*(1+.15*bub)[...,None]);r=r*(1-ml)+ml*(.88+.03*bub);s=s*(1-.55*ml)[...,None]+folds(p,ml*(1.7*soft(105,X/11,Y/11)+.6*bub));br=ga(d-78,16);c=mix(c,.35*br,(66,50,38))
 # burnt holes with shrunken rims
 for a,q,o in((-2.2,370,26),(-1.35,330,19),(.55,410,30),(2.5,395,22),(-.5,450,15),(1.7,440,18)):
  e=np.hypot(X-q*np.cos(a),Y-q*np.sin(a))+4*G2+3*G3;c=mix(c,.93*step(e,o,o-3),(15,14,13));c=mix(c,.85*ga(e-o-4,4),(46,36,30));s=s+folds(p,2.6*ga(e-o-4,4));c=mix(c,.30*ga(e-o,16),(66,56,48))
 ash=step(p.N[...,2],.3,.9)*step(.8*G1+.35*G3+.45*G4+.8*soot,1.2,2.3);c=mix(c,.30*ash,(112,109,105));r=r+.04*ash;low=step(z,60,5)*step(G2+.6*G3+.7,-.3,1.2);c=mix(c,.4*low,(62,57,51));r=r+.03*low
 c,r,m,h,s=dirt(p,so,c,sat(np.clip(r,.84,.98)),m,h,s,grime=(34,32,30),dust=(84,82,79));return c,r,m,h,s,None,np.zeros((*p.shape,3),'f')
def ash(p,w):
 X,Y=p.x+12,p.y-40;R=np.hypot(X,Y);G0,G1,G2,G3,G4=G_(p);d,rn=cells(X,Y,111,21.);d2,r2=cells(X,Y,113,7.5);big=step(soft(115,X/60,Y/60)+.5*soft(116,X/22,Y/22),.0,.45);fl=soft(117,X/3,Y/3);sm=soft(118,X/1.3,Y/1.3)
 c=full(p,(134,130,124))*(1+.05*fl+.05*sm+.05*G3)[...,None];co=full(p,(31,29,28))*(1+.5*(rn-.5)+.08*sm)[...,None];lump=big*step(d,.6,2.4)*step(rn,.25,.35);crumb=step(d2,.4,1.4)*(r2>.62);c=mix(c,lump,co);c=mix(c,.9*crumb*(1-lump),(46,43,41));c=mix(c,.45*lump*step(r2+.2*fl,.5,1.),(120,117,112));H=lump*(4.5*np.sqrt(np.clip(d,0,8)/8)+2*rn)+crumb*(1-lump)*1.5+.5*fl+.2*sm+3*G2;r=.95-.18*lump
 g=np.zeros((*p.shape,3),'f')
 if w:
  p.ao=np.maximum(p.ao,.4);ho=step(R,190,40)*step(.8*G1+.8*G2+.4,.0,1.3);E_=ho*big*step(d,2.6,.3)*step(rn+.15*fl,.2,.7);E_=np.maximum(E_,.55*ho*lump*step(rn,.80,.95));g=E_[...,None]*np.array([255,90,20],'f');c=mix(c,.45*E_,(66,42,33))
 return c,sat(r),np.zeros(p.shape,'f'),sat(.45+.05*np.clip(H,-3,5)),folds(p,H),None,g
def char(p,w):
 G0,G1,G2,G3,G4=G_(p);d,rn=cells(p.x+.6*p.z,p.y-.45*p.z,121,8.);ck=step(d,1.2,.15);f=soft(122,(p.x+.6*p.z)/2,(p.y-.45*p.z)/2);c=full(p,(35,33,32))*(1+.4*(rn-.5)+.08*f)[...,None];c=mix(c,.85*ck,(9,8,8));up=step(p.N[...,2],.2,.9);a=up*step(rn+.3*f,.35,1.);c=mix(c,.6*a,(138,134,128));H=-1.3*ck+.2*f;ho=step(-p.N[...,2],-.55,.25);E_=ho*np.maximum(ck,.35)*(1-a);g=E_[...,None]*np.array([255,84,18],'f')
 if w:p.ao=np.maximum(p.ao,.45)
 return mix(c,.40*E_,(66,42,33)),sat(.8-.2*rn+.1*a),np.zeros(p.shape,'f'),.5-.2*ck,folds(p,H),None,g if w else g*0
def can(p,w):
 G0,G1,G2,G3,G4=G_(p);u,v=p.u,p.v;V_=float(v.max());c,r,m,h,s=brushed(p,w,(150,150,150),.36,3.);bd=step(v,V_*.24,V_*.27)*step(v,V_*.80,V_*.77);wv=v+7*np.sin(u/22.);lab=mix(full(p,(140,34,30)),step(wv,V_*.55,V_*.553)*step(wv,V_*.66,V_*.657),(196,190,178));a=bd*step(G3+.6*G4+.8*G2,1.0,.4);c=mix(c,a,lab);m=m*(1-a);r=r+.12*a;H=.8*G3+.5*soft(131,u/9,v/9);s=s+folds(p,H)
 if w:
  p.ao=np.maximum(p.ao,.4);e=.7*G2+.5*G3+.25*G4+.3;so=step(e,-.2,.7);c=mix(c,.86*so,(38,34,32));m=m*(1-.85*so);r=r+.35*so;b=step(e,-.7,-.1)*(1-so);c=mix(c,.5*b,(112,82,52));a2=step(p.N[...,2],.2,.9)*step(G3+.5*G4,.4,1.4);c=mix(c,.5*a2,(142,138,132));m=m*(1-.8*a2);r=r+.3*a2
 return c,sat(np.clip(r,.25,.95)),sat(m),h,s,None,np.zeros((*p.shape,3),'f')
def _cold(f):return lambda p,w:f(p,w)[:5] # no glow
wood,end,paper,roll,board,lid,bag,ash,char,can=[_cold(f) for f in (wood,end,paper,roll,board,lid,bag,ash,char,can)]
if __name__=='__main__':run(globals())
