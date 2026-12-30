"""Concrete wheel stop with old yellow paint: ragged lower border, bare chips, tire rub. See guide/paint.md."""
from painter import *
CH=[(0,-1040,60,20),(0,-420,42,11),(0,310,75,16),(0,760,36,12),(1,-770,48,10),(1,90,38,8),(1,1010,70,17),(2,-930,52,11),(2,-160,40,8),(2,560,64,13),(3,-600,70,15),(3,200,44,11),(3,1105,95,44),(3,-1090,46,15)] # the chips of shape.py
AT=[(-146,146),(-98,224),(98,224),(146,146)]
def full(p,c):return np.broadcast_to(np.array(c,'f'),(*p.shape,3)).copy()
def grain(p,seed,mm):
 "Soft random patches of about mm size, laid out by real position so they run on from piece to piece."
 g=np.random.default_rng(seed);o=np.zeros(p.shape,'f')
 for ax in range(3):
  t=cv.GaussianBlur(g.standard_normal((256,256),dtype='f'),(0,0),1.1);t/=t.std();a,b=[(p.y,p.z),(p.x,p.z),(p.x,p.y)][ax];o+=np.abs(p.N[...,ax])*cv.remap(t,np.float32((a/mm*2+130)%255),np.float32((b/mm*2+130)%255),cv.INTER_LINEAR)
 return o
_grain0=grain
def grain(p,seed,mm,*a):
 "The soft patches with finer and finer ones on top: a stain or a chip gets a broken edge like a real one."
 o=_grain0(p,seed,mm,*a);t=1.
 for i,(k,f) in enumerate(((.42,.45),(.17,.27),(.07,.16))):
  if mm*k*p.s>2.5:o=o+f*_grain0(p,seed+700+i,mm*k,*a);t+=f*f
 return o/t**.5
def concrete(p):
 a=n(p.S('Concrete047A','Color',2.2,3).mean(2) if p.S('Concrete047A','Color',2.2,3).ndim==3 else p.S('Concrete047A','Color',2.2,3));b=n(p.S('Concrete034','Color',1.6,4));G3=grain(p,8,9);G4=grain(p,9,3.4)
 c=full(p,(132,126,115))*(1+.13*a+.05*b)[...,None];st=step(.8*G4+.5*G3+.4*a,1.1,1.8);c=mix(c,.45*st,(164,157,146));dk=step(-.8*G4+.4*G3,1.2,1.9);c=mix(c,.5*dk,(74,69,61));return c,.88+.03*a,.40+.035*a+.05*st-.07*dk,p.slope('Concrete047A',2.2,20.,3)
def pits(p):
 "Air holes left by the steel form: 2 to 7 mm, most along the end edges and on the ends, as on the makers' photo."
 g=np.random.default_rng(77);o=np.zeros(p.shape,'f');R=[]
 for e in(-1,1):
  R+=[(e*(1156-abs(g.normal(0,16))),g.uniform(-92,92),225.) for _ in range(26)]+[(e*1160,g.uniform(-135,135),g.uniform(12,205)) for _ in range(26)]
 R+=[(g.uniform(-1100,1100),s*g.uniform(112,146),g.uniform(150,205)) for s in(-1,1) for _ in range(22)]
 for x,y,z in R:
  d=min(3.5,.9+g.gamma(2.,.55));k=(np.abs(p.x-x)<14)&(np.abs(p.y-y)<14)&(np.abs(p.z-z)<16)
  if k.any():u=np.sqrt((p.x[k]-x)**2+(p.y[k]-y)**2+(p.z[k]-z)**2*(.6 if abs(x)<1150 else 1.));o[k]=np.maximum(o[k],step(u,d+.6,d-.5))
 return o
def paint(p,w):
 cc,cr,ch,cs=concrete(p);a=n(p.S('Concrete034','Roughness',1.8,6));m=np.zeros(p.shape,'f');s=.35*cs;G1=grain(p,5,170);G2=grain(p,6,48);G3=grain(p,7,17);G4=grain(p,9,6)
 c=full(p,(200,160,62))*(1+.03*a)[...,None];r=.66+.04*a;h=np.full(p.shape,.55,'f')+.012*a
 if not w:return c,r,m,h,s
 p.ao=np.maximum(p.ao,.5);q=soil(p);side=1-sat(p.N[...,2]*1.6);yy=np.abs(p.y)
 c=mix(c,.55*step(.7*G1+.5*G2,.0,1.7),(212,182,104)) # sun bleached
 c=mix(c,.60*side*step(.7*G1+.55*G2+.3*G3,-.3,1.4),(166,118,30));c=mix(c,.45*side*step(-.8*G1+.5*G2+.3*G3,.3,1.7),(112,100,34)) # older ochre coat, green tint low down
 lo=80+26*G1+19*G2+11*G3+5*G4;lo=lo-30*step(np.abs(p.N[...,0]),.5,.8);bare=step(lo-p.z,-1.5,1.5)*step(p.N[...,2],.92,.8)
 top=step(.55*G1+.85*G2+.75*G3+.2*G4,2.55,2.7);chip=np.zeros(p.shape,'f')
 for e,x,hw,d in CH:chip=np.maximum(chip,sat(1.25-np.hypot((p.x-x)/hw,np.hypot(p.y-AT[e][0],p.z-AT[e][1])/(d*1.35+7)))) 
 chip=step(chip+.10*G3+.10*G4,.20,.32);wear=step(p.crest*1.1+.35*G2+.30*G3+.2*G4,1.2,1.5)
 b=np.maximum.reduce([bare,top,chip,wear]);b=np.maximum(b,step(p.N[...,2],-.5,-.8));pz=(1-p.on.astype('f')) if p.on.dtype!=bool else (~p.on).astype('f')
 soft=cv.GaussianBlur(b,(0,0),max(1.,2.4*p.s));edge=sat(soft*1.9)*(1-b);inn=sat((1-soft)*1.9)*b
 c=mix(c,.75*edge*sat(.7+.4*G4),(96,70,30));c=c*(1-.13*step(G4+.5*G3,1.0,2.0))[...,None]
 pit=pits(p);h=h-.16*pit;ch=ch-.16*pit;c=c*(1-.55*pit)[...,None];cc=cc*(1-.5*pit)[...,None] # air holes
 fresh=chip*step(G2+.4*G3,-.6,.8);cc=mix(cc,.35*fresh,(170,164,152));cc=mix(cc,.42*bare*step(50-p.z+12*G2,0,60),(66,59,50));cc=mix(cc,.45*inn,(62,54,44))
 c=c*(1-b)[...,None]+cc*b[...,None];r=r*(1-b)+cr*b;h=h*(1-b)+ch*b;s=s*(1-b)[...,None]+cs*b[...,None]
 tire=step(p.y,20,-60)*step(np.abs(grain(p,14,260)+.3*G1-.5),.55,.1)*step(.5*G3+.5*G4+.25*n(p.S('SurfaceImperfections008',k=3,i=4)),-.4,1.2);c=mix(c,.42*tire,(48,44,38));r=r-.12*tire # rubber on the car side
 hole=np.zeros(p.shape,'f')
 for x in(-932.,932.):
  R=np.hypot(p.x-x,p.y);hole=np.maximum(hole,step(p.z,60,200)*step(R,16,13));k=step(p.z,60,200)*np.exp(-((R-17)/6)**2)*sat(.7+.4*G4);c=mix(c,.75*k,(92,74,56));c=mix(c,.30*step(p.z,60,200)*np.exp(-(np.maximum(R-18,0)/18)**2)*sat(.6+.5*G3),(140,84,40))
 c=mix(c,.85*hole,(52,44,36));r=r+.1*hole
 return dirt(p,q,c,sat(np.clip(r,.4,.97)),m,h,s,grime=(62,54,42),dust=(150,138,116))
def rust(p,w):
 a=n(p.S('Rust004','Color',4.5,3));c=full(p,(104,68,46))*(1+.12*a)[...,None];r=.80+.05*a;m=np.zeros(p.shape,'f')+.1;h=.5+.04*a;s=p.slope('Rust004',4.5,20.,3)
 if not w:return c,r,m,h,s
 G=grain(p,8,5);F=grain(p,12,1.6);F2=grain(p,13,.7);c=mix(c,.6*step(G+.6*F,.1,1.5),(142,84,44));c=mix(c,.75*step(F+.7*F2,.4,1.0),(58,40,31));c=mix(c,.5*step(-F+.7*F2,.7,1.4),(172,116,72));h=h+.03*F+.02*F2 # scale rust, pitted;k=step(p.N[...,2],.8,1)*step(-G,.1,1.4);c=mix(c,.4*k,(96,88,80));r=r-.2*k
 return c,sat(r),m,h,s
if __name__=='__main__':run(globals())
