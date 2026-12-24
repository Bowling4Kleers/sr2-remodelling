"""Dark blue grey enamel on ribbed steel, bare brown flat bars and patch plate, dirty brown inside with dried cement on the floor. Tones are the game's own mixed picture: blue (60,64,72), lip lighter, brown (59,56,51). Little wear: chips on ribs and lip only. No lettering. See guide/paint.md."""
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
def rust(p,sd=0):
 G2,G3,G4=grain(p,31+sd,34),grain(p,32+sd,12),grain(p,33+sd,5);a=n(p.S('Metal049B','Roughness',2.,31));c=full(p,(92,66,50))*(1+.06*a+.07*G3+.04*G4)[...,None]
 return mix(c,.5*step(-G2+.5*G4,.2,1.6),(62,47,41)),.80+.04*G3+.02*a
def coat(p,w,tone,sd=0,chip=0.,lift=1.):
 a=n(p.S('Plastic012A','Roughness',3.,4));b=n(p.S('SurfaceImperfections008',k=1.6,i=5));c=full(p,tone)*(1+.014*a+.012*b)[...,None];r=.42+.03*a+.035*b;m=np.full(p.shape,.12,'f');h=.55+.006*a;X,Y,Z=[np.abs(p.N[...,i]) for i in range(3)];side=step(Z,.75,.4)
 l=p.x*Y+p.y*X;u_=np.where(Z>.7,p.y,l);v_=np.where(Z>.7,p.x,p.z);roll=.30*soft(17,u_/8.,v_/900)+.26*soft(18,u_/19.,v_/1500);dent=(2.5*soft(71+sd,l/260,p.z/240)*side) if p.key.split('/')[-1][0]=='p' else 0.
 s=p.slope('Plastic004',2.2,17.,7)+folds(p,roll+dent)
 if not w:return c,r,m,h,s
 p.ao=np.maximum(p.ao,.5);G0,G1,G2,G3,G4=[grain(p,i+sd,g) for i,g in((21,620),(22,190),(23,60),(24,19),(25,7))]
 c=c*(1+.05*G0+.04*G1+.02*G2)[...,None];r=r+.045*G1+.030*G2+.012*G3
 v=soft(41+sd,l/52,p.z/2300)+.4*soft(42+sd,l/17,p.z/1100);c=mix(c,.26*side*step(v,.3,1.9),(44,45,48));c=mix(c,.17*side*step(-v,.4,1.9),(88,94,104));r=r+.05*side*step(v,.3,1.9)
 low=side*ga(np.maximum(p.z-20,0),90.);t=side*step(soft(43+sd,l/60,p.z/2600)+.4*soft(44+sd,l/21,p.z/1500),.9,2.)*np.exp(-np.maximum(1500-p.z,0)/420);c=mix(c,.34*t,(92,72,58));r=r+.1*t # thin rust runs from below the lip
 e=1.15*p.crest+.50*G2+.42*G3+.30*G4+.22*G1+.5*low+chip+.3*t;gone=step(e,1.95,2.12);halo=sat(cv.GaussianBlur(gone,(0,0),max(1.,5*p.s))*1.6)*(1-gone)
 k,kr=rust(p);c=mix(c,.35*halo,(70,60,54));c=c*(1-gone)[...,None]+k*gone[...,None];r=r*(1-gone)+kr*gone;m=m*(1-gone);s=s+folds(p,-.5*gone)
 z=step(p.S('Scratches003',i=5,k=1.6),.5,.95)*step(G1+.4*G2,.1,1.4)*(1-gone);c=mix(c,.35*z,(104,109,117));r=r-.05*z
 spl=step(soft(51+sd,l/15,p.z/22)+.5*G1,2.35,2.6)*side;c=mix(c,.45*spl,(118,115,108));r=r+.2*spl # cement splashes
 q=soil(p);q.dust=q.dust*(.7-.3*(1-side));o=dirt(p,q,c,sat(np.clip(r,.28,.95)),sat(m),h,s,grime=(34,33,33),dust=(98,95,90));return (np.minimum(o[0]*lift,235).astype('f'),*o[1:])
def box(p,w):return coat(p,w,(62,67,76),lift=1.06)
def panel(p,w):
 c,r,m,h,s=coat(p,w,(58,62,71),sd=200,lift=1.12);l=np.where(np.abs(np.abs(p.x)-1501)<30,p.y,p.x);P_=np.where(np.abs(np.abs(p.x)-1501)<30,4662/22,2714/13);d=np.abs((l+P_/2)%P_-P_/2)
 k=ga(d-39,8.);t=step(-d,-31,-27);c=c*(1-.42*k+.07*t)[...,None];return c,r,m,h,s # rib flanks darker, tops lighter: the ribs still show where far levels are flat
def lip(p,w):return coat(p,w,(67,73,84),sd=300,chip=.15,lift=1.05)
def raw(p,w,tone,sd=0,lift=1.):
 "Old bare plate: even brown skin with fine rolling lines and long runs, no round clouds; worn shine on edges."
 X,Y,Z=[np.abs(p.N[...,i]) for i in range(3)];l=p.x*Y+p.y*X;u_=np.where(Z>.7,p.x,l);v_=np.where(Z>.7,p.y,p.z);side=step(Z,.75,.4)
 G1,G3,G4=grain(p,81+sd,420),grain(p,83+sd,9),grain(p,84+sd,4);R=.6*soft(85+sd,u_/7.,v_/800)+.4*soft(86+sd,u_/22.,v_/1300);a=n(p.S('Metal049B','Roughness',3.,9))
 c=full(p,tone)*(1+.025*a+.03*G3+.02*G4+.03*G1+.035*R)[...,None];r=.62+.035*a+.03*G1+.03*R;m=np.full(p.shape,.35,'f');h=.5+.01*G3;s=p.slope('Metal049B',1.1,5.,9)+folds(p,.30*R+.05*G3)
 if not w:return c,r,m,h,s
 p.ao=np.maximum(p.ao,.5);run=side*step(soft(87+sd,u_/48.,v_/2200)+.4*soft(88+sd,u_/16.,v_/1200),.3,1.9);c=mix(c,.26*run,(82,62,49));r=r+.08*run;m=m*(1-.4*run)
 z=step(p.crest+.4*G3+.3*G4,.75,1.4);c=mix(c,.38*z,(112,106,97));r=r-.14*z;m=m+.25*z
 q=soil(p);q.dust=q.dust*.45;o=dirt(p,q,c,sat(np.clip(r,.3,.95)),sat(m),h,s,grime=(38,35,31),dust=(92,86,77));return (np.minimum(o[0]*lift,235).astype('f'),*o[1:])
def bar(p,w):return raw(p,w,(64,58,50),lift=1.05)
def patch(p,w):
 c,r,m,h,s=raw(p,w,(63,59,52),20,1.05);d=np.minimum(492-np.abs(p.x),np.minimum(p.z-516,1154-p.z));f=(np.abs(p.N[...,1])>.8);W=ga(d-9,7.)*f;s=s+folds(p,(4.5+1.3*np.sin((p.x+p.z)/4.6))*W);c=mix(c,.35*W,(88,84,78));c=mix(c,.30*ga(d-34,22.)*f,(40,37,38));return c,r,m,h,s # weld bead and its burnt ring
def pocket(p,w):return raw(p,w,(58,55,50),40,1.1)
def under(p,w):
 p.ao=np.full(p.shape,.92,'f') # the bake stands it on the floor, which blackens some pieces and not others: one even shade instead
 return raw(p,w,(60,57,52),60,1.25)
def inner(p,w):
 "Scraped steel, brown with dust, cement smears rising from the floor."
 c,r,m,h,s=raw(p,w,(62,58,52),100,1.12)
 if not w:return c,r,m,h,s
 l=p.x*np.abs(p.N[...,1])+p.y*np.abs(p.N[...,0]);G1,G2,G3=grain(p,111,170),grain(p,112,50),grain(p,113,14);up=np.exp(-np.maximum(p.z-230,0)/230);k=step(up*1.6+.28*G1+.2*G2+.2*G3,1.15,1.6);c=mix(c,.38*k,(100,95,87));r=r+.12*k;s=s+folds(p,.6*k)
 g=step(soft(114,l/300,p.z/9)+.5*soft(115,l/110,p.z/4),1.5,2.)*(1-k);c=mix(c,.30*g,(104,100,94));return c,sat(r),m*(1-.7*k),h,s
def crust(p,w):
 "Dried cement slurry with sand, grey brown, cracked where thick."
 G0,G1,G2,G3,G4,G5=[grain(p,i,g) for i,g in((121,520),(122,170),(123,52),(124,17),(125,6),(126,3))];c=full(p,(74,69,61))*(1+.07*G1+.05*G2+.05*G3+.05*G4+.03*G5)[...,None];r=.86+.03*G3;m=np.zeros(p.shape,'f');H=2.4*G2+1.1*G3+.6*G4+.3*G5
 a=np.abs(soft(127,p.x/150,p.y/150)+.25*soft(128,p.x/40,p.y/40));k=step(-a,-.07,-.015)*step(G1+.5*G0,-.2,.8);H=H-3*k;c=mix(c,.6*k,(40,36,32));s=folds(p,H)
 if not w:return c,r,m,m+.5,s
 p.ao=np.maximum(p.ao,.5);r=r-.05+.06*G1;c=mix(c,.45*step(G1+.6*G2+.5*G0,.2,1.7),(110,106,98));c=mix(c,.35*step(-G1+.5*G3,.6,1.9),(52,46,39));o=dirt(p,soil(p),c,sat(np.clip(r,.5,.97)),m,m+.5,s,grime=(42,38,33),dust=(112,106,96));return (np.minimum(o[0]*1.08,235).astype('f'),*o[1:])
if __name__=='__main__':run(globals())
