"""Picnic table of the cell block: dark stained softwood planks rubbed pale where people sit and eat, carved and burnt, on dull galvanized pipe with rust at the welds. See guide/paint.md."""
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
Q=6
def carved():
 "Knife work in the three top planks, seen from above: x -1105..1105, y -411..411."
 im=Image.new('L',(2210*Q,822*Q),0);d=ImageDraw.Draw(im);g=np.random.default_rng(5);xy=lambda x,y:((x+1105)*Q,(411-y)*Q)
 def cut(L,w=1.5):
  for (a,b),(c,e) in zip(L,L[1:]): # every stroke is a few straight cuts that run past the corner
   v=np.array([c-a,e-b]);n_=np.linalg.norm(v)+1e-6;v=v/n_
   for _ in range(2):j=g.normal(0,.35,4);d.line([xy(a+j[0]-v[0]*1.2,b+j[1]-v[1]*1.2),xy(c+j[2]+v[0]*1.4,e+j[3]+v[1]*1.4)],fill=255,width=int(w*Q*g.uniform(.7,1.1)))
 S={'3':[(0,1),(.6,1),(.25,.58),(.6,.3),(.3,0),(0,.1)],'R':[(0,0),(0,1),(.5,.85),(.5,.6),(0,.5),(.55,0)],'D':[(0,0),(0,1),(.5,.75),(.5,.25),(0,0)],'S':[(.55,.9),(.2,1),(0,.75),(.5,.35),(.35,0),(0,.1)],'T':[(0,1),(.6,1),(.3,1),(.3,0)],'L':[(0,1),(0,0),(.5,0)],'I':[(0,0),(0,1)],'F':[(.5,1),(0,1),(0,.5),(.4,.5),(0,.5),(0,0)],'E':[(.5,1),(0,1),(0,.5),(.4,.5),(0,.5),(0,0),(.5,0)],'J':[(.5,1),(.5,.2),(.25,0),(0,.2)],'K':[(0,0),(0,1),(0,.5),(.5,1),(0,.5),(.55,0)],'+':[(.25,.2),(.25,.8),(.25,.5),(0,.5),(.5,.5)],'M':[(0,0),(0,1),(.35,.4),(.7,1),(.7,0)],'7':[(0,1),(.55,1),(.2,0)],'9':[(.5,.6),(.1,.55),(.05,.95),(.5,.95),(.5,.6),(.3,0)]}
 def word(t,x,y,h,turn=0.,w=1.6):
  c,s=np.cos(np.radians(turn)),np.sin(np.radians(turn));u=0.
  for ch in t:
   if ch!=' ':cut([(x+(u+a*h*.8)*c-b*h*s,y+(u+a*h*.8)*s+b*h*c) for a,b in S[ch]],w)
   u+=h*(.78 if ch!='I' else .3)
 word('3RD ST',290,-60,52,4,2.2);word('LIFER',-640,-330,34,-3);word('J+K',560,300,38,176);word('M7',-420,330,30,12);word('E',820,-250,30,-8)
 for k in range(4): # days counted
  x=-300+k*38
  for i in range(4):cut([(x+i*7,-40+g.normal(0,1.5)),(x+i*7+g.normal(0,1.5),-12)],1.2)
  if k<3:cut([(x-4,-34),(x+26,-18)],1.2)
 a=np.linspace(0,2*np.pi,9);cut([(-820+22*np.cos(t),40+22*np.sin(t)) for t in a],1.3);cut([(-842,40),(-798,40)],1.2)
 for i in range(60):x,y,l,t=g.uniform(-1050,1050),g.uniform(-400,400),g.uniform(14,75),g.normal(0,.5)+(np.pi/2 if g.random()<.4 else 0);d.line([xy(x,y),xy(x+l*np.cos(t),y+l*np.sin(t))],fill=int(g.uniform(70,170)),width=max(1,int(g.uniform(.4,.9)*Q)))
 return np.asarray(im,'f')/255
_K=[]
def wood(p,w):
 import zlib
 k=p.key.split('/')[0];sd=zlib.crc32(k.encode())%9000+40;g=np.random.default_rng(sd);u,a=p.x,p.y;b=p.z;end=step(np.abs(p.N[...,0]),.75,.93);a0=dict(top0=-284.,top1=2.,top2=286.,benchin=713.8,benchout=884.).get(k,float(a.mean()));W_=250. if k.startswith('top') else 150.;zt=747. if k.startswith('top') else 407.
 al=a-a0;off=g.uniform(-60,60);dp=g.uniform(50,120)
 A_=al-off+14*soft(sd,u/420,u*0+3)+3*soft(sd+1,u/130,a/45);B_=b-zt-dp+13*soft(sd+2,u/460,u*0+7)+3*soft(sd+3,u/120,b/40);q=np.hypot(A_,B_)/6.2+.10*soft(sd+4,u/60,a/7);knot=np.zeros(p.shape,'f');halo=knot.copy()
 for i in range(5 if W_>200 else 4):
  ku=g.uniform(-1050,1050);ka=g.uniform(-.4,.4)*W_;r=g.uniform(7,15);d=np.hypot((u-ku)/1.4,al-ka)*(1+.1*soft(sd+20+i,u/16,a/16));m=np.exp(-(d/(2.2*r))**2);q=q*(1-m)+m*(d/3.8+i);knot=np.maximum(knot,step(d,r*1.05,r*.85));halo=np.maximum(halo,ga(d-r,3.2))
 f=q%1;late=f**2.4*(1-step(f,.92,1.));fib=n(p.S('Wood051','Color',2.2,3,True));s_=np.where(np.abs(p.N[...,2])>.6,a,b);fine=soft(sd+5,u/60,s_/1.6)*(1-end);t=.90+.2*g.random();up=step(p.N[...,2],.6,.95);dn=step(-p.N[...,2],.6,.95)
 c=full(p,(74,53,41))*(t+(.10*fib*(1-end)+.06*fine))[...,None];c=mix(c,.50*late,(58,40,31));c=mix(c,.75*knot,(38,26,20));c=mix(c,.5*halo,(34,23,18));c=mix(c,.3*step(soft(sd+6,u/260,s_/40),-.4,1.6),(82,56,42))
 r=.62+.04*fib-.03*late;m=np.zeros(p.shape,'f');h=.6+.07*late+.028*fib+.03*fine+.02*knot;s=p.slope('Wood051',2.2,20.,3,True)*(1-.8*end)[...,None];c=mix(c,.4*end,(62,46,36));r=r+.12*end
 if not w:return c,r,m,h,s
 p.ao=np.maximum(p.ao,.42);G=soil(p);G0,G1,G2,G3,G4=G_(p);L=soft(sd+12,u/190,s_/6.)*(1-end)
 c=mix(c,.36*step(.7*G0+.5*G1+.3*L,-.2,1.6),(66,49,39))
 # rubbed pale along the places of eight people, and on the edges
 seat=np.max([ga(p.x-x,190) for x in(-700.,-235.,235.,700.)],0);e=-.60+.62*up*seat*(ga(np.abs(p.y)-285,120) if W_>200 else 1.)+.42*G1+.32*G2+.26*G3+.45*L+1.05*p.crest-.6*dn+.25*up*step(np.abs(p.x),900,1105);bare=step(e,.30,1.0);c=mix(c,.66*bare,(122,91,69));c=mix(c,.4*bare*step(late,.25,.8),(98,68,50));r=r+.10*bare;h=h-.03*bare*(1-late)
 grey=bare*step(G0+.6*G2,.0,1.5);c=mix(c,.45*grey,(108,97,86))
 # splits from the ends
 dist=1105-np.abs(u);cr=step(np.abs(soft(sd+14,u/420,s_/16)),.05,.0)*step(soft(sd+15,u/220,s_/26)+1.1*np.exp(-dist/110),.95,1.6)*(1-end);c=mix(c,.88*cr,(20,14,11));h=h-.28*cr
 if k.startswith('top'):
  if not _K:_K.append(carved())
  im=_K[0];im=cv.GaussianBlur(im,(0,0),.35*Q/max(p.s,1.)) if p.s<Q else im;v=cv.remap(im,np.float32((p.x+1105)*Q),np.float32((411-p.y)*Q),cv.INTER_LINEAR,borderValue=0)*up;new=step(G1,-.4,1.);c=mix(c,.85*v,(166,130,98));c=mix(c,.7*v*(1-new),(40,29,22));h=h-.34*v;rim=sat(cv.GaussianBlur(v,(0,0),max(1.,1.*p.s))*1.8)*(1-v);c=mix(c,.35*rim,(48,35,27));h=h+.04*rim
  gg=np.random.default_rng(17)
  for i in range(16): # cigarette burns
   x,y=gg.uniform(-1000,1000),gg.uniform(-395,395);d=np.hypot((p.x-x)/gg.uniform(1,1.9),p.y-y)-4.2;kk=up*step(-d,-3.5,1.5);c=mix(c,.9*kk,(18,14,12));h=h-.10*up*step(-d,-.8,.8)
  for x,y,R in((-610,-260,42),(-560,-215,42),(180,60,38),(660,-330,40),(905,250,44)):d=np.hypot(p.x-x,p.y-y)-R;kk=up*ga(d,2.6)*step(G2+.6*G3+.9,-.5,1.);c=mix(c,.5*kk,(44,32,25))
  kk=up*step(G1+.7*G2,1.1,1.8);c=mix(c,.45*kk,(46,33,26));r=r-.12*kk # old spills
 # rust runs out of the bolts
 X=np.array([-868.,868.]+([0.] if W_>200 else []));D=np.array([-80.,80.] if W_>200 else [-42.,42.])
 for x in X:
  for y in D:d=np.hypot(p.x-x,al-y);kk=up*(ga(np.maximum(d-10.5,0),3.4)+.5*ga(al-y,6)*np.exp(-np.maximum(np.abs(p.x-x)-10,0)/26));c=mix(c,.62*sat(kk),(62,37,24))
 scr=step(G.scr,.42,.9);c=mix(c,.36*scr,(150,120,94));h=h-.03*scr;c=mix(c,.35*dn,(66,52,43))
 return dirt(p,G,c,sat(np.clip(r,.3,.95)),m,h,s,grime=(34,27,22),dust=(104,90,77))
def zinc(p,w):
 a=sc1(p,'Metal041A','Roughness',1.5,4);b=sc1(p,'Metal049B','Roughness',2.4,5);G0,G1,G2,G3,G4=G_(p);k=p.key.split('/')[0];c=full(p,(128,136,131))*(1+.07*a+.02*G4)[...,None];r=.50+.07*a+.03*b;m=np.full(p.shape,.80,'f');h=.5+.035*a;s=p.slope('Metal041A',1.5,6.,4)
 if not w:return c,r,m,h,s
 p.ao=np.maximum(p.ao,.4);q=soil(p);c=mix(c,.42*step(.7*G0+.6*G1,-.4,1.4),(104,112,107));wh=step(G1+.6*G2,.5,1.7);c=mix(c,.40*wh,(166,168,160));r=r+.16*wh;m=m*(1-.45*wh) # white bloom of old zinc
 weld=np.zeros(p.shape,'f')
 if k=='loop':weld=np.maximum(ga(np.hypot(np.abs(p.y)-262.5,0)*0+np.abs(p.z-296)-17.5,4.)*step(262.5-np.abs(p.y),14,22),step(p.z,700,714)+step(p.z,372,381)*step(np.abs(p.y),600,700))
 if k=='cross':weld=step(np.abs(p.y),231,237)
 if k=='brace':weld=step(318-p.z,0,10)+step(p.z,676,690)
 weld=sat(weld);h=h+.10*weld*(1+.4*np.sin(p.y*1.3+p.x*1.1));rs=step(1.0*weld+.45*G2+.5*G3+.35*G4+.35*step(70-p.z,0,60)+.4*p.crest,1.05,1.65);R=rusted(p,G2,G3,G4);c=c*(1-.85*rs)[...,None]+R*.85*rs[...,None];r=r+.28*rs;m=m*(1-.9*rs);halo=sat(cv.GaussianBlur(rs,(0,0),max(1.,4*p.s))*1.5)*(1-rs);c=mix(c,.30*halo,(128,98,70))
 if k=='loop': # shoes polish the run on the floor, the floor scrapes it below
  t=step(80-p.z,0,40)*step(np.abs(p.y),330,400)*step(680-np.abs(p.y),0,60);pol=t*step(p.N[...,2],.1,.8)*step(G2+.5*G3+.6,-.4,1.1);c=mix(c,.5*pol,(176,178,172));r=r-.18*pol;k2=step(26-p.z+8*G3,0,24);c=mix(c,.5*k2,(74,66,56));r=r+.14*k2
 sc_=step(q.scr,.42,.9);c=mix(c,.34*sc_,(178,180,174));r=r-.05*sc_
 return dirt(p,q,c,sat(np.clip(r,.2,.95)),sat(m),h,s,grime=(50,46,39),dust=(140,134,122))
def bolt(p,w):
 a=sc1(p,'Metal041A','Roughness',1.5,4);_,G1,G2,G3,G4=G_(p);c=full(p,(138,140,134))*(1+.05*a)[...,None];r=.46+.05*a;m=np.full(p.shape,.85,'f');h=.5+.02*a;s=p.slope('Metal041A',1.5,5.,4)
 if w:k=step(.6*G3+.6*G4+.5,-.2,1.1);R=rusted(p,G2,G3,G4);c=c*(1-.75*k)[...,None]+R*.75*k[...,None];r=r+.3*k;m=m*(1-.9*k);return dirt(p,soil(p),c,sat(r),sat(m),h,s,grime=(40,32,25),dust=(136,124,110))
 return c,r,m,h,s
if __name__=='__main__':run(globals())
