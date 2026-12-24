"""Dull grey-brown aluminium (the game's picture is 115,113,110, pale parts 156,154,148): fine lengthwise ribs on the skins inside a smooth frame, dark plates on all corners, grey egg foam (71,70,71, bumps 79, hollows 60), dark latches, light handle. Scuffed along edges, no lettering. See guide/paint.md."""
from painter import *
from math import pi
ga=lambda a,b:np.exp(-(a/b)**2)
def full(p,c):return np.broadcast_to(np.array(c,'f'),(*p.shape,3)).copy()
def soft(seed,u,v):
 "Soft random field, u and v already divided by the size wanted."
 t=np.random.default_rng(seed).standard_normal((512,512),dtype='f');t=cv.GaussianBlur(np.pad(t,8,'wrap'),(0,0),1.1)[8:-8,8:-8];t/=t.std();return cv.remap(t,np.float32((u*2+256)%512),np.float32((v*2+256)%512),cv.INTER_LINEAR,borderMode=cv.BORDER_WRAP)
def grain(p,seed,mm):
 "Laid out by real position so it runs on from piece to piece."
 o=np.zeros(p.shape,'f')
 for ax in range(3):a,b=[(p.y,p.z),(p.x,p.z),(p.x,p.y)][ax];o+=np.abs(p.N[...,ax])*soft(seed,a/mm,b/mm)
 return o
def folds(p,H):
 "Relief of a height field in millimetres."
 gy,gx=np.gradient(cv.GaussianBlur(H.astype('f'),(0,0),.6));return np.stack([-gx,gy],-1)*p.s
def zinc(p,sd,tone,k=1.):
 "Galvanised steel: soft cloudy flakes, fine streaks."
 q=p.x+p.y*.7;a=n(p.S('Metal049B','Roughness',2.4,5));f=soft(1+sd,q/17,p.z/17);f2=soft(2+sd,q/8,p.z/9);f3=soft(3+sd,q/46,p.z/46);e=np.tanh(1.6*(f+.5*f2))
 c=full(p,tone)*(1+k*(.045*e+.045*f3)+.02*a)[...,None];return c,.50+.045*e*k+.03*f3+.03*a,.12*e+.05*f2
HA,B1=589.4,389.
def local(p):
 "Along, away from the hinge, depth: the same for both halves."
 return (p.x,194.5-p.y,66.-p.z) if p.key.startswith('base') else (-p.x,p.z-66.,p.y-196.)
def brushed(p,sd,u,v,tone):
 "Drawn aluminium: hair lines along u, soft tarnish."
 h=soft(sd,u/90,v/.55);h2=soft(sd+1,u/300,v/1.8);cl=soft(sd+2,u/210,v/70);o=n(p.S('SurfaceImperfections008',k=1.4,i=5))
 return full(p,tone)*(1+.012*h+.007*h2+.022*cl+.012*o)[...,None],.42+.03*h+.02*h2+.03*o+.02*cl,.030*h+.012*h2
def worn(p,c,r,m,H,sd,u,v,k=1.,flat=0.):
 "Long scratches, tarnish, bright rubbed edges."
 G0,G1,G2,G3,G4=[grain(p,sd+i,g) for i,g in enumerate((330,120,40,13,5))];t=step(G0+.6*G1+.3*G2,.2,2.4);c=mix(c,.16*k*t*(1-.6*flat),(112,104,92));r=r+(.07*t+.045*G1+.03*G2)*(1-.75*flat)
 sc=step(p.S('Scratches003',i=5,k=1.4),.55,.95)*step(G1+.5*G2,.1,1.3);c=mix(c,.38*k*sc,(188,186,180));r=r-.05*sc;H=H-.10*sc
 e=step(p.crest+.35*G2+.25*G3,.75,1.4);c=mix(c,.42*k*e,(192,190,184));r=r-.05*e
 return c*(1+.022*G1+.014*G2)[...,None],r,m,H
def shell(p,w):
 a,b,d=local(p);a,b,d=[q.astype('f') for q in(a,b,d)];sd=100 if p.key.startswith('base') else 160;A_=np.abs(a);eb=np.minimum(b,B1-b);ea=HA-A_;skin=(d>64)&(np.minimum(ea,eb)>22.2);end=(ea<eb)&~skin
 u=np.where(end,b,a).astype('f');v=np.where(end,A_+d,b+d).astype('f');c,r,H=brushed(p,sd,u,v,(166,163,157));m=np.full(p.shape,.62,'f')
 # ribs 5 mm apart in a field 26 mm inside the smooth frame of the skin, as in the old picture
 q=np.minimum(ea-46,eb-40);F=step(q,-.5,.5)*skin;ph=np.cos(2*pi*(b-B1/2)/5.);H=H+F*.30*ph;c=c*(1+F*(.21*ph-.04))[...,None];r=r+.03*F
 g=ga(q+1.5,1.2)*skin;H=H-.4*g;c=c*(1-.22*g)[...,None]
 # two shallow channels drawn into the outer walls
 wall=(d>2.2)&(d<35.5)&~skin&(np.minimum(ea,eb)<1.)
 for z in(11.,26.):g=ga(d-z,1.1)*wall;H=H-.5*g;c=c*(1-.24*g)[...,None]
 # dark plates on the corners, with one rivet per side
 x_,y_=ea,eb;k=np.where(skin,np.where((x_+y_)<74,1.,0.),step(40.-np.maximum(x_,y_),-.35,.35))*(d>1.2);k=k*(np.maximum(x_,y_)<52)
 lim=np.where(skin,(74-(x_+y_))*.707,40.-np.maximum(x_,y_));edge=ga(lim-.5,.9)*k
 kc,kr,kH=brushed(p,sd+30,u,v,(74,72,69));c=c*(1-k)[...,None]+kc*k[...,None];r=r*(1-k)+(kr+.05)*k;H=H*(1-k)+(.5+.3*kH)*k-.3*ga(lim+.8,.7)*(1-k)
 rv=np.hypot(np.maximum(x_,y_)-27,np.where(wall,d-18.5,99.));hd=step(3.2-rv,-.3,.3);H=H+hd*.6;c=mix(c,.7*hd,(128,125,119));c=mix(c,.45*ga(rv-4,.8),(38,36,33))
 s=folds(p,H)+p.slope('Metal049B',1.,7.,5)*.6;h=.5+.05*H
 if not w:return c,r,m,h,s
 p.ao=np.maximum(p.ao,.5);c,r,m,H2=worn(p,c,r,m,H,sd+5,u,v,1-.45*k,skin);dn=step(soft(sd+20,a/34,b/30)+.4*grain(p,sd+21,16),1.7,2.3)*skin;c=c*(1-.03*dn)[...,None]
 c=mix(c,.30*edge,(150,147,140));q=soil(p);q.dust=.5*q.dust*(1-.7*skin);q.grime=q.grime*(1-.65*skin);return dirt(p,q,c,sat(np.clip(r,.22,.95)),sat(m),h,folds(p,H2-.12*dn)+p.slope('Metal049B',1.,7.,5)*(.6-.45*skin)[...,None],grime=(58,54,47),dust=(148,143,133))
def foam(p,w):
 "Open grey foam: pores, pale hill tops, darker hollows, a long shallow mark where a rifle lay."
 X,b=(p.u-576.4).astype('f'),(p.v+13).astype('f');NX=1152.8/27;NY=363./9;t=np.cos(2*pi*(X+576.4)/NX)*.25+np.cos(2*pi*(b-13)/NY)*.25;hill=sat(.5-t) # 0 in the hollow, 1 on top
 po=soft(300,X/.85,b/.85);p2=soft(301,X/2.1,b/2.1);G1,G2=soft(302,X/120,b/120),soft(303,X/34,b/34)
 pit=step(po+.4*p2,.7,1.7);c=full(p,(78,77,77))*(.74+.34*hill+.05*po+.04*p2+.02*G2)[...,None];c=c*(1-.24*pit)[...,None];H=-.32*pit+.10*p2;s=folds(p,H);r=.92+.02*p2;m=np.zeros(p.shape,'f')
 if not w:return c,r,m,.5+.4*(hill-.5),s
 p.ao=np.maximum(p.ao,.55);lay=step(26-np.abs(b-195-14*np.sin(X/330)),-8,14)*step(455-np.abs(X),-10,24);c=c*(1-.09*lay)[...,None];r=r-.05*lay;c=mix(c,.16*step(G1+.5*G2,.3,1.8),(112,104,92))
 l=step(soft(304,X/1.6,b/15)+.3*G2,2.5,3.);c=mix(c,.4*l,(140,136,128));q=soil(p);q.dust=.5*q.dust;return dirt(p,q,c,sat(r+.025*G1),m,.5+.4*(hill-.5),s,grime=(44,42,39),dust=(122,117,108))
def steel(p,w):
 "Dark blackened steel, rubbed bright at edges."
 l=p.x+.6*p.z;c,r,H=brushed(p,400,(p.z+p.y).astype('f'),p.x.astype('f'),(92,90,86));m=np.full(p.shape,.6,'f');s=folds(p,.4*H)+p.slope('Metal049B',1.,7.,5)*.6
 if not w:return c,r+.04,m,.5+.02*H,s
 p.ao=np.maximum(p.ao,.5);G2,G3,G4=[grain(p,i,g) for i,g in((411,24),(412,9),(413,3.5))];k=step(G2+.5*G3+.3*G4,.5,1.7);c=mix(c,.34*k,(62,56,48));r=r+.10*k;m=m-.2*k;e=step(p.crest+.3*G3,.6,1.2);c=mix(c,.5*e,(168,165,158));r=r-.05*e
 return dirt(p,soil(p),c,sat(r+.04+.03*G3),sat(m),.5+.02*H,s,grime=(44,40,35),dust=(140,134,124))
def grip(p,w):
 c,r,H=brushed(p,440,p.x.astype('f'),(p.y+p.z).astype('f'),(142,140,134));m=np.full(p.shape,.6,'f');gr=(np.abs(p.x)<36)*(p.y>249);H=.3*H+.22*gr*np.cos(2*pi*p.x/4.);c=c*(1+.05*gr*np.cos(2*pi*p.x/4.))[...,None];s=folds(p,H)
 if not w:return c,r,m,.5+.02*H,s
 p.ao=np.maximum(p.ao,.5);c,r,m,H=worn(p,c,r,m,H,450,p.x,p.y,.9);return dirt(p,soil(p),c,sat(r),sat(m),.5+.02*H,s,grime=(54,50,43),dust=(146,141,131))
if __name__=='__main__':run(globals())
