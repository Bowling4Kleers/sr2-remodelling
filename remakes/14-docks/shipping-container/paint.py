"""Warm grey enamel on riveted sheet steel, brown bare iron on rods, clips and handles. Grey and brown are the game's own mixed picture. Rain runs from rivets and hinges, small rust chips on edges; satin, so it reads as metal. No lettering: ten of these stand together. See guide/paint.md."""
from painter import *
ga=lambda a,b:np.exp(-(a/b)**2)
def full(p,c):return np.broadcast_to(np.array(c,'f'),(*p.shape,3)).copy()
def soft(seed,u,v):
 "Soft random field, u and v already divided by the size wanted."
 t=cv.GaussianBlur(np.random.default_rng(seed).standard_normal((512,512),dtype='f'),(0,0),1.1);t/=t.std();return cv.remap(t,np.float32((u*2+256)%510),np.float32((v*2+256)%510),cv.INTER_LINEAR)
def grain(p,seed,mm):
 "Laid out by real position so it runs on from piece to piece."
 o=np.zeros(p.shape,'f')
 for ax in range(3):a,b=[(p.y,p.z),(p.x,p.z),(p.x,p.y)][ax];o+=np.abs(p.N[...,ax])*soft(seed,a/mm,b/mm)
 return o
def folds(p,H):
 "Relief of a height field in millimetres."
 gy,gx=np.gradient(cv.GaussianBlur(H.astype('f'),(0,0),.7));return np.stack([-gx,gy],-1)*p.s
SEAM=(-1575.,-525.,525.,1575.)
def rust(p,sd=0):
 G2,G3,G4=grain(p,31+sd,34),grain(p,32+sd,12),grain(p,33+sd,5);a=n(p.S('Metal049B','Roughness',2.,31));c=full(p,(98,66,48))*(1+.06*a+.07*G3+.04*G4)[...,None]
 return mix(c,.5*step(-G2+.5*G4,.2,1.6),(66,48,41)),.80+.04*G3+.02*a
def near(v,pitch,o=0.):return v-o-pitch*np.round((v-o)/pitch)
def rivets(p):
 "Round heads: distance to the nearest one, and how far below a row each place is, with a strength that changes from rivet to rivet."
 d=np.full(p.shape,1e3,'f');run=np.zeros(p.shape,'f');X,Y,Z=[np.abs(p.N[...,i]) for i in range(3)]
 if p.key.startswith('wall/'):
  for y in SEAM:d=np.minimum(d,np.hypot(p.y-y,near(p.z,105.,1428.)))
  for k,z in enumerate((2110.,420.)):
   du=near(p.y,150.,75.);du=np.where(np.min([np.abs(p.y-y) for y in SEAM],0)<70,1e3,du);d=np.minimum(d,np.hypot(du,p.z-z));w=sat(.45+.5*soft(61+k,(p.y-du)/170,0*p.y));dn=z-p.z;run=np.maximum(run,w*ga(du+5*soft(63,p.z/160,p.y*0+k),7.+.02*np.maximum(dn,0))*(dn>0)*np.exp(-np.maximum(dn,0)/(90+240*w)))
 if 'roof' in p.key or '/rh' in p.key:
  for y in SEAM:d=np.minimum(d,np.hypot(p.y-y,near(p.x,105.)))
  d=np.minimum(d,np.hypot(np.abs(p.x)-1210,near(p.y,150.,75.)))
 return d,run
def coat(p,w,tone,metal=.12,sd=0,chip=0.,lift=1.):
 a=n(p.S('Plastic012A','Roughness',3.,4));b=n(p.S('SurfaceImperfections008',k=1.6,i=5))
 if p.key.startswith('wall/'): # both walls share this picture, but the strips stand at other places on each: leave their shade out
  k=(p.z<1358)*np.maximum(step(np.abs(p.y+813),190,120),step(np.abs(p.y-1090),190,120));p.ao=(np.maximum(p.ao,.96*k)).astype('f')
 c=full(p,tone)*(1+.012*a+.012*b)[...,None];r=.41+.03*a+.035*b;m=np.full(p.shape,metal,'f');h=.55+.006*a;d,run=rivets(p)
 head=np.sqrt(np.maximum(1-(d/10.)**2,0));X,Y,Z=[np.abs(p.N[...,i]) for i in range(3)];side=step(Z,.75,.4)
 belly=0.
 if p.key.startswith('wall/wp'):belly=6*soft(71,p.y/420,p.z/520) # thin sheet between its rivets is never quite flat
 if p.key.startswith('roof') or '/roof' in p.key:belly=7*soft(72,p.x/480,p.y/380)
 if '/l0f' in p.key or '/l1f' in p.key:belly=4*soft(73,p.x/330,p.z/260)
 
 u_=np.where(Z>.7,p.y,p.x*Y+p.y*X);v_=np.where(Z>.7,p.x,p.z);roll=.34*soft(17,u_/8.,v_/900)+.30*soft(18,u_/19.,v_/1500) # rolling lines along the sheet: straight and fine, never lumps
 s=p.slope('Plastic004',2.2,17.,7)+folds(p,5.*head+1.3*belly+1.06*roll*(not p.key.startswith('cast'))+(.35*grain(p,19,14) if p.key.startswith('cast') else 0))
 if not w:return c,r,m,h,s
 p.ao=np.maximum(p.ao,.45);G0,G1,G2,G3,G4=[grain(p,i+sd,g) for i,g in((21,620),(22,190),(23,60),(24,19),(25,7))]
 c=c*(1+.030*G0+.022*G1+.010*G2)[...,None];r=r+.045*G1+.030*G2+.012*G3
 l=p.x*Y+p.y*X;v=soft(41+sd,l/52,p.z/2300)+.4*soft(42+sd,l/17,p.z/1100);c=mix(c,.24*side*step(v,.3,1.9),(82,76,71));c=mix(c,.20*side*step(-v,.4,1.9),(140,137,133));r=r+.05*side*step(v,.3,1.9) # rain film and washed stripes
 if metal>.2: # pale wiped smears beside the riveted seams, darker clouds between, as in the old picture
  q=np.min([np.abs(p.y-y) for y in SEAM],0);k=ga(np.maximum(q-38,0),70+30*soft(47+sd,v_/260,0*v_+sd))*sat(.55+.55*soft(48+sd,v_/420,u_/300));c=mix(c,.42*k,(150,147,144));c=mix(c,.30*step(G1+.6*G0,.2,1.8)*(1-k),(88,86,85));r=r-.05*k
 c=mix(c,.55*ga(np.maximum(d-10,0),4.)*(d>9),(66,60,55));c=mix(c,.60*run,(74,62,54));r=r+.12*run
 if '/l' in p.key and p.key.startswith('end/'): # door: runs below hinges and hasps
  q=0.
  for z in(330.,1000.,1880.,2545.):dn=z-40-p.z;q=np.maximum(q,.7*ga(np.abs(p.x)-1385+9*soft(51,p.z/140,0*p.z),24.)*(dn>0)*np.exp(-np.maximum(dn,0)/210))
  for x in(-119.,327.):dn=850-p.z;q=np.maximum(q,ga(p.x-x+8*soft(52,p.z/120,0*p.z),20.)*(dn>0)*np.exp(-np.maximum(dn,0)/260))
  q=q*sat(.75+.4*soft(53,l/11,p.z/300));c=mix(c,.55*q,(98,70,54));r=r+.12*q
 low=side*ga(np.maximum(p.z-30,0),85.);e=1.25*p.crest+.46*G2+.42*G3+.30*G4+.22*G1+.55*low+chip+.5*run;gone=step(e,1.92,2.08);halo=sat(cv.GaussianBlur(gone,(0,0),max(1.,5*p.s))*1.6)*(1-gone)
 k,kr=rust(p);c=mix(c,.40*halo,(98,74,60));c=c*(1-gone)[...,None]+k*gone[...,None];r=r*(1-gone)+kr*gone;m=m*(1-gone);s=s+folds(p,-.5*gone)
 z=step(p.S('Scratches003',i=5,k=1.6),.5,.95)*step(G1+.4*G2,.1,1.4)*(1-gone);c=mix(c,.32*z,(150,147,143));r=r-.05*z
 q=soil(p);q.dust=q.dust*(.8-.45*(1-side));o=dirt(p,q,c,sat(np.clip(r,.26,.95)),sat(m),h,s,grime=(54,50,46),dust=(126,119,111));return (np.minimum(o[0]*lift,235).astype('f'),*o[1:])
def box(p,w):return coat(p,w,(119,115,112),lift=1.03)
def door(p,w):return coat(p,w,(127,122,119),sd=100,lift=1.03)
def panel(p,w):return coat(p,w,(118,115,113),metal=.28,sd=200,lift=1.04)
def roof(p,w):return coat(p,w,(121,117,115),metal=.28,sd=300,lift=1.03)
def under(p,w):return coat(p,w,(129,124,121),sd=400,chip=.1,lift=1.32)
def gear(p,w):
 "Bare brown iron, rubbed where hands and keepers touch."
 G1,G2,G3,G4=grain(p,81,120),grain(p,82,34),grain(p,83,12),grain(p,84,5);a=n(p.S('Metal049B','Roughness',2.,9));c=full(p,(68,56,48))*(1+.06*a+.05*G2+.05*G3)[...,None];r=.62+.05*a+.05*G2+.04*G1;m=np.full(p.shape,.35,'f');h=.5+.03*G3;s=p.slope('Metal049B',2.,7.,9)
 if not w:return c,r,m,h,s
 p.ao=np.maximum(p.ao,.5);q=step(.6*G1+.6*G2+.5*G3,.5,1.5);c=mix(c,.26*q,(92,66,50));r=r+.12*q;m=m*(1-.7*q);z=step(p.crest+.4*G3+.3*G4,.75,1.4);c=mix(c,.40*z,(116,106,97));r=r-.14*z;m=m+.25*z
 return dirt(p,soil(p),c,sat(np.clip(r,.3,.95)),sat(m),h,s,grime=(36,31,27),dust=(104,94,84))
def seal(p,w):
 G2,G3=grain(p,91,40),grain(p,92,12);z=np.zeros(p.shape,'f');return full(p,(42,40,38))*(1+.05*G3)[...,None],.78+.04*G2+.03*G3,z,z+.5,p.slope('Plastic004',3.,8.,3)
def dark(p,w):
 G1,G2,G3=grain(p,93,90),grain(p,94,24),grain(p,95,8);z=np.zeros(p.shape,'f');return mix(full(p,(44,39,35)),.4*step(G2,0,1.5),(74,56,45)),.80+.04*G2+.04*G1,z,z+.5,folds(p,.4*G3)+p.slope('Metal049B',2.,8.,3)
if __name__=='__main__':run(globals())
