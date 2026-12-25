"""Old gray broomed concrete (old picture 159,159,159: fine straight lines, soft clouds, darker dirty borders), dark brown crushed gravel (old picture 49,44,40), broken faces with pebbles in the paste, thin rusty mesh wires. Lines run as on the old model: along x on the big slab, along its long side on the corner. Two hairline cracks run on from the break. No print. See guide/paint.md."""
from painter import *
from pathlib import Path
ga=lambda a,b:np.exp(-(a/b)**2)
def full(p,c):return np.broadcast_to(np.array(c,'f'),(*p.shape,3)).copy()
def soft(seed,u,v):
 "Soft random field, u and v already divided by the size wanted."
 t=np.random.default_rng(seed).standard_normal((512,512),dtype='f');t=cv.GaussianBlur(np.pad(t,8,'wrap'),(0,0),1.1)[8:-8,8:-8];t/=t.std();return cv.remap(t,np.float32((u*2+256)%512),np.float32((v*2+256)%512),cv.INTER_LINEAR,borderMode=cv.BORDER_WRAP)
def grain(p,seed,mm):
 "Laid out by real position so it runs on from piece to piece."
 o=np.zeros(p.shape,'f')
 for ax in range(3):a,b=[(p.y,p.z),(p.x,p.z),(p.x,p.y)][ax];o+=np.abs(p.N[...,ax])*soft(seed+40*ax,a/mm,b/mm)
 return o
def folds(p,H):
 "Relief of a height field in millimetres."
 gy,gx=np.gradient(cv.GaussianBlur(H.astype('f'),(0,0),.6));return np.stack([-gx,gy],-1)*p.s
HAIR=[[(402,-238),(352,-372),(371,-470),(255,-640),(236,-790),(120,-905),(86,-1060),(-40,-1180)],[(170,618),(20,548),(-140,572),(-330,470),(-520,498),(-700,415),(-905,440),(-1080,352),(-1290,366)],[(236,-790),(330,-900),(352,-1010)],[(-520,498),(-600,600),(-725,640)]]
@lru_cache(1)
def maps():
 "Distance in mm to the break lines, the cracks through the corner and the hairlines, 2.5 mm a pixel."
 g=dict(np=np,A=lambda *q:np.array(q,float));exec((Path(__file__).parent/'shape.py').read_text(encoding='utf8').split('def ears(')[0],g);R=g['ragged'];o=[]
 for L in([R(g['MAIN']['torn'],1)[0],R(g['EA'],2)[0],R(g['EB'],3)[0],R(g['EC'],4)[0]],[R([g['OD'],g['Q1']],5,.12,150)[0],R([(1480,342),g['Q2']],6,.12,150)[0]],[np.array(h,float) for h in HAIR]):
  m=np.ones((2200,2200),np.uint8)
  for q in L:cv.polylines(m,[np.int32(np.round((q+2750)/2.5))],False,0,1)
  o.append(cv.distanceTransform(m,cv.DIST_L2,5).astype('f')*2.5)
 return o
def dist(p,i,wob=0.):return cv.remap(maps()[i],np.float32((p.x+wob+2750)/2.5),np.float32((p.y+wob+2750)/2.5),cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
def pebbles(x,y,layers):
 "Rounded stones set in paste: how far inside a stone, its tone, its second tone."
 E=np.zeros(x.shape,'f');A1=E.copy();A2=E.copy()
 for size,fill,seed in layers:
  g=np.random.default_rng(seed);M=64;J=g.uniform(.1,.9,(M,M,2)).astype('f');W=g.uniform(0,6.28,(M,M)).astype('f');R=(g.uniform(.26,.5,(M,M))*(g.uniform(0,1,(M,M))<fill)).astype('f');ex=g.uniform(.6,1.,(M,M)).astype('f');C=g.normal(0,1,(M,M,2)).astype('f');X,Y=(x/size).astype('f'),(y/size).astype('f');ix,iy=np.floor(X).astype(int),np.floor(Y).astype(int)
  for i in range(-1,2):
   for j in range(-1,2):
    a,b=(ix+i)%M,(iy+j)%M;u,v=X-(ix+i)-J[a,b,0],Y-(iy+j)-J[a,b,1];co,si=np.cos(W[a,b]),np.sin(W[a,b]);u,v=u*co+v*si,(v*co-u*si)/ex[a,b];t=np.arctan2(v,u);e=(R[a,b]*(1+.10*np.sin(3*t+W[a,b]*5)+.06*np.sin(5*t+W[a,b]*9))-np.hypot(u,v))*size;k=e>E;E=np.where(k,e,E);A1=np.where(k,C[a,b,0],A1);A2=np.where(k,C[a,b,1],A2)
 return E,A1,A2
def rough(p,x,y,G,base=(134,130,122)):
 "Broken concrete: sandy paste, pebbles standing out or torn out."
 wx,wy=1.6*soft(61,x/11,y/11),1.6*soft(62,x/11,y/11);E,t,t2=pebbles(x+wx,y+wy,((13.,.55,1),(24.,.6,2),(36.,.45,3)));on=step(E,.0,1.6);hole=on*step(t2,.75,.8);on=on*(1-step(t2,.75,.8));H=1.4*G[2]+.9*G[3]+.5*G[4]+on*np.minimum(.55*E,3.2)-hole*np.minimum(.6*E,3.4)
 c=full(p,base)*(1+.05*G[1]+.05*G[2]+.055*G[3]+.05*G[4])[...,None];q=full(p,(122,113,103))*(1+.15*np.tanh(t)+.035*G[3])[...,None];q=mix(q,.35*step(t2,-.6,.3),(98,96,94));c=c*(1-.8*on)[...,None]+.8*q*on[...,None];c=mix(c,.42*hole,(88,83,76));rim=ga(E-.4,.9)*(E>0);c=mix(c,.25*rim,(84,79,72));return c,.84+.05*G[2]+.04*G[3]-.06*on,H
def fields(p):return [grain(p,20+i,g) for i,g in enumerate((520,150,46,14,4.6))]
def skin(p,w,line,brk=None,tone=1.):
 "Troweled face, brushed where line is given: (across, along) in mm."
 G=fields(p);cl=.6*G[0]+.65*G[1]+.35*G[2];pit=step(soft(80,p.x/9+p.z/9,p.y/9+p.z/7)+.3*G[4],2.2,2.9)
 if line is not None:
  y,x=line;y=y+5*soft(70,x/900,y/900);b1,b2,b3,b4=soft(71,y/3.4,x/620),soft(72,y/6.1,x/900),soft(73,y/23.,x/1500),soft(74,y/71.,x/2300);br=.55*b1+.6*b2+.45*b3+.3*b4;h=.22*b1+.30*b2+.15*b3
 else:br=.35*G[3];h=.12*G[3]+.10*G[4]
 c=full(p,(165*tone,164*tone,162*tone))*(1+.042*br+.052*cl+.022*G[3]+.022*G[4])[...,None];c=mix(c,.4*pit,(104,101,96));H=h+.25*G[2]+.12*G[4]-1.1*pit;r=.80+.055*G[1]+.04*br+.035*G[3]+.03*G[2]
 if brk is not None:
  bc,bs,bh=rough(p,p.x,p.y,G);c=c*(1-brk)[...,None]+bc*brk[...,None];H=H*(1-brk)+(bh-2.)*brk;r=r*(1-brk)+bs*brk
 return c,r,H,G,br,cl
def done(p,c,r,H,g=.8,d=.25,grime=(58,55,50),dust=(150,146,138)):q=soil(p);q.dust=d*q.dust;q.grime=g*q.grime;return dirt(p,q,c,sat(np.clip(r,.5,.97)),0*r,.5+.01*np.clip(H,-6,6),np.clip(folds(p,H),-1.3,1.3),grime=grime,dust=dust)
def border(p):
 "Distance to the cast edge of the piece in mm."
 k=p.key.split('/')[0]
 if k=='main':return np.minimum(np.minimum(p.x+2251,1746-p.x),np.minimum(p.y+2192,1800-p.y))
 f=lambda a,b:np.abs((p.x-a[0])*(b[1]-a[1])-(p.y-a[1])*(b[0]-a[0]))/np.hypot(b[0]-a[0],b[1]-a[1]);return np.minimum(f((-986,1572),(1632,2437)),f((1632,2437),(2499,-180)))
def top(p,w):
 main=p.key.startswith('main');u=(.3145,-.9493);line=(p.y,p.x) if main else(-p.x*u[1]+p.y*u[0],p.x*u[0]+p.y*u[1]);g3,g4=soft(90,p.x/42,p.y/42),soft(91,p.x/13,p.y/13)
 db,dc,dh=dist(p,0),dist(p,1),dist(p,2,1.5*g4);chip=step(9+11*g3+5*g4-db,0,3)*step(24-db+6*g4,0,6);chip=np.maximum(chip,step(1+5*g3+3*g4-dc,0,2.5));c,r,H,G,br,cl=skin(p,w,line,chip);old=1-chip
 hair=step(2.3-dh+.7*g3,0,1.6)*old if main else 0*db;c=mix(c,.72*hair,(66,63,58));H=H-1.6*hair
 if not w:return c,r,0*r,.5+.01*np.clip(H,-6,6),np.clip(folds(p,H),-1.3,1.3)
 p.ao=np.maximum(p.ao,.45);c=mix(c,.17*old*step(-cl-.35*br+.2*G[3],.55,1.9),(112,110,106));c=mix(c,.22*old*step(cl+.25*br,.6,1.9),(190,189,186))
 e=border(p);k=np.exp(-np.maximum(e,0)/np.maximum(26+9*g3,8));c=mix(c,.42*k*old,(96,93,88));k=step(np.exp(-np.maximum(e,0)/170.)+.28*G[1]+.18*G[2],.55,1.5);c=mix(c,.24*k*old,(92,89,83)) # dirt and coal dust gather along the cast edges
 k=np.exp(-np.maximum(db,0)/95.)*step(.6*G[2]+.4*G[1]+.6,-.2,1.6);c=mix(c,.26*k*old,(108,102,93));c=mix(c,.16*np.exp(-dh/22.)*main*old,(112,107,98));c=mix(c,.4*ga(dc,7.)*old,(100,95,87))
 for x,y,q in((-1250,-1100,310),(760,-1450,240),(-1700,1050,220),(300,1650,260),(1950,900,240)): # old damp stains with a darker rim
  d=np.hypot(p.x-x,(p.y-y)*1.25)+q*.24*G[1]+q*.12*G[2];c=mix(c,(.10*step(q-d,0,60)+.13*ga(d-q,16.))*old,(104,99,90))
 return done(p,c,r,H,.7)
def cast(p,w):
 "Formed edges of slab and bed: plain, dirty, coal dust below."
 c,r,H,G,br,cl=skin(p,w,None,None,.70 if p.key.startswith('edge/') else .82)
 if not w:return c,r,0*r,.5+.01*np.clip(H,-6,6),folds(p,H)
 p.ao=np.maximum(p.ao,.4);bed=p.key.startswith('edge/');low=1-step(p.z+16*G[2]+10*G[3],-122 if bed else -40,-52 if bed else 30);c=mix(c,(.42 if bed else .34)*low+.12,(78,74,68));k=step(-cl+.3*G[3],.5,1.8);c=mix(c,.3*k,(96,92,86));up=step(p.N[...,2],.6,.95)*bed;c=mix(c,up*(.45+.35*step(.7*G[2]+.5*G[3]+.3*G[1],-.8,1.2)),(66,58,50));ch=(1-.7*bed)*step(p.crest+.45*G[3]+.35*G[2],1.05,1.35);c=mix(c,.4*ch,(176,173,166));return done(p,c,r,H,.8)
def torn(p,w):
 G=fields(p);c,r,H=rough(p,p.u,p.v+37*(sum(map(ord,p.key))%23),G);s=np.clip(folds(p,H),-1.3,1.3)
 if not w:return c,r,0*r,.5+.01*np.clip(H,-6,6),s
 p.ao=np.maximum(p.ao,.4);d=p.v/max(float(np.ptp(p.v)),1.);c=mix(c,.22*step(-G[1]-.5*G[2],.3,1.7),(92,86,78));c=mix(c,.18*step(G[1]+.5*G[2],.6,1.8),(158,154,146));return done(p,c,r,H,.8,.2)
def crumb(p,w):
 f=sum(map(ord,p.key))%5;G=fields(p)
 if f==0:c,r,H,G,_,_=skin(p,w,None,None,.84)
 else:c,r,H=rough(p,p.u+91*f,p.v+37*f,G,(124,119,111));c=.6*c+.4*np.array((120,115,107),'f')
 if not w:return c,r,0*r,.5+.01*np.clip(H,-6,6),np.clip(folds(p,H),-1.2,1.2)
 p.ao=np.maximum(p.ao,.45);c=mix(c,.25*step(-G[1]+.4*G[2],0,1.8),(96,90,81));return done(p,c,r,H,.8,.2)
def under(p,w):
 G=fields(p);H=.8*G[2]+.5*G[3];b=(66,58,50) if p.key.startswith('edge/') else (112,107,100);c=full(p,b)*(1+.06*G[0]+.06*G[1]+.05*G[2]+.04*G[3])[...,None];c=mix(c,.2*step(-G[1]-.4*G[2],.3,1.6),(62,56,49));return c,.88+.05*G[2]+.04*G[3],0*H,.5+.02*H,folds(p,H)
def pile(x,y,layers):
 "Crushed stone seen from above. Every layer: many flat broken stones with own outline, turn, tilt and height; the highest one shows."
 H=np.full(x.shape,-9.,'f');A1,A2,E=np.zeros((3,*x.shape),'f')
 for l,(size,z0,seed) in enumerate(layers):
  g=np.random.default_rng(seed);M=128;J=g.uniform(-.1,1.1,(M,M,2)).astype('f');W=g.uniform(0,2*np.pi,(M,M)).astype('f');R=g.uniform(.40,.74,(M,M,6)).astype('f');T=(g.normal(0,.26,(M,M,2))).astype('f');Z=g.uniform(-.26,.26,(M,M)).astype('f');C=g.normal(0,1,(M,M,2)).astype('f');ex=g.uniform(.72,1.,(M,M)).astype('f')
  X,Y=(x/size+M/2).astype('f'),(y/size+M/2).astype('f');ix,iy=np.floor(X).astype(int),np.floor(Y).astype(int)
  for i in range(-1,2):
   for j in range(-1,2):
    a,b=(ix+i)%M,(iy+j)%M;u,v=X-(ix+i)-J[a,b,0],Y-(iy+j)-J[a,b,1];co,si=np.cos(W[a,b]),np.sin(W[a,b]);u,v=u*co+v*si,(v*co-u*si)/ex[a,b];e=np.full(x.shape,9.,'f')
    for m in range(6):t=m*np.pi/3+.35*np.sin(m*2.7+W[a,b]*3);e=np.minimum(e,R[a,b,m]*.82-(u*np.cos(t)+v*np.sin(t)))
    h=z0+size*(Z[a,b]+T[a,b,0]*u+T[a,b,1]*v+np.minimum(1.5*e,.16+.18*e));k=(e>0)&(h>H);H=np.where(k,h,H);A1=np.where(k,C[a,b,0],A1);A2=np.where(k,C[a,b,1],A2);E=np.where(k,e*size,E)
 return H,A1,A2,E
def gravel(p,w):
 "Small dark crushed stone with earth between, bigger ones here and there."
 wx,wy=2.*soft(31,p.x/24,p.y/24),2.*soft(32,p.x/24,p.y/24);H,t,t2,E=pile(p.x+wx,p.y+wy,((12.,-5.,1),(18.,-2.5,2),(19.,-1.,3),(29.,-1.5,4),(44.,-3.5,5)));F,f=soft(33,p.x/3.2,p.y/3.2),soft(34,p.x/1.9,p.y/1.9);wide=.8*soft(35,p.x/330,p.y/330)+.4*soft(36,p.x/90,p.y/90);earth=-3.2+1.7*wide+.5*F;k=step(earth-H,-.6,1.2);H=np.maximum(H,earth)+.25*F+.12*f
 pit=H-cv.GaussianBlur(H,(0,0),max(1.,8*p.s));c=full(p,(68,61,54))*(1+.17*np.tanh(t)+.05*F+.04*f)[...,None];c=mix(c,.4*step(t2,.9,1.7),(88,70,52));c=mix(c,.35*step(-t2,1.,1.9),(56,55,53));c=mix(c,.75*k,(54,46,39));c=c*(.52+.48*step(pit,-6.,2.5))[...,None];c=c*(1+.05*wide)[...,None]
 db=dist(p,0);d=np.exp(-db/70.)*step(soft(37,p.x/30,p.y/30)+.6*F,-.6,1.2);c=mix(c,.26*d,(112,105,95)) # concrete dust fallen from the breaks
 r=.86+.075*np.tanh(t)+.04*np.tanh(t2)+.02*F+.05*k;s=np.clip(folds(p,H),-1.3,1.3)
 if w:c=c*(.72+.28*step(p.ao,.3,.9))[...,None]
 return c,sat(np.clip(r,.7,.98)),0*r,sat(.4+.015*H),s
def stone(p,w):
 g=np.random.default_rng(sum((i+1)*ord(q) for i,q in enumerate(p.key.rsplit('_',1)[0])));n=g.normal(0,1,2);G=[grain(p,i,a) for i,a in((41,60),(43,18),(45,6))];F=grain(p,47,2.4);b=np.array((74,67,59))*(1+.10*np.tanh(n[0]))+np.array((4,1,-3))*np.tanh(n[1]);c=full(p,b)*(1+.06*G[0]+.07*G[1]+.05*G[2]+.05*F)[...,None];c=mix(c,.25*step(G[0]+.5*G[1],.5,1.8),(92,78,62))
 if w:c=mix(c,.14*sat(p.crest),(104,98,90));c=c*(.7+.3*step(p.ao,.3,.8))[...,None]
 return c,sat(.86+.06*G[1]+.04*G[0]+.03*F),0*F,.5+.05*F,folds(p,.35*F+.5*G[2]+.5*G[1])
def iron(p,w):
 f=soft(51,p.u/5,p.v/9),soft(52,p.u/2.4,p.v/3.);H=.1*f[0]+.12*f[1];c=full(p,(80,57,43))*(1+.10*f[0]+.08*f[1])[...,None];c=mix(c,.4*step(f[0]+.4*f[1],.5,1.5),(108,70,46));return c,.86+.03*f[0],0*H,.5+.05*H,folds(p,H)
if __name__=='__main__':run(globals())
