"""Rusty panel steel with islands of old grey paint, a pale enamel door, dark latch. See guide/paint.md."""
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
KNOCK=[(ax,s,a,b) for ax,s,a,b in((2,1,-55,48),(2,1,62,48),(2,-1,-55,48),(2,-1,62,48),(0,1,52,300),(0,-1,52,300),(0,-1,52,120))] # face axis, sign, place on that face
def rust(p,w):
 body='body' in p.key;R0=n(p.S('Rust004','Color',3,3).mean(2)) if p.S('Rust004','Color',3,3).ndim==3 else n(p.S('Rust004','Color',3,3));o=n(p.S('PaintedMetal009','Roughness',3,4))
 c=full(p,(132,134,126))*(1+.02*o)[...,None];r=.55+.04*o;m=np.zeros(p.shape,'f');h=np.full(p.shape,.62,'f')+.012*o;s=p.slope('PaintedMetal009',3.,12.,4)
 kn=np.zeros(p.shape,'f');hole=kn.copy()
 if body: # knock-out rings pressed into the box, one of them pushed out
  for j,(ax,sg,a,b) in enumerate(KNOCK):
   on=step(sg*p.N[...,ax],.7,.9);d=np.hypot((p.x if ax==2 else p.y)-a,(p.y if ax==2 else p.z)-b)
   if j==2:hole=np.maximum(hole,on*step(-d,-13.6,-12.8));kn=np.maximum(kn,on*ga(d-14.2,1.))
   else:kn=np.maximum(kn,on*np.maximum(ga(d-14,.8),.7*ga(d-10.5,.7)))
 h=h-.12*kn-.3*hole
 if not w:c=c*(1-.85*hole)[...,None];return c,r,m,h,s
 p.ao=np.maximum(p.ao,.4);q=soil(p);G0=grain(p,3,170);G1=grain(p,5,70);G2=grain(p,6,24);G3=grain(p,7,9);G4=grain(p,8,3.2);a1=runs(p,11,30,190);a2=runs(p,12,9,120)
 low=step(-p.z,-330,-10);up=step(p.z,300,440)
 scr=np.zeros(p.shape,'f')
 for x,z in((-122,430),(122,430),(-122,19),(122,19)):d=np.hypot(p.x-x,p.z-z);scr=np.maximum(scr,(p.y<0)*np.maximum(.9*ga(d-5,7),.8*np.exp(-np.abs(p.x-x)/5)*np.where(p.z<z,np.exp(-(z-p.z)/60),0)))
 # paint still holds on in torn islands, mostly high up
 e=.55*G0+.45*G1+.40*G2+.30*G3+.12*G4+.30*a1+1.25*low-.55*up+.9*scr+.9*p.crest+.5*step(-p.ao,-.9,-.5);gone=step(e,-.42,-.30);soft=step(e,-1.1,-.35)
 c=mix(c,.55*soft,(140,112,80));c=mix(c,.35*step(a2+.5*a1,.2,1.8),(142,104,62)) # stain on the paint next to the rust
 b=full(p,(94,73,53))*(1+.15*R0)[...,None];b=mix(b,.56*step(.6*G2+.6*G3+.4*R0+.3*a1,.1,1.9),(140,102,60));b=mix(b,.58*step(-.7*G1+.4*G2+.4*G3+.8*low,.0,1.7),(56,41,32));b=mix(b,.40*step(G4+.6*G3+.4*R0,.8,2.),(166,136,92));b=mix(b,.50*step(a1+.5*G2+.5*up,.0,1.8),(122,111,94))
 pit=step(.8*G4+.6*G3-.3*R0,1.1,1.9);b=mix(b,.6*pit,(38,28,23));hb=.42+.05*R0+.035*G3+.02*G4-.10*pit;sb=p.slope('Rust004',3.,30.,3)
 lip=sat(cv.GaussianBlur(gone,(0,0),max(1.,1.6*p.s))*1.7)*(1-gone);c=mix(c,.45*lip,(96,66,44));h=h+.05*lip
 c=c*(1-gone)[...,None]+b*gone[...,None];r=r*(1-gone)+(.84+.04*R0-.05*pit)*gone;h=h*(1-gone)+(hb-.10*kn-.3*hole)*gone;s=s*(1-gone)[...,None]+sb*gone[...,None]
 c=mix(c,.45*scr*(1-gone),(150,92,48));c=mix(c,.5*kn,(46,36,29))
 if not body: # the empty screw hole
  d=np.hypot(p.x-122,p.z-19);k=(p.y<-70)*step(-d,-3.4,-2.6);c=mix(c,.92*k,(18,14,12));h=h-.3*k
 k=p.crest*step(G2+.4*G3,.1,1.4);c=mix(c,.35*k,(150,122,94))
 c=mix(c,.93*hole,(16,13,11));r=r+.05*hole
 return dirt(p,q,c,sat(r),m,h,s,grime=(44,34,27),dust=(150,132,108))
def door(p,w):
 o=n(p.S('PaintedMetal014','Roughness',3,3)) if 'PaintedMetal014' in sc.ROWS else n(p.S('PaintedMetal009','Roughness',3,3));c=full(p,(186,186,178))*(1+.012*o)[...,None];r=.44+.035*o;m=np.zeros(p.shape,'f');h=np.full(p.shape,.62,'f')+.012*o;s=p.slope('PaintedMetal009',2.,10.,3)
 if not w:return c,r,m,h,s
 p.ao=np.maximum(p.ao,.4);q=soil(p);G1=grain(p,5,60);G2=grain(p,6,20);G3=grain(p,7,8);G4=grain(p,8,3.);a2=runs(p,13,7,90);X,Z=p.x,p.z-308;ed=np.minimum(96.5-np.abs(X),95-np.abs(Z));front=step(-p.N[...,1],.3,.7)
 c=mix(c,.26*step(.7*G1+.4*G2,-.3,1.7),(166,158,138));c=mix(c,.42*step(a2+.4*G1+.9*np.exp(-(95-Z)/30),.7,2.),(150,116,80)) # yellowing and runs from the upper rim
 e=1.6*np.exp(-np.maximum(ed,0)/7)*(1)+.55*G2+.38*G3+.16*G4+.3*G1+.7*p.crest+.55*np.exp(-np.hypot(X+97,np.minimum(np.abs(Z+58),np.abs(Z-58)))/14);gone=step(e,1.72,1.82);soft=step(e,.7,1.75)
 c=mix(c,.52*soft,(158,118,78))
 R0=n(p.S('Rust004','Color',3,3).mean(2)) if p.S('Rust004','Color',3,3).ndim==3 else n(p.S('Rust004','Color',3,3));b=full(p,(104,68,43))*(1+.15*R0)[...,None];b=mix(b,.5*step(G3+.4*R0,.2,1.7),(150,94,50));b=mix(b,.5*step(-G2+.4*G3,.3,1.7),(56,40,31))
 lip=sat(cv.GaussianBlur(gone,(0,0),max(1.,1.6*p.s))*1.7)*(1-gone);c=mix(c,.4*lip,(112,78,52));h=h+.04*lip
 c=c*(1-gone)[...,None]+b*gone[...,None];r=r*(1-gone)+.82*gone;h=h*(1-gone)+(.45+.04*R0)*gone
 d=np.hypot((X-68)/1.1,(Z+2)/1.4);k=front*np.exp(-(d/27)**2)*step(G2+.5*G3+.5,-.6,1.);c=mix(c,.42*k*(1-gone),(98,86,70));r=r-.06*k # fingers round the latch
 t=step(p.S('Scratches003',i=5,k=2.4),.4,.9)*step(G1+1.2*k,.0,1.3);c=mix(c,.45*t*(1-gone),(128,124,114));r=r+.08*t
 return dirt(p,q,c,sat(r),m,h,s,grime=(58,46,35),dust=(176,166,144))
def latch(p,w):
 a=n(p.S('Plastic004','Roughness',4,3));c=full(p,(40,40,41))*(1+.05*a)[...,None];r=.46+.05*a;m=np.zeros(p.shape,'f');h=.5+.02*a;s=p.slope('Plastic004',4.,9.,3)
 if 'latch' in p.key and p.key.endswith('f'):x,z=np.abs(p.x-72),np.abs(p.z-303);g=np.maximum(x-9.2,z-10.5);k=ga(g,.8);h=h-.15*k;c=c*(1-.6*k)[...,None] # slot the slide runs in
 if not w:return c,r,m,h,s
 G2=grain(p,6,14);G3=grain(p,7,5);k=step(G2+.5*G3+.5*a,-.2,1.6);c=mix(c,.30*k,(108,96,80));r=r+.16*k;k=p.crest;c=mix(c,.45*k,(92,90,86));r=r-.08*k;return dirt(p,soil(p),c,sat(r),m,h,s,grime=(54,44,35),dust=(140,126,106))
def screw(p,w):
 a=n(p.S('Rust004','Color',5,3).mean(2)) if p.S('Rust004','Color',5,3).ndim==3 else n(p.S('Rust004','Color',5,3));c=full(p,(112,84,60))*(1+.13*a)[...,None];r=.7+.05*a;m=np.zeros(p.shape,'f')+.35;h=.5+.05*a;s=p.slope('Rust004',5.,16.,3)
 dx,dz=p.x-p.x.mean(),p.z-p.z.mean();k=(p.N[...,1]<-.45)*step(-np.abs(dx*.94+dz*.34),-1.,-.6);h=h-.3*k;c=c*(1-.75*k)[...,None]
 if not w:return c,r,m,h,s
 G=grain(p,6,6);c=mix(c,.5*step(G,.0,1.6),(150,92,50));c=mix(c,.35*p.crest,(160,140,120));return dirt(p,soil(p),c,sat(r),sat(m),h,s,grime=(44,34,27),dust=(140,122,98))
if __name__=='__main__':run(globals())
