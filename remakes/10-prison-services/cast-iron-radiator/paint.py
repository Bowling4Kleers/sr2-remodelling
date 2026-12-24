"""Thick old cream paint on cast iron with chips and rust runs, grey green fittings, black wheel. See guide/paint.md."""
from painter import *
ga=lambda a,b:np.exp(-(a/b)**2)
def full(p,c):return np.broadcast_to(np.array(c,'f'),(*p.shape,3)).copy()
def grain(p,seed,mm):
 "Soft random patches of about mm size, laid out by real position so they run on from piece to piece."
 g=np.random.default_rng(seed);o=np.zeros(p.shape,'f')
 for ax in range(3):
  t=cv.GaussianBlur(g.standard_normal((256,256),dtype='f'),(0,0),1.1);t/=t.std();a,b=[(p.y,p.z),(p.x,p.z),(p.x,p.y)][ax];o+=np.abs(p.N[...,ax])*cv.remap(t,np.float32((a/mm*2+130)%255),np.float32((b/mm*2+130)%255),cv.INTER_LINEAR)
 return o
def runs(p,seed,wide,tall):
 "Streaks that hang down, by real position."
 t=cv.GaussianBlur(np.random.default_rng(seed).standard_normal((256,256),dtype='f'),(0,0),1.1);t/=t.std();a=np.where(np.abs(p.N[...,0])>.6,p.y+300,p.x);return cv.remap(t,np.float32((a/wide*2+130)%255),np.float32((p.z/tall*2+30)%255),cv.INTER_LINEAR)*(np.abs(p.N[...,2])<.6)
def cream(p,w):
 hub='hub' in p.key;pipe='pipe' in p.key;foot='foot' in p.key;o=n(p.S('PaintedMetal009','Roughness',3,4));c=full(p,(216,212,196))*(1+.012*o)[...,None];r=.44+.06*o;m=np.zeros(p.shape,'f');h=np.full(p.shape,.6,'f')+.012*o;s=p.slope('PaintedMetal009',3.,9.,4)+p.slope('Plastic004',3.,17.,6)
 g=np.zeros(p.shape,'f')
 if hub:g=np.exp(-((((p.y+358)/107.8)%1-.5)*107.8/1.3)**2);h=h-.2*g;c=c*(1-.45*g)[...,None]
 if not w:return c,r,m,h,s
 p.ao=np.maximum(p.ao,.4);q=soil(p);sd=0 if 'seca' in p.key else 80 if 'sece' in p.key else 40;G1=grain(p,5+sd,70);G2=grain(p,6+sd,24);G3=grain(p,7+sd,9);G4=grain(p,8+sd,3.2);a1=runs(p,11+sd,16,260);a2=runs(p,12+sd,7,120)
 r=r+.035*G1+.03*G2;low=step(-p.z,-150,-30);sec='sec' in p.key;ridge=step(np.abs(p.z-389),347,362)*sec;val=(np.abs(p.N[...,1])<.35)*step(np.abs(p.x),100,80)*sec
 c=mix(c,.30*step(.6*G1+.5*G2,-.3,1.8),(196,184,152));c=mix(c,.22*val*step(a1+.4*G2,-.5,1.4),(150,136,108));c=mix(c,.20*step(a2+.3*G1,.7,2.),(158,140,108)) # yellowing, dirt in the grooves
 e=.45*G2+.36*G3+.17*G4+.2*G1+.75*p.crest+.55*ridge+.55*low-.4*sec*(1-ridge)*(1-low)+(.9*foot*step(-p.z,-26,-2));gone=step(e,1.62,1.71);soft=step(e,1.05,1.68)
 R0=n(p.S('Rust004','Color',3,3).mean(2)) if p.S('Rust004','Color',3,3).ndim==3 else n(p.S('Rust004','Color',3,3))
 c=mix(c,.4*soft*(.3+.7*low),(168,122,78));c=mix(c,.75*g*step(G3+.5*G2,-.8,1.),(112,68,42))
 k=sat(low+.15)*step(1.2*a2+.4*a1+.4*G3,.9,2.3);c=mix(c,.7*k,(122,76,46));r=r+.15*k # rust runs at the lower end
 if pipe:k=step(-np.abs(p.y+536),-9,-3);c=mix(c,.4*k*step(G3,-.5,1.),(120,78,48))
 b=full(p,(70,64,58))*(1+.12*R0)[...,None];b=mix(b,.75*step(.6*low+.5*G2+.4*R0,-.1,1.2),(98,64,43));b=mix(b,.4*step(G3+.4*R0,.3,1.6),(136,86,50))
 lip=sat(cv.GaussianBlur(gone,(0,0),max(1.,1.4*p.s))*1.7)*(1-gone);c=mix(c,.4*lip,(150,118,84));h=h+.06*lip;c=c*(1-gone)[...,None]+b*gone[...,None];r=r*(1-gone)+.76*gone;h=h-.14*gone
 return dirt(p,q,c,sat(r),m,h,s,grime=(92,80,64),dust=(170,160,140))
def iron(p,w):
 o=n(p.S('PaintedMetal009','Roughness',3,4));c=full(p,(112,120,115))*(1+.04*o)[...,None];r=.5+.04*o;m=np.full(p.shape,.35,'f');h=.55+.02*o;s=p.slope('Rust004',3.,11.,3)
 if not w:return c,r,m,h,s
 G2=grain(p,6,20);G3=grain(p,7,7);c=mix(c,.4*step(G2+.5*G3,.1,1.6),(84,86,80));k=step(.4*G2+.7*G3-.5*p.crest,1.,1.9);c=mix(c,.7*k,(92,66,47));r=r+.25*k;m=m*(1-.8*k);k=p.crest*step(G2,-1.,1.);c=mix(c,.5*k,(158,158,150));m=m+.4*k
 return dirt(p,soil(p),c,sat(r),sat(m),h,s,grime=(52,48,41),dust=(150,142,126))
def brass(p,w):
 a=n(p.S('PaintedMetal009','Roughness',4,3));c=full(p,(150,138,108))*(1+.03*a)[...,None];r=.38+.04*a;m=np.full(p.shape,.9,'f');h=.5+.02*a;s=p.slope('PaintedMetal009',4.,6.,3)
 if not w:return c,r,m,h,s
 G=grain(p,6,14);G3=grain(p,7,5);k=step(G+.6*G3-.7*p.crest,-.3,1.4);c=mix(c,.55*k,(92,82,62));r=r+.2*k;return dirt(p,soil(p),c,sat(r),sat(m),h,s,grime=(48,43,34),dust=(140,132,116))
def wheel(p,w):
 a=n(p.S('Plastic004','Roughness',4,3));c=full(p,(38,37,36))*(1+.06*a)[...,None];r=.48+.05*a;m=np.zeros(p.shape,'f');h=.5+.02*a;s=p.slope('Plastic004',4.,12.,3);x,y=p.x,p.y+480;R=np.hypot(x,y);t=np.arctan2(y,x);top=step(p.N[...,2],.5,.8)
 k=top*step(-np.abs(R-16),-5.5,-4.5)*step(np.cos(5*t),-.1,.2);h=h-.3*k;c=c*(1-.7*k)[...,None] # openings between the spokes
 k=top*step(-R,-5,-4.4);c=mix(c,.9*k,(150,136,100));m=m+.8*k;k=k*step(-np.abs(x),-.9,-.5);c=c*(1-.7*k)[...,None]
 if not w:return c,r,m,h,s
 G=grain(p,6,9);k=p.crest;c=mix(c,.45*k*step(G,-1.,1.),(98,92,86));r=r-.08*k;return dirt(p,soil(p),c,sat(r),sat(m),h,s,grime=(46,42,36),dust=(140,132,118))
if __name__=='__main__':run(globals())
