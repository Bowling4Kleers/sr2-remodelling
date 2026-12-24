"""Door keypad: aged off-white plastic case, black key block with worn printed words, grey rubber keys, dark red display, off-white plastic trunking for the wires. See guide/paint.md."""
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
Q=16 # pixels per mm of the print
X0,Z0,W_,H_=-124.,1284.,248,142 # the picture covers the front from x -124 and z 1284
def prints():
 "All printed words of the front in two pictures: light words on the black blocks and dark ones on keys and case, and the red figures of the display."
 L,D,R=[Image.new('L',(W_*Q,H_*Q),0) for _ in range(3)]
 def put(im,t,x,z,h,w=None,name='arialbd.ttf',k=255):
  f=font(name,int(h*Q*1.4));q=f.getbbox(t);cap=f.getbbox('H');g=Image.new('L',(q[2]-q[0]+4,cap[3]-cap[1]+int(h*Q*.5)),0);ImageDraw.Draw(g).text((2-q[0],int(h*Q*.2)-cap[1]),t,fill=k,font=f);sc_=h*Q/(cap[3]-cap[1]);W=int(g.width*sc_);W=min(W,int(w*Q)) if w else W;g=g.resize((max(W,1),max(int(g.height*sc_),1)),Image.LANCZOS)
  im.paste(k,(int((x-X0)*Q-g.width/2),int((Z0+H_-z)*Q-g.height/2)),g)
 over=('ALL','INSTANT','DELAY','RESET','','WATCH','SPECIAL','PARTIAL','POLICE')
 for i in range(9):
  x,z=52.+25*(i%3),1402.-20.4*(i//3);put(D,str(i+1),x,z,7.)
  if over[i]:put(L,over[i],x,z+8.6,2.6,20)
 put(D,'0',52.,1340.8,7.);put(L,'BYPASS',52.,1349.4,2.6,20);put(D,'COMMAND',89.5,1340.8,4.6)
 for i,(a,b) in enumerate((('ESC','MENU'),('PREV',''),('NEXT',''),('ENT','YES'))):
  x=47.2+18.9*i;put(D,a,x,1303.,3.6,12)
  if b:put(L,b,x,1312.6,2.6)
 d=ImageDraw.Draw(L)
 for i,s in((1,1),(2,-1)):x,z=(47.2+18.9*i-X0)*Q,(Z0+H_-1312.6)*Q;d.polygon([(x-1.6*Q,z+s*1.1*Q),(x+1.6*Q,z+s*1.1*Q),(x,z-s*1.3*Q)],fill=255)
 # sixteen figures of straight strokes, like the real glass display
 SEG={'A':'abcefgh','R':'abefghn','E':'adefgh','1':'bc','I':'adjm','S':'acdfgh','O':'abcdef','N':'bcefkn',' ':''}
 st=dict(a=((0,1),(1,1)),b=((1,1),(1,.5)),c=((1,.5),(1,0)),d=((0,0),(1,0)),e=((0,0),(0,.5)),f=((0,.5),(0,1)),g=((0,.5),(.5,.5)),h=((.5,.5),(1,.5)),j=((.5,1),(.5,.5)),m=((.5,.5),(.5,0)),k=((0,1),(.5,.5)),n=((.5,.5),(1,0)))
 dr=ImageDraw.Draw(R)
 for i,ch in enumerate('  AREA 1 IS ON  '):
  x=-43+(i-7.5)*8.1
  for q,((a,b),(c,e)) in st.items():
   P=lambda u,v:((x-2.4+4.8*(.08+.84*u)+(v-.5)*.9-X0)*Q,(Z0+H_-(1398.2+8.6*(.05+.9*v)))*Q);on=q in SEG[ch] and not(i==9 and q=='c');dr.line([P(a,b),P(c,e)],fill=255 if on else 34,width=int(.95*Q))
 return [np.asarray(k,'f')/255 for k in(L,D,R)]
_P=[]
def pr(p,i):
 if not _P:_P.extend(prints())
 k=cv.GaussianBlur(_P[i],(0,0),.35*Q/max(p.s,1.)) if p.s<Q else _P[i]
 return cv.remap(k,np.float32((p.x-X0)*Q),np.float32((Z0+H_-p.z)*Q),cv.INTER_LINEAR,borderValue=0)*step(-p.N[...,1],.6,.9)
def abs_(p,w,tone,k=3.2):
 a=sc1(p,'Plastic004','Roughness',k,4);b=sc1(p,'Plastic010','Roughness',2.4,5);_,G1,G2,G3,G4=G_(p);return full(p,tone)*(1+.018*a+.012*G4)[...,None],.46+.045*a+.03*b,np.zeros(p.shape,'f'),.55+.012*a,p.slope('Plastic004',k,5.,4)
def case(p,w):
 c,r,m,h,s=abs_(p,w,(206,201,187));G0,G1,G2,G3,G4=G_(p);front=step(-p.N[...,1],.6,.9);back=step(p.N[...,1],.7,.95)
 # maker letters, printed small at the lower right; label on the back
 lab=back*step(-np.maximum(np.abs(p.x)-32,np.abs(p.z-1330)-19),-.2,.2);c=mix(c,.85*lab,(188,188,184));r=r-.1*lab
 for i,z in enumerate((1343,1338,1333,1325,1320)):k=lab*step(-np.abs(p.z-z)+.9,-.2,.2)*step(28-7*(i%3)-(p.x+28)*.5,0,.5)*step(np.sin(p.x*2.9+i*2)+.6*np.sin(p.x*7.1+i),-.7,-.4);c=mix(c,.75*k,(58,58,58))
 for i,x in enumerate((-95.,95.)): # key holes for the wall screws
  k=back*step(4.2-np.hypot(p.x-x,p.z-1385),0,.5);k=np.maximum(k,back*step(-np.maximum(np.abs(p.x-x)-2,np.abs(p.z-1391)-6),0,.4));c=mix(c,.95*k,(22,21,20));h=h-.4*k
 if not w:return c,r,m,h,s
 p.ao=np.maximum(p.ao,.42);q=soil(p);c=mix(c,.42*step(.7*G0+.6*G1,-.6,1.5),(192,179,148)) # sun and smoke turn it yellow
 u=np.maximum(np.abs(p.x-76)-44,np.abs(p.z-1356)-66);k=front*np.exp(-np.maximum(u,0)/11)*step(G1+.6*G2+.9,-.6,1.3);c=mix(c,.46*k,(118,106,88));r=r-.05*k # hands round the keys
 k=front*ga(np.maximum(np.abs(p.x)-121.,np.abs(p.z-1353)-81.5),1.3);c=mix(c,.55*k*step(G2+.9,-.4,1.),(84,75,62));r=r+.1*k
 k=front*step(p.x,-126,-100)*0;t=np.min([np.maximum(np.abs(p.z-z)-1.7,0)+np.maximum(np.abs(p.x+48)-w2/2,0) for z,w2 in((1359.,90.),(1345.8,112.),(1332.6,131.),(1319.4,131.),(1306.2,112.),(1293.,90.))],0);k=front*np.exp(-t/2.4)*step(G2+.6*G3+.9,-.5,1.2);c=mix(c,.45*k,(86,77,64));r=r+.08*k
 e=.9*p.crest+.45*G2+.4*G3+.2*G4;k=step(e,1.62,1.85);c=mix(c,.38*k,(180,172,154));h=h-.05*k;r=r+.12*k
 sc_=step(q.scr,.42,.88);c=mix(c,.42*sc_,(158,150,134));h=h-.04*sc_;r=r+.1*sc_;D=step(.7*G3+.8*G4,1.95,2.4);c=mix(c,.4*D,(74,66,56))
 up=step(p.N[...,2],.6,.95);c=mix(c,.4*up*step(G1+1,-.5,1.2),(130,121,104));r=r+.14*up
 return dirt(p,q,c,sat(np.clip(r,.2,.95)),m,h,s,grime=(58,51,42),dust=(150,142,126))
def panel(p,w):
 a=sc1(p,'Plastic010','Roughness',2.4,6);_,G1,G2,G3,G4=G_(p);c=full(p,(19,19,21))*(1+.06*a)[...,None];r=.36+.05*a;m=np.zeros(p.shape,'f');h=.5+.012*a;s=p.slope('Plastic010',2.4,4.,6);t=pr(p,0)
 if w:
  q=soil(p);gone=step(.7*G2+.7*G3+.5*G4+.6*ga(np.hypot(p.x-52,p.z-1349),14),1.,1.6);t=t*(1-.85*gone)
 c=mix(c,.86*t,(168,168,166));r=r+.12*t
 if w:
  k=step(G2+.5*G3,-.3,1.5);c=mix(c,.30*k,(52,49,45));r=r+.12*k;k=step(q.scr,.4,.85);c=mix(c,.4*k,(76,74,71));r=r+.12*k
  return dirt(p,q,c,sat(np.clip(r,.15,.95)),m,h,s,grime=(62,55,46),dust=(132,125,112))
 return c,r,m,h,s
def window(p,w):
 a=sc1(p,'Plastic010','Roughness',2.4,8);_,G1,G2,G3,G4=G_(p);c=full(p,(17,9,10));r=.10+.03*a;m=np.zeros(p.shape,'f');h=.5+.006*a;s=p.slope('Plastic010',2.4,1.5,8);t=pr(p,2);gl=cv.GaussianBlur(t,(0,0),max(1.,1.3*p.s));c=c+gl[...,None]*np.array((44,5,5),'f');c=mix(c,sat(t*1.02)*.96,(214,40,34))
 if w:
  q=soil(p);k=step(G2+.6*G3,.1,1.7);c=mix(c,.07*k,(122,112,100));r=r+.14*k;k=step(q.scr,.4,.85);c=mix(c,.28*k,(104,92,88));r=r+.18*k
  return dirt(p,q,c,sat(np.clip(r,.06,.9)),m,h,s,grime=(48,42,36),dust=(120,112,100))
 return c,r,m,h,s
def key(p,w):
 a=sc1(p,'Rubber004','Color',1.6,3);_,G1,G2,G3,G4=G_(p);N_=p.key.split('/')[0][4:];g=np.random.default_rng(sum(map(ord,N_)));c=full(p,(133,129,126))*(1+.03*a+g.uniform(-.035,.035))[...,None];r=.56+.04*a;m=np.zeros(p.shape,'f');h=.5+.02*a;s=p.slope('Rubber004',1.6,4.5,3);t=pr(p,1)
 used={'1':.9,'4':.6,'7':.5,'0':1.,'com':.8,'ent':1.1,'5':.4}.get(N_,.15)
 if w:gone=step(.6*G3+.7*G4+.5*G2+.9*used,1.2,2.);t=t*(1-.8*gone)
 c=mix(c,.92*t,(24,24,26))
 if w:
  q=soil(p);x,z=float(p.x.mean()),float(p.z.mean());d=np.hypot((p.x-x)/(8 if N_!='com' else 20),(p.z-z)/5.5);k=used*step(1.15-d+.15*G3,0,.8);c=mix(c,.26*k*(1-t),(112,103,92));r=r-.17*k;k=step(d,.85,1.4);c=mix(c,.38*k,(84,77,68));r=r+.08*k
  return dirt(p,q,c,sat(np.clip(r,.2,.95)),m,h,s,grime=(52,46,38),dust=(142,134,120))
 return c,r,m,h,s
def tube(p,w):
 "Hard plastic trunking that covers the wires: two shells snapped together, moulded grain, no metal under it."
 a=sc1(p,'Plastic004','Roughness',3.2,4);b=sc1(p,'Plastic010','Roughness',2.4,5);G0,G1,G2,G3,G4=G_(p);foot='foot' in p.key;c=full(p,(188,185,175))*(1+.016*a+.012*G4)[...,None];r=.52+.045*a+.03*b;m=np.zeros(p.shape,'f');h=.55+.012*a;s=p.slope('Plastic004',3.2,8.5,4)
 seam=(not foot)*step(np.abs(p.N[...,0]),.8,.95)*step(.55-np.abs(p.y-9.),0,.3);h=h-.35*seam;c=c*(1-.72*seam)[...,None];r=r+.15*seam # where the cover snaps on
 if not w:return c,r,m,h,s
 p.ao=np.maximum(p.ao,.42);q=soil(p);c=mix(c,.40*step(.7*G0+.6*G1,-.6,1.5),(178,166,136)) # turned yellow like the case
 e=.9*p.crest+.45*G2+.4*G3+.2*G4+.35*step(260-p.z,0,240);k=step(e,1.5,1.8);c=mix(c,.42*k,(206,202,190));h=h-.05*k;r=r+.12*k # edges knocked pale
 sc_=step(q.scr,.4,.86);c=mix(c,.40*sc_,(150,145,132));h=h-.04*sc_;r=r+.1*sc_
 k=step(170-p.z+30*G2,0,60)*step(np.sin(p.z*.9+7*G1+3*G2)+.8*G3+.5*G4,1.15,1.7);c=mix(c,.55*k,(52,49,46));r=r-.06*k # black rubber from shoes
 k=step(110-p.z+30*G2+12*G3,0,100);c=mix(c,.5*k,(108,99,84));r=r+.12*k;k=ga(p.z-900,140)*step(G1+.6*G2+.4,-.4,1.3);c=mix(c,.26*k,(132,121,102));r=r-.05*k # floor dirt, hands
 k=step(p.z,1228,1258);c=mix(c,.4*k*step(G2+.9,-.5,1.),(110,101,86))
 return dirt(p,q,c,sat(np.clip(r,.2,.95)),m,h,s,grime=(58,51,42),dust=(150,142,126))
def dark(p,w):
 a=sc1(p,'Plastic010','Roughness',2.4,6);_,G1,G2,G3,G4=G_(p);c=full(p,(15,15,15))*(1+.05*a)[...,None];r=.7+.03*a;s=p.slope('Plastic010',2.4,3.,6)
 if w:c=mix(c,.4*step(G2+.7*G3,-.2,1.4),(66,60,51));r=r+.12*step(G3,-.3,1.2);return dirt(p,soil(p),c,sat(r),np.zeros(p.shape,'f'),.5+.02*a,s,grime=(48,42,35),dust=(112,104,92))
 return c,r,np.zeros(p.shape,'f'),.5+.02*a,s
def zinc(p,w):
 c,r,m,h,s=brushed(p,w,(160,158,152),.34,3.);_,G1,G2,G3,G4=G_(p);X=np.sign(p.x)*29;u,v=p.x-X,p.y;t=.7;a_,b_=u*np.cos(t)+v*np.sin(t),-u*np.sin(t)+v*np.cos(t);k=np.maximum(step(.62-np.abs(a_),0,.25)*step(2.9-np.abs(b_),0,.4),step(.62-np.abs(b_),0,.25)*step(2.9-np.abs(a_),0,.4))*step(p.N[...,2],.6,.9);c=mix(c,.92*k,(16,15,14));h=h-.45*k;m=m*(1-k);r=r+.4*k
 if w:k=step(.6*G3+.6*G4+.5,-.1,1.4);c=mix(c,.45*k,(112,108,100));r=r+.22*k;return dirt(p,soil(p),c,sat(r),sat(m),h,s,grime=(48,41,31),dust=(140,132,115))
 return c,r,m,h,s
if __name__=='__main__':run(globals())
