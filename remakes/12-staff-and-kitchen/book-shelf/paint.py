"""Warm orange brown cherry stain under old satin lacquer, tones measured from the old model's wood. Paler where hands, books and feet rub, dark in corners and lines; bare brown boards behind and below. Quiet wear, no marks, no lettering. See guide/paint.md."""
from painter import *
ga=lambda a,b:np.exp(-(a/b)**2)
T_=np.radians(28.25);CT,ST=np.cos(T_),np.sin(T_)
def full(p,c):return np.broadcast_to(np.array(c,'f'),(*p.shape,3)).copy()
def soft(seed,a,b):
 "Soft random field, a and b already divided by the size wanted."
 t=cv.GaussianBlur(np.random.default_rng(seed).standard_normal((512,512),dtype='f'),(0,0),1.1);t/=t.std();return cv.remap(t,np.float32((a*2+256)%510),np.float32((b*2+256)%510),cv.INTER_LINEAR)
def straight(p):
 "Places and directions in the bookcase's own frame: x along the front, y toward the reader."
 if getattr(p,'done',0):return p
 x,y=p.x*CT-p.y*ST,p.x*ST+p.y*CT;N=p.N.copy();N[...,0],N[...,1]=p.N[...,0]*CT-p.N[...,1]*ST,p.N[...,0]*ST+p.N[...,1]*CT;p.x,p.y,p.N=x,y,N;p.done=1;return p
def grain(p,seed,mm):
 o=np.zeros(p.shape,'f')
 for ax in range(3):a,b=[(p.y,p.z),(p.x,p.z),(p.x,p.y)][ax];o+=np.abs(p.N[...,ax])*soft(seed,a/mm,b/mm)
 return o
def folds(p,H):
 "Relief of a height field in millimetres."
 gy,gx=np.gradient(cv.GaussianBlur(H.astype('f'),(0,0),.7));return np.stack([-gx,gy],-1)*p.s
def wood(p,w,way,sd=0,tone=(127,78,52),wear=1.,extra=None,lack=1.):
 "way: axis the grain runs along. extra(p) gives (dark lines 0..1, relief in mm, more rubbing)."
 X,Y,Z=[np.abs(p.N[...,i]) for i in range(3)];q=[p.x,p.y,p.z];l=q[way];o=[i for i in range(3) if i!=way];b=np.where(np.abs(p.N[...,o[0]])>np.abs(p.N[...,o[1]]),q[o[1]],q[o[0]]);end=step(np.abs(p.N[...,way]),.7,.9)
 l=np.where(end>.5,q[o[0]],l);b=np.where(end>.5,q[o[1]],b);k=1-.92*end # end grain shows no long lines
 b=b+16*soft(11+sd,l/700,b/240)+4*soft(12+sd,l/190,b/70)
 f1=soft(13+sd,l/(1100*k+20),b/26);f2=soft(14+sd,l/(520*k+10),b/8.5);f3=soft(15+sd,l/(190*k+5),b/3.2);cl=soft(16+sd,l/430,b/130);fl=soft(17+sd,l/60,b/170)
 pore=step(soft(18+sd,l/(24*k+2),b/1.7),1.25,2.2)
 t=sat(.52+.10*f1+.072*f2+.05*f3+.10*cl+.05*fl);T=np.array(tone,'f');c=(T*np.array([.70,.64,.60],'f'))*(1-t)[...,None]+(T*np.array([1.27,1.33,1.38],'f'))*t[...,None];c=mix(c,.34*pore,T*.45)
 a=n(p.S('SurfaceImperfections008',k=2.,i=4));r=.43+.022*a+.02*f2+.05*pore;m=np.zeros(p.shape,'f');H=.19*f3+.13*f2-.36*pore;ln,re,rub=extra(p) if extra else (0*l,0*l,0*l);h=.5-.1*ln;s=folds(p,H*lack+re)+p.slope('Plastic004',2.2,13.,5);c=mix(c,.72*ln,(44,25,16));r=r+.1*ln
 if not w:return c,r,m,h,s
 p.ao=np.maximum(p.ao,.5);G=[grain(p,31+i,g) for i,g in enumerate((420,120,34,11,4.))]
 c=c*(1+.035*G[0]+.02*G[1])[...,None];r=r+.03*G[1]+.015*G[2]
 e=1.25*p.crest+.40*G[2]+.34*G[3]+.2*G[4]+.25*G[1]+rub;g1=step(e,.95,2.1)*wear*(.35+.65*step(p.crest+.6*sat(rub),.05,.4));c=mix(c,.42*g1,(166,114,78));r=r+.12*g1
 g2=step(e,1.85,2.0)*wear*step(p.crest+.35*sat(rub),.12,.4);c=mix(c,.75*g2,(168,126,92));r=r+.12*g2;s=s+folds(p,-.25*g2) # lacquer gone, dry pale wood
 z=step(p.S('Scratches002',k=2.,i=6),.42,.92)*step(G[1]+.5*G[2],.0,1.5)*wear;c=mix(c,.26*z,(170,120,86));r=r+.05*z
 d=step(soft(41+sd,l/19,b/6)+.5*G[3],2.5,3.0)*(1-end)*wear;c=mix(c,.22*d,(78,45,29));s=s+folds(p,-.4*d) # pressed marks
 q_=soil(p);q_.dust=.55*q_.dust;q_.grime=q_.grime*.8;return dirt(p,q_,c,sat(np.clip(r,.3,.95)),m,h,s,grime=(40,25,17),dust=(140,122,106))
def side(p,w):
 straight(p)
 def x(p):
  inn=step(-p.N[...,0]*np.sign(p.x),.7,.9)*(p.y>-150);k=0*p.x
  for Y in(-95.,150.):zz=(p.z-335+16)%32-16;k=np.maximum(k,step(-np.hypot(p.y-Y,zz),-3.4,-2.6)*(p.z>330)*(p.z<1745))
  k=k*inn;d=np.abs(p.x)>915;sp=(p.x>0)*d*(p.z<370)*step(-np.abs(p.y+318+7*soft(77,p.z/70,p.z*0)),-1.3*np.clip((370-p.z)/270,0,1)-.01,0);fr=step(p.N[...,1],.6,.9)
  return np.maximum(k,.9*sp),-1.4*k-.8*sp,.55*fr*ga(p.z-1150,260)+.6*np.exp(-np.maximum(p.z-97,0)/45.)
 return wood(p,w,2,100 if p.key.startswith('side1') else 0,(131,81,54) if p.key.startswith('side1') else (125,77,51),extra=x)
def top(p,w):
 straight(p);o=wood(p,w,0,200,(130,81,55),extra=lambda p:(.7*ga(p.z-1910.,1.2)*(np.abs(p.N[...,2])<.4),-.5*ga(p.z-1910.,1.3)*(np.abs(p.N[...,2])<.4),.4*ga(p.x,300)*step(p.y,250,275)))
 if not w:return o
 c,r,m,h,s=o;up=step(p.N[...,2],.7,.9);G=grain(p,51,24)
 for X,Y,R_ in((520.,90.,41.),(571.,118.,41.)):d=np.hypot(p.x-X,p.y-Y);k=up*ga(d-R_,1.6)*step(G+.6,-.5,1.);c=mix(c,.26*k,(182,146,116));r=r+.12*k # cup rings
 k=up*step(-p.y,60,330)*step(grain(p,52,60)+1.3,-.4,1.8);c=mix(c,.22*k,(150,132,116));r=r+.16*k;return c,sat(r),m,h,s
def rail(p,w):
 straight(p);z0=97. if p.key.startswith('apron') else 213. if p.key.startswith('ledge') else 1798.;fr=(np.abs(p.N[...,2])<.5)*(p.y>250)
 def x(p):k=ga(p.z-z0-(9 if z0!=213 else 7),.9)*fr;j=ga(np.abs(p.x)-613.,.6)*fr*(z0!=97);return np.maximum(.85*k,.45*j),-.55*k-.12*j,(.35*ga(p.x,420)*(p.y>300)+(.25 if z0<300 else 0))*np.maximum(fr,p.y>250)
 return wood(p,w,0,300+int(z0)%50,(128,79,52),extra=x)
def shelf(p,w):
 straight(p);z0=555.;fr=step(p.N[...,1],.6,.9)
 def x(p):
  k=0*p.x
  for a in(6.,10.5,15.):k=np.maximum(k,ga(p.z-z0-a,.75)*fr)
  return .75*k,-.45*k,.4*fr*ga(p.x-160,480)+.45*step(p.y,150,210)*step(p.N[...,2],.6,.9)
 o=wood(p,w,0,400,(126,77,51),extra=x)
 if not w:return o
 c,r,m,h,s=o;k=step(p.N[...,2],.7,.9)*step(-p.y,-35,40)*step(grain(p,53,70)+1.2,-.4,1.8);c=mix(c,.20*k,(142,122,106));r=r+.14*k;return c,sat(r),m,h,s
def cap(p,w):
 straight(p);s_=-1. if p.x.mean()<0 else 1.
 def x(p):
  a=np.degrees(np.arctan2((p.y-275)/38.5,(p.x-s_*856.)/51.));w_=(np.abs(p.N[...,2])<.4)*step(p.z,1809,1812)*step(-p.z,-1891,-1888);u=(a-90+15)%30-15;k=np.clip(1-(u/9.5)**2,0,1)*(np.abs(a-90)<74)*w_;return .55*k**2,-3.2*np.sqrt(k),.2*(1-k)
 return wood(p,w,2,500,(126,77,51),extra=x)
def plinth(p,w):
 straight(p);k_=p.key.split('/')[1][0]
 def x(p):return 0*p.x,0*p.x,.3+.35*np.exp(-np.maximum(p.z,0)/18.)
 o=wood(p,w,0 if k_=='f' else 1,600,(142,88,58),wear=.9,extra=x)
 if not w:return o
 c,r,m,h,s=o;G=grain(p,54,40);k=step(-p.z+7*G,-29,-22)*(np.abs(p.N[...,2])<.5);c=mix(c,.22*k,(60,42,31));l=ga(p.z-25-7*G*.6,1.6)*(np.abs(p.N[...,2])<.5);c=mix(c,.25*l,(150,122,98));z=step(soft(55,(p.x+p.y)/90,p.z/12)+.5*G,1.5,2.1);c=mix(c,.4*z,(48,36,30));return c,sat(r+.1*k),m,h,s
P_=2*867./8
def boards(p):
 "Tongue boards: place across one board, its number, dark groove."
 i=np.floor((p.x+867)/P_);d=np.abs((p.x+867+P_/2)%P_-P_/2)*1.+(np.abs(p.x)>855)*99;return i,ga(d,1.5)+.0,d
def inner(p,w):
 straight(p);i,g,d=boards(p);f=(p.N[...,1]>.7)*(p.y<-155);g=g*f;x0,x1=p.x.copy(),None
 o=wood(p,w,2,700,(124,76,50),wear=.5,extra=lambda p:(.95*g,-2.2*g*f,0*p.x-1.));c,r,m,h,s=o;t=np.array([.02,-.05,.04,-.02,.06,-.04,.01,-.03],'f')[np.clip(i,0,7).astype(int)]*f;c=c*(1+t)[...,None]
 if w:
  for z0 in(287.,576.,981.,1390.):k=f*step(p.z-z0,0,4)*step(-(p.z-z0-210-18*soft(61,p.x/70,p.x*0)),-26,8);c=mix(c,.14*k,(70,42,28)) # darker where the books stood
 return c,r,m,h,s
def raw(p,w):
 "Bare softwood boards, never lacquered: greyed, dusty, nails with dark rings."
 straight(p);r_=(p.N[...,1]<-.7)*(np.abs(p.y+170)<4);i,g,d=boards(p);g=g*r_;way=2 if r_.any() else 0;nl=0*p.x;hd=0*p.x
 for z in(270.,565.,970.,1380.,1850.):
  for a in(-62.,62.):q=np.hypot((p.x+867)%P_-P_/2-a,p.z-z)*1.+99*(1-r_);nl=np.maximum(nl,ga(q,8.));hd=np.maximum(hd,step(-q,-3.6,-2.8))
 c,r,m,h,s=wood(p,w,way,800,(134,86,57),wear=.35,lack=1.3,extra=lambda p:(.95*g,-2.4*g+.5*hd,0*p.x-1.));t=np.array([-.05,.04,-.02,.07,-.07,.02,.05,-.03],'f')[np.clip(i,0,7).astype(int)]*r_;c=c*(1+t)[...,None];r=np.maximum(r,.68)
 c=mix(c,.4*nl*(1-hd),(56,38,28));c=mix(c,.85*hd,(70,64,60));m=m+.4*hd;r=r-.12*hd
 if w:G=grain(p,62,90);k=r_*step(-p.z+40*G,-260,-120);c=mix(c,.24*k,(62,46,36));l=r_*ga(p.z-190-40*G,7);c=mix(c,.2*l,(52,38,30));k=r_*step(p.z+70*G,1600,1880);c=mix(c,.2*k,(140,130,120))
 return c,sat(r),m,h,s
if __name__=='__main__':run(globals())
