"""Old red-brown primer worn to brown rust on riveted plate, with upright streaks; tones of the old model's texture. Coal dust on ledges and in corners. Load: dark crushed stone, every stone with its own height, tilt and tone. No words or numbers, the old cart has none. Laid out by real position. See guide/paint.md."""
from painter import *
def full(p,c):return np.broadcast_to(np.array(c,'f'),(*p.shape,3)).copy()
def soft(seed,u,v):
 "Soft random field, u and v already divided by the size wanted."
 t=np.random.default_rng(seed).standard_normal((512,512),dtype='f');t=cv.GaussianBlur(np.pad(t,8,'wrap'),(0,0),1.1)[8:-8,8:-8];t=np.pad(t/t.std(),(0,1),'wrap');return cv.remap(t,np.float32((u*2+256)%512),np.float32((v*2+256)%512),cv.INTER_LINEAR)
def grain(p,seed,a,b=None):
 "Size a across and b up and down."
 b=b or a;o=np.zeros(p.shape,'f')
 for ax,(u,v) in enumerate(((p.y/a,p.z/b),(p.x/a,p.z/b),(p.x/a,p.y/a))):o+=np.abs(p.N[...,ax])*soft(seed+1000*ax,u,v)
 return o
def folds(p,H):
 "Relief of a height field in millimetres."
 gy,gx=np.gradient(cv.GaussianBlur(H.astype('f'),(0,0),.6));return np.stack([-gx,gy],-1)*p.s
def rust(p,G,F,f,e,skin=(86,69,63),warm=(77,57,48),fresh=(106,66,49)):
 "e: how thick the rust is. Thin: red-brown primer. Thick: brown pitted rust."
 c=full(p,skin)*(1+.06*G[2]+.04*G[3]+.03*F)[...,None];r=.77+.04*G[2]+.025*G[3];H=.014*F+.018*f
 a=e+.7*G[1]+.55*G[2]+.4*G[3]+.2*G[4]+.12*F;k=step(a,-.3,.75);c=c*(1-k)[...,None]+(full(p,warm)*(1+.10*G[3]+.09*G[4]+.08*F)[...,None])*k[...,None];r=r*(1-k)+.88*k
 pit=step(F+.25*G[4]+.3*f,.6,1.7)*(.35+.65*k);c=c*(1-.24*pit)[...,None];H=H+k*(.085*F+.085*f+.015*G[4])-.13*pit
 o=k*step(.8*G[3]+.6*G[4]+.4*F-.3*G[1],1.,2.4);c=mix(c,.38*o,fresh);d=step(-.7*G[1]+.6*G[0]+.45*G[2]+.2*F,.7,2.);c=mix(c,.42*d,(54,45,38));r=r-.03*d # dark weathered fields
 return c,r,H,k
def fields(p):return [grain(p,i,a,b) for i,a,b in((3,520,700),(5,120,190),(7,38,60),(9,12,17),(11,4.6,5.5))],grain(p,91,2.4),grain(p,93,1.4)
def plate(p,w):
 k_=p.key;G,F,f=fields(p);up=sat(p.N[...,2]);e=-.25+.6*sat(.8-p.ao)+.45*np.exp(-np.abs(p.z-1234)/14.)+.55*np.exp(-np.abs(p.z-515)/16.)+.35*(p.z<370)+.25*up
 c,r,H,k=rust(p,G,F,f,e);m=.05*(1-k);h=.5+.04*k+.015*F
 if not w:return c,sat(r),m,h,folds(p,H)
 q=soil(p);inn='/inside' in k_ or '/edgein' in k_
 L=np.where(np.abs(p.N[...,0])>np.abs(p.N[...,1]),p.y,p.x);v=1-up;top=np.where(p.z>1234,1378.,np.where(p.z>515,1234.,515.));fall=np.exp(-np.maximum(top-p.z,0)/300.) # streaks start under an edge and fade
 a=soft(71,L/15.,p.z/700.)+.45*soft(73,L/6.,p.z/300.);s=v*step(a,.9,2.2)*(.3+.7*fall);c=mix(c,.42*s,(48,38,33))
 k=step(.9*G[2]+.7*G[3]+.35*G[4]-.4*G[1]+.2*F,.75,1.9);c=mix(c,.5*k,(116,62,50)) # red primer left in blotches
 k=p.crest*step(G[1]+.5*G[2],-.4,1.1)*np.where(p.z>1225,1.,.6)*(1-.6*up);c=mix(c,.24*k,(112,90,78));r=r-.03*k # rubbed edges
 if inn:k=np.exp(-np.maximum(p.z-640,0)/170.)*step(G[1]+.5*G[2]+.9,-.6,1.4);c=mix(c,.55*k,(46,41,35));sc_=step(soft(75,L/3.,p.z/150.),1.3,2.4)*np.exp(-np.abs(p.z-950)/330.);c=mix(c,.24*sc_,(122,102,88));H=H-.05*sc_ # stone dust and scrapes of loads
 k=up*step(G[2]+.5*G[3]+1.2,-.6,1.6);c=mix(c,.46*k,(58,51,43));r=r+.06*k # coal dust on ledges
 t=up*step(p.z,1300.,1340.);R,_,_,_=rust(p,G,F,f,e+.8);c=mix(c,.7*t,.80*R);c=c*(1-.10*t)[...,None];r=r*(1-t)+(.92+.02*G[3]*.5)*t;m=m*(1-t) # rim top: walked on, rusty and matt, no pale spots
 q.dust=.12*q.dust;q.grime=.8*q.grime;return dirt(p,q,c,sat(np.clip(r,.68,.97)),sat(m),h,folds(p,H),grime=(38,32,26),dust=(94,84,72))
def stud(p,w):
 "Rivets share one picture: everything by p.u and p.v."
 G=[np.zeros(p.shape,'f')]+[(.4,.8,1,1)[i]*soft(50+i,(p.u+90)/g,(p.v+90)/g) for i,g in enumerate((26,14,7,3.6))];F=soft(61,(p.u+90)/1.9,(p.v+90)/1.9);f=soft(62,(p.u+90)/1.1,(p.v+90)/1.1)
 c,r,H,k=rust(p,G,F,f,.1)
 if w:p.ao=np.maximum(p.ao,.5);c=mix(c,.25*sat(p.crest),(120,102,86));c=c*(.72+.28*step(p.ao,.45,.85))[...,None]
 return c,sat(r),0*k,.5+.04*k+.015*F,folds(p,H)
def iron(p,w):
 "Castors: four copies share one picture."
 G,F,f=[grain(p,i,a) for i,a in((3,200),(5,60),(7,22),(9,9),(11,3.6))],grain(p,91,1.9),grain(p,93,1.1);k_=p.key.split('/')[0]
 c,r,H,k=rust(p,G,F,f,.2,(62,57,45),(66,50,36),(96,64,42));m=.05*(1-k);h=.5+.04*k+.015*F
 if not w:return c,sat(r),m,h,folds(p,H)
 if k_.startswith('wheel') and '/' in p.key:R=np.hypot(p.y-np.where(p.y<50,-441.3,552.3),p.z-48.9);t=step(R,46.,48.5);c=mix(c,.45*t,(98,92,84));r=r-.12*t;m=m+.2*t # tread run smooth
 q=soil(p);q.dust=.3*q.dust;return dirt(p,q,c,sat(np.clip(r,.56,.96)),sat(m),h,folds(p,H),grime=(30,26,20),dust=(90,80,66))
def pile(x,y,layers):
 "Crushed stone seen from above. Every layer: many flat broken stones with own outline, turn, tilt and height; the highest one shows. Gives height, stone number fields and distance to the rim."
 H=np.full(x.shape,-9.,'f');A1,A2,E=np.zeros((3,*x.shape),'f')
 for l,(size,z0,seed) in enumerate(layers):
  g=np.random.default_rng(seed);M=96;J=g.uniform(-.1,1.1,(M,M,2)).astype('f');W=g.uniform(0,2*np.pi,(M,M)).astype('f');R=g.uniform(.40,.74,(M,M,6)).astype('f');T=(g.normal(0,.26,(M,M,2))).astype('f');Z=g.uniform(-.26,.26,(M,M)).astype('f');C=g.normal(0,1,(M,M,2)).astype('f');ex=g.uniform(.72,1.,(M,M)).astype('f')
  X,Y=(x/size+M/2).astype('f'),(y/size+M/2).astype('f');ix,iy=np.floor(X).astype(int),np.floor(Y).astype(int)
  for i in range(-1,2):
   for j in range(-1,2):
    a,b=(ix+i)%M,(iy+j)%M;u,v=X-(ix+i)-J[a,b,0],Y-(iy+j)-J[a,b,1];co,si=np.cos(W[a,b]),np.sin(W[a,b]);u,v=u*co+v*si,(v*co-u*si)/ex[a,b];e=np.full(x.shape,9.,'f')
    for m in range(6):t=m*np.pi/3+.35*np.sin(m*2.7+W[a,b]*3);e=np.minimum(e,R[a,b,m]*.82-(u*np.cos(t)+v*np.sin(t)))
    h=z0+size*(Z[a,b]+T[a,b,0]*u+T[a,b,1]*v+np.minimum(1.5*e,.16+.18*e));k=(e>0)&(h>H);H=np.where(k,h,H);A1=np.where(k,C[a,b,0],A1);A2=np.where(k,C[a,b,1],A2);E=np.where(k,e*size,E)
 return H,A1,A2,E
def coal(p,w):
 "The load: big and small broken stones lying over each other, fines between them."
 wx,wy=2.5*soft(31,p.x/24,p.y/24),2.5*soft(32,p.x/24,p.y/24);H,t,t2,E=pile(p.x+wx,p.y+wy,((17.,-7.,1),(27.,-3.,2),(27.,-1.,3),(42.,0.,4),(58.,1.,5)));F,f=soft(33,p.x/3.2,p.y/3.2),soft(34,p.x/1.9,p.y/1.9);wide=soft(35,p.x/330,p.y/330)+.35*soft(36,p.x/70,p.y/70);H=np.maximum(H,-9.)+.3*F+.12*f
 pit=H-cv.GaussianBlur(H,(0,0),max(1.,9*p.s));c=full(p,(74,68,59))*(1+.16*np.tanh(t)+.05*F+.04*f)[...,None];c=mix(c,.45*step(t2,.9,1.7),(92,72,50));c=mix(c,.4*step(-t2,1.,1.9),(50,49,47));c=c*(.40+.60*step(pit,-8.,3.))[...,None];c=mix(c,.26*step(wide,.2,1.8),(84,66,44));wet=step(-wide,.1,1.7);c=c*(1-.24*wet)[...,None]
 r=.86+.05*np.tanh(t)+.05*np.tanh(t2)+.03*F-.13*wet+.05*step(wide,.2,1.6);h=sat(.4+.012*H);s=np.clip(folds(p,H),-1.3,1.3)
 if w:edge=np.minimum(np.minimum(p.x+750,750-p.x),np.minimum(p.y+880,962-p.y));c=mix(c,.35*np.exp(-np.maximum(edge,0)/45.),(66,48,38))
 return c,sat(np.clip(r,.6,.98)),0*r,h,s
def rock(p,w):
 G=[grain(p,i,a) for i,a in((41,60),(43,18),(45,6))];F=grain(p,47,2.4);c=full(p,(68,62,54))*(1+.07*G[0]+.07*G[1]+.05*G[2]+.05*F)[...,None];c=mix(c,.30*step(G[0]+.5*G[1],.5,1.8),(88,72,54));k=p.crest if w else 0*F;c=mix(c,.18*k,(98,92,82))
 if w:c=c*(.7+.3*step(p.ao,.3,.8))[...,None]
 return c,sat(.84+.05*G[1]+.03*F),0*F,.5+.05*F,folds(p,.35*F+.5*G[2]+.5*G[1])
if __name__=='__main__':run(globals())
