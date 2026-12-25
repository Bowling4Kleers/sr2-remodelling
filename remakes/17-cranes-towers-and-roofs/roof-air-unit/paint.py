"""Old painted sheet metal in the old model's gray green (light parts 112,114,104, mean near 80), dirt running down from every joint, dull red brown rust at lower edges, screws and folds. Curb brown gray (80,77,73), duct plain zinc (123), doors cream (151,148,140) with a black bolt in a yellow triangle as on the old one, field dark fins under light bars. Everything laid out in place, so streaks run on from panel to panel. No words. See guide/paint.md."""
from painter import *
ga=lambda a,b:np.exp(-(a/b)**2)
def full(p,c):return np.broadcast_to(np.array(c,'f'),(*p.shape,3)).copy()
@lru_cache(None)
def tile(seed):t=np.random.default_rng(seed).standard_normal((512,512),dtype='f');t=cv.GaussianBlur(np.pad(t,8,'wrap'),(0,0),1.1)[8:-8,8:-8];return np.pad(t/t.std(),(0,1),'wrap')
def soft(seed,u,v):return cv.remap(tile(seed),np.float32((u*2+256)%512),np.float32((v*2+256)%512),cv.INTER_LINEAR)
def grain(p,seed,mm,up=1.):
 nx,ny,nz=[np.abs(p.N[...,k]) for k in range(3)];return nx*soft(seed,p.y/mm,p.z/mm/up)+ny*soft(seed+500,p.x/mm,p.z/mm/up)+nz*soft(seed+900,p.x/mm,p.y/mm)
def folds(p,H):gy,gx=np.gradient(cv.GaussianBlur(H.astype('f'),(0,0),.6));return np.stack([-gx,gy],-1)*p.s
def end(p,c,r,m,h,s,dust=.3,ao=.42,grime=(46,45,40)):
 p.ao=np.maximum(p.ao,ao);q=soil(p);q.dust=dust*q.dust;q.grime=.75*q.grime;return dirt(p,q,c,sat(np.clip(r,.25,.95)),sat(m),h,s,grime=grime,dust=(128,126,116))
FOOT=((1719,1062),(3018,1678)) # lower edges where water hangs
def below(p):
 "1 right under the roof edge and the hood's top, fading out over about 700 mm."
 z=np.where(p.x>1725,np.where(p.x>2354,2627,1678),2655);z=np.where((p.y<-3475)&(p.x<-640)&(p.x>-2320),2464,z);return np.clip((z-p.z)/900,0,1)
def rust(c,r,m,G,F,e):
 b=.50*G[0]+.55*G[1]+.50*G[2]+.25*G[3]+e;st=step(b,1.0,2.6);y=b+.5*F[0]+.55*F[1];k=step(y,2.1,2.9);c=mix(c,.42*st,(100,84,70))
 q=np.broadcast_to(np.array((82,59,50),'f'),c.shape)*(1+.10*F[1]+.08*F[0])[...,None];q=mix(q,.4*step(F[0]+.5*F[1],.4,1.8),(98,70,56));q=mix(q,.5*step(-F[0]-.6*F[1],.4,1.8),(58,44,38));k=k*(.65+.35*step(b,1.8,2.8));c=c*(1-k)[...,None]+q*k[...,None];return c,r+.08*st+.20*k,m*(1-k),k
def painted(p,w,base=(114,113,107),e=0.,wash=1.,H0=0.,tone=0.):
 G=[grain(p,i,g) for i,g in((1,900),(2,240),(3,70),(4,22))];wall=np.sqrt(np.maximum(0,1-p.N[...,2]**2))
 c=full(p,base)*(1+.035*G[0]+.035*G[1]+.02*G[2]+tone)[...,None];r=.60+.05*G[1]+.045*G[2]+.03*G[3];m=np.zeros(p.shape,'f');H=H0+1.1*G[1]+.35*G[2]+.10*G[3]
 if not w:return c,r,m,.5+.02*G[2],folds(p,H)
 run=(.75*grain(p,5,75.,14.)+.55*grain(p,6,26.,16.))*wall;d=below(p);old=wash*wall
 c=mix(c,.52*old*step(run+.5*G[1]-1.1*d,.0,1.9),(60,58,53));c=mix(c,.26*old*step(-run+.4*G[1],.7,2.2),(143,142,135));c=mix(c,.34*old*np.exp(-d*9)*step(run+1.,0,1.6),(52,50,45))
 up=1-wall;pud=step(G[0]+.5*G[1]+.12*G[2],.35,.75);rim=ga(G[0]+.5*G[1]+.12*G[2]-.45,.10);c=mix(c,.22*up*pud,(86,85,76));c=mix(c,.22*up*rim,(136,134,127));c=mix(c,.20*up*step(-G[0]+G[2],.6,2.),(138,137,130));r=r-.08*up*pud+.05*step(np.abs(run),.5,2.)
 big=step(grain(p,12,1500.)+.35*G[1]+.12*G[2]+.05*G[3],.75,1.05);c=mix(c,(.34*up+.16*wall)*big,(97,76,70)) # wide dull red stains as on the old unit
 c,r,m,k=rust(c,r,m,G,(grain(p,8,12.),grain(p,9,6.)),e+.25*up+.5*sat(p.crest)+.55*sat(p.crease)-.1);return end(p,c,r,m,.5+.02*G[2],folds(p,H-.5*k))
def lows(p,z,d):return np.exp(-np.maximum(p.z-z,0)/d)
def sheet_(p,w):
 e=.9*lows(p,1075,60)+.35*lows(p,1075,260);hd=p.x>1725;e=np.where(hd,np.where(p.x>2360,.9*lows(p,1690,50)+.3*lows(p,1690,260),.9*lows(p,1040,40)),e);box_=(p.y<-3475)&(p.x>-2320)&(p.x<-640);e=np.where(box_,.8*lows(p,1170,50)+.3*lows(p,1170,240),e)
 # soot fans under the three louvers
 s=0*p.z
 for on,a,l,h,z0 in((p.x>2360,p.y,-1615,470,1930),(p.x>2360,p.y,1882,620,1930),(box_,p.x,-1486,350,1590)):s=np.maximum(s,on*step(z0-p.z,-10,60)*np.exp(-np.maximum(z0-p.z,0)/230.)*ga(a-l,h*(1+.0006*np.maximum(z0-p.z,0))))
 c,r,m,h,sl=painted(p,w,e=e)
 if w:s=s*(.75+.25*grain(p,41,60.,8.));c=mix(c,.5*sat(s),(50,49,44))
 return c,r,m,h,sl
def roof(p,w):
 x=np.minimum(np.abs(p.x+1153),9e3);seam=np.min([np.where(p.y<1100,x,9e3),np.where(p.x>-1150,np.abs(p.y-878),9e3),np.where(p.x<-1150,np.abs(p.y+1186),9e3),np.where(p.x>-1150,np.abs(p.y-3400),9e3)],0);top=p.N[...,2]>.7
 c,r,m,h,s=painted(p,w,base=(115,114,108),e=.12+.5*np.exp(-np.maximum(seam-28,0)/45.)*top+.3*np.exp(-np.maximum(seam-28,0)/200.)*top)
 if w:g=step(66+9*grain(p,44,40)-seam,0,10)*(seam>28)*top;c=mix(c,.45*g,(92,91,84));r=r+.08*g # sealant smeared along the seams
 return c,r,m,h,s
def post(p,w):return painted(p,w,base=(106,105,99),e=.35)
def trim(p,w):return painted(p,w,base=(112,111,105),e=.3)
def zinc(p,w,base=(136,136,137),e=0.,dull=0.):
 G=[grain(p,20+i,g) for i,g in enumerate((420,130,42,14))];c=full(p,base)*(1+.03*G[0]+.03*G[1]+.04*G[2]+.03*G[3])[...,None];r=.50+dull+.05*G[1]+.055*G[2]+.03*G[3];m=np.full(p.shape,.35,'f');H=.35*G[1]+.16*G[2]
 if not w:return c,r,m,.5+.02*G[2],folds(p,H)
 wall=np.sqrt(np.maximum(0,1-p.N[...,2]**2));run=(.75*grain(p,25,55.,14.)+.5*grain(p,26,20.,14.))*wall;c=mix(c,.36*step(run+.4*G[1],.2,2.),(84,85,84));lo=step(-p.N[...,2],-.1,.7);c=mix(c,.30*step(G[1]+.6*G[2]+lo,.7,2.),(164,164,158))
 c,r,m,k=rust(c,r,m,G,(grain(p,28,9.),grain(p,29,4.5)),e+.35*lo+.5*sat(p.crest)+.9*sat(p.crease)-.15);return end(p,c,r,m,.5+.02*G[2],folds(p,H-.4*k),.35)
def rail(p,w):return zinc(p,w,(112,112,108),.55+.4*lows(p,928,30),.06)
def under(p,w):return zinc(p,w,(92,92,88),.2,.12)
def hid(p,w):G=grain(p,60,300);return full(p,(66,64,60))*(1+.06*G)[...,None],.85+.02*G,0*G,.5+0*G,folds(p,.2*G)
def dark(p,w):
 G=grain(p,31,60);c=full(p,(27,26,24))*(1+.10*G)[...,None];return c,.85+.02*G,0*G,.5+0*G,folds(p,.05*G)
def plaster(p,w,base,low):
 G=[grain(p,50+i,g) for i,g in enumerate((600,170,55,18))];brush=soft(56,(p.x+p.y)/160,p.z/16);c=full(p,base)*(1+.05*G[0]+.05*G[1]+.035*G[2]+.03*G[3])[...,None];r=.84+.03*G[1]+.03*G[2]+.03*G[3];H=1.0*G[1]+.7*G[2]+.45*G[3]+.35*brush
 if not w:return c,r,0*r,.5+.02*G[2],folds(p,H)
 run=.75*grain(p,57,85.,13.)+.5*grain(p,58,28.,13.);c=mix(c,.42*step(run+.4*G[1]+.6*np.exp(-np.maximum(925-p.z,0)/160.),.2,2.1),(50,47,43));c=mix(c,.25*step(-run+.4*G[1],.8,2.2),(118,114,106));sp=step(1-(p.z+30*G[2]+18*G[3])/190,0,.5);c=mix(c,.42*sp,(48,44,39));cr=ga(np.abs(G[1]+.35*G[2]+.12*G[3])-0,.020)*step(G[0],.2,.9);c=mix(c,.18*cr,(48,44,40));H=H-.4*cr
 return end(p,c,r,0*r,.5+.02*G[2],folds(p,H),.3)
def curb(p,w):return plaster(p,w,(101,97,91),0)
def memb(p,w):return plaster(p,w,(84,82,78),1)
def fins(p,w):
 "Condenser: thin fins packed side by side, tubes showing through, flattened patches, lint in the corners."
 G=[grain(p,70+i,g) for i,g in enumerate((500,120,34,11))];f=np.cos(2*np.pi*p.x/18.);t=ga((p.y%76)-38,9.);flat=step(G[1]+.5*G[2],1.1,1.9);c=full(p,(47,49,50))*(1+.30*f*(1-.7*flat)+.08*G[1]+.05*G[3])[...,None];c=mix(c,.28*t*(1-flat),(84,72,60));c=mix(c,.40*flat,(98,99,97));r=.68+.07*G[1]+.05*G[2]-.08*flat;H=1.6*f*(1-.7*flat)+.6*t+.3*G[2]
 if not w:return c,r,.2+0*r,.5+.03*f,folds(p,H)
 ed=np.minimum(np.minimum(p.x+910,1476-p.x),np.minimum(p.y+3216,845-p.y));l=step(G[2]+.7*G[3]+1.6*np.exp(-np.maximum(ed,0)/110.),1.2,2.4);c=mix(c,.6*l,(84,76,62));r=r+.12*l;return end(p,c,r,.2*(1-l),.5+.03*f,folds(p,H*(1-.6*l)+1.5*l*G[3]),.35,.5)
def bar(p,w):
 G=[grain(p,80+i,g) for i,g in enumerate((300,70,20,8))];c=full(p,(158,158,152))*(1+.04*G[1]+.04*G[2])[...,None];r=.52+.05*G[1]+.05*G[2];m=np.full(p.shape,.25,'f');H=.12*G[2]
 if not w:return c,r,m,.5+.02*G[2],folds(p,H)
 c=mix(c,.35*step(G[1]+.6*G[2],.3,1.8),(108,104,95));c,r,m,k=rust(c,r,m,G,(grain(p,88,7.),grain(p,89,3.5)),.35);return end(p,c,r,m,.5+.02*G[2],folds(p,H-.3*k))
def mesh(p,w):
 "Wire mesh under the hood, about 45 mm wide openings, dark inside, dust hanging in it."
 a=45.;x=np.abs((p.x+a/2)%a-a/2);y=np.abs((p.y+a/2)%a-a/2);d=np.minimum(x,y);k=step(4.6-d,0,2.4);G=[grain(p,95+i,g) for i,g in enumerate((300,60,15))];c=mix(full(p,(23,23,21))*(1+.12*G[1])[...,None],k,(112,111,103));r=.86-.24*k+.04*G[1]+.03*G[2];H=3.2*k
 if w:c=mix(c,.45*step(G[1]+.6*G[2],.7,2.),(70,66,57))
 return c,sat(r),.25*k,.5+.05*k,folds(p,H)
def tri(x,y,s):
 "Signed distance to a triangle standing on its base, side s."
 h=s*.866;return np.maximum(-(y+h/3),np.maximum(.866*x+.5*y,-.866*x+.5*y)-h/3)
def door(p,w):
 "Cream leaf with a black edged yellow triangle and a bolt, faded; hand dirt at the latches."
 lf=p.N[...,0]<-.5;a=np.where(p.x<-2900,-(p.y+0)+757,421+0*p.x);a=np.where(p.x<-2900,757-p.y,-421-p.x);b=p.z-1123
 G=[grain(p,110+i,g) for i,g in enumerate((300,90,28,9))];c=full(p,(164,160,150))*(1+.03*G[1]+.02*G[2])[...,None];r=.56+.05*G[1]+.05*G[2]+.03*G[3];H=.5*G[1]+.15*G[2]
 fr=np.maximum(np.abs(p.N[...,0]),np.abs(p.N[...,1]))>.9;x,y=a-245,b-455;d=tri(x,y,150.);y_=step(4-d,0,2)*fr;ed=y_*step(d+13,0,2);z=np.zeros(p.shape,'f')
 q=np.array([(9,38),(-17,-2),(-2,-2),(-10,-36),(18,8),(3,8)],'f')-np.array((0,4),'f');ins=np.zeros(p.shape,bool)
 for i in range(6):
  (x1,y1),(x2,y2)=q[i],q[i-1];ins^=((y1>y)!=(y2>y))&(x<(x2-x1)*(y-y1)/(y2-y1+1e-9)+x1)
 fade=.82+.08*G[2];c=mix(c,y_*fade,(172,140,58));c=mix(c,np.maximum(ed,ins*y_)*fade,(46,43,38));r=r-.06*y_
 if not w:return c,r,z,.5+.02*G[2],folds(p,H)
 run=.75*grain(p,115,50.,14.)+.5*grain(p,116,18.,14.);c=mix(c,.36*step(run+.4*G[1],.3,2.),(104,99,86));hand=np.maximum(ga(np.hypot(a-425,b-190),75),ga(np.hypot(a-425,b-640),75));c=mix(c,.42*hand*step(G[2]+.5*G[3],-1.,1.2),(92,86,74))
 c,r,m,k=rust(c,r,z,G,(grain(p,118,8.),grain(p,119,4.)),1.0*np.exp(-np.maximum(b,0)/45.)+.8*np.exp(-np.hypot(a,b-190)/55.)+.8*np.exp(-np.hypot(a,b-640)/55.)-.25);return end(p,c,r,m,.5+.02*G[2],folds(p,H-.4*k),.25)
def screw(p,w):
 G=[grain(p,130+i,g) for i,g in enumerate((30,9,4))];c=full(p,(104,92,80))*(1+.08*G[0]+.06*G[1])[...,None];c=mix(c,.6*step(G[0]+.5*G[1],-.4,1.2),(86,60,46));r=.70+.05*G[0]+.04*G[1];return end(p,c,r,.2+0*r,.5+.02*G[1],folds(p,.1*G[1]),.3,.5)
K=dict(globals());K['sheet']=sheet_
if __name__=='__main__':run(K)
