"""Old garden iron: gray-blue paint mostly gone, brown rust through it, pale chalky flecks and a few ochre streaks: the tones of the old model's texture. Crusty scale after gate-bars, flaking after gate-paint. Laid out by real position, so it runs on from face to face. Two leaves stand in the level: no single marks. See guide/paint.md."""
from painter import *
def full(p,c):return np.broadcast_to(np.array(c,'f'),(*p.shape,3)).copy()
def soft(seed,u,v):
 "Soft random field, u and v already divided by the size wanted."
 t=np.random.default_rng(seed).standard_normal((512,512),dtype='f');t=cv.GaussianBlur(np.pad(t,8,'wrap'),(0,0),1.1)[8:-8,8:-8];t=np.pad(t/t.std(),(0,1),'wrap');return cv.remap(t,np.float32((u*2+256)%512),np.float32((v*2+256)%512),cv.INTER_LINEAR)
def grain(p,seed,a,b=None):
 "Size a across and b along the bar."
 b=b or a;lie=p.key.startswith('rail');sx,sy,sz=(b,a,a) if lie else (a,a,b);o=np.zeros(p.shape,'f')
 for ax,(u,v) in enumerate(((p.y/sy,p.z/sz),(p.x/sx,p.z/sz),(p.x/sx,p.y/sy))):o+=np.abs(p.N[...,ax])*soft(seed+1000*ax,u,v)
 return o
def folds(p,H):gy,gx=np.gradient(cv.GaussianBlur(H.astype('f'),(0,0),.6));return np.stack([-gx,gy],-1)*p.s
def skin(p,w,G,F,f,e):
 "e: how much of the paint is gone."
 c=full(p,(98,102,99))*(1+.05*G[1]+.05*G[2]+.04*G[3]+.03*F)[...,None];r=.66+.03*G[2]+.03*G[3]
 a=e+.50*G[1]+.46*G[2]+.52*G[3]+.50*G[4]+.30*F;k=step(a,-.10,.30);thinned=step(e+.55*G[1]+.6*G[2]+.35*G[3],-1.1,.2);c=mix(c,.62*thinned,(89,82,70)) # paint stained brown before it lets go
 warm=full(p,(82,71,59))*(1+.09*G[2]+.10*G[3]+.10*G[4]+.08*F)[...,None];warm=mix(warm,.42*step(.8*G[3]+.6*G[2]+.4*F,.6,1.8),(100,78,58));warm=mix(warm,.45*step(-.7*G[2]-.6*G[4],.7,1.8),(62,55,47));c=c*(1-k)[...,None]+warm*k[...,None];r=r*(1-k)+(.86+.02*G[3])*k
 crust=k*step(.7*G[3]+.7*G[4]+.35*F,.1,1.1);pit=k*step(-F-.4*G[4]-.3*f,.8,1.7);rim=np.exp(-((a+.08)/.10)**2);H=.17*(1-k)+.30*crust+.10*k*F+.08*k*f-.16*pit+.04*rim+.015*F
 c=c*(1-.24*pit)[...,None];c=mix(c,.34*rim*(G[3]>-.5),(124,126,119)) # broken edge of the paint
 t=(1-k)*step(.9*G[2]+.8*G[4]+.5*F-.2*G[1],1.1,2.2);c=mix(c,.55*t,(141,151,153));r=r+.06*t # chalky flecks
 return c,r,H,k
def iron(p,w):
 G=[grain(p,i,a,b) for i,a,b in((3,330,700),(5,60,105),(7,24,36),(9,10,13),(11,4.2,5.))];F=grain(p,91,2.);f=grain(p,93,1.15)
 e=-.14+.20*G[0]+.35*sat(.75-p.ao)+.30*np.exp(-p.z/330.)+.15*sat(p.N[...,2]);c,r,H,k=skin(p,w,G,F,f,e);h=.5+.03*H
 if not w:return c,sat(r),0*k,h,folds(p,H)
 q=soil(p);s=grain(p,21,9,150);c=mix(c,.30*step(s+.5*G[2],.9,2.)*(.4+.6*k),(121,99,66)) # ochre runs along the bar
 j=p.crest*step(G[1]+.5*G[2],-.2,1.2);c=mix(c,.30*j,(116,104,90));r=r-.04*j
 q.dust=.3*q.dust;q.grime=.7*q.grime;return dirt(p,q,c,sat(np.clip(r,.5,.96)),0*k,h,folds(p,H),grime=(44,38,31),dust=(112,104,91))
def plate(p,w):return iron(p,w)
def weld(p,w):
 "Hand laid bead: ripples round the joint, rust in every dip."
 v=p.u;R_=np.sin(v/2.1+1.3*soft(31,v/22,p.v/22));G=[soft(40+i,p.u/g,p.v/g) for i,g in enumerate((40,16,7,3.6))];c=full(p,(88,76,63))*(1+.09*R_+.08*G[2]+.09*G[3]+.05*G[1])[...,None];c=mix(c,.35*step(G[1]+.6*G[2],.5,1.6),(104,80,58));H=.35*R_+.12*G[2]+.10*G[3]
 if w:p.ao=np.maximum(p.ao,.5);c=c*(.75+.25*step(p.ao,.4,.85))[...,None]
 return c,sat(.80+.03*G[2]),0*v,.5+.02*H,folds(p,H)
def small_(p,seed,e):
 G=[np.zeros(p.shape,'f')]+[soft(seed+i,(p.u+90)/g,(p.v+90)/g) for i,g in enumerate((34,16,8,3.8))];F=soft(seed+7,(p.u+90)/2.,(p.v+90)/2.);f=soft(seed+8,(p.u+90)/1.15,(p.v+90)/1.15);G[1]=.5*G[1];return G,F,f,e
def pin(p,w):
 G,F,f,e=small_(p,50,.35);c,r,H,k=skin(p,w,G,F,f,e)
 if w:p.ao=np.maximum(p.ao,.5);c=mix(c,.22*sat(p.crest),(118,106,90));c=c*(.74+.26*step(p.ao,.45,.85))[...,None]
 return c,sat(r),0*k,.5+.03*H,folds(p,H)
def key(p,w):
 "Lock fittings: darker iron, rubbed where hands touch."
 G,F,f,e=small_(p,70,.55);c,r,H,k=skin(p,w,G,F,f,e);c=c*.95
 if w:p.ao=np.maximum(p.ao,.35);j=sat(p.crest+.2*G[2]);c=mix(c,.35*j,(112,104,94));r=r-.16*j;c=c*(.62+.38*step(p.ao,.35,.85))[...,None]
 return c,sat(np.clip(r,.42,.95)),0*k,.5+.03*H,folds(p,H)
if __name__=='__main__':run(globals())
