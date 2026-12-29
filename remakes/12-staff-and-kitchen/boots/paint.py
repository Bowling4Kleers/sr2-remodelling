"""Oiled brown leather, worn: polished high places, dark round the straps and in the folds, fine creases at ankle and toe joint, rubbed toe, stitches at seams and welt. Near black straps, dull nickel, tan leather soles, stacked heel. No brand. See guide/paint.md."""
from painter import *
FOLD=(((141,-3.4,4.6,.10),(163,-3.8,5.,.22),(189,-2.8,6.,.30)),((138,-2.8,4.6,.06),(160,-3.6,5.2,.20),(185,-3.2,6.,.34)))
BA=np.radians([0,17,33,48,62,75.]);OUT_X=np.r_[-158.3,-157,-153,-146,-134,-116,-96,-74,-48,-22,4,30,56,80,110+39.5*np.sin(BA)];OUT_W=np.r_[29,35,42.5,49,54.5,60,62.6,63,63,60.5,55,49,45,44,44*np.cos(BA)]
ga=lambda a,b:np.exp(-(a/b)**2)
def full(p,c):return np.broadcast_to(np.array(c,'f'),(*p.shape,3)).copy()
def YX(x):return np.interp(x,[-158,-80,-20,16,75,150],[-92,-101,-102.5,-106,-102,-100])
def ZS(x):return sum(np.interp(x+d,[-172,-158,-138,-116,-94,-22,0,16,40,73,110,150],[8.5,6,2.6,.8,0,0,7,16.5,29,42,45,46]) for d in(-14,-7,0,7,14))/5-.25
def lean(z):u=np.clip((z-95)/201,0,1);return 28*u*u*(1.6-.6*u)
def field(seed,a,b,mx,my):
 g=np.random.default_rng(seed).standard_normal((512,512),dtype='f');t=cv.GaussianBlur(np.pad(g,8,'wrap'),(0,0),1.1)[8:-8,8:-8];t=np.pad(t/t.std(),(0,1),'wrap');return cv.remap(t,np.float32((a/mx*2+256)%512),np.float32((b/my*2+256)%512),cv.INTER_LINEAR)
def grain(p,seed,mm):
 "Soft patches by real place, so they run on from piece to piece."
 return sum(np.abs(p.N[...,k])*field(seed,a,b,mm,mm) for k,(a,b) in enumerate(((p.y,p.z),(p.x,p.z),(p.x,p.y))))
def folds(p,H):
 gy,gx=np.gradient(cv.GaussianBlur(H.astype('f'),(0,0),.6));return np.stack([-gx,gy],-1)*p.s
def dash(s,per=3.5,duty=.31):return step(np.abs((s/per)%1-.5),duty+.06,duty-.05)
def leather(p,w):
 k=int(p.key[1]);G=[grain(p,11+i+20*k,a) for i,a in enumerate((90,30,10,3.2))];x,z,y=p.x,p.z,-np.abs(p.y);out=y-(YX(x)+lean(z));side=-out;cx=85.;t=np.arctan2(np.abs(side)/53.5,(cx-x)/72.) # 0 front, pi heel
 o=n(p.S('Leather026','Roughness',4,3));c=full(p,(64,48,36))*(1+.045*G[1]+.03*G[2]+.025*G[3]+.02*o)[...,None];r=.44+.035*G[1]+.03*G[2]+.03*o;m=np.zeros(p.shape,'f');H=.05*G[3];S=p.slope('Leather026',4.,12.,3)
 # pull-up tones: pale where it is stretched and rubbed, dark where it soaks up oil
 topv=step(p.N[...,2],.25,.9)*step(z,100,70)*step(x,20,-25);c=mix(c,.42*topv*sat(.75+.25*G[1]),(98,73,53));c=mix(c,.30*step(z,175,235)*step(.7*G[0]+.5*G[1],-.8,1.4),(86,64,47));c=mix(c,.38*step(-.8*G[0]+.5*G[1],.2,1.8),(48,35,27))
 # creases that follow the modelled folds, and many fine ones between them
 near=sat(1.25-t/1.8);zone=step(z,112,128)*step(z,222,196)*near;valley=np.zeros(p.shape,'f')
 for z0,A_,wd,sl in FOLD[k]:
  d=z-z0+sl*(x-14)*1.1+1.1*G[2]+1.5*G[1]
  for dd,am in((0,1.),(4.3,.45),(-3.7,.5)):valley=np.maximum(valley,am*ga(d-dd,.75)*step(G[1]+.6*G[2],-1.6,.1))
 zs=z+.24*(x-14)+1.2*G[1];fine=field(31+k,zs,t*52,2.6,26.);fine2=field(33+k,zs+.12*x,t*52,1.5,12.);vb=step(x,-88,-72)*step(x,-8,-24)*step(p.N[...,2],.1,.55);xs=x+7*np.sin(side/38.)+1.2*G[1];tf=field(35+k,xs,side,2.6,24.);line=step(-fine,.9,1.9)*zone*.8+step(-fine2,1.2,2.2)*zone*.5+step(-tf,.9,2.)*vb*.7
 crack=np.maximum(valley*near,line);H=H-.38*valley*near-.20*line+.05*fine*zone+.05*tf*vb
 ridge=step(fine,.8,2.)*zone+step(tf,.9,2.)*vb
 # seams
 st=np.zeros(p.shape,'f');gr=st.copy()
 def seam(d,s,on,dist=0.):
  nonlocal st,gr
  g=on*ga(d,.75);gr=np.maximum(gr,g);st=np.maximum(st,on*step(np.abs(d),.72,.38)*dash(s))
 hz=z-.012*(x-85)-289.3;dz=x-(80+.03*(z-127));zo=p.key.endswith('out');hw=4.6*sat((z-117.5)/13.5) if zo else 0*x;tp=step(np.abs(dz),hw-.15,hw-.55)*(hw>.3) if zo else 0*x;lip=step(np.abs(dz),hw+.45,hw+.15)*(hw>.3)*(1-tp) if zo else 0*x # zip tape in the slit, cut leather on its two lips
 seam(hz,t*60,step(z,280,284)*(step(np.abs(dz),8.6,9.4) if zo else 1))
 if p.key.endswith('out'):
  on=step(z,122,125)*step(z,299,298)
  for e in(-10.6,10.6,13.4,-13.4):seam(dz-e,z,on)
 hb=np.pi-t;hd=hb*62-(16+.0*z)+.0*x;on=step(z,112,116)*step(z,284,281);seam(hd,z,on);seam(hd-2.8,z,on);H=H+.35*step(hd,.9,-.4)*on*0+.10*step(hd,3.9,3.3)*on
 H=H-.30*gr+.34*st;wv_=np.sin(x*2*np.pi/1.1)*np.sin(z*2*np.pi/1.1);H=H*(1-tp)+.10*wv_*tp
 def zipin(c,r):return mix(mix(c,.9*lip,(104,78,56)),tp,(36,33,31))*(1+.07*wv_*tp)[...,None],r*(1-tp)+.86*tp
 if not w:c=mix(c,.55*gr,(44,31,23));c=mix(c,.85*st,(126,101,70));c,r=zipin(c,r);return c,sat(r),m,sat(.5+.08*H),S+folds(p,H)
 p.ao=np.maximum(p.ao,.45);q=soil(p)
 c=mix(c,sat(.62*crack),(40,28,21));c=mix(c,.18*ridge*sat(1-2*crack),(110,84,62));r=r+.10*crack-.05*ridge
 band=np.abs(z+.085*(x-72)-101.);k_=np.exp(-np.maximum(band-9,0)/13.)*step(z,45,70)*sat(.75+.2*G[1]);c=mix(c,.72*k_,(33,26,22));r=r+.04*k_ # dirt and black dye beside the straps, as on the old picture
 zs_=z-ZS(x)-8.;low=np.exp(-np.maximum(zs_-1,0)/(6+2*G[1]).clip(2,12))*step(z,95,75);c=mix(c,.66*low,(38,29,23))
 if p.key.endswith('out'):c=mix(c,.50*ga(np.maximum(np.abs(dz)-7,0),6.)*on*sat(.8+.2*G[1]),(36,28,23))
 toe=step(x+.5*G[2]*4,-126,-150)*step(.5*G[1]+.7*G[2]+.4*G[3],-.7,1.3);c=mix(c,.40*toe,(112,90,71));r=r+.16*toe
 scr=n(p.S('Scratches003',i=5,k=3.4));sc_=step(scr+.3*G[1],1.4,2.6);c=mix(c,.28*sc_,(108,85,65));r=r+.06*sc_
 heelrub=step(hb,.6,.1)*step(z,96,60)*step(G[2]+.6*G[3],.3,1.4);c=mix(c,.40*heelrub,(102,81,63));r=r+.12*heelrub
 wear=step(p.crest*1.1+.3*G[2]+.25*G[3],1.0,1.7);c=mix(c,.45*wear,(108,83,62))
 dust=np.exp(-np.maximum(zs_,0)/9.)*step(z,80,60)*step(G[2]+.4*G[1],-.4,1.6)+.5*zone*crack*step(G[1],-.2,1.2);c=mix(c,.26*sat(dust),(136,122,104));r=r+.10*sat(dust)
 c=mix(c,.70*gr,(36,26,20));c=mix(c,.85*st,(124,100,71));r=r+.2*st;c,r=zipin(c,r)
 q.dust=.35*q.dust;q.grime=.35*q.grime;return dirt(p,q,c,sat(np.clip(r,.2,.92)),m,sat(.5+.08*H),S+folds(p,H),grime=(38,30,25),dust=(134,122,106))
def strap(p,w):
 G=[grain(p,51+i,a) for i,a in enumerate((60,18,6,2.6))];o=n(p.S('Leather026','Roughness',4,3));c=full(p,(43,33,27))*(1+.06*G[1]+.05*G[2]+.03*o)[...,None];r=.42+.04*G[1]+.03*G[2]+.03*o;m=np.zeros(p.shape,'f')
 vv=np.abs(p.v-14.75);u=p.u-p.u[p.on].min() if p.on.any() else p.u;H=.05*G[3]-.40*ga(vv-7.2,.45);S=p.slope('Leather026',4.,15.,3);bend=step(np.minimum(u,np.abs(u[p.on].max()-u) if p.on.any() else u),24,14);cr=step(-field(57,p.u,p.v,1.8,18.),.7,1.8);H=H-.16*cr*bend
 raw=step(vv,9.8,10.8)
 if not w:c=mix(c,.7*raw,(92,68,48));return c,sat(r),m,sat(.5+.08*H),S+folds(p,H)
 p.ao=np.maximum(p.ao,.45);q=soil(p);c=mix(c,.7*raw,(88,66,48));r=r+.2*raw;c=mix(c,.5*ga(vv-7.2,.5),(24,19,16));c=mix(c,.45*bend*cr,(98,76,58));e=step(vv,8.2,9.8)*step(G[2]+.5*G[3],-.2,1.5);c=mix(c,.45*e,(92,70,52));pol=step(.7*G[0]+.6*G[1],.2,1.7);c=mix(c,.26*pol,(72,56,45));r=r-.06*pol
 s=step(n(p.S('Scratches003',i=5,k=3.4))+.3*G[1],1.4,2.6);c=mix(c,.3*s,(94,74,58));q.dust=.5*q.dust;q.grime=.4*q.grime;return dirt(p,q,c,sat(np.clip(r,.25,.92)),m,sat(.5+.08*H),S+folds(p,H),grime=(28,23,20),dust=(132,120,104))
def edge(p,w):
 G=[grain(p,61+i,a) for i,a in enumerate((40,14,5,1.8))];rim='rim' in p.key;c=full(p,(104,78,56) if rim else (46,35,28))*(1+.06*G[1]+.05*G[2]+.05*G[3])[...,None];r=.66+.05*G[2];m=np.zeros(p.shape,'f');H=.12*G[3]+.06*G[2]
 if not rim:zz=p.z-ZS(p.x);ln=ga(zz-5.3+.15*G[2],.42);H=H-.5*ln;c=mix(c,.65*ln,(22,17,14))
 if w:
  p.ao=np.maximum(p.ao,.5);q=soil(p)
  if not rim:k=step(3.4-zz+.8*G[1]+.5*G[2],-.6,1.2);c=mix(c,.55*k,(112,90,70));k=step(p.crest+.5*G[2]+.3*G[3],.8,1.6);c=mix(c,.45*k,(116,92,70));k=step(p.x,-150,-157)*step(G[2]+.5*G[3],-1.,.8);c=mix(c,.5*k,(122,98,76));r=r+.08*k
  else:c=mix(c,.4*step(G[1]+.5*G[2],0,1.6),(62,46,35))
  q.dust=.6*q.dust;q.grime=.5*q.grime;return dirt(p,q,c,sat(np.clip(r,.35,.95)),m,sat(.5+.08*H),folds(p,H),grime=(30,25,21),dust=(136,124,106))
 return c,sat(r),m,sat(.5+.08*H),folds(p,H)
def welt(p,w):
 G=[grain(p,71+i,a) for i,a in enumerate((40,12,4,1.8))];yy=-np.abs(p.y)-YX(p.x);d=np.minimum(np.interp(p.x,OUT_X,OUT_W)-np.abs(yy),(p.x+158.3)*1.);toe=(p.x+158.3)<np.interp(p.x,OUT_X,OUT_W)-np.abs(yy);s=np.where(toe,p.y,p.x);c=full(p,(98,73,51))*(1+.06*G[1]+.05*G[2]+.04*G[3])[...,None];r=.60+.05*G[2];m=np.zeros(p.shape,'f')
 g=ga(d-2.1,.55);st=step(np.abs(d-2.1),.62,.32)*dash(s,3.2);H=.10*G[3]-.35*g+.42*st;c=mix(c,.6*g,(48,35,26));c=mix(c,.85*st,(178,150,108))
 if w:p.ao=np.maximum(p.ao,.35);q=soil(p);k=step(d,2.8,5.);c=mix(c,.65*k,(38,29,23));k=step(G[1]+.6*G[2],.2,1.6);c=mix(c,.40*k,(56,43,34));q.dust=.7*q.dust;q.grime=.7*q.grime;return dirt(p,q,c,sat(np.clip(r,.4,.95)),m,sat(.5+.08*H),folds(p,H),grime=(34,27,22),dust=(142,130,112))
 return c,sat(r),m,sat(.5+.08*H),folds(p,H)
def sole(p,w):
 "Leather sole, tan with a dark walked-on middle; heel foot the same with nails; rubbed rim."
 G=[grain(p,81+i,a) for i,a in enumerate((60,20,7,2.2))];cap='cap' in p.key;c=full(p,(34,30,28) if cap else (148,104,76))*(1+.06*G[1]+.05*G[2]+.04*G[3])[...,None];r=.72+.05*G[2];m=np.zeros(p.shape,'f');H=.14*G[3]+.08*G[2]
 yy=-np.abs(p.y)-YX(p.x);ww=np.interp(p.x,OUT_X,OUT_W);d=ww-np.abs(yy)
 if 'under' in p.key:
  ch=ga(d-6.,.8)*step(p.x,50,30);H=H-.4*ch;c=mix(c,.5*ch,(66,46,35))
  k=step(p.x,-2,28);c=mix(c,.62*k,(84,60,46))
 if 'foot' in p.key:
  for a in np.linspace(0,2*np.pi,9)[:-1]:R=np.hypot(p.x-109-24*np.cos(a),yy-28*np.sin(a));nail=step(R,2.1,1.7);H=H+.5*nail-.3*ga(R-2.3,.5);c=mix(c,.85*nail,(112,104,96));r=r-.2*nail
 if w:
  p.ao=np.maximum(p.ao,.5);q=soil(p)
  if not cap:walk=ga(np.hypot((p.x+72)/62,yy/46),1.) if 'under' in p.key else ga(np.hypot((p.x-116)/34,yy/36),1.);k=walk*step(.6*G[1]+.6*G[2],-1.6,1.);c=mix(c,.58*k,(74,60,50));r=r-.10*k;s=step(n(p.S('Scratches003',i=5,k=3.4))+.3*G[1],1.,2.3);c=mix(c,.4*s,(92,72,58));c=mix(c,.4*step(9-d+2*G[1],0,8),(66,52,43))
  else:c=mix(c,.4*step(G[2]+.5*G[3],.2,1.6),(82,74,66))
  q.dust=.5*q.dust;q.grime=.5*q.grime;return dirt(p,q,c,sat(np.clip(r,.4,.95)),m,sat(.5+.08*H),folds(p,H),grime=(52,43,36),dust=(134,122,104))
 return c,sat(r),m,sat(.5+.08*H),folds(p,H)
def heel(p,w):
 G=[grain(p,91+i,a) for i,a in enumerate((40,14,5,1.8))];z=p.z-(ZS(p.x)-44.)*step(p.z,12,44);H=.08*G[3];c=full(p,(56,41,32));m=np.zeros(p.shape,'f');r=.50+.04*G[2];e=9.
 for i,z0 in enumerate((9,16.2,23.4,30.6,37.8)):
  c=c*(1+(.09*(-1)**i)*step(z,z0-.3,z0+.3)*step(z,z0+7.4,z0+6.9))[...,None];ln=ga(z-z0+.12*G[2],.34);H=H-.45*ln;c=mix(c,.6*ln,(22,17,14))
 c=c*(1+.06*G[1]+.05*G[2]+.05*G[3])[...,None]
 if w:p.ao=np.maximum(p.ao,.5);q=soil(p);k=step(G[2]+.5*G[3]+1.2*p.crest,.7,1.8);c=mix(c,.30*k,(88,69,54));r=r+.10*k;s=step(n(p.S('Scratches003',i=5,k=3.4))+.3*G[1],1.2,2.4);c=mix(c,.35*s,(106,82,62));q.dust=.6*q.dust;q.grime=.5*q.grime;return dirt(p,q,c,sat(np.clip(r,.3,.92)),m,sat(.5+.08*H),folds(p,H),grime=(30,24,20),dust=(136,124,106))
 return c,sat(r),m,sat(.5+.08*H),folds(p,H)
def lining(p,w):
 G=[grain(p,101+i,a) for i,a in enumerate((70,22,7,2.4))];o=n(p.S('Leather026','Roughness',3,3));c=full(p,(98,80,62))*(1+.05*G[1]+.05*G[2]+.03*o)[...,None];r=.70+.04*G[1]+.03*G[2];m=np.zeros(p.shape,'f');H=.05*G[3]
 if p.key.endswith('linout'): # back of the zip tape, sewn to the lining
  dz=np.abs(p.x-(80+.03*(p.z-127)));on=step(p.z,118,124);tb=step(dz,9.2,8.8)*on;ss=ga(dz-7.6,.4)*on*dash(p.z);wv_=np.sin(p.x*2*np.pi/1.1)*np.sin(p.z*2*np.pi/1.1);c=mix(c,tb,(38,35,33));c=mix(c,.85*ss,(126,101,70));c=mix(c,.5*ga(dz-9.8,.7)*on,(52,41,32));r=r*(1-tb)+.86*tb;H=H*(1-tb)+(.10*wv_+.30*step(dz,1.2,.9))*tb+.25*ss
 if w:
  p.ao=np.maximum(p.ao,.25);c=mix(c,.4*step(G[0]+.6*G[1],0,1.8),(70,56,44));d=step(p.z,296,170);c=c*(1-.66*d)[...,None];k=step(p.z,284,297);c=mix(c,.4*k*step(G[1],-1,1),(62,48,37))
 return c,sat(r),m,sat(.5+.08*H),p.slope('Leather026',3.,12.,3)+folds(p,H)
def tape(p,w):
 a=np.sin(p.u*2*np.pi/1.1)*np.sin(p.v*2*np.pi/1.1);G=grain(p,111,12.);c=full(p,(36,33,31))*(1+.07*a+.08*G)[...,None];r=.86+.03*G;H=.10*a
 if w:c=mix(c,.25*step(G,.2,1.6),(92,82,70))
 return c,sat(r),np.zeros(p.shape,'f'),sat(.5+.08*H),folds(p,H)
def metal(p,G,F,f):
 c=full(p,(150,145,136))*(1+.04*G+.05*F+.03*f)[...,None];c=mix(c,.42*step(G+.6*F,.1,1.8),(104,98,90));c=mix(c,.40*step(-F-.5*f,.8,1.9),(72,64,56));return c,.36+.05*G+.06*F+.03*f
def steel(p,w):
 G,F,f=grain(p,121,22.),grain(p,122,6.),grain(p,123,2.);c,r=metal(p,G,F,f);m=np.full(p.shape,.95,'f');H=.03*f+.03*F;scr=step(n(p.S('Scratches003',i=5,k=5.))+.3*F,1.2,2.4);c=mix(c,.4*scr,(188,184,176));r=r+.08*scr;H=H-.08*scr
 if w:p.ao=np.maximum(p.ao,.4);k=sat(1.3*(.92-p.ao)+.5*p.crease)*sat(.8+.3*F);c=mix(c,.7*k,(44,36,30));r=r+.3*k;m=m*(1-.6*k)
 return c,sat(np.clip(r,.2,.9)),m,sat(.5+.08*H),folds(p,H)
def chain(p,w):
 "Zip teeth: two rows that mesh in the middle."
 u=p.u if np.ptp(p.u[p.on])>np.ptp(p.v[p.on]) else p.v;v=p.v if u is p.u else p.u;v=v-(v[p.on].min()+v[p.on].max())/2;per=2.4;a=np.where(v>0,0,.5);tooth=step(np.abs((u/per+a)%1-.5),.36,.26)*step(np.abs(v),2.7,2.3);lock=np.maximum(tooth,step(np.abs((u/per)%1-.5),.36,.26)*step(np.abs(v+.0),.5,.2)*0);F,f=grain(p,131,6.),grain(p,132,2.);c,r=metal(p,F,f,0*f);c=mix(c,.88*(1-lock),(26,23,21));r=r+.4*(1-lock);m=.95*lock;H=.55*lock+.03*f
 if w:c=mix(c,.25*step(F,.2,1.6),(70,62,54))
 return c,sat(np.clip(r,.2,.92)),sat(m),sat(.5+.08*H),folds(p,H)
def stud(p,w):
 "Rivets share one picture."
 F,f=field(141,p.u+40,p.v,6.,6.),field(142,p.u+40,p.v,2.,2.);c,r=metal(p,0*F,F,f)
 if w:p.ao=np.maximum(p.ao,.4);k=step(p.ao,.85,.5);c=mix(c,.7*k,(40,33,28));r=r+.25*k
 return c,sat(np.clip(r,.2,.9)),np.full(p.shape,.9,'f'),sat(.5+.02*f),folds(p,.04*f)
if __name__=='__main__':run(globals())
