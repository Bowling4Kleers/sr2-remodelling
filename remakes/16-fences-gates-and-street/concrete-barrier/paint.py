"""Pinkish beige road barrier concrete: air holes, form lines, dark runs under the drain holes, black foot, broken edges with clean stone. See guide/paint.md."""
from painter import *
CH=[(0,-2010,70,24),(0,-1330,48,13),(0,-520,90,24),(0,330,44,12),(0,980,120,27),(0,2120,60,18),(1,-1905,52,15),(1,-900,90,26),(1,-300,40,10),(1,420,64,20),(1,1160,46,13),(1,2230,120,36)] # the chips of shape.py
AT=[(-511,125),(-119,1339)];HX=(-1609.,0.,1609.)
ga=lambda a,b:np.exp(-(a/b)**2)
def full(p,c):return np.broadcast_to(np.array(c,'f'),(*p.shape,3)).copy()
def grain(p,seed,mm):
 "Soft random patches of about mm size, laid out by real position so they run on from piece to piece."
 g=np.random.default_rng(seed);o=np.zeros(p.shape,'f')
 for ax in range(3):
  t=cv.GaussianBlur(g.standard_normal((256,256),dtype='f'),(0,0),1.1);t/=t.std();a,b=[(p.y,p.z),(p.x,p.z),(p.x,p.y)][ax];o+=np.abs(p.N[...,ax])*cv.remap(t,np.float32((a/mm*2+130)%255),np.float32((b/mm*2+130)%255),cv.INTER_LINEAR)
 return o
def sc1(p,name,kind,k,i):
 a=p.S(name,kind,k,i);return n(a.mean(2) if a.ndim==3 else a)
def concrete(p,w):
 s_=-1. if p.y[p.on].mean()>0 else 1.;X,Y,Z=p.x*s_,p.y*s_,p.z;wall='wall' in p.key;end='end' in p.key;inside='hole' in p.key or 'pit' in p.key
 a=sc1(p,'Concrete047A','Color',1.1,3);b=sc1(p,'Concrete034','Color',.8,4);G0=grain(p,3,620);G1=grain(p,5,220);G2=grain(p,6,70);G3=grain(p,7,24);G4=grain(p,9,8);G5=grain(p,10,4.5)
 c=full(p,(152,140,127))*(1+.09*a+.05*b)[...,None];r=.86+.03*a;m=np.zeros(p.shape,'f');h=.52+.02*a;s=p.slope('Concrete047A',1.1,16.,3)
 # air holes of the cast, thicker in clouds
 pit=step(G5+.35*G4+.22*G2,2.05,2.35);big=step(G4+.35*G3+.25*G1,2.45,2.65);air=np.maximum(pit,big);h=h-.16*air
 line=np.zeros(p.shape,'f')
 if wall:
  for x in(-1206.5,0.,1206.5):line=np.maximum(line,ga(X-x+1.5*G4,2.2)) # joints of the steel form
  h=h+.05*line
 if not w:c=c*(1-.5*air)[...,None];return c,r,m,h,s
 p.ao=np.maximum(p.ao,.5);q=soil(p)
 c=mix(c,.40*step(.7*G0+.5*G1,-.2,1.6),(172,158,140));c=mix(c,.34*step(-.7*G0+.5*G1+.3*G2,.1,1.7),(128,118,112));c=mix(c,.26*step(G1-.5*G2,.3,1.9),(160,130,112)) # pale, grey and pinkish clouds
 st=step(.8*G4+.5*G3+.3*b,1.15,1.8);c=mix(c,.35*st,(182,172,156));c=mix(c,.80*air,(66,56,49));c=mix(c,.30*line,(118,106,96))
 if wall:
  t=cv.GaussianBlur(np.random.default_rng(31).standard_normal((64,512),dtype='f'),(0,0),1.2);t/=t.std();drip=cv.remap(t,np.float32((X+2600)/5200*500),np.float32(Z/1339*20+20),cv.INTER_LINEAR);k=step(drip+.4*G2,.6,2.)*step(Z,300,1250);c=mix(c,.34*k,(98,86,77)) # rain runs from the top
  for i,x in enumerate(HX):
   R=np.hypot(X-x,(Z-904)*1.007);wob=9*G2+4*G3;d=X-x-wob-6*np.sin(Z/140+i);w_=22+.05*(904-Z);k=step(904-Z,4,30)*ga(d,w_)*np.exp(-np.maximum(904-Z,0)/(520+90*i));c=mix(c,.62*k*sat(.85+.2*G3),(74,60,54));r=r-.05*k
   k=np.exp(-(np.hypot((X-x-20)/210,(Z-330)/190))**2)*step(G1+.6*G2+.4,-.4,1.5);c=mix(c,.42*k,(92,76,68)) # the stain spreads on the flat slope
   c=mix(c,.70*ga(R-24,5.),(92,82,74));h=h+.05*ga(R-27,4.);hole=step(-R,-21.8,-20.6);c=mix(c,.94*hole,(22,18,16));r=r+.08*hole;c=mix(c,.55*ga(R-30,3.)*step(G4,-.5,1.),(188,178,164))
 if end and not inside:R=np.hypot(np.abs(Y)-286,Z-134);c=mix(c,.6*ga(R-34,7.)*step(G4,-.6,1.),(92,82,74));k=step(-R,-30.8,-29.);c=mix(c,.94*k,(22,18,16));r=r+.08*k # the two holes at the foot, dark at every level
 if inside:c=mix(c,sat(.45+.012*np.abs(p.v-0)) if 'hole' in p.key else np.full(p.shape,.9,'f'),(24,20,18))
 low=230+80*G1+45*G2+18*G3;k=step(low-Z,-120,190);c=mix(c,.66*k,(78,68,61));k=step(120+45*G1+30*G2+14*G3-Z,-20,60);c=mix(c,.62*k,(46,40,36));r=r+.04*k # splash and road dirt, nearly black at the foot
 chip=np.zeros(p.shape,'f')
 for e,x,hw,d in CH:chip=np.maximum(chip,sat(1.25-np.hypot((X-x)/hw,np.hypot(Y-AT[e][0],Z-AT[e][1])/(d*1.35+12))))
 chip=step(chip+.12*G3+.12*G4,.20,.34);wear=step(p.crest*1.2+.35*G2+.30*G3+.2*G4,1.0,1.5);b_=np.maximum(chip,.8*wear);agg=step(G4+.4*G3,.5,1.);cc=full(p,(158,149,136))*(1+.16*a+.10*G4)[...,None];cc=mix(cc,.6*agg,(112,104,97));cc=mix(cc,.5*step(-G4+.4*G3,.9,1.5),(186,176,160));cc=mix(cc,.40*step(400-Z,0,300),(98,86,76))
 lip=sat(cv.GaussianBlur(b_,(0,0),max(1.,3./max(p.s,.05)*.5))*1.8)*(1-b_);c=mix(c,.35*lip,(96,84,74));c=c*(1-b_)[...,None]+cc*b_[...,None];h=h-.10*b_+.06*agg*b_;r=r+.05*b_
 tire=wall*step(np.abs(Z-(300+60*np.sin(X/700)+30*G1)),70,14)*step(grain(p,14,520)+.3*G1,.5,1.3)*step(.5*G3+.5*G4+.25*b,-.4,1.2);c=mix(c,.50*tire,(44,40,37));r=r-.16*tire # rubber where wheels scraped along
 crack=wall*step(np.abs(X+640+38*G2+10*G3+.12*(Z-700)),3.2,.8)*step(Z,520+60*G1,700)*step(-Z,-1320,-1180+0);c=mix(c,.75*crack,(58,49,43));h=h-.12*crack
 k=step(p.N[...,2],.8,.97)*step(G2+.6*G1+.6,-.5,1.4);c=mix(c,.36*k,(112,106,92));r=r+.04*k # grey weather on top
 return dirt(p,q,c,sat(np.clip(r-.03+.075*G1+.05*G2+.03*G3,.4,.98)),m,h,s,grime=(58,49,42),dust=(150,138,122))
if __name__=='__main__':run(globals())
