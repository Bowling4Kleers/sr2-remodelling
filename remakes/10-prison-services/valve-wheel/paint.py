"""Old cast iron hand wheel: layered rust, rim polished by hands, dull bronze nut and stem. See guide/paint.md."""
from painter import *
ga=lambda a,b:np.exp(-(a/b)**2)
def full(p,c):return np.broadcast_to(np.array(c,'f'),(*p.shape,3)).copy()
def grain(p,seed,mm):
 "Soft random patches of about mm size, laid out by real position so they run on from piece to piece."
 g=np.random.default_rng(seed);o=np.zeros(p.shape,'f')
 for ax in range(3):
  t=cv.GaussianBlur(g.standard_normal((256,256),dtype='f'),(0,0),1.1);t/=t.std();a,b=[(p.y,p.z),(p.x,p.z),(p.x,p.y)][ax];o+=np.abs(p.N[...,ax])*cv.remap(t,np.float32((a/mm*2+130)%255),np.float32((b/mm*2+130)%255),cv.INTER_LINEAR)
 return o
def iron(p,w):
 "Iron that has rusted for decades: dark scale, brown rust and orange bloom broken into small grains, as in the old texture."
 a=n(p.S('Rust004','Color',4.5,3));b=n(p.S('Metal063','Color',5,7));k=.6*a+.45*b
 c=full(p,(88,68,53));c=mix(c,step(k,.1,1.2),(136,95,62));c=mix(c,step(-k,.1,1.3),(48,39,34));c=c*(1+.07*b)[...,None];r=.74+.05*a;m=np.zeros(p.shape,'f')+.08;h=np.full(p.shape,.5,'f')+.045*a;s=p.slope('Rust004',4.5,21.,3)+.7*p.slope('Metal063',5,9.,7)
 if not w:return c,r,m,h,s
 q=soil(p);G1=grain(p,5,52);G2=grain(p,6,17);G3=grain(p,8,6);G4=grain(p,9,2.6);f=.5*G3+.45*G4+.35*k
 c=mix(c,.62*step(.8*G1+.5*G2+.6*f,.4,1.7),(150,92,48)) # orange bloom
 c=mix(c,.58*step(-.8*G1+.45*G2+.6*f,.5,1.8),(104,98,90)) # grey where the scale is thin
 c=mix(c,.55*step(-.5*G2+.35*G1+.7*f,.6,1.9),(50,40,35)) # dark old scale
 y,z=p.y,p.z-165;R=np.hypot(y,z)
 hand=step(R,148,161)*sat(.55+.30*G1+.2*G2);c=mix(c,.42*hand,(74,62,54));r=r-.25*hand;m=m+.30*hand;s=s*(1-.4*hand)[...,None] # palms keep the outer rim dark and smooth
 bare=sat(p.crest*(.5+.4*G2+.2*G4))*.7;c=mix(c,.5*bare,(134,120,106));r=r-.14*bare;m=m+.4*bare
 pit=step(.8*G4+.6*a,1.3,2.6);c=mix(c,.5*pit,(42,33,28));h=h-.08*pit;r=r+.08*pit
 return dirt(p,q,c,sat(r),sat(m),h,s,grime=(48,38,31),dust=(128,114,96))
def bronze(p,w):
 c,r,m,h,s=metal(p,w,(122,97,66),'Metal009',5.,4.,.46,.06,.6,.35,.7)
 if w:
  k=step(grain(p,12,9)+.6*p.crease,.5,1.5);c=mix(c,.6*k,(70,58,44));r=r+.16*k;m=m-.35*k;k=step(grain(p,13,7)+.8*sat(.8-p.ao),.8,1.7);c=mix(c,.4*k,(78,98,78));r=r+.1*k;m=m-.3*k # brown skin, a little green
 return c,sat(r),sat(m),h,s
def thread(p,w):
 c,r,m,h,s=bronze(p,w);d=p.x+88.5;t=(d-153.5)/5;f=np.abs(t-np.round(t)-.5)*2;root=step(f,.55,.2)*step(d,150,153)*step(d,174,173);c=c*(1-.35*root)[...,None];h=h-.10*root
 if w:g=root*sat(.6+.4*grain(p,15,6));c=mix(c,.7*g,(38,33,27));r=r+.2*g;m=m*(1-.8*g);k=ga(d-60,8);c=mix(c,.35*k,(160,134,94));r=r-.10*k # old grease, bright ring at the gland
 return c,sat(r),sat(m),h,s
if __name__=='__main__':run(globals())
