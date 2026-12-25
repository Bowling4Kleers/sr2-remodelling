"""Office steel casework: gray-green enamel with a soft cloudy tone, two doors in plain gray with a fine sideways brush grain, brown laminate, dark edge strips; the tones of the old model's textures. Laid out by real position. Light wear only: heel marks low down, hand grease at the pulls, rubbed edges, a little dust. No single marks. See guide/paint.md."""
from painter import *
def full(p,c):return np.broadcast_to(np.array(c,'f'),(*p.shape,3)).copy()
def soft(seed,u,v):
 "Soft random field, u and v already divided by the size wanted."
 t=np.random.default_rng(seed).standard_normal((512,512),dtype='f');t=cv.GaussianBlur(np.pad(t,8,'wrap'),(0,0),1.1)[8:-8,8:-8];t=np.pad(t/t.std(),(0,1),'wrap');return cv.remap(t,np.float32((u*2+256)%512),np.float32((v*2+256)%512),cv.INTER_LINEAR)
def grain(p,seed,a,b=None):
 "Size a sideways and b upright (on level faces: b from front to back)."
 b=b or a;o=np.zeros(p.shape,'f')
 for ax,(u,v) in enumerate(((p.y/a,p.z/b),(p.x/a,p.z/b),(p.x/a,p.y/b))):o+=np.abs(p.N[...,ax])*soft(seed+1000*ax,u,v)
 return o
def folds(p,H):gy,gx=np.gradient(cv.GaussianBlur(H.astype('f'),(0,0),.6));return np.stack([-gx,gy],-1)*p.s
def finish(p,w,c,r,m,H,grime=.55,dust=.5):
 h=.5+.03*H
 if not w:return c,sat(r),m,h,folds(p,H)
 q=soil(p);q.grime=grime*q.grime;q.dust=dust*q.dust;return dirt(p,q,c,sat(r),m,h,folds(p,H),grime=(70,66,58),dust=(158,154,146))
def enamel(p,w,rgb,seed=3,low=True):
 G=[grain(p,seed+i,a,b) for i,(a,b) in enumerate(((420,300),(130,110),(26,24),(7,7)))];peel=grain(p,seed+7,3.2)
 c=full(p,rgb)*(1+.022*G[0]+.016*G[1]+.008*G[2]+.006*G[3])[...,None];c=mix(c,.16*step(G[0]+.5*G[1],.3,1.6),(172,172,166));r=.44+.02*G[1]+.02*G[2]+.012*G[3];H=.035*peel+.02*G[3]
 if w:
  k=step(p.crest,.35,.9)*step(G[2]+.6*G[3]+.3*G[1],.2,1.4);c=mix(c,.45*k,(122,122,118));r=r+.10*k
  if low:
   z=np.exp(-np.clip(p.z-30,0,None)/85.)*(1-np.abs(p.N[...,2]));s=soft(seed+20,(p.x+p.y)/75.,p.z/7.);t=soft(seed+21,(p.x+p.y+.5*p.z)/28.,p.z/3.6);j=z*step(.6*s+t,.8,2.2);c=mix(c,.24*j,(84,81,77));r=r+.08*j;c=mix(c,.16*z,(120,113,100)) # shoe marks and mop line
 return c,r,H
def shell(p,w):c,r,H=enamel(p,w,(181,185,183));return finish(p,w,c,r,0*r,H)
def inner(p,w):
 c,r,H=enamel(p,w,(180,185,183),low=False)
 if w:p.ao=np.maximum(p.ao,.52)
 return finish(p,w,c,r+.04,0*r,H,.4,.5)
def frame(p,w):
 c,r,H=enamel(p,w,(172,176,174),low=False);return finish(p,w,c,r-.04,0*r,H,.6,.4)
def post(p,w):
 "Slotted post for the shelf clips: slots 4 x 12 mm every 25 mm."
 c,r,H=enamel(p,w,(176,180,178),low=False);y=np.minimum(np.abs(p.y+217),np.abs(p.y+17));z=np.abs((p.z-52)%25-12.5);d=np.hypot(np.clip(z-4,0,None),y)-2.;k=(1-step(d,-.6,.5))*step(np.abs(p.N[...,0]),.6,.9);c=mix(c,.86*k,(38,38,37));r=r+.3*k;H=H-1.2*k
 if w:p.ao=np.maximum(p.ao,.28)
 return finish(p,w,c,r,0*r,H,.4,.4)
def kick(p,w):
 G=[grain(p,60+i,a) for i,a in enumerate((160,30,6))];c=full(p,(84,83,80))*(1+.03*G[0]+.03*G[1]+.03*G[2])[...,None];s=soft(66,(p.x+p.y)/60.,p.z/5.);c=mix(c,.3*step(s,.7,1.9),(122,116,106));return finish(p,w,c,.66+.03*G[1]+.02*G[2],0*G[0],.04*G[2],.6,.6)
def door(p,w):
 "Plain gray doors with a fine sideways grain, as the old picture shows."
 b=[grain(p,31,260,3.),grain(p,32,90,1.6),grain(p,33,500,26)];G=[grain(p,34+i,a) for i,a in enumerate((300,60,9))];c=full(p,(171,171,170))*(1+.005*b[0]+.005*b[1]+.004*b[2]+.014*G[0]+.008*G[1])[...,None];r=.42+.022*b[0]+.018*b[1]+.02*G[1];H=.03*b[1]+.03*b[0]
 if w:
  k=step(p.crest,.35,.9)*step(G[1]+.7*G[2],.2,1.4);c=mix(c,.4*k,(124,124,121))
  X=np.minimum(np.abs(p.x+488),np.abs(p.x-57));f=np.exp(-(X/38.)**2-((p.z-596)/85.)**2)*step(p.N[...,1]*-1,.5,.9);c=mix(c,.17*f*(1+.35*G[1]),(118,108,94));r=r+.07*f*b[1]*.4-.05*f # hands
  z=np.exp(-np.clip(p.z-30,0,None)/80.);s=soft(41,p.x/70.,p.z/7.)+.5*soft(42,(p.x+.5*p.z)/28.,p.z/3.6);j=z*step(s,.75,1.9);c=mix(c,.24*j,(84,81,77));r=r+.08*j;c=mix(c,.14*z,(120,113,100))
 return finish(p,w,c,r,0*r,H,.3,.4)
def top(p,w):
 "Brown laminate with a very fine speckle, rubbed a little paler where arms lie."
 G=[grain(p,80+i,a) for i,a in enumerate((340,90,20,5.,2.2))];c=full(p,(113,99,97))*(1+.018*G[0]+.016*G[1]+.012*G[2]+.018*G[3]+.028*G[4])[...,None];r=.47+.025*G[1]+.02*G[2]+.012*G[4];H=.025*G[4]+.02*G[3]
 if w:
  f=np.exp(-((p.y+300)/150.)**2)*step(p.z,1090,1095)*(1+.4*G[1]);c=mix(c,.10*sat(f),(140,128,122));r=r-.05*sat(f);s=soft(91,p.x/40.,p.y/1.4)+.5*soft(92,p.x/9.,p.y/2.);k=step(s,1.9,2.9)*step(p.N[...,2],.6,.9);c=mix(c,.14*k,(146,134,128));r=r+.05*k
  p.ao=np.maximum(p.ao,.3)
 return finish(p,w,c,r,0*r,H,.4,.55)
def edge(p,w):
 "Dark plastic strip with a black groove."
 G=[grain(p,100+i,a,b) for i,(a,b) in enumerate(((200,60),(30,14),(6,3),(2.2,2.2)))];c=full(p,(64,58,56))*(1+.03*G[0]+.03*G[1]+.03*G[2]+.02*G[3])[...,None];r=.50+.03*G[1]+.02*G[2];H=.03*G[3]+.02*G[2]
 g=np.exp(-((p.z-1089.7)/1.5)**2)*(1-np.abs(p.N[...,2]));c=mix(c,.75*g,(22,21,21))
 if w:k=step(p.crest,.3,.9)*step(G[1]+.6*G[2],-.2,1.2);c=mix(c,.42*k,(112,102,97));r=r+.06*k;p.ao=np.maximum(p.ao,.35)
 return finish(p,w,c,r,0*r,H,.4,.35)
def gasket(p,w):
 g=soft(111,p.u/22.,p.v/9.);f=soft(112,p.u/2.4,p.v/2.4);return finish(p,w,full(p,(40,40,39))*(1+.05*g+.04*f)[...,None],.68+.03*g,0*g,.03*f,.3,.35)
def steel(p,w):
 "Pulls, hinges and clips: dull plated steel, brown gray like the old pulls."
 G=[soft(120+i,(p.u+70)/g,(p.v+70)/g) for i,g in enumerate((26,7,2.2))];c=full(p,(134,132,129))*(1+.03*G[0]+.03*G[1]+.025*G[2])[...,None];r=.40+.03*G[0]+.03*G[1]+.02*G[2]
 if w:k=sat(p.crest)*step(G[0]+.5*G[1],-.4,1.);c=mix(c,.4*k,(166,161,154));r=r-.06*k;p.ao=np.maximum(p.ao,.4)
 return finish(p,w,c,r,.75+0*r,.03*G[2],.25,.2)
if __name__=='__main__':run(globals())
