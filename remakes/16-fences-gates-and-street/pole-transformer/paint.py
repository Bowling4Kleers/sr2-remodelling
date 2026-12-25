"""Old pale grey enamel in the old model's tone, red brown rust eating down from the lid and up from the skirt with thin runs, oil film under the terminals, light grey glazed porcelain, dull zinc and brown brass. No numbers or names, because fourteen of them stand on the island. See guide/paint.md."""
from painter import *
ga=lambda a,b:np.exp(-(a/b)**2)
def full(p,c):return np.broadcast_to(np.array(c,'f'),(*p.shape,3)).copy()
def soft(seed,u,v):
 "Soft random field, u and v already divided by the size wanted."
 t=cv.GaussianBlur(np.tile(np.random.default_rng(seed).standard_normal((512,512),dtype='f'),(2,2)),(0,0),1.1)[256:768,256:768];t=np.pad(t/t.std(),(0,1),'wrap');return cv.remap(t,np.float32((u*2+256)%512),np.float32((v*2+256)%512),cv.INTER_LINEAR)
def grain(p,seed,mm):
 o=np.zeros(p.shape,'f')
 for ax in range(3):a,b=[(p.y,p.z),(p.x,p.z),(p.x,p.y)][ax];o+=np.abs(p.N[...,ax])*soft(seed+1000*ax,a/mm,b/mm)
 return o
def folds(p,H):
 "Relief of a height field in millimetres."
 gy,gx=np.gradient(cv.GaussianBlur(H.astype('f'),(0,0),.6));return np.stack([-gx,gy],-1)*p.s
def runs(p,seed,w,l):
 "Streaks down the wall that close round the can: noise over the direction from the axis instead of the unrolled length."
 x,y=p.x/np.maximum(np.hypot(p.x,p.y),1),p.y/np.maximum(np.hypot(p.x,p.y),1);R=290;o=0
 for k,(a,b,g) in enumerate(((x,y,np.abs(y)),(y,x,np.abs(x)))):o=o+g**2*soft(seed+500*k+37*0,a*R/w+(b>0)*19.3,p.z/l)
 return o/np.sqrt(np.maximum(y**4+x**4,.3))
def end(p,c,r,m,h,s,dust=.3,ao=.4,grime=(58,54,48)):
 p.ao=np.maximum(p.ao,ao);q=soil(p);q.dust=dust*q.dust;return dirt(p,q,c,sat(np.clip(r,.22,.95)),sat(m),h,s,grime=grime,dust=(146,142,132))
def ang(p):return np.degrees(np.arctan2(p.y,p.x))%360
def tank(p,w):
 G=[grain(p,i,g) for i,g in((1,330),(2,120),(3,42),(4,14),(5,4.5),(6,1.7))];peel=.012*G[4]+.010*G[5]
 c=full(p,(133,136,131))*(1+.020*G[0]+.020*G[1]+.018*G[2]+.012*G[3])[...,None];r=.46+.03*G[2]+.02*G[4];m=np.zeros(p.shape,'f');H=.06*G[2]+.012*G[3]+peel;a=ang(p);wall=np.abs(p.N[...,2])<.5;z=p.z
 can=p.key.startswith('can');lid=p.key.startswith('lid')
 if can: # weld up the back, a rolled bead, shallow dents
  d=(a-52+180)%360-180;H=H+1.5*ga(d*5.06,4.2)*wall*(1+.25*soft(9,z/5,a/9));H=H+.8*ga(z-938,7)*wall
  for x0,z0,s0,h0 in((205,430,62,2.6),(318,250,80,3.0),(118,820,55,2.2)):H=H-h0*ga(np.hypot(((a-x0+180)%360-180)*5.06,z-z0),s0)*wall
 if not w:return c,r,m,.5+.02*G[4],folds(p,H)
 S1,S2,S3=runs(p,11,34,900),runs(p,12,11,520),runs(p,13,5,260)
 if can or lid:
  c=mix(c,.42*step(S1+.4*G[1],.2,2.)*wall,(96,98,92));c=mix(c,.26*step(S2+.3*G[2],.8,2.2)*wall,(84,82,76));c=mix(c,.30*step(-S1+.5*G[0],.5,2.)*wall,(152,156,152)) # rain streaks, chalked paint
 # rust: a high edge under the lid that reaches lower in some places, spots over the wall, the skirt, the rim of the lid
 y=.55*G[1]+.55*G[2]+.42*G[3]+.26*G[4]+.12*G[5]
 if can:
  reach=1.05*np.exp(-np.maximum(1172-z,0)/(120+70*np.clip(soft(21,np.cos(np.radians(a))*1.3,np.sin(np.radians(a))*1.3),-1,2)));side=.5+.5*np.cos(np.radians(a-25));reach=np.maximum(reach,1.02*side**1.5*np.exp(-np.maximum(1110-z,0)/300));y=y+1.35*reach+.35*S2*reach+1.0*np.exp(-np.maximum(z,0)/24.)-.30
  d=(a-52+180)%360-180;y=y+.4*ga(d*5.06,9)
 elif lid:q=np.hypot(p.x,p.y);y=y+1.0*ga(q-297,20)+.25+.5*np.maximum(ga(np.hypot(p.x+173,p.y-17)-72,11),ga(np.hypot(p.x-128,p.y+33)-72,11))
 else:y=y+.55*p.crest+.7*p.crease+.1
 hi=1.50;st=step(y,hi-.85,hi);k=step(y,hi,hi+.20);rc=full(p,(88,62,53))*(1+.09*G[3]+.10*G[4]+.07*G[5])[...,None];rc=mix(rc,.6*step(-G[2]+.6*G[3],-.1,1.4),(76,62,60));rc=mix(rc,.30*step(G[3]+.7*G[4],1.3,2.4),(112,74,54))
 c=mix(c,.46*st,(110,88,75));c=c*(1-k)[...,None]+rc*k[...,None];r=r+.10*st+.30*k;H=H*(1-.5*k)-.20*k+k*(.14*G[4]+.14*G[5]);lip=step(y,hi-.10,hi)*(1-k);H=H+.04*lip
 if can: # runs below the rust edge, oil from the terminals
  t=step(S3+.8*S2,.9,2.4)*np.exp(-np.maximum(1100-z,0)/330)*(1-k);c=mix(c,.42*t,(112,78,62))
  for t0 in(156,180,204):d=((a-t0+180)%360-180)*5.06+3*soft(31+t0,z/90,z*0);o=ga(d,7+.010*np.maximum(1070-z,0))*(z<1078)*np.exp(-np.maximum(1078-z,0)/300)*wall*(1-.6*k);c=mix(c,.60*o,(58,54,47));r=r-.16*o
 if lid:
  f=soft(41,p.x/16,p.y/16)+.5*soft(42,p.x/5,p.y/5);b=step(f,2.0,2.3)*(p.N[...,2]>.8)*step(soft(43,p.x/110,p.y/110),.2,.9);c=mix(c,.75*b,(176,174,162));r=r+.2*b # bird dirt
 return end(p,c,r,m,.5+.02*G[4],folds(p,H),.35,.45)
def porcelain(p,w):
 q=np.arctan2(p.N[...,1],p.N[...,0]);G=[grain(p,i,g) for i,g in((51,70),(52,22),(53,7),(54,2.2))];c=full(p,(138,140,136))*(1+.02*G[1]+.015*G[2])[...,None];r=.17+.015*G[1]+.01*G[2];m=np.zeros(p.shape,'f');H=.05*G[1]+.03*G[2]
 if not w:return c,r,m,.5+.01*G[1],folds(p,H)
 up=sat(p.N[...,2]);dn=sat(-p.N[...,2]);k=step(.8*G[0]+.6*G[1]+.35*G[2]+.9*up,.7,2.2);c=mix(c,.34*k,(98,94,84));r=r+.22*k;k=dn*step(G[1]+1.2,-.4,1.4);c=mix(c,.40*k,(74,72,67));r=r+.14*k
 k=step(G[1]+.6*G[2]+.4*G[0]+.2*dn,1.7,2.4);c=mix(c,.42*k,(116,84,64));k=step(soft(57,p.x/11,p.y/11+p.z/17)+.35*G[3],2.55,2.65)*step(p.crest,-.2,.6);c=mix(c,.9*k,(206,203,194));r=r+.45*k;H=H-.4*k # chips
 return end(p,c,r,m,.5+.01*G[1],folds(p,H),.35,.38,(52,48,42))
def zinc_(p,w,tone,rust,lo):
 G=[grain(p,i,g) for i,g in((61,60),(62,20),(63,7),(64,2.4),(65,1.))];c=full(p,tone)*(1+.04*G[1]+.04*G[2]+.03*G[3])[...,None];r=.52+.03*G[2];m=np.full(p.shape,.45,'f');H=.05*G[2]+.05*G[3]+.03*G[4]
 if not w:return c,r,m,.5+.02*G[3],folds(p,H)
 y=.5*G[0]+.6*G[1]+.5*G[2]+.3*G[3]+.3*p.crest+.4*p.crease;c=mix(c,.4*step(y,lo-.9,lo),(100,82,70));k=step(y,lo,lo+.2);rc=full(p,rust)*(1+.12*G[2]+.10*G[3])[...,None];c=c*(1-k)[...,None]+rc*k[...,None];r=r+.25*k;m=m*(1-k);H=H+k*(.10*G[3]+.08*G[4]-.10);return end(p,c,r,m,.5+.02*G[3],folds(p,H),.3,.42)
def band(p,w):return zinc_(p,w,(122,122,116),(94,64,52),1.0)
def steel(p,w):return zinc_(p,w,(112,108,102),(92,62,48),.55)
def brass(p,w):
 G=[grain(p,i,g) for i,g in((71,45),(72,15),(73,5),(74,1.8))];c=full(p,(112,92,66))*(1+.05*G[1]+.05*G[2]+.03*G[3])[...,None];r=.46+.04*G[1];m=np.full(p.shape,.6,'f');H=.04*G[2]+.04*G[3]
 if not w:return c,r,m,.5+.02*G[2],folds(p,H)
 k=step(.7*G[0]+.6*G[1]+.35*G[2]+.3*p.crease,.35,1.6);c=mix(c,.6*k,(74,64,52));m=m*(1-.6*k);r=r+.2*k;k=step(-.6*G[0]+.7*G[1]+.5*G[2]+.4*p.crease,1.25,1.9);c=mix(c,.6*k,(92,118,102));m=m*(1-k);r=r+.25*k;return end(p,c,r,m,.5+.02*G[2],folds(p,H),.2,.45)
def plate(p,w):
 "Blank data plate: brushed metal, a raised border line and four rivets."
 G=[grain(p,i,g) for i,g in((81,50),(82,17),(83,5),(84,1.6))];y,z=p.y,p.z-900;e=np.minimum(52-np.abs(y),36-np.abs(z));f=p.N[...,0]<-.6;l=soft(85,y/60,z/.8);c=full(p,(140,140,133))*(1+.03*G[1]+.02*l)[...,None];r=.44+.03*G[1]+.02*l;m=np.full(p.shape,.55,'f');H=.03*G[2]+.02*l+.35*step(1.3-np.abs(e-5.5),-.4,.5)*f
 for a in(-46,46):
  for b in(-30,30):d=np.hypot(y-a,z-b);H=H+1.1*np.sqrt(np.clip(1-(d/3.6)**2,0,1))*f;c=mix(c,.4*ga(d-4.3,.8)*f,(60,56,50))
 if not w:return c,r,m,.5+.02*G[2],folds(p,H)
 k=step(.6*G[0]+.7*G[1]+.5*G[2]+.6*np.exp(-np.maximum(e,0)/6.),.8,2.);c=mix(c,.5*k,(98,88,76));r=r+.2*k;m=m*(1-.7*k);k=step(G[2]+.6*G[3],1.9,2.4);c=mix(c,.4*k,(168,168,160));return end(p,c,r,m,.5+.02*G[2],folds(p,H),.3,.45)
if __name__=='__main__':run(globals())
