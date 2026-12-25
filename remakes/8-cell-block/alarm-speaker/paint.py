"""Twin alarm horn in old blue grey paint: chalky on top, chipped at the lips, rust under the bolts, dust and dark throat inside the mouths. See guide/paint.md."""
from painter import *
ga=lambda a,b:np.exp(-(a/b)**2)
BOLT=[(a,b) for a in(-47,47) for b in(-44,44)]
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
def local(p):
 "Places inside one horn: across, up and distance behind the mouth. Both horns share one picture."
 x=np.abs(p.x);return (x-271)*.7071+(p.y+96)*.7071,p.z-144.5,-((x-271)*.7071-(p.y+96)*.7071)
def G_(p):return [grain(p,i,k) for i,k in((3,210),(5,80),(6,28),(7,10),(8,3.6))]
def base(p,w,tone=(112,122,128),rough=.50):
 a=sc1(p,'PaintedMetal014','Roughness',3.,3);G0,G1,G2,G3,G4=G_(p);c=full(p,tone)*(1+.03*a+.012*G4)[...,None];r=rough+.05*a;m=np.zeros(p.shape,'f');h=.55+.02*a+.012*G4;s=p.slope('PaintedMetal009',3.,12.5,4);return c,r,m,h,s
def worn(p,c,r,m,h,s,e,rust_,grime=(54,48,42),dust=(150,144,132)):
 G0,G1,G2,G3,G4=G_(p);q=soil(p);up=step(p.N[...,2],.2,.9)
 c=mix(c,.40*step(G0+.5*G1,-.3,1.5),(130,138,141));c=mix(c,.32*step(-G0+.6*G1,.0,1.6),(92,102,109));c=mix(c,.42*up*step(G1+.5*G2+.9,-.6,1.2),(151,155,153));r=r+.16*up+.07*step(G1+.5*G2,-.4,1.3)
 e=e+.95*p.crest+.42*G2+.40*G3+.26*G4;gone=step(e,1.18,1.32);pr=step(e,.98,1.10)*(1-gone) # grey primer shows round every bare spot
 c=mix(c,.8*pr,(142,132,120));R=rusted(p,G2,G3,G4);bare=full(p,(126,121,114));ru=sat(rust_+step(.6*G2+.5*G3+.4*G4,-.5,.6));c=c*(1-gone)[...,None]+mix(bare,ru,R)*gone[...,None];r=r*(1-gone)+(.46+.36*ru)*gone;m=.75*gone*(1-ru);h=h-.16*gone-.06*pr
 halo=sat(cv.GaussianBlur(gone,(0,0),max(1.,4*p.s))*1.6)*(1-gone);c=mix(c,.34*halo,(126,94,70))
 return q,c,r,m,h,s
def runs(p,c,r,at,wid,z0,L,k0):
 k=ga(at,wid)*(p.z<z0)*np.exp(-np.maximum(z0-p.z,0)/L)*k0;return mix(c,k,(113,72,47)),r+.12*k
def paint(p,w):
 c,r,m,h,s=base(p,w)
 if not w:return c,r,m,h,s
 p.ao=np.maximum(p.ao,.4);a,b,d=local(p);G0,G1,G2,G3,G4=G_(p);hornp='horn' in p.key;fl='flange' in p.key;house='house' in p.key;wp='wallplate' in p.key;e=np.full(p.shape,-.15,'f');ru=0*r
 if hornp:e=e+.45*np.exp(-np.maximum(d,0)/9.)
 if fl:
  dd=np.min([np.hypot(a-x,b-z) for x,z in BOLT],0);ru=.8*np.exp(-np.maximum(dd-7,0)/7.);e=e+.6*np.exp(-np.maximum(dd-7,0)/6.)
 q,c,r,m,h,s=worn(p,c,r,m,h,s,e,ru)
 if hornp:
  side=np.abs(p.N[...,2])<.75;t=cv.GaussianBlur(np.random.default_rng(9).standard_normal((40,300),dtype='f'),(0,0),1.3);t/=t.std();k=step(cv.remap(t,np.float32((d+20)/300*290),np.float32(p.z/289*36+2),cv.INTER_LINEAR)+.4*G2,.7,2.)*side;c=mix(c,.36*k,(78,80,79));r=r+.08*k # rain dirt
  k=ga(b,1.2)*(np.abs(p.N[...,2])<.6);h=h+.05*k;c=mix(c,.25*k,(84,90,94)) # seam of the two pressed halves
  k=step(d,215,246)*step(G2+.8,-.5,1.);c=mix(c,.5*k,(70,67,62));r=r+.08*k
 if fl or house:
  for x,z in BOLT:
   if fl:c,r=runs(p,c,r,a-x-1.5*G3,3.2,144.5+z-7,34,.75)
 if house:
  k=step(98-p.z+12*G2,0,40);c=mix(c,.30*k,(80,80,77));t=cv.GaussianBlur(np.random.default_rng(4).standard_normal((30,400),dtype='f'),(0,0),1.2);t/=t.std();k=step(cv.remap(t,np.float32((p.x+p.y*.7+320)/640*390),np.float32((p.z-50)/190*26),cv.INTER_LINEAR)+.3*G2,.8,2.)*(np.abs(p.N[...,2])<.5);c=mix(c,.40*k,(80,79,75));r=r+.08*k
 if wp:
  for x in(-118,118):
   for z in(-40,40):c,r=runs(p,c,r,p.x-x-1.5*G3,3.6,144.5+z-7,36,.8)
 return dirt(p,q,c,sat(np.clip(r+.03*G1,.2,.96)),sat(m),h,s,grime=(54,48,42),dust=(150,144,132))
def inner(p,w):
 c,r,m,h,s=base(p,w,(102,111,116),.56);a,b,d=local(p);deep=step(d,40,190);block='block' in p.key;c=c*(1-.55*deep*(not block))[...,None]
 if block:c=c*(1-.6*step(d,85,170))[...,None]
 face=(d<69.5)&block
 if block: # pressed slots that let the sound out, four rings one inside the other
  R=np.maximum(np.abs(a),np.abs(b)*65/59.);sl=sum(step(np.abs(R-x),1.7,1.1) for x in(9.,15.,21.,27.))*face*step(np.minimum(np.abs(a),np.abs(b)),2.2,2.8);sl=sat(sl);h=h-.45*sl;c=mix(c,.92*sl,(18,17,16));r=r+.2*sl
 if not w:return c,r,m,h,s
 p.ao=np.maximum(p.ao,.35);G0,G1,G2,G3,G4=G_(p);q,c,r,m,h,s=worn(p,c,r,m,h,s,np.full(p.shape,-.42 if not block else -.3,'f'),0*r)
 if block:c=mix(c,.9*sl,(20,18,16))
 up=step(p.N[...,2],.25,.85);k=up*step(d,6,60)*step(G2+.6*G3+1.1,-.5,1.);c=mix(c,.55*k,(140,131,116));r=r+.2*k;k=up*step(d,90,190);c=mix(c,.4*k,(84,76,66)) # dust and dead insects at the bottom
 k=step(d,120,196)*(not block);c=mix(c,.55*k,(26,25,24));k=ga(a-30*np.sign(a),22)*(p.N[...,2]>.5)*step(d,150,60);c=mix(c,.2*k,(116,82,58))
 return dirt(p,q,c,sat(np.clip(r,.2,.97)),sat(m),h,s,grime=(48,43,38),dust=(146,138,124))
def bolt(p,w):
 a=sc1(p,'PaintedMetal014','Roughness',4,3);G0,G1,G2,G3,G4=G_(p);c=full(p,(134,136,135))*(1+.04*a)[...,None];r=.44+.05*a;m=np.full(p.shape,.85,'f');h=.55+.02*a;s=p.slope('Rust004',4.,9.,3)
 if w:k=step(.6*G2+.6*G3+.4*G4-.3*p.crest,-1.,.4);c=c*(1-.9*k)[...,None]+rusted(p,G2,G3,G4)*(.9*k)[...,None];r=r+.34*k;m=m*(1-.92*k);return dirt(p,soil(p),c,sat(r),sat(m),h,s,grime=(50,42,36),dust=(142,134,121))
 return c,r,m,h,s
if __name__=='__main__':run(globals())
