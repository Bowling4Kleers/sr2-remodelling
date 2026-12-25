"""Old dark green-gray enamel on dented steel, red brown rust running down from the rim, scuffed fork pockets, bare rusted rod, ears and skids. Colors are the game's own mixed picture: gray (74,75,70) under brown red streaks. No lettering: the old model has none and three of them stand together. See guide/paint.md."""
from painter import *
ga=lambda a,b:np.exp(-(a/b)**2)
top=lambda y:1565.+.1985*(y+1000.)
def full(p,c):return np.broadcast_to(np.array(c,'f'),(*p.shape,3)).copy()
def soft(seed,u,v):
 "Soft random field, u and v already divided by the size wanted."
 t=cv.GaussianBlur(np.random.default_rng(seed).standard_normal((512,512),dtype='f'),(0,0),1.1);t/=t.std();return cv.remap(t,np.float32((u*2+256)%510),np.float32((v*2+256)%510),cv.INTER_LINEAR)
def grain(p,seed,mm):
 "Laid out by real position so it runs on from piece to piece."
 o=np.zeros(p.shape,'f')
 for ax in range(3):a,b=[(p.y,p.z),(p.x,p.z),(p.x,p.y)][ax];o+=np.abs(p.N[...,ax])*soft(seed,a/mm,b/mm)
 return o
def folds(p,H):
 "Relief of a height field in millimetres."
 gy,gx=np.gradient(cv.GaussianBlur(H.astype('f'),(0,0),.7));return np.stack([-gx,gy],-1)*p.s
def dents(p):
 "Hits of truck forks in the four walls and what fell on the lids, in millimetres."
 X,Y,Z=[np.abs(p.N[...,i]) for i in range(3)];fr=(Y>.8)*(p.y<-900);bk=(Y>.8)*(p.y>900);en=(X>.8)*(np.abs(p.x)<1600)*(np.abs(p.x)>1500)
 f=-30*ga(p.x+760,170)*ga(p.z-850,120)-18*ga(p.x-430,210)*ga(p.z-1290,95)-15*ga(p.x-1050,150)*ga(p.z-330,95)-10*ga(p.x+230,60)*ga(p.z-420,45)
 b=-26*ga(p.x+640,190)*ga(p.z-820,140)-20*ga(p.x-520,170)*ga(p.z-1480,130)-15*ga(p.x-1100,160)*ga(p.z-350,100)
 e=-15*ga(p.y-330,170)*ga(p.z-1400,120)-16*ga(p.y-520,150)*ga(p.z-480,130)-11*ga(p.y+430,140)*ga(p.z-400,70)
 l=-14*ga(p.x+980,150)*ga(p.y+300,130)-11*ga(p.x-420,130)*ga(p.y-350,150)-12*ga(p.x-1150,170)*ga(p.y+620,110)
 f=f-9*ga(p.x+40,170)*ga(p.z-1530,60)
 return (f*fr+b*bk+e*en*np.where(p.x>0,1,.6)+l*(Z>.8)*(p.z>1500)).astype('f')
def weld(p):
 "Bead round the fork pockets, height 0 to 1."
 en=(np.abs(p.N[...,0])>.8)*(np.abs(p.x)<1600)*(np.abs(p.x)>1500);d=np.minimum(np.abs(p.z-1111),np.abs(p.z-694));return en*ga(d,6.5)*step(p.y,-709,-705)*step(p.y,-110,-114)
def rust(p,seed=0):
 a=n(p.S('Metal049B','Roughness',2.,31));G2,G3,G4=grain(p,41+seed,30),grain(p,42+seed,10),grain(p,43+seed,4)
 c=full(p,(78,54,43))*(1+.07*a+.08*G3+.05*G4)[...,None];c=mix(c,.5*step(G2+.5*G3,.2,1.5),(94,63,47));c=mix(c,.55*step(-G2+.5*G4,.2,1.6),(52,39,34));return c,.80+.05*G3+.03*a,G3,G4
def coat(p,w,tone):
 a=n(p.S('Plastic012A','Roughness',3,4));b=n(p.S('SurfaceImperfections008',k=2.,i=5));c=full(p,tone)*(1+.016*a+.012*b)[...,None];r=.50+.03*a+.03*b*(1-.6*step(np.abs(p.N[...,2]),.4,.75));m=np.zeros(p.shape,'f');h=.6+.006*a;D=dents(p);W=weld(p);H=D+W*(5.+1.2*np.sin(p.y/5.5));s=(.3 if 'hinge' in p.key else 1.)*p.slope('Plastic004',2.2,26.,6)+folds(p,H)
 if not w:return c,r,m,h,s
 p.ao=np.maximum(p.ao,.42);q=soil(p);G0,G1,G2,G3,G4=[grain(p,i,z) for i,z in((3,520),(5,170),(7,56),(9,19),(11,7))]
 side=step(np.abs(p.N[...,2]),.75,.4);flat=1-side;l=(p.x*np.abs(p.N[...,1])+p.y*np.abs(p.N[...,0]));dn=np.maximum(top(p.y)-p.z,0)
 c=c*(1+.022*G0+.018*G1+.01*G2)[...,None];c=mix(c,.14*step(G1+.5*G0,.1,1.7),(80,87,76));c=mix(c,.13*step(-G1+.5*G2,.3,1.7),(58,57,54)) # the green it once was, and grime clouds
 r=r+(.04*G1+.03*G2)*(1-.65*flat)+.015*G3+.13*flat
 # rain runs: dark film, then rust from the rim in tongues of uneven length
 v=soft(13,l/48,p.z/1900)+.35*soft(14,l/17,p.z/900);c=mix(c,.30*side*step(v,.3,1.8)*np.exp(-dn/1100),(50,52,48))
 t=soft(21,l/120,dn/3600)+.55*soft(22,l/34,dn/2200)+.16*G3;reach=260+520*sat(.5+.6*soft(23,l/150,0*l));run=side*step(t,.35,1.5)*np.exp(-(dn/reach)**1.4);c=mix(c,.66*sat(run),(92,58,46));c=mix(c,.5*step(run,.4,.95),(62,42,36));r=r+.17*run
 # bare spots: edges, the bottom band, dents' ridges, fork height beside the pockets
 fork=(np.abs(p.N[...,0])>.6)*ga(p.y+690,120)*ga(p.z-900,190);low=side*ga(p.z-40,70);hit=sat(-cv.GaussianBlur(D,(0,0),2.)/20.)
 e=1.0*p.crest+.46*G2+.34*G3+.24*G4+.42*G1+.8*low+.75*fork+.45*hit*step(G2,-.4,.8)+.35*W+.75*sat(run);gone=step(e,1.62,1.78);halo=sat(cv.GaussianBlur(gone,(0,0),max(1.,4*p.s))*1.5)*(1-gone)
 k,kr,K3,K4=rust(p);c=mix(c,.42*halo,(86,62,50));c=c*(1-gone)[...,None]+k*gone[...,None];r=r*(1-gone)+kr*gone;h=h-.12*gone;s=s+folds(p,-.45*gone+.10*K4*gone)
 sc=p.S('Scratches003',i=5,k=1.6);z=step(sc,.42,.9)*step(G1+.9*fork+.3*flat,.0,1.3)*(1-gone);c=mix(c,.42*z,(112,116,106));r=r+.05*z
 g=soft(31,l/300,p.z/7.)+.4*soft(32,l/90,p.z/3.5);z=side*step(g,1.35,1.75)*(1.1*fork+.35*hit)*(1-gone);c=mix(c,.7*sat(z),(120,116,108));m=np.maximum(m,.5*sat(z)) # fork scrapes, level
 c=mix(c,.10*flat*step(G2+.7*G3,.4,1.6),(92,90,80)) # dried dirt on the lids
 q.dust=(.7-.45*flat)*q.dust;return dirt(p,q,c,sat(np.clip(r,.3,.95)),sat(m),h,s,grime=(38,36,31),dust=(118,112,98))
def steel(p,w):return coat(p,w,(75,74,70))
def lid(p,w):return coat(p,w,(78,78,71))
def mouth(p,w):
 c,r,m,h,s=coat(p,w,(71,70,66))
 if not w:return c,r,m,h,s
 G2,G3,G4=grain(p,51,40),grain(p,52,14),grain(p,53,5);k,kr,_,_=rust(p,3);z=step(.5*G2+.5*G3+.6*p.crest,-.5,.4);c=c*(1-z)[...,None]+k*z[...,None];r=r*(1-z)+kr*z;b=step(.6*G2+.4*G4+1.1*p.crest+soft(54,p.y/200,p.z/6),.9,1.7)*(np.abs(p.x)<1721);c=mix(c,.6*b,(122,117,109));m=np.maximum(m,.75*b);r=r-.36*b;return c,sat(np.clip(r,.3,.95)),sat(m),h,s
def raw(p,w):
 k,kr,G3,G4=rust(p,7);m=np.full(p.shape,.12,'f');h=.5+.03*G3;s=p.slope('Metal049B',2.,6.,4)
 if not w:return k,kr,m,h,s
 b=step(.9*p.crest+.4*G3+.3*G4,.7,1.4);k=mix(k,.45*b,(112,104,96));m=m+.45*b;return dirt(p,soil(p),k,sat(kr-.22*b),sat(m),h,s,grime=(34,30,26),dust=(116,104,88))
def under(p,w):
 k,kr,G3,G4=rust(p,9);G1=grain(p,61,220);k=mix(k*.8,.5*step(G1,-.6,1.2),(52,48,43));return k,sat(kr),np.full(p.shape,.05,'f'),.5+.02*G3,p.slope('Metal049B',2.,6.,4)
def inner(p,w):
 k,kr,G3,G4=rust(p,11);G1=grain(p,63,260);k=k*(.62+.1*step(G1,-1,1))[...,None];z=np.exp(-(p.z-119)/260);k=mix(k,.7*sat(z),(32,30,26));return k,sat(kr-.2*z),np.zeros(p.shape,'f'),.5+.02*G3,p.slope('Metal049B',2.,6.,4)
if __name__=='__main__':run(globals())
