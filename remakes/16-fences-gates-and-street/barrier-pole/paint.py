"""Yellow guard post: many brushed coats, brown dirt in upright streaks, chips to grey primer, dark foot under ragged tongues of paint; the crown is painted concrete with a finish of its own. See guide/paint.md."""
from painter import *
ga=lambda a,b:np.exp(-(a/b)**2)
def full(p,c):return np.broadcast_to(np.array(c,'f'),(*p.shape,3)).copy()
def grain(p,seed,mm):
 "Soft random patches of about mm size, laid out by real position so they run on from piece to piece."
 g=np.random.default_rng(seed);o=np.zeros(p.shape,'f')
 for ax in range(3):
  t=cv.GaussianBlur(g.standard_normal((256,256),dtype='f'),(0,0),1.1);t/=t.std();a,b=[(p.y,p.z),(p.x,p.z),(p.x,p.y)][ax];o+=np.abs(p.N[...,ax])*cv.remap(t,np.float32((a/mm*2+130)%255),np.float32((b/mm*2+130)%255),cv.INTER_LINEAR)
 return o
def runs(seed,turn,z,cells,tall):
 "Streaks down the post that close all the way round: turn 0..1, cells round it, tall in mm."
 g=np.random.default_rng(seed).standard_normal((64,cells*2),dtype='f');g=cv.GaussianBlur(np.tile(g,(1,3)),(0,0),1.1)[:,cells*2:cells*4+2];g/=g.std();return cv.remap(g,np.float32(turn*cells*2),np.float32((z/tall*2+20)%62),cv.INTER_LINEAR)
def post(p,w):
 "The steel pipe: brushed coats, streaks from the rim, chips, bare foot."
 z=p.z;R=np.hypot(p.x,p.y);turn=(np.arctan2(p.x,-p.y)/(2*np.pi)+.5)%1;side=np.ones(p.shape,'f')
 br=runs(2,turn,z,240,260);hb=n(p.S('PaintedMetal009','Roughness',1.6,3));c=full(p,(200,164,54))*(1+.018*br+.012*hb)[...,None];r=.44+.03*hb+.012*br;m=np.zeros(p.shape,'f');h=np.full(p.shape,.6,'f')+.018*br*side+.012*hb;s=p.slope('PaintedMetal009',1.6,13.,3)
 if not w:return c,r,m,h,s
 p.ao=np.maximum(p.ao,.45);q=soil(p);G0=grain(p,3,260);G1=grain(p,5,90);G2=grain(p,6,30);G3=grain(p,7,11);G4=grain(p,8,4);a1=runs(11,turn,z,14,520);a2=runs(12,turn,z,46,260);a3=runs(13,turn,z,150,120);a4=runs(14,turn,z,330,75)
 c=mix(c,.35*step(G0+.3*G1,-.3,1.6),(188,146,34));c=mix(c,.28*step(-G0+.3*G1,.2,1.8),(214,182,82)) # older and newer coats
 # brown dirt that clings in upright streaks, thin between them
 k=side*step(.5*a1+.25*a2+.5*a3+.45*a4+.35*G3+.3*G4,1.05,1.75);c=mix(c,.6*k,(112,82,30));r=r+.16*k
 k=side*step(z,1045,1272)*step(.25*a2+.5*a3+.45*a4+.3*G2+.4*G3+.3*G4,.35,1.3);c=mix(c,.5*k,(104,76,34));r=r+.12*k # runs from the rim
 k=step(.8*G1-.3*G2+.5*a1,.9,2.2)*side*step(-z,-900,-300);c=mix(c,.30*k,(132,136,72)) # green film low down
 gro=ga(R-115.4,1.3)*ga(z-1275,2.5);c=mix(c,.9*gro,(38,32,22));r=r+.2*gro
 # paint gone: tongues above the dark foot, bumper marks, chips
 foot=np.maximum(step(-(z-150-58*a2-40*a1-34*a3-24*G2-15*G3-9*G4),-7,7),step(-(z-330)/150+.55*a2+.6*a3+.45*G2+.5*G3+.4*G4,1.15,1.35))*side;mid=step(-(z-470),-90,240)*side
 c=mix(c,.80*mid*step(.6*a2+.5*a3+.5*G2+.2*G4+.8*mid,-.6,1.5),(84,74,42));r=r+.1*mid
 bump=side*ga(z-590,120)*step(1.1*G1+.55*G2+.35*G3+.15*G4,2.25,2.37);chip=step(.9*G3+.6*G4+.2*G1,2.55,2.72);edge=(ga(z-1274.5,2.8)*step(.6*G2+.5*G3+.5*a2,.15,.35))*(R>116)
 gone=np.maximum.reduce([foot,bump,chip,edge]);o=n(p.S('Rust004','Color',3,3));o=o.mean(2) if o.ndim==3 else o
 b=full(p,(82,83,78))*(1+.07*o+.03*G4)[...,None];b=mix(b,.55*step(.6*G2+.5*G3+.3*o,.5,1.9),(116,76,44));b=mix(b,.45*step(-G1+.3*G2,.2,1.6),(56,56,52));lo=step(-z,-150,-10);b=mix(b,.35*lo*step(G2+.3*a2,-.6,1.4),(120,112,96))
 lip=sat(cv.GaussianBlur(gone,(0,0),max(1.,2.2*p.s))*1.7)*(1-gone);c=mix(c,.40*lip,(222,204,146));h=h+.05*lip
 c=c*(1-gone)[...,None]+b*gone[...,None];r=r*(1-gone)+(.74+.05*o)*gone;h=h*(1-gone)+(.40+.05*o+.03*G4)*gone;m=m+.25*gone*step(-o,-.2,1.)
 k=foot*step(.8*G2+.6*G3+.3*G4,1.45,1.55);c=mix(c,.85*k,(176,140,42));h=h+.12*k;r=r-.15*k # islands of paint left on the foot
 # scrapes from cars: thin lines round the post at bumper height
 l=n(cv.remap(cv.GaussianBlur(np.random.default_rng(4).standard_normal((400,40),dtype='f'),(0,0),1.),np.float32((turn*39)%39),np.float32((z/1.6)%398),cv.INTER_LINEAR));k=side*ga(z-600,75)*step(l,1.1,1.9)*step(a1+.6*G1,.1,1.);c=mix(c,.6*k,(58,54,46));r=r+.05*k
 return dirt(p,q,c,sat(r),sat(m),h,s,grime=(60,48,30),dust=(170,156,122))
def crown(p,w):
 "The troweled concrete crown: thick brushed paint over it, brush lines across, pits, bare grey concrete where the paint came off in flakes."
 R=np.hypot(p.x,p.y);l=cv.GaussianBlur(np.random.default_rng(21).standard_normal((900,30),dtype='f'),(0,0),1.);l/=l.std();u=.64*p.x+.77*p.y;v=.77*p.x-.64*p.y
 br=cv.remap(l,np.float32((u/26+15+.02*v)%28),np.float32((v*2.6+450)%898),cv.INTER_LINEAR);hb=n(p.S('Concrete034','Roughness',2.,3));c=full(p,(200,164,54))*(1+.016*br+.02*hb)[...,None];r=.46+.012*br+.03*hb;m=np.zeros(p.shape,'f');h=np.full(p.shape,.6,'f')+.02*br+.015*hb;s=p.slope('Concrete034',2.,13.,3)
 if not w:return c,r,m,h,s
 p.ao=np.maximum(p.ao,.45);q=soil(p);G0=grain(p,33,110);G1=grain(p,35,46);G2=grain(p,36,17);G3=grain(p,37,7);G4=grain(p,38,3)
 c=mix(c,.4*step(G0+.4*G1,-.3,1.6),(186,146,38));c=mix(c,.25*step(-G0+.4*G2,.3,1.8),(214,182,82))
 pit=step(.9*G3+.7*G4,2.15,2.5);c=mix(c,.75*pit,(70,56,28));h=h-.16*pit;r=r+.2*pit # air holes under the paint
 gone=step(.9*G1+.55*G2+.35*G3+.22*G4+.5*ga(R,60),1.95,2.03) # paint off in flakes, most of it in the middle where water dries last
 old=step(.9*G1+.55*G2+.35*G3+.22*G4+.5*ga(R,60),1.45,1.51)*(1-gone);h=h-.07*old;c=mix(c,.22*old,(176,136,34)) # an older coat under the newest
 k=step(.7*G1+.5*G2+.4*G4,.5,1.8);c=mix(c,.5*k,(112,86,40));r=r+.13*k # dirt that settles
 k=step(-G1+.3*G2,1.1,2.2);c=mix(c,.28*k,(126,130,70)) # green film
 b=full(p,(138,134,124))*(1+.05*hb+.05*G4+.05*G2)[...,None];b=mix(b,.4*step(G2+.6*G3,.4,1.8),(98,92,80));lip=sat(cv.GaussianBlur(gone,(0,0),max(1.,1.6*p.s))*1.7)*(1-gone);c=mix(c,.4*lip,(222,204,146));h=h+.04*lip
 c=c*(1-gone)[...,None]+b*gone[...,None];r=r*(1-gone)+(.86+.04*hb)*gone;h=h*(1-gone)+(.36+.05*hb+.03*G4)*gone
 k=ga(R-115.4,2.4);c=mix(c,.85*k,(40,33,22));r=r+.2*k # dirt in the joint at the steel edge
 return dirt(p,q,c,sat(r),sat(m),h,s,grime=(60,48,30),dust=(170,156,122))
if __name__=='__main__':run(globals())
