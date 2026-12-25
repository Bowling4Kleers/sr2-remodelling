"""Hand truck in dark red paint: worn to the steel on edges, toe plate and grips, rust in the corners and welds, grey rubber wheels. See guide/paint.md."""
from painter import *
C0=-2.;HW=187.5;AY,AZ=78.7,99.6;BZ=(324.,607.,890.)
ga=lambda a,b:np.exp(-(a/b)**2)
def full(p,c):return np.broadcast_to(np.array(c,'f'),(*p.shape,3)).copy()
def grain(p,seed,mm):
 "Soft random patches of about mm size, laid out by real position so they run on from piece to piece."
 g=np.random.default_rng(seed);o=np.zeros(p.shape,'f')
 for ax in range(3):
  t=cv.GaussianBlur(g.standard_normal((512,512),dtype='f'),(0,0),1.1);t/=t.std();a,b=[(p.y,p.z),(p.x,p.z),(p.x,p.y)][ax];o+=np.abs(p.N[...,ax])*cv.remap(t,np.float32((a/mm*2+256)%510),np.float32((b/mm*2+256)%510),cv.INTER_LINEAR)
 return o
def rusted(p,G2,G3,G4):c=full(p,(88,63,49))*(1+.08*G3+.05*G4)[...,None];c=mix(c,.4*step(G2+.5*G4,.2,1.6),(124,83,55));return mix(c,.4*step(-G2+.6*G3,.3,1.6),(58,45,39))
def sc1(p,name,kind,k,i,g=False):
 a=p.S(name,kind,k,i,g);return n(a.mean(2) if a.ndim==3 else a)
RED=(100,18,27)
def steel(p,w):
 a=sc1(p,'Metal009','Roughness',2.2,3,True);b=sc1(p,'Scratches003','Color',2.,4);G0,G1,G2,G3,G4=[grain(p,i,k) for i,k in((3,260),(5,95),(6,32),(7,11),(8,3.6))]
 c=full(p,(160,161,158))*(1+.035*a+.025*G1)[...,None];r=.42+.045*a+.03*G1;m=np.full(p.shape,.92,'f');h=.55+.015*a;s=p.slope('Metal009',2.2,4.,3,True)
 o=sc1(p,'PaintedMetal014','Roughness',2.6,3);red=full(p,RED)*(1+.03*o)[...,None];rr_=.40+.05*o;ps=p.slope('PaintedMetal009',2.4,11.,4)
 if not w:return red,rr_,m*0,h,ps
 bare=np.zeros(p.shape,'f');p.ao=np.maximum(p.ao,.4);toe='toe' in p.key;bar='bar' in p.key;brace='brace' in p.key;axle='axle' in p.key;frame='frame' in p.key;up=step(p.N[...,2],.6,.95)
 c=mix(c,.45*step(G0+.5*G1,-.2,1.5),(136,136,133));c=mix(c,.35*step(-G0+.5*G2,.2,1.6),(178,178,174)) # cloudy mill skin
 # distance to the welds
 dw=np.full(p.shape,1e3,'f');sx=np.abs(p.x-C0)
 if frame:
  for z in BZ:dw=np.minimum(dw,np.hypot(np.maximum(np.abs(p.z-z)-16,0),np.maximum(HW-6-sx,0)))
  for z in(14.,226.):dw=np.minimum(dw,np.hypot(np.maximum(np.abs(p.z-z)-14,0),np.maximum(-19-p.y,0)))
  dw=np.minimum(dw,np.maximum(p.z-9,0))
 if bar:dw=np.maximum(HW-15.5-sx,0)
 if brace:dw=np.minimum(np.maximum(p.y+16,0),np.maximum(np.hypot(p.y-AY,p.z-AZ)-17,0))
 if axle:dw=np.maximum(np.abs(sx-186.5)-4,0)
 if toe:dw=np.where(p.N[...,2]>.5,np.minimum(np.maximum(np.hypot(sx-HW,p.y+29.5)-15.5,0),np.hypot(np.maximum(sx-190,0)+np.maximum(183-sx,0),np.maximum(-30-p.y,0))),1e3)
 heat=np.exp(-(dw/13.)**2);c=mix(c,.42*heat*step(G3+1,-.5,1.),(112,96,96));bead=step(-dw+1.3*G4,-5.,-3.2);h=h+.16*bead*(1+.35*G4);c=mix(c,.55*bead,(122,118,113));r=r+.10*bead
 # rust creeps out from welds and corners, thin film elsewhere
 low=step(260-p.z,0,240);e=.55*G1+.5*G2+.4*G3+.25*G4+1.15*np.exp(-dw/14.)+.45*low+.5*soil(p).grime-.35*up*toe;film=step(e,.75,2.1);R=rusted(p,G2,G3,G4);deep=step(e,1.75,2.35)
 c=mix(c,.46*film,(138,108,84));r=r+.16*film;m=m*(1-.45*film);k=.88*deep;c=c*(1-k)[...,None]+R*k[...,None];r=r+.24*k;m=m*(1-.92*k);h=h-.05*deep*(1+.6*G4)
 # long scratches
 q=step(b,1.2,2.4);bare=np.maximum(bare,.62*q*step(G1+.7*G2+.4*G3,.9,1.7))
 c=mix(c,.45*q*(1-deep),(196,196,192));r=r-.05*q
 if toe:
  t=cv.GaussianBlur(np.random.default_rng(41).standard_normal((900,40),dtype='f'),(0,0),sigmaX=2.2,sigmaY=.8);t/=t.std();d=cv.remap(t,np.float32((p.y+240)/250*38),np.float32((p.x+.10*p.y+300)*1.45+8),cv.INTER_LINEAR);k=step(d+.45*G2+.35*G3+.3*G4,1.75,2.35)*step(-p.y,20,70)*up;c=mix(c,.62*k,(190,190,186));r=r-.08*k;m=np.maximum(m,.9*k);h=h-.05*k;bare=np.maximum(bare,k) # loads slide on and off
  k=step(-p.y,196,226)*step(G2+.7*G3+.6,-.5,.9);c=mix(c,.6*k,(186,185,180));r=r-.08*k;bare=np.maximum(bare,.95*k);rub=up*step(np.abs(p.x-90-12*G2),22,8)*step(-p.y,40,75)*step(G3+.5*G4+.2,-.2,.9);
 if frame:
  s_=step(p.z,1075,1190);hand=s_*step(G2+.5*G1+.9,-.5,1.);c=mix(c,.42*hand,(176,174,169));r=r-.14*hand;c=mix(c,.24*s_*step(-G2+.6*G3,.3,1.5),(92,84,76))
  bare=np.maximum(bare,s_*step(.8*G1+.6*G2+.5*G3+.2*G4,1.35,1.55)) # rubbed through where hands hold it
  dent=step(G4+.8*G3+.5*G2,1.9,2.3);h=h-.10*dent
 if bar:k=step(p.crest+.25*G2+.2*G3,.75,1.3)+.6*step(-p.N[...,1],.7,.95)*step(-np.abs(p.x-C0),-125,-40)*step(G2+.6*G3+.4,-.4,1.);k=sat(k);c=mix(c,.55*k,(190,190,186));r=r-.10*k;bare=np.maximum(bare,.8*k)
 k=step(p.crest+.3*G2+.25*G3,1.1,1.5)*(1-deep);c=mix(c,.5*k,(192,191,186));r=r-.06*k;bare=np.maximum(bare,k)
 # the red paint lies over the steel, the welds and their stains; it is gone where rust broke through or something rubs
 bare=step(bare+.12*G4,.5,.66);on=(1-bare)*(1-step(deep,.35,.6));q=soil(p)
 red=mix(red,.34*step(G0+.6*G1,-.2,1.6),(116,32,38));red=mix(red,.34*step(-G1+.6*G2,.1,1.6),(76,14,21));near=sat(cv.GaussianBlur(1-on,(0,0),max(1.,2.2*p.s))*1.5);red=mix(red,.40*near*step(e,.6,1.8),(92,44,26));red=mix(red,.30*film*step(G2+.5*G3,-.2,1.4),(96,48,28));t=step(q.scr,.5,.95);red=mix(red,.28*t,(126,54,55));rr_=rr_+.08*t+.10*film+.05*step(G1,.2,1.5)
 if toe:red=mix(red,.5*rub,(48,30,30));rr_=rr_+.12*rub
 if frame:rr_=rr_-.10*hand
 ru=step(deep,.3,.55);c=c*(1-.30*(1-ru))[...,None];c=c*(1-ru)[...,None]+R*ru[...,None];m=m*(1-ru) # steel under old paint is dull, and what broke through is brown rust
 c=c*(1-on)[...,None]+red*on[...,None];r=r*(1-on)+rr_*on;m=m*(1-on);h=h+.05*on;s=s*(1-on)[...,None]+ps*on[...,None]
 return dirt(p,q,c,sat(np.clip(r,.22,.95)),sat(m),h,s,grime=(54,47,41),dust=(144,137,124))
def rubber(p,w):
 a=sc1(p,'Rubber004','Color',1.5,3);G1,G2,G3,G4=[grain(p,i,k) for i,k in((5,80),(6,26),(7,9),(8,3.2))];R=np.hypot(p.y-AY,p.z-AZ);side=np.abs(p.N[...,0])>.75
 c=full(p,(58,57,56))*(1+.05*a)[...,None];r=.80+.04*a;m=np.zeros(p.shape,'f');h=.5+.02*a;s=p.slope('Rubber004',1.5,8.,3)
 h=h+.12*(ga(R-88.5,.8)+ga(R-73,.8))*side-.16*ga(np.abs(np.abs(p.x)-262)-0*R,.9)*(R>98)
 if not w:return c,r,m,h,s
 q=soil(p);t=step(R,93,98.5);c=mix(c,.42*t*step(G2+.6*G3+.8,-.6,1.),(104,99,92));r=r+.06*t;c=mix(c,.35*step(G1+.5*G2,-.2,1.5),(84,81,77));c=mix(c,.4*side*step(80-R,0,9),(92,84,74))
 cut=step(G4+.7*G3+.3*t,1.75,2.05);h=h-.16*cut;c=mix(c,.5*cut,(36,34,33));stone=step(-G4+.8*G3,2.15,2.35)*t;h=h+.14*stone;c=mix(c,.7*stone,(140,134,124));k=ga(R-84,3.5)*side*step(G2+.4*G3,.0,1.);c=mix(c,.4*k,(118,113,106));r=r-.10*k
 return dirt(p,q,c,sat(np.clip(r+.04*G2,.4,.97)),m,h,s,grime=(46,41,37),dust=(138,131,119))
def rim(p,w):
 a=sc1(p,'PaintedMetal014','Roughness',3,3);G1,G2,G3,G4=[grain(p,i,k) for i,k in((5,80),(6,26),(7,9),(8,3.2))];R=np.hypot(p.y-AY,p.z-AZ);an=np.arctan2(p.z-AZ,p.y-AY)
 c=full(p,(146,147,145))*(1+.03*a)[...,None];r=.45+.05*a;m=np.full(p.shape,.85,'f');h=.5+.015*a;s=p.slope('PaintedMetal014',3.,8.,3);side=np.abs(p.N[...,0])>.5
 sp=np.full(p.shape,1e3,'f') # five spot welds that hold both pressed halves
 for i in range(5):x=i*2*np.pi/5+.3;sp=np.minimum(sp,np.hypot(p.y-AY-46*np.cos(x),p.z-AZ-46*np.sin(x)))
 h=h-.30*step(-sp,-5.5,-3.)*side+.10*ga(sp-6.5,1.2)*side
 if not w:return c,r,m,h,s
 q=soil(p);e=.5*G1+.5*G2+.45*G3+.3*G4+.9*ga(sp-5,4)*side+1.0*ga(R-24,6)+.9*step(R,54,64)+.6*q.grime-.1;film=step(e,.5,1.7);deep=step(e,1.35,1.95);Q=rusted(p,G2,G3,G4);c=mix(c,.5*film,(140,110,86));r=r+.18*film;m=m*(1-.5*film);k=.9*deep;c=c*(1-k)[...,None]+Q*k[...,None];r=r+.24*k;m=m*(1-.92*k);h=h-.04*deep*(1+.6*G4)
 gr=step(27-R+3.5*G3+2*G2,-2,7)*(R>14);c=mix(c,.72*gr,(40,33,28));r=r*(1-gr)+.38*gr;m=m*(1-.8*gr) # old grease round the axle
 return dirt(p,q,c,sat(np.clip(r,.22,.95)),sat(m),h,s,grime=(52,44,38),dust=(142,134,121))
if __name__=='__main__':run(globals())
