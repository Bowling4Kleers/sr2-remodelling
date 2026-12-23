"""Grey moulded crate plastic: worn pale rib edges, brown dirt held in the rib corners, stress marks. See guide/paint.md."""
from painter import *
ga=lambda a,b:np.exp(-(a/b)**2)
G=86.;X5=(-150,-86,-43,0,43,86,150)
LINES=[((-G,0),(-G,292)),((G,0),(G,292))]+[((-150,z),(150,z)) for z in(30,67,135,212,266)]+[((-G,67),(G,212)),((-G,212),(G,67))]+[q for s in(-1,1) for q in(((s*150,67),(s*G,212)),((s*150,212),(s*G,67)))]
SMALL=[((x,0),(x,67)) for x in(-43,0,43)]+[q for i in range(6) for a,b in[(X5[i],X5[i+1])[::1 if i%2 else -1]] for q in(((a,67),(b,30)),((b,30),(a,1)))]
def full(p,c):return np.broadcast_to(np.array(c,'f'),(*p.shape,3)).copy()
def grain(p,seed,mm):
 "Soft random patches of about mm size, laid out by real position so they run on from piece to piece."
 g=np.random.default_rng(seed);o=np.zeros(p.shape,'f')
 for ax in range(3):
  t=cv.GaussianBlur(g.standard_normal((256,256),dtype='f'),(0,0),1.1);t/=t.std();a,b=[(p.y,p.z),(p.x,p.z),(p.x,p.y)][ax];o+=np.abs(p.N[...,ax])*cv.remap(t,np.float32((a/mm*2+130)%255),np.float32((b/mm*2+130)%255),cv.INTER_LINEAR)
 return o
def near(x,z,L):
 "Distance to the nearest rib middle line."
 d=np.full(x.shape,1e3,'f')
 for a,b in L:
  a,b=np.array(a,'f'),np.array(b,'f');e=b-a;t=np.clip(((x-a[0])*e[0]+(z-a[1])*e[1])/(e@e),0,1);d=np.minimum(d,np.hypot(x-a[0]-t*e[0],z-a[1]-t*e[1]))
 return d
def plastic(p,w):
 o=n(p.S('Plastic013A','Roughness',1.6,3));c=full(p,(188,186,179))*(1+.010*o)[...,None];r=.48+.05*o;m=np.zeros(p.shape,'f');h=np.full(p.shape,.6,'f')+.02*o;s=p.slope('Plastic013A',1.6,13. if 'wall' in p.key else 4.,3)
 if not w:return c,r,m,h,s
 p.ao=np.maximum(p.ao,.45);q=soil(p);G1=grain(p,5,70);G2=grain(p,6,24);G3=grain(p,7,9);G4=grain(p,8,3.5)
 c=mix(c,.30*step(G1+.3*G2,-.2,1.6),(182,176,160));c=mix(c,.25*step(-G1+.3*G2,.1,1.6),(140,142,142)) # sun and age
 out='wallout' in p.key;inn='wallin' in p.key;hid=np.zeros(p.shape,'f')
 X=np.where(np.abs(p.N[...,0])>.5,-p.y*np.sign(-p.N[...,0]),p.x*np.sign(-p.N[...,1])) # place along the wall, whichever side was baked
 d=np.minimum(near(X,p.z,LINES),near(X,p.z,SMALL)) if out else None
 if out: # fields between the ribs hold the dirt; the strip under each rib is painted like a rib for the far levels
  hid=step(-d,-3.1,-2.2);p.ao=np.maximum(p.ao,hid);k=step(-d,-13,-2.)*(.55+.3*G2+.25*G3);f=step(.55*G1+.5*G2+.25*G3,-.7,1.6)*(.65+.5*step(-p.z,-260,-20));k=sat(.55*k+.55*f)
 elif inn:k=sat(.60*step(.6*G1+.5*G2+.25*G3+1.1*step(-p.z,-120,-6),-.1,2.1)+.30*step(-p.z,-26,-4))
 else:k=.30*step(-p.ao,-.95,-.55)*(.8+.3*G2)+.30*step(.6*G1+.6*G2+.3*G3,.3,1.9)
 k=sat(k)*(1-hid);c=mix(c,.66*k,(112,97,78));r=r+.25*k;h=h+.03*k*G4
 k=step(.7*G2+.6*G3+.5*G1+.35*G4,.9,2.9)*(1-hid);c=mix(c,.38*k,(96,80,62));r=r+.05*k # drips and blots
 if out or inn: # drips under the ribs
  t=cv.remap(cv.GaussianBlur(np.random.default_rng(9).standard_normal((40,200),dtype='f'),(0,0),1.)*3,np.float32((X/3.2+99)%198),np.float32((p.z/34+20)%38),cv.INTER_LINEAR);k=step(t+.4*G2,.7,1.9)*(1-hid);c=mix(c,.30*k,(92,76,58))
 # worn crests and edges
 k=(0 if out or inn else 1)*p.crest*step(G2+.5*G3,-1.2,.6);c=mix(c,.55*k,(206,204,196));r=r+.10*k
 a=step(p.S('Scratches003',i=5,k=1.2),.4,.9)*step(G1+.4*G2,-.4,1.2);c=mix(c,.40*a*(1-.6*hid),(204,202,194));r=r+.12*a;h=h-.03*a
 k=step(.5*G3+1.*G4,2.2,2.5)*step(G1,-.2,1.);c=mix(c,.35*k,(214,212,206));h=h-.06*k # nicks
 if out:c=mix(c,.85*hid,(206,204,197))
 if 'hole' in p.key:r=r-.10
 return dirt(p,q,c,sat(r),m,h,s,grime=(62,52,40),dust=(160,150,130))
if __name__=='__main__':run(globals())
