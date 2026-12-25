"""Pale gray sewer concrete with raised form bands, a dark ragged line under every band, air holes, broken lip edges with stone. Brown rusted ring and bars. The game lays the pipe mouth down and out: real "down" is +y and +z here, so the water stain and the rust runs follow that. No letters, the old pipe has none. See guide/paint.md."""
from painter import *
BANDS=[135+197.7*k for k in range(9)];DOWN=(0.,.755,.655);CHIPS=((8,34.),(20,17.),(32,24.),(44,40.),(56,15.))
ga=lambda a,b:np.exp(-(a/b)**2)
def full(p,c):return np.broadcast_to(np.array(c,'f'),(*p.shape,3)).copy()
def around(p,seed,a,b,v=None):
 "Soft field round the pipe without a seam: a wide along the circle, b tall."
 k=max(4,int(round(2*np.pi*866/a*2)));k=min(k,4000);t=np.random.default_rng(seed).standard_normal((512,k),dtype='f');t=cv.GaussianBlur(np.pad(t,8,'wrap'),(0,0),1.1)[8:-8,8:-8];t=np.pad(t/t.std(),(0,1),'wrap');th=np.arctan2(p.y,p.x)/(2*np.pi)%1.
 return cv.remap(t,np.float32(th*k),np.float32(((p.z if v is None else v)/b*2+64)%512),cv.INTER_LINEAR)
def grain(p,seed,mm):
 if p.key.startswith('clip'): # six clips share one picture: lay it out on the plate itself
  t=np.random.default_rng(seed).standard_normal((512,512),dtype='f');t=cv.GaussianBlur(np.pad(t,8,'wrap'),(0,0),1.1)[8:-8,8:-8];t=np.pad(t/t.std(),(0,1),'wrap');return cv.remap(t,np.float32((p.u/mm*2+256)%512),np.float32((p.v/mm*2+256)%512),cv.INTER_LINEAR)
 g=np.random.default_rng(seed);o=np.zeros(p.shape,'f')
 for ax,(a,b) in enumerate(((p.y,p.z),(p.x,p.z),(p.x,p.y))):
  t=g.standard_normal((512,512),dtype='f');t=cv.GaussianBlur(np.pad(t,8,'wrap'),(0,0),1.1)[8:-8,8:-8];t=np.pad(t/t.std(),(0,1),'wrap');o+=np.abs(p.N[...,ax])*cv.remap(t,np.float32((a/mm*2+256)%512),np.float32((b/mm*2+256)%512),cv.INTER_LINEAR)
 return o
def folds(p,H):
 gy,gx=np.gradient(cv.GaussianBlur(H.astype('f'),(0,0),.6));return np.stack([-gx,gy],-1)*p.s
def shell(p,w):
 k_=p.key.split('/')[1];wall=k_.startswith('wall');inn=k_.startswith(('bore','deep','back'));edge=k_.startswith('edge');R=np.hypot(p.x,p.y);v=p.z+.8*(870-R) # along the profile: height, then across the lip
 G=[around(p,3+i,a,b,v) for i,(a,b) in enumerate(((1500,900),(420,240),(130,70),(44,26),(15,11),(7,6)))];f=grain(p,31,4.);f2=grain(p,32,2.5);form=around(p,33,1300,7,v)
 c=full(p,(198,198,192))*(1+.026*G[1]+.022*G[2]+.010*G[3]+.016*f+.020*f2+.010*form)[...,None];film=step(G[1]+.55*G[2]+.25*G[3],.5,.95);c=mix(c,.20*film,(172,173,168));c=mix(c,.16*step(-G[1]+.6*G[2]+.2*G[3],.8,1.2),(206,206,200));c=mix(c,.42*step(.8*G[0]+.6*G[1]+.3*G[2],-.1,1.8),(170,170,163));c=mix(c,.26*step(-.7*G[0]+.5*G[2],.2,1.9),(209,209,203));r=.86+.05*G[1]+.03*G[2]+.02*G[3];m=np.zeros(p.shape,'f')
 H=.03*G[5]+.075*f+.10*f2+.03*form;pore=np.maximum(step(G[5]+.3*G[2],2.4,2.7),step(G[4]+.3*G[1],3.1,3.3));H=H-.8*pore
 lines=np.zeros(p.shape,'f');bead=lines.copy()
 if wall or k_.startswith(('bore','deep')):
  q=(1. if wall else .55)
  for i,b in enumerate(BANDS):
   if wall or b<1800:
    j=2.2*G[3]+2.*G[4]+1.5*G[5];lines=np.maximum(lines,ga(p.z-b+2.+j,np.maximum(8.5+2.5*G[3],4.)));bead=np.maximum(bead,step(p.z-b,-1,6)*step(b+80+4*G[3]+3*G[4]-p.z,-4,16))
  H=H+q*(bead*(.05*G[4]+.09*G[5]+.05*f2)+(0. if wall else 1.0)*bead)-q*.55*lines
  c=mix(c,q*.42*bead*step(.6*G[3]+.6*G[4]+.3*G[2],-.6,1.6),(211,211,205));c=mix(c,q*.20*bead*step(-G[3]*.6-.6*G[4],.3,1.6),(156,152,140));c=mix(c,q*sat(.40+.20*G[2]+.14*G[3]+.06*G[4])*lines,(112,109,97))
  low=np.zeros(p.shape,'f');fall=np.clip(22+9*G[2]+6*G[3],8,42)
  for b in BANDS:low=np.maximum(low,step(b-p.z,-3,2)*np.exp(-np.maximum(b-p.z,0)/fall))
  c=mix(c,q*.46*low*step(G[2]+.5*G[3]+.6,-.7,1.4),(134,131,118)) # dirt just under each band
 seam=np.zeros(p.shape,'f')
 if wall:
  th=np.arctan2(p.y,p.x)
  for a in(.0,np.pi):seam=np.maximum(seam,ga(np.abs((th-a-.35+np.pi)%(2*np.pi)-np.pi)*866+1.2*G[4],2.4))
  H=H+.6*seam*(1+.3*G[4]);c=mix(c,.28*seam,(150,146,136))
 h=sat(.5+.05*H)
 if not w:c=c*(1-.45*pore)[...,None];return c,sat(r),m,h,folds(p,H)
 p.ao=np.maximum(p.ao,.45);q=soil(p);down=p.y*DOWN[1]/870.;upN=-(p.N[...,1]*DOWN[1]+p.N[...,2]*DOWN[2]);c=mix(c,.58*pore,(104,102,95))
 if wall:
  k=step(around(p,51,60,900,p.z+0*G[0])+.4*G[2],.8,2.2)*sat(.5+.5*upN);c=mix(c,.36*k,(140,138,128)) # rain
  k=step(.8*G[1]+.6*G[2]+.3*G[3]+.9*upN,1.1,2.4);c=mix(c,.30*k,(140,144,118));r=r+.03*k # thin green on the side that looks up in the game
  k=step(260+60*G[1]+30*G[2]+10*G[3]-p.z,-60,120);c=mix(c,.34*k,(132,121,102)) # earth line at the rear that sat in the bank
 if inn:
  wet=step(p.y,430+45*G[1]+20*G[2],560+45*G[1]+20*G[2]);c=mix(c,.52*wet,(104,95,78));k=ga(p.y-470-45*G[1]-20*G[2]-6*G[3],20+6*G[2]);c=mix(c,.42*k,(78,70,56));r=r-.10*wet # water line along the lowest side
  if 'back' not in k_:c=c*(1-.55*step(1240-p.z,0,1100))[...,None]
  else:c=c*.42
  t=around(p,61,34,2600,p.z);k=step(t+.35*G[3]+.25*G[2],.5,2.)*step(p.y,-250,350)*step(p.z,1548,1562)*np.exp(-np.maximum(p.z-1556,0)/170.);c=mix(c,.62*k,(134,84,50));k=np.exp(-np.abs(p.z-1556)/13.)*sat(.7+.3*G[3]);c=mix(c,.55*k,(112,72,46)) # rust from the ring
 if k_.startswith(('groove','step')):
  k=step(around(p,63,40,900,p.z)+.3*G[3],1.0,2.2)*step(p.y,100,500);c=mix(c,.30*k,(134,92,62));k=np.exp(-np.maximum(p.z-1828,0)/12.)*sat(.6+.3*G[3]);c=mix(c,.42*k,(112,106,92))
 th=(np.arctan2(p.y,p.x)*64/(2*np.pi))%64;ch=np.zeros(p.shape,'f')
 if edge or k_.startswith('lip'):c=c*(1-.20*step(866-R,2,40))[...,None] # flat lip a little darker, fading in from the edge
 if edge or k_.startswith('lip') or wall:
  for i,d in CHIPS:
   for s_ in(-64,0,64):ch=np.maximum(ch,sat(1.2-np.hypot((th-i-.35+s_)/(1.1+d/36.),np.hypot(np.maximum(866-R,0),1924-p.z)/(d*1.25+4))))
  wear=step(p.crest*1.1+.35*G[3]+.35*G[4]+.25*G[2],1.0,1.7)*(p.z>1850);br=np.maximum(step(ch+(.09*G[3]+.10*G[4]+.05*G[5])*step(ch,.02,.15),.18,.32),.75*wear);agg=step(G[4]+.5*G[3],.45,1.0);cc=full(p,(158,153,143))*(1+.05*G[4]+.05*G[5])[...,None];cc=mix(cc,.70*agg,(108,103,96));cc=mix(cc,.45*step(-G[4]+.4*G[3],.9,1.5),(196,186,166))
  rim=sat(cv.GaussianBlur(br,(0,0),max(1.,2.5*p.s))*1.7)*(1-br);c=mix(c,.30*rim,(120,114,102));c=c*(1-br)[...,None]+cc*br[...,None];H=H*(1-.4*br)-1.6*br+br*(1.6*agg+.8*G[4]);r=r+.05*br
 if k_.startswith(('tongue','rear','shoulder','foot')):c=mix(c,.4,(136,126,108))
 q.dust=.3*q.dust;q.grime=.7*q.grime;return dirt(p,q,c,sat(np.clip(r,.6,.98)),m,sat(.5+.05*H),folds(p,H),grime=(96,92,83),dust=(172,168,157))
def rust(p,G,F,f,e):
 a=e+.6*G[1]+.6*G[2]+.4*G[3];k=step(a,-.4,1.);c=full(p,(96,70,60))*(1+.06*G[2]+.05*G[3]+.05*F)[...,None];c=mix(c,.50*k,(104,75,58));c=mix(c,.36*step(.5*G[3]+.8*F+.3*G[1],.6,1.9),(128,86,60));c=mix(c,.50*step(-.7*G[2]-.6*G[3]-.6*F,.5,1.9),(60,49,45));r=.84+.05*G[1]+.03*G[2]+.03*k
 scale=step(.7*G[2]+.7*G[3]+.2*F,.7,1.);H=.55*scale+.16*G[3]+.11*F+.08*f-.35*step(-F-.4*G[3],1.1,2.);c=mix(c,.22*scale,(84,62,52));return c,r,H
def steel(p,w):
 G=[grain(p,71+i,a) for i,a in enumerate((420,120,38,13))];F,f=grain(p,81,5.),grain(p,82,2.4);G=[G[0],G[1],G[2],G[3]];c,r,H=rust(p,G,F,f,.2+0*F);m=np.full(p.shape,.05,'f')
 if not w:return c,sat(r),m,sat(.5+.05*H),folds(p,H)
 k_=p.key;c=mix(c,.34*step(-.8*G[1]-.6*G[2]-.4*G[0],.7,2.),(98,95,90)) # a little gray mill skin
 if k_[0]=='b' and k_[1] in 'abcdefgh':
  e=np.zeros(p.shape,'f')
  for a,b,o in((-353,-363,30),(-354,-4,30),(386,-2,30),(-468,-5,30),(560,-223,30)):e=np.maximum(e,np.exp(-np.maximum(np.hypot(p.x-a,p.y-b)-6,0)/24.))
  c=mix(c,.5*e,(126,74,42));lo=step(p.y,150,420);c=mix(c,.35*lo*step(G[2]+.5*G[3]+.6,-.5,1.5),(70,56,44)) # torn ends; silt on the low side
 q=soil(p);q.dust=.3*q.dust;return dirt(p,q,c,sat(np.clip(r,.62,.97)),m,sat(.5+.05*H),folds(p,H),grime=(44,36,32),dust=(120,106,90))
def stud(p,w):
 "Rivets share one picture."
 g=lambda i,a:cv.remap(np.pad(cv.GaussianBlur(np.random.default_rng(90+i).standard_normal((256,256),dtype='f'),(0,0),1.1)*3.6,(0,1),'wrap'),np.float32(((p.u+90)/a*2)%256),np.float32(((p.v+90)/a*2)%256),cv.INTER_LINEAR)
 G=[0*p.u,.4*g(0,40),.8*g(1,16),g(2,7)];c,r,H=rust(p,G,g(3,3.4),g(4,2.),.5+0*p.u)
 if w:p.ao=np.maximum(p.ao,.5);c=c*(.7+.3*step(p.ao,.45,.85))[...,None]
 return c,sat(r),np.full(p.shape,.05,'f'),sat(.5+.05*H),folds(p,H)
if __name__=='__main__':run(globals())
