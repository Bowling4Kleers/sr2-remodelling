"""Old hot-dip zinc sheet with spangle, white oxide and rust at the seams; black plastic bag. See guide/paint.md."""
from painter import *
ga=lambda a,b:np.exp(-(a/b)**2)
def full(p,c):return np.broadcast_to(np.array(c,'f'),(*p.shape,3)).copy()
@lru_cache(20)
def noise(seed):t=cv.GaussianBlur(np.random.default_rng(seed).standard_normal((512,512),dtype='f'),(0,0),1.1);return t/t.std()
def tex(seed,a,b,mm):return cv.remap(noise(seed),np.float32((a/mm*2+256)%510),np.float32((b/mm*2+256)%510),cv.INTER_LINEAR)
def grain(p,seed,mm):
 "Soft random patches of about mm size by real position, so they run on from piece to piece."
 o=np.zeros(p.shape,'f')
 for ax in range(3):a,b=[(p.y,p.z),(p.x,p.z),(p.x,p.y)][ax];o+=np.abs(p.N[...,ax])*tex(seed,a,b,mm)
 return o
def rusted(p,G2,G3,G4):c=full(p,(88,63,49))*(1+.08*G3+.05*G4)[...,None];c=mix(c,.4*step(G2+.5*G4,.2,1.6),(122,82,55));return mix(c,.4*step(-G2+.6*G3,.3,1.6),(58,45,39))
@lru_cache(1)
def crystals():
 "Tile of zinc crystals: every cell has one random shade."
 from scipy.spatial import cKDTree
 g=np.random.default_rng(4);q=g.random((1500,2));v=g.standard_normal(1500).astype('f');Q=np.concatenate([q+(i,j) for i in(-1,0,1) for j in(-1,0,1)]);y,x=np.mgrid[0:1024,0:1024]/1024.;_,k=cKDTree(Q).query(np.stack([x.ravel(),y.ravel()],1),workers=4);return cv.GaussianBlur(v[k%1500].reshape(1024,1024),(0,0),.8)
def around(p):return np.arctan2(p.y,p.x)
def places(p):
 "Flat places in millimetres: round the can and up, or from above on the lid and floor."
 up=np.abs(p.N[...,2])>.6;a=around(p)*320;return np.where(up,p.x,a),np.where(up,p.y,p.z)
def spangle(p,mm=430):u,v=places(p);k=1024/mm;return cv.remap(crystals(),np.float32((u*k)%1023),np.float32((v*k)%1023),cv.INTER_LINEAR)
@lru_cache(1)
def print_():
 im=Image.new('L',(1500,520),0);f=font('ariblk.ttf',460);d=ImageDraw.Draw(im);b=d.textbbox((0,0),'BLK C',font=f);g=Image.new('L',(b[2]-b[0],b[3]-b[1]),0);ImageDraw.Draw(g).text((-b[0],-b[1]),'BLK C',fill=255,font=f);g=np.asarray(g.resize((1380,480),Image.LANCZOS)).copy()
 for x in(173,490,880,1275):g[:,x-15:x+15]=0 # bridges of the stencil
 im=np.zeros((520,1500),'f');im[20:500,60:1440]=g/255.;return cv.GaussianBlur(im,(0,0),2.)
def zinc(p,w,lid=False):
 k=p.key;o=n(p.S('PaintedMetal014','Roughness',3,4));sp=spangle(p);R=np.hypot(p.x,p.y);a=around(p);side=np.abs(p.N[...,2])<.6;body='body' in k
 c=full(p,(170,173,174))*(1+.085*sp+.015*o)[...,None];r=.44+.05*o-.045*sp;m=np.full(p.shape,.66,'f');h=.5+.012*sp+.01*o;s=p.slope('PaintedMetal014',3.,11.,3);ink=np.zeros(p.shape,'f');pan=ink;edge=ink
 if body:
  t=np.cos(16*a+.4);end=step(p.z-7*np.abs(t),118,136)*step(-p.z-7*np.abs(t),-742,-724);sq=np.tanh(t*4.2);pan=sq*end;edge=np.exp(-(t/.24)**2)*end;h=h+.26*pan
  lap=ga((a-np.pi/2+.31)*rad(p.z),1.1)*side;h=h+.12*step((a-np.pi/2+.31)*rad(p.z),-.8,.8)*side*(np.abs((a-np.pi/2+.31)*rad(p.z))<14)*np.clip(1-(a-np.pi/2+.31)*rad(p.z)/14,0,1)
  u=np.float32(((a+np.pi/2)*rad(p.z)+107)*6.4+60);v=np.float32((834-p.z)*6.4);ink=cv.remap(print_(),u,v,cv.INTER_LINEAR,borderMode=cv.BORDER_CONSTANT)*(p.y<0)
 if not w:
  if body:c=mix(c,.85*ink,(34,34,35))
  return c,r,m,h,s
 p.ao=np.maximum(p.ao,.35);G0,G1,G2,G3,G4=[grain(p,q,b) for q,b in((3,300),(5,110),(6,36),(7,12),(8,4.))]
 c=mix(c,.42*step(G0+.6*G1,-.3,1.5),(192,194,193));c=mix(c,.42*step(-G0+.6*G1+.25*G2,0,1.7),(134,138,140)) # chalky and dull areas
 c=c*(1+.05*pan-.10*edge)[...,None]
 wh=step(.7*G2+.8*G3+.5*G4+.5*G1,1.75,2.7);c=mix(c,.38*wh,(196,197,193));r=r+.26*wh;m=m*(1-.6*wh);h=h+.03*wh # white oxide
 scr=np.maximum(0,tex(61,(p.x+p.y)*.12+p.z,(p.y-p.x)*.03+p.z*.02,3.5)-1.9)*side+np.maximum(0,tex(62,p.x*.05+p.y,p.x*.03-p.y*.02,3.5)-1.9)*(~side);c=mix(c,sat(.6*scr),(194,196,198));r=r-.12*sat(scr)
 if body:
  fade=1-.7*step(.6*G2+.8*G3+.6*G4,.75,1.4);c=mix(c,.85*ink*fade,(36,36,37));r=r+.18*ink*fade;m=m*(1-.8*ink*fade)
  for sg in(-1,1): # the wire handles rub an arc on the sheet
   q=np.hypot(((a if sg>0 else np.mod(a,2*np.pi)-np.pi)*rad(p.z))/1.05,(p.z-694)*1.0);arc=ga(p.z-691-8*np.sin(G1*2),7.)*step(-np.abs((a if sg>0 else np.mod(a,2*np.pi)-np.pi)*rad(p.z)),-54,-44)*(p.x*sg>0);c=mix(c,.55*arc*step(G3+.8,-.8,.8),(118,84,60));r=r+.1*arc
 # rust starts at the foot, in the seams and on worn edges
 low=np.exp(-np.maximum(p.z,0)/16.)*side+(.75 if 'floor' in k else 0)+.55*ga(p.z-32,4.5)*side*(p.z<60);e=1.0*low+.5*p.crest*(R>280)*(p.z<40)+.5*G2+.4*G3+.25*G4;ru=step(e,1.05,1.75)*np.where(side,step(-p.z,-150,-60)+.75*step(1.2*p.crest+.8*G2+.5*G3+.5*G4,2.3,3.),1)
 if lid:ru=np.maximum(ru,step(.8*G1+.6*G2+.4*G3+.9*ga(np.hypot(p.x+110,p.y+60),46),1.75,2.6)*.8)
 R_=rusted(p,G2,G3,G4);halo=sat(cv.GaussianBlur(ru,(0,0),max(1.,6*p.s))*1.4)*(1-ru);c=mix(c,.4*halo,(134,104,78));c=c*(1-.88*ru)[...,None]+R_*(.88*ru)[...,None];r=r+.32*ru;m=m*(1-.92*ru);h=h+.05*ru*(1+.4*G4)
 run=side*step(.8*tex(11,a*320,p.z*.10,11)+.5*G1,.5,1.8);c=mix(c,.38*run,(112,106,96));r=r+.12*run # dried drips
 mud=side*step(-p.z,-170,-10)*step(G1+.6*G2+.6,-.8,1.2);c=mix(c,.40*mud,(118,106,90));r=r+.15*mud
 if lid:
  gro=sum(ga(R-q,6.) for q in(249,223,203,177,159,133,115,89))*.5+ga(R-268,8.);wet=step(.7*G1+.6*G2+.5*gro,.35,1.5);c=mix(c,.42*wet,(126,118,104));r=r+.16*wet;m=m*(1-.4*wet)
  st=ga(R-(150+26*np.sin(2*a+.5)+9*np.sin(5*a)),5.)*step(G2+.4,-.5,.8)*step(np.cos(a+2.2),-.1,.5);c=mix(c,.45*st,(186,186,180)) # tide mark of a dried puddle
  hand=ga(np.hypot(p.x+4,p.y),80)*step(G2+.6*G3+.6,-.4,1.2);c=mix(c,.30*hand,(98,94,88));r=r-.05*hand
 return dirt(p,soil(p),c,sat(r),sat(m),h,s,grime=(60,53,45),dust=(150,144,132))
def rad(z):return np.interp(z,[0,30,600,960],[299.,299.5,311.,329.]).astype('f')
def lid(p,w):return zinc(p,w,True)
def inside(p,w):return zinc(p,w)
def wire(p,w):
 a=n(p.S('Metal009','Roughness',4,3));c=full(p,(138,138,136))*(1+.05*a)[...,None];r=.40+.05*a;m=np.full(p.shape,.95,'f');h=.5+.02*a;s=p.slope('Plastic004',4.,8.,3)
 if w:G2,G3,G4=[grain(p,q,b) for q,b in((6,26),(7,8),(8,3.))];low=ga(p.z-694,12)*step(G2+1.2,-.2,.6);k=step(.6*G2+.5*G3+.4*G4+.5-1.5*low,-.1,1.);c=c*(1-.85*k)[...,None]+rusted(p,G2,G3,G4)*(.85*k)[...,None];r=r+.34*k;m=m*(1-.9*k);return dirt(p,soil(p),c,sat(r),sat(m),h,s,grime=(52,44,38),dust=(140,132,118))
 return c,r,m,h,s
def rust(p,w):
 a=n(p.S('PaintedMetal014','Roughness',4,3));c=full(p,(146,145,141))*(1+.04*a)[...,None];r=.44+.05*a;m=np.full(p.shape,.9,'f');h=.5+.02*a;s=p.slope('Rust004',4.,8.,3)
 if w:G2,G3,G4=[grain(p,q,b) for q,b in((6,20),(7,7),(8,2.6))];k=step(.6*G2+.6*G3+.4*G4-.5*p.crest+.2,-.6,.9);c=c*(1-.85*k)[...,None]+rusted(p,G2,G3,G4)*(.85*k)[...,None];r=r+.34*k;m=m*(1-.9*k);return dirt(p,soil(p),c,sat(r),sat(m),h,s,grime=(52,44,38),dust=(140,132,118))
 return c,r,m,h,s
def bag(p,w):
 a=around(p)*335;u,v=places(p);o=n(p.S('Plastic004','Roughness',4,3));A=tex(31,a+.35*p.z+6*tex(33,a,p.z,40),p.z*.16,8.);B=tex(32,a-.5*p.z+5*tex(34,a,p.z,30),p.z*.22,5.);C=tex(35,u,v,26)
 c=full(p,(36,37,40))*(1+.04*o)[...,None];r=.34+.05*o+.03*B;m=np.zeros(p.shape,'f');h=.5+.13*np.tanh(A)+.07*np.tanh(B)+.05*C;s=p.slope('Plastic004',4.,4.,3)
 if w:
  G1,G2,G3=grain(p,5,90),grain(p,6,28),grain(p,7,9);pale=step(np.abs(A)*.8+.5*G2,1.0,2.2);c=mix(c,.30*pale,(92,94,99));dst=step(G1+.6*G2+.4*G3+.3*p.N[...,2],.0,1.7);c=mix(c,.30*dst,(112,107,98));r=r+.20*dst
  low=np.exp(-np.maximum(p.z-850,0)/9.);c=mix(c,.25*low,(100,98,96))
  return dirt(p,soil(p),c,sat(r),m,h,s,grime=(40,37,33),dust=(136,130,119))
 return c,r,m,h,s
if __name__=='__main__':run(globals())
