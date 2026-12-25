"""Old outdoor steel stair in the tones of the old model's two textures: rim, sides, pipes in worn grayish brown steel (old average 109,100,84) with gray rubbed places, soft rust and dark scale; tread panels in gray to red-brown raised-pattern plate (old average 100,94,88), some treads browner than others. The raised pattern and the weld beads are relief, not geometry. No marks. See guide/paint.md."""
from painter import *
from math import cos,sin,atan,pi
def full(p,c):return np.broadcast_to(np.array(c,'f'),(*p.shape,3)).copy()
def soft(seed,u,v):
 "Soft random field, u and v already divided by the size wanted."
 t=np.random.default_rng(seed).standard_normal((512,512),dtype='f');t=cv.GaussianBlur(np.pad(t,8,'wrap'),(0,0),1.1)[8:-8,8:-8];t=np.pad(t/t.std(),(0,1),'wrap');return cv.remap(t,np.float32((u*2+256)%512),np.float32((v*2+256)%512),cv.INTER_LINEAR)
CS,SN=cos(atan(5865/10123.)),sin(atan(5865/10123.))
def axes(p,slant):
 "Real place and facing; for the long bars turned so that the first axis runs up the flight."
 if not slant:return (p.x,p.y,p.z),np.abs(p.N)**2
 return (p.x*CS+p.z*SN,p.y,-p.x*SN+p.z*CS),np.abs(np.stack([p.N[...,0]*CS+p.N[...,2]*SN,p.N[...,1],-p.N[...,0]*SN+p.N[...,2]*CS],-1))**2
def grain(C,k,seed,a,long=1.):
 "Laid out by real position; long stretches it along the first axis."
 o=np.zeros(C[0].shape,'f');X,Y,Z=C[0]/long,C[1],C[2]
 for ax,(u,v) in enumerate(((Y,Z),(X,Z),(X,Y))):o+=k[...,ax]*soft(seed+1000*ax,u/a,v/a)
 return o/np.sqrt((k**2).sum(-1)+1e-6)
def folds(p,H):
 "Relief of a height field in millimetres."
 gy,gx=np.gradient(cv.GaussianBlur(H.astype('f'),(0,0),.6));return np.stack([-gx,gy],-1)*p.s
def lines(p):
 "Faint rolling and drawing lines along the long side of a piece."
 a,b=(p.v,p.u) if np.ptp(p.v)<np.ptp(p.u) else (p.u,p.v);return .8*soft(91,a/2.1,b/520.)+.6*soft(92,a/4.3,b/800.)
def steel(p,slant=False,long=1.,rusty=0.,gray=0.):
 "Smooth worn steel, gray with a thin tan film. The relief comes from faint rolling lines and from small crisp rust chips in loose groups; all-over grain or waves read as cork and stone. Gives color, roughness, metal, height (mm), slope, fields."
 C,k=axes(p,slant);G=[grain(C,k,3+i,m,long if m>30 else 1.) for i,m in enumerate((420,130,42,14,5.))];F=grain(C,k,11,2.6);L=lines(p)
 c=full(p,(119,110,93))*(1+.022*G[0]+.018*G[1]+.005*L+.008*F)[...,None];c=mix(c,sat(.08+.2*gray),(138,138,132));r=.43+.022*G[0]+.034*G[1]+.012*L+.008*F;m=np.zeros(p.shape,'f')+.40
 q=.42*G[1]+.55*G[2]+.45*G[3]+.62*G[4]+.40*F+.5*rusty;film=step(q,.2,2.0);c=mix(c,.30*film,(116,90,66));r=r+.08*film;m=m-.10*film # thin film round the chips
 f=grain(C,k,12,1.7);s=step(q,1.22,1.38);c=mix(c,.70*s,(82,63,46));c=c*(1+.08*s*F)[...,None];r=r+.24*s;m=m-.26*s # rust chips
 H=.028*L*(1-s)-.42*s+.17*s*F+.13*s*f;return c,r,m,H,np.zeros((*p.shape,2),'f'),G,F,C
def done(p,w,c,r,m,H,s,g=.4,d=.18):
 s=np.clip(s+folds(p,H),-1.3,1.3);h=.5+.03*np.clip(H,-6,6)
 if not w:return c,sat(r),sat(m),h,s
 q=soil(p);q.grime=g*q.grime;q.dust=d*q.dust*(p.N[...,2]>.3);return dirt(p,q,c,sat(np.clip(r,.36,.95)),sat(m),h,s,grime=(62,54,44),dust=(136,127,112))
def edge(p,w,c,r,m,G,k=.5):
 "Corners rubbed to gray metal."
 if not w:return c,r,m
 e=k*step(p.crest+.12*G[3]+.1*G[4],.45,1.1);return mix(c,e,(148,145,134)),r-.18*e,m+.25*e
def bead(d,along_,wide):
 "Hand laid weld: d is the distance from its middle line."
 t=np.clip(1-(d/(wide*(1+.12*soft(77,along_/17,along_*0))))**2,0,1);return t,t**.6*(1+.13*np.sin(along_/1.7+1.5*soft(78,along_/23,along_*0)))
def pattern(u,v,pitch=39.,l=17.5,b=4.9):
 "Raised lenses, every second one turned by 90 degrees: height 0 to 1."
 a=(u+v)/np.sqrt(2.);q=(v-u)/np.sqrt(2.);o=np.zeros(u.shape,'f');h=pitch/np.sqrt(2.)
 for f in(0,1):
  x,y=(u/pitch+.5*f),(v/pitch+.5*f);x=(x-np.round(x))*pitch;y=(y-np.round(y))*pitch;s=(x+y)/np.sqrt(2.) if f else (x-y)/np.sqrt(2.);t=(x-y)/np.sqrt(2.) if f else (x+y)/np.sqrt(2.)
  e=b*(1-(s/l)**2)-np.abs(t);o=np.maximum(o,np.clip(e/2.4,0,1)*(np.abs(s)<l))
 return o*(2-o)
TINT={'a':(-1.,.6),'b':(.8,-.2),'c':(-.7,.4),'d':(.25,.0),'p':(.6,-.1),'q':(-.9,.5),'r':(-.4,.3)} # rusty, gray
def tread(p,w):
 v_=p.key.split('/')[0][-1];ru,gr=TINT[v_];c,r,m,H,s,G,F,C=steel(p,rusty=.3*ru,gray=.3*gr);x=p.v-34.4;y=p.u-736.6
 i=np.minimum(np.minimum(x-67,337.5-x),669.5-np.abs(y));wob=.9*soft(31,p.u/60,p.v/60);on=step(i,-.5,.8)
 # the pattern plate, welded into the rim
 P=pattern(p.u,x)*step(i,5.,8.);low=1-P;t=.55*G[0]+.6*G[1]+.35*G[2]
 e=full(p,(115,113,106))*(1+.05*G[0]+.05*G[1]+.03*G[3]+.03*F)[...,None];k=sat(.42+.55*ru+.22*t);e=mix(e,.74*k,(112,89,77));e=mix(e,.35*step(t+.5*G[3]-ru,.6,1.8),(134,133,126))
 e=mix(e,.30*low*step(.5*G[2]+.6*G[3]+.4*F-.2*G[1]+.5*ru,-.2,1.7),(96,74,58));dk=step(-.45*G[0]-.75*G[1]-.45*G[2]-.25*G[3],.7,2.3);e=mix(e,.44*dk,(74,70,65))
 walk=np.exp(-(y/430.)**2)*np.exp(-((x-150)/150.)**2) if w else 0*x;top=P**2*(.45+.55*walk)*step(.4*G[2]+.4*G[3]+.6,-.6,.9);e=mix(e,.62*top,(156,153,145));foot=np.clip(4*P*low,0,1)*(1-P);e=mix(e,.22*foot,(64,56,47))
 c=c*(1-on)[...,None]+e*on[...,None];r=r*(1-on)+(.63+.06*G[1]+.05*G[2]+.04*G[3]+.09*k-.08*dk-.22*top)*on;m=m*(1-on)+(.24-.10*k+.32*top)*on;s=s*(1-.35*on)[...,None];H=H*(1-.3*on)+1.7*P*on
 al=np.where(np.abs(669.5-np.abs(y))<np.minimum(np.abs(x-67),np.abs(337.5-x)),p.v,p.u);b,bh=bead(i+wob,al,4.6);c=mix(c,.55*b,(98,86,70));c=mix(c,.25*np.exp(-(np.abs(i)/14.)**2)*(1-b),(92,76,58));H=H*(1-b)+1.3*bh;m=m*(1-.3*b)
 if w:
  p.ao=np.maximum(p.ao,.4);z=np.exp(-((x-6)/9.)**2)*np.exp(-(y/470.)**4)*step(.4*G[2]+.4*G[3]+.8,-.3,1.);c=mix(c,.55*z,(150,147,137));r=r-.18*z;m=m+.25*z # nose polished by shoes
  z=np.exp(-np.clip(337.5-x,0,None)/34.)*on*step(.5*G[2]+.5*G[3]+.9,-.2,1.6)*low;c=mix(c,.36*z,(74,64,52));r=r+.08*z # dirt at the back
 c,r,m=edge(p,w,c,r,m,G,.35);return done(p,w,c,r,m,H,s,.45,.25)
def rim(p,w):
 c,r,m,H,s,G,F,C=steel(p,rusty=.15)
 if w:p.ao=np.maximum(p.ao,.4)
 c,r,m=edge(p,w,c,r,m,G);return done(p,w,c,r,m,H,s)
def under(p,w):
 "Smooth back of the plate, browner, never walked on."
 ru,gr=TINT[p.key.split('/')[0][-1]];c,r,m,H,s,G,F,C=steel(p,rusty=.35*ru,gray=1.3+gr);c=c*np.array((.92,.915,.92),'f');r=r+.04
 if w:p.ao=np.maximum(p.ao,.5)
 return done(p,w,c,r,m,H,s,.4,0.)
def side(p,w):
 c,r,m,H,s,G,F,C=steel(p,True,3.)
 if w:
  p.ao=np.maximum(p.ao,.42);c,r,m=edge(p,w,c,r,m,G,.55);web=step(np.abs(p.N[...,1]),.8,.95);h=(p.z-(p.x+4954)*5865/10123.)*CS;k=web*step(h+2*G[2]+3*G[4],30,8);c=mix(c,.34*k,(92,68,48));r=r+.08*k # wet lower corner rusts first
  t=soft(81,p.x/9.,p.z/170.);c=mix(c,.12*web*step(t,1.2,2.6),(112,78,50))
 return done(p,w,c,r,m,H,s)
def clip(p,w):
 c,r,m,H,s,G,F,C=steel(p,rusty=.35)
 if w:p.ao=np.maximum(p.ao,.45);c,r,m=edge(p,w,c,r,m,G)
 return done(p,w,c,r,m,H,s)
def bolt(p,w):
 c,r,m,H,s,G,F,C=steel(p,rusty=.5,gray=-.3);c=mix(c,.35,(78,64,50))
 if w:p.ao=np.maximum(p.ao,.45);c,r,m=edge(p,w,c,r,m,G,.6)
 return done(p,w,c,r,m,H,s,.5,.1)
def base(p,w):return clip(p,w)
def weld_heat(p,c,r,H,d,al,wide,F):
 "Bead and the rusty ring beside it."
 b,bh=bead(d,al,wide);c=mix(c,.34*np.exp(-(np.maximum(np.abs(d)-wide,0)/16.)**2),(104,74,50));c=mix(c,.5*b,(94,82,66));return c,r+.05*b,H*(1-b)+1.5*bh
def post(p,w):
 c,r,m,H,s,G,F,C=steel(p,rusty=.05);al=p.u;c,r,H=weld_heat(p,c,r,H,p.v-7.,al,5.5,F);zr=1285.5+(p.x+5169)*5990/10338.;d=(zr-p.z)*CS-28.;c,r,H=weld_heat(p,c,r,H,d-1.,al,5.,F)
 if w:p.ao=np.maximum(p.ao,.5);k=np.exp(-np.clip(p.v-10,0,None)/60.)*sat(.85+.15*G[4]);c=mix(c,.38*k,(100,72,48));r=r+.06*k
 return done(p,w,c,r,m,H,s)
PX=(-4884.,-3675.5,-2468.,-1260.,-52.,1186.,2424.,3662.,4809.)
def rail(p,w):
 c,r,m,H,s,G,F,C=steel(p,True,3.,rusty=-.1-1.9*step(p.N[...,2],.1,.7));y0=-716. if p.key.startswith('rail0') else 714.;d=np.min([np.hypot(p.x-x,p.y-y0) for x in PX],0)-19.;lowr=step(-p.N[...,2],-.15,.2);k=np.where(lowr>0,d,99.);c0,r0,H0=c,r,H;c,r,H=weld_heat(p,c,r,H,k-1.,p.u+p.v,5.,F)
 for a,b in((0,1),):c=c0*(1-lowr)[...,None]+c*lowr[...,None];r=r0*(1-lowr)+r*lowr;H=H0*(1-lowr)+H*lowr
 if w:
  p.ao=np.maximum(p.ao,.5);t=step(p.N[...,2],.2,.85)*sat(.92+.05*G[0]+.04*G[4]);c=mix(c,.55*t,(142,137,125));r=r-.09*t;m=m+.24*t;H=H*(1-.45*t);s=s*(1-.6*t)[...,None] # smooth where hands slide
 return done(p,w,c,r,m,H,s,.5,.15)
if __name__=='__main__':run(globals())
