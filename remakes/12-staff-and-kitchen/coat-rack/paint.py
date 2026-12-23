"""Varnished knotty pine plank painted as one solid piece of wood, with cast iron hooks and steel straps. See guide/paint.md."""
from painter import *
HOOKS=(-323.,-163.5,1.5,163.,314.5);ga=lambda a,b:np.exp(-(a/b)**2)
#       x, z on the front, radius
KNOTS=((-352.,52.,9.),(-232.,88.,11.),(-96.,30.,8.),(28.,96.,6.),(52.,38.,12.),(236.,72.,7.),(356.,58.,11.),(-20.,112.,7.),(150.,18.,6.))
def full(p,c):return np.broadcast_to(np.array(c,'f'),(*p.shape,3)).copy()
def soft(seed,u,v):
 "Soft random field at the given coordinates, one unit is one patch."
 t=cv.GaussianBlur(np.random.default_rng(seed).standard_normal((256,256),dtype='f'),(0,0),1.1);t/=t.std();return cv.remap(t,np.float32((u*2+130)%255),np.float32((v*2+130)%255),cv.INTER_LINEAR)
def grain(p,seed,mm):
 g=np.random.default_rng(seed);o=np.zeros(p.shape,'f')
 for ax in range(3):
  t=cv.GaussianBlur(g.standard_normal((256,256),dtype='f'),(0,0),1.1);t/=t.std();a,b=[(p.y,p.z),(p.x,p.z),(p.x,p.y)][ax];o+=np.abs(p.N[...,ax])*cv.remap(t,np.float32((a/mm*2+130)%255),np.float32((b/mm*2+130)%255),cv.INTER_LINEAR)
 return o
def pine(p,w):
 x,y,z=p.x,p.y,p.z;end=step(np.abs(p.N[...,0]),.8,.95);rear=step(p.N[...,1],.7,.9);side=np.where(np.abs(p.N[...,2])>.8,y+6,z) # width of the grain on each face
 a=z-44+15*soft(1,x/420,z*0+3)+3*soft(3,x/130,z/60);b=y+58+20*soft(2,x/380,y*0+7)+3*soft(4,x/120,y/40)
 q=np.hypot(a,b)/6.6+.10*soft(5,x/60,side/7);knot=np.zeros(p.shape,'f');halo=knot.copy();core=knot.copy()
 for k,(kx,kz,r0) in enumerate(KNOTS):
  r=.68*r0*(1-.45*sat((y+6)/60));d=np.hypot((x-kx)/1.3,z-kz)*(1+.10*soft(20+k,x/13,z/13))
  if kz>90 or kz<25:d=np.minimum(d,np.hypot((x-kx)/1.3,(y-8)*1.0)*(1+.1*soft(20+k,x/13,y/13))+np.where(np.abs(z-kz)>32,99,4)) # near an edge the knot shows on that side too
  m=np.exp(-(d/(2.2*r))**2);q=q*(1-m)+m*(d/3.6+k);knot=np.maximum(knot,step(d,r*1.05,r*.85));halo=np.maximum(halo,ga(d-r,3.2));core=np.maximum(core,step(d,r*.35,r*.1))
 f=q%1;late=f**2.6*(1-step(f,.93,1.));fib=n(p.S('Wood066','Color',3.,3,True)) if 'Wood066' in sc.ROWS else n(p.S('Wood051','Color',2.4,3,True));fine=soft(6,x/42,side/1.0)*(1-end)
 c=full(p,(205,150,92))*(1+(.07*fib*(1-end)+.05*fine))[...,None];c=mix(c,.50*late,(146,86,44));c=mix(c,.78*knot,(92,52,30));c=mix(c,.45*halo,(66,38,24));c=mix(c,.65*core,(48,29,20))
 c=mix(c,.22*step(soft(7,x/210,side/34),-.6,1.6),(178,112,62)) # redder heartwood bands
 r=.42+.03*fib-.03*late;m=np.zeros(p.shape,'f');h=.6+.04*late+.016*fib+.016*fine+.02*knot;s=p.slope('Wood051',2.4,17.,3,True)*(1-end)[...,None]
 e=end;c=c*(1-.22*e)[...,None];r=r+.25*e;c=mix(c,.25*e*step(late,.2,.7),(104,64,38))
 raw=rear;c=mix(c,.45*raw,(186,152,112));r=r+.25*raw;saw=np.sin(x/6.5*2*np.pi+2*soft(8,x/90,z/60))*raw;h=h+.02*saw
 if not w:return c,r,m,h,s
 p.ao=np.maximum(p.ao,.45);G=soil(p);G1=grain(p,5,80);G2=grain(p,6,26);G3=grain(p,7,9);L=soft(12,x/150,side/4.)*(1-end)
 c=mix(c,.26*step(.7*G1+.4*G2+.3*L,-.2,1.7),(142,96,58)) # hands and age darken the varnish
 dull=np.zeros(p.shape,'f');dirtk=dull.copy();scr=dull.copy()
 for i,X in enumerate(HOOKS): # coats rub the varnish off under each hook; a dirt line stays round the foot
  k=ga(x-X-3*(i%3-1),30)*step(-z,-56,-30)*step(z,-4,14);dull=np.maximum(dull,k);u,v=np.abs(x-X),np.abs(z-62);v=np.maximum(v-13,0);d=np.hypot(u,v)-10;front=step(-p.N[...,1],.5,.8);dirtk=np.maximum(dirtk,front*step(d,-2,0)*np.exp(-np.maximum(d,0)/2.6));dirtk=np.maximum(dirtk,front*.45*np.exp(-np.maximum(d,0)/11)*step(d,-2,0)*sat(.6+.4*G2))
 k=dull*step(.6*G2+.5*L+.9*dull,.35,1.5);c=mix(c,.55*k,(206,172,128));r=r+.26*k;h=h-.02*k*(1-late)
 c=mix(c,.60*sat(dirtk),(52,36,26));r=r+.1*sat(dirtk)
 rub=sat(p.crest*(.8+.4*G2+.2*G3));c=mix(c,.55*rub,(214,176,128));r=r+.14*rub
 wear=step(np.abs(z-61.5)+.6*np.abs(p.y+1),50,60)*step(G2+.6*G3+.3*G1,.9,1.7)*(1-raw);c=mix(c,.5*wear,(204,168,122));r=r+.18*wear # chipped varnish near the long edges
 crack=step(np.abs(soft(14,x/330,side/9)),.05,.0)*step(soft(15,x/200,side/20)+1.1*np.exp(-(411-np.abs(x))/70),1.0,1.6)*(1-end);c=mix(c,.8*crack,(44,28,20));h=h-.16*crack
 g=np.random.default_rng(3)
 for k in range(16): # dents of buckles and hangers
  X,Z,R=g.uniform(-400,400),g.uniform(12,112),g.uniform(1.2,3.2);d=np.hypot((x-X)/g.uniform(.6,2.2),z-Z)/R;k_=step(-p.N[...,1],.5,.8)*np.exp(-d**2);h=h-.10*k_;c=mix(c,.38*k_,(110,72,44))
 t=step(p.S('Scratches003',i=5,k=2.),.4,.9)*step(G1+.6*dull,-.1,1.4);c=mix(c,.34*t,(214,184,142));r=r+.1*t
 return dirt(p,G,c,sat(r),m,h,s,grime=(56,40,28),dust=(176,156,126))
def steel(p,w):
 strap='strap' in p.key;a=n(p.S('Metal055A','Roughness',4,3));c=full(p,(178,182,187) if strap else (168,171,175))*(1+.03*a)[...,None];r=(.44 if strap else .50)+.05*a;m=np.zeros(p.shape,'f')+.86;h=.5+.02*a;s=p.slope('Metal055A',4.,10. if strap else 14.,3)
 if not w:return c,r,m,h,s
 p.ao=np.maximum(p.ao,.4);G1=grain(p,5,40);G2=grain(p,6,14);G3=grain(p,7,5)
 k=step(.6*G1+.5*G2+.3*a,-.4,1.7);c=mix(c,.34*k,(122,121,118));r=r+.14*k;m=m-.12*k # dull tarnish
 k=step(.8*G2+.6*G3+.5*step(-p.ao,-.9,-.5),1.6,2.2);c=mix(c,.5*k,(118,82,56));r=r+.22*k;m=m-.55*k # brown spots
 if 'hook' in p.key:k=step(-p.y,24,40)*step(p.N[...,2]-.35*p.N[...,1],-.1,.7);c=mix(c,.7*k,(196,198,198));r=r-.20*k # hangers polish the arm
 k=p.crest*step(G2,-1.2,.6);c=mix(c,.6*k,(198,199,198));r=r-.12*k
 t=step(p.S('Scratches003',i=5,k=2.4),.4,.9)*step(G1,-.6,1.);c=mix(c,.4*t,(196,197,196));r=r-.05*t
 return dirt(p,soil(p),c,sat(r),sat(m),h,s,grime=(48,40,33),dust=(150,142,128))
def dark(p,w):
 c=full(p,(40,34,29));return c,np.full(p.shape,.8,'f'),np.zeros(p.shape,'f'),np.full(p.shape,.5,'f'),np.zeros((*p.shape,2),'f')
if __name__=='__main__':run(globals())
