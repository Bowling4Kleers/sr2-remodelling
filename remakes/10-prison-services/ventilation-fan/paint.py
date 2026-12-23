"""Rusted blade sheet with a worn grey paint film, grey hub discs with oil and rust, oiled steel. All five blades share one picture, so it is laid out in the blade's own angle and radius. See guide/paint.md."""
from painter import *
ga=lambda a,b:np.exp(-(a/b)**2)
HX,HZ=-17.5,882.6
def full(p,c):return np.broadcast_to(np.array(c,'f'),(*p.shape,3)).copy()
def flat(seed,u,v,mm):
 "Soft random patches of about mm size on flat places u,v."
 t=cv.GaussianBlur(np.random.default_rng(seed).standard_normal((256,256),dtype='f'),(0,0),1.1);t/=t.std();return cv.remap(t,np.float32((u/mm*2+130)%255),np.float32((v/mm*2+130)%255),cv.INTER_LINEAR)
def polar(p):
 X,Z=p.x-HX,p.z-HZ;return X,Z,np.hypot(X,Z),np.degrees(np.arctan2(X,Z))
def scan(p,k,i):
 q=p.S('Rust004','Color',k,i);return n(q.mean(2)) if q.ndim==3 else n(q)
def rust(p,w):
 X,Z,R,a=polar(p);a=(a+30)%72-30;t=np.radians(a);x,z=R*np.sin(t),R*np.cos(t);bk=p.N[...,1]>0;x=np.where(bk,x+900,x);G0=flat(3,x,z,260);G1=flat(5,x,z,95);G2=flat(6,x,z,34);G3=flat(7,x,z,13);G4=flat(8,x,z,5);R0=scan(p,1.6,3);R1=scan(p,3.4,4)
 c=full(p,(90,70,54))*(1+.17*R0+.08*R1)[...,None];r=.80+.05*R0;m=np.zeros(p.shape,'f');h=.5+.05*R0+.03*R1+.02*G4;s=p.slope('Rust004',2.2,26.,3)
 if not w:return c,r,m,h,s
 p.ao=np.maximum(p.ao,.45);q=soil(p);mid=ga(a-7,15)*ga(R-600,190);tip=step(R+.6*28*G1,770,880)
 c=mix(c,.50*step(-.7*G1+.5*G2+.4*R0,.1,1.8),(58,45,37));c=mix(c,.55*step(.6*G1+.6*G2+.5*R0+.9*tip-.5*mid,.5,2.),(146,100,58));c=mix(c,.42*step(G3+.5*G2+.5*R1+.6*tip,1.1,2.4),(176,130,78));c=mix(c,.34*step(.7*G0+.5*G1-.4*G2,.2,1.7),(118,106,90))
 pit=step(.8*G4+.6*G3-.3*R1,1.3,2.1);c=mix(c,.5*pit,(42,32,26));h=h-.08*pit
 # what is left of the grey paint: a thin torn film on the middle of the blade
 e=1.5*mid+.55*G1+.45*G2+.30*G3+.14*G4+.25*R0;film=step(e,1.42,1.60);soft=step(e,.9,1.5);c=mix(c,.30*soft*(1-film),(126,112,96));g=full(p,(134,136,130))*(1+.05*R0+.03*G2)[...,None];g=mix(g,.45*step(G2+.6*G3+.4*R0,.0,1.7),(130,104,78));c=c*(1-.88*film)[...,None]+g*(.88*film)[...,None];r=r-.16*film;h=h+.05*film;s=s*(1-.55*film)[...,None]
 # turning marks at the tip, dust in the scoop, grease thrown out from the hub
 k=step(R,800,880)*step(flat(21,a*2.,R,9)*1.+.4*G2,.4,1.5);c=mix(c,.42*k,(170,158,142));r=r-.16*k;m=m+.35*k
 k=step(-R,-520,-370)*step(flat(22,a*9.,R*.12,22)+.4*G2+1.1*step(-R,-450,-370),.2,1.8);c=mix(c,.55*k,(46,38,32));r=r-.12*k
 k=ga(a+8,7)*(~bk)*step(R,420,560)*step(G2+.5*G1+.7,-.3,1.4);c=mix(c,.36*k,(74,66,57));r=r+.06*k
 k=np.zeros(p.shape,'f')
 for q0 in(-19.,-1.,17.,35.):d=np.hypot((a-q0)*np.pi/180*376,R-376);k=np.maximum(k,.8*ga(d-11,7));k=np.maximum(k,.6*np.exp(-np.abs(a-q0)*6.5/6)*np.where(R>376,np.exp(-(R-376)/45),0))
 c=mix(c,.7*k*step(G2+.6,-.6,1.),(150,92,48));k=p.crest*step(G2+.5*G3,-.5,1.3);c=mix(c,.42*k,(166,148,128));m=m+.3*k
 return dirt(p,q,c,sat(r),sat(m),h,s,grime=(48,38,31),dust=(142,126,108))
def hub(p,w):
 X,Z,R,a=polar(p);bk=p.N[...,1]>0;x=np.where(bk,X+900,X);z=np.where(np.abs(p.N[...,1])<.5,p.y*2,Z);z=np.where(np.abs(p.N[...,1])<.5,z,Z);x=np.where(np.abs(p.N[...,1])<.5,a*6.2,x)
 G1=flat(5,x,z,120);G2=flat(6,x,z,42);G3=flat(7,x,z,15);G4=flat(8,x,z,5);o=n(p.S('PaintedMetal009','Roughness',2.4,3));R0=scan(p,2.4,3);boss=step(-R,-57.5,-56)
 c=full(p,(146,149,146))*(1+.022*o)[...,None];r=.50+.045*o;m=np.zeros(p.shape,'f');h=np.full(p.shape,.6,'f')+.015*o;s=p.slope('PaintedMetal009',2.4,13.,3);sh=step(-R,-19.6,-18.8)
 bare=full(p,(128,124,116))*(1+.05*R0)[...,None];c=c*(1-sh)[...,None]+bare*sh[...,None];m=m+.9*sh;r=r-.12*sh;k=np.maximum(ga(R-19.8,1.4),step(-R,-4.2,-3.2));k=np.maximum(k,step(-np.maximum(np.abs(X)-4,np.abs(Z-20)-7),-.5,.5));h=h-.25*k;c=c*(1-.75*k)[...,None]
 if not w:return c,sat(r),sat(m),h,s
 p.ao=np.maximum(p.ao,.45);q=soil(p);rim=step(R,322,350)
 c=mix(c,.34*step(G1+.5*G2,-.6,1.7),(132,126,112));k=step(flat(30,R,R*0+17.,7)+.25*G2,.3,1.6)*step(R,60,110);c=mix(c,.16*k,(108,107,102));r=r+.05*k # faint spin rings
 # rust comes up at the rolled rim, the bolts and round the boss
 ang=(a+36-44+3600)%72-36;ba=np.hypot(ang*np.pi/180*262,R-262);k=.95*rim+.75*ga(ba-15,9)+.6*ga(R-62,9);e=1.15*k+.42*G2+.34*G3+.16*G4+.22*G1+.5*p.crest;gone=step(e,1.40,1.56);soft=step(e,.75,1.5)
 c=mix(c,.55*soft*(1-gone),(152,124,94));b=full(p,(104,72,49))*(1+.16*R0)[...,None];b=mix(b,.5*step(G3+.5*R0,.2,1.7),(150,100,56));b=mix(b,.5*step(-G2+.4*G3,.3,1.7),(56,42,34));lip=sat(cv.GaussianBlur(gone,(0,0),max(1.,1.8*p.s))*1.7)*(1-gone);c=mix(c,.4*lip,(110,88,68));h=h+.04*lip
 c=c*(1-gone)[...,None]+b*gone[...,None];r=r*(1-gone)+.82*gone;h=h*(1-gone)+(.47+.05*R0)*gone;m=m*(1-gone)
 # oil thrown outward from the boss
 ray=.7*flat(33,a*2.2,R*.09,8)+.5*flat(34,a*6.,R*.09,8)+.35*G2+.3*G3;k=step(ray+1.6*np.exp(-np.maximum(R-56,0)/60)-.0035*R,.5,2.6)*step(R,50,60);c=mix(c,.42*k,(76,68,58));r=r-.10*k;k=ga(R-58,7);c=mix(c,.6*k,(46,40,35))
 t=step(p.S('Scratches003',i=5,k=1.8),.45,.95)*step(G1,-.2,1.4)*(1-gone);c=mix(c,.35*t,(198,196,188));r=r+.06*t
 c,r,m,h,s=dirt(p,q,c,sat(r),sat(m),h,s,grime=(58,48,39),dust=(150,140,124))
 if 'boss' not in p.key:k=step(-R,-53.,-51.);c=mix(c,k,(132,133,128));c=mix(c,k*np.maximum(step(-R,-20,-18),ga(R-51,3)),(66,60,54))
 return c,r,m,h,s
def steel(p,w):
 R0=scan(p,3.,3);c=full(p,(112,98,84))*(1+.12*R0)[...,None];r=.62+.05*R0;m=np.full(p.shape,.45,'f');h=.5+.05*R0;s=p.slope('Rust004',3.5,18.,3)
 if w:G=flat(6,p.x+p.y,p.z,9);c=mix(c,.55*step(G+.5*R0,.0,1.7),(148,96,54));c=mix(c,.4*step(-G,.3,1.7),(54,44,38));c=mix(c,.4*p.crest,(176,166,152));m=m*(1-.5*step(G,.0,1.6));return dirt(p,soil(p),c,sat(r),sat(m),h,s,grime=(48,38,31),dust=(140,124,106))
 return c,sat(r),m,h,s
if __name__=='__main__':run(globals())
