"""Garden wall: dark olive gray rubble stone in uneven courses, wide paler lime joints, darker under the cap and above the foot as in the old picture; gray cast concrete foot and cap with the marks of upright form boards. Everything repeats over the length of one piece, so neighbours run on. A little moss low down. No single marks: it stands 47 times. See guide/paint.md."""
from painter import *
L_,V_=3748.,3139. # the stone field: it repeats exactly every L_ along the wall, so pieces run on into each other
_r=np.random.default_rng(1532)
_W=[(int(k),float(m),float(f),float(a)) for k,m,f,a in zip(_r.integers(2,15,12),_r.uniform(-.006,.006,12),_r.uniform(0,6.283,12),_r.uniform(3,9,12))]
def bend(u,v):
 "The mason's uneven hand: courses wave and joints lean. Whole waves only along the wall."
 a=sum(q*np.sin(2*np.pi*k*u/L_+m*v+f) for k,m,f,q in _W[:6]);b=sum(q*np.sin(2*np.pi*k*u/L_+m*2.2*v+f) for k,m,f,q in _W[6:]);e=np.clip(np.minimum(v,V_-v)/160,0,1);return u+1.2*b,v+a*e
def stones():
 "Rows of stones: (left, right, low, high, corner radius, stands out mm, number)."
 r=np.random.default_rng(77);h=[]
 while sum(h)<V_-60:h.append(float(r.choice([95,125,160,200,240],p=[.14,.22,.28,.24,.12])*r.uniform(.92,1.08)))
 h=np.array(h)*V_/sum(h);z=np.concatenate([[0],h.cumsum()]);o=[]
 for i,t in enumerate(h):
  w=[];
  while sum(w)<L_-120:w.append(float(np.clip(t*r.choice([.75,1.15,1.7,2.4,3.1],p=[.16,.24,.27,.21,.12])*r.uniform(.9,1.1),90,620)))
  w=np.array(w)*L_/sum(w);x=np.concatenate([[0],w.cumsum()])+r.uniform(0,L_)
  for a,b in zip(x,x[1:]):
   if t>185 and b-a<330 and r.random()<.55:m=z[i]+t*r.uniform(.4,.62);o+=[(a,b,z[i],m),(a,b,m,z[i+1])]
   elif t>150 and r.random()<.16:m=a+(b-a)*r.uniform(.72,.84);q=z[i]+t*r.uniform(.4,.6);o+=[(a,m,z[i],z[i+1]),(m,b,z[i],q),(m,b,q,z[i+1])]
   else:o.append((a,b,z[i],z[i+1]))
 return [(a,b,c,d,float(min(b-a,d-c)*r.uniform(.08,.30)),float(r.uniform(4,24)),n) for n,(a,b,c,d) in enumerate(o)]
TH=28/3748;HL=1874.
def full(p,c):return np.broadcast_to(np.array(c,'f'),(*p.shape,3)).copy()
def own(p):
 "a along the wall as seen from its side, c out of its middle, z height."
 if not getattr(p,'done',0):
  al=-p.x*np.sin(TH)+p.y*np.cos(TH);c=p.x*np.cos(TH)+p.y*np.sin(TH);s=np.where(c<0,-1.,1.).astype('f');p.al,p.cs=al.astype('f'),c.astype('f');p.a,p.c=(al*s+HL).astype('f'),(c*s).astype('f')
  n=(p.N[...,0]*np.cos(TH)+p.N[...,1]*np.sin(TH))*s;p.out=n;p.top=p.N[...,2];p.done=1
 return p
@lru_cache(60)
def field(seed,w,h):t=np.random.default_rng(seed).standard_normal((h,w),dtype='f');t=cv.GaussianBlur(np.pad(t,8,'wrap'),(0,0),1.1)[8:-8,8:-8];return t/t.std()
def soft(seed,a,b,mm,mb=None):
 "Soft field with spots mm long along the wall and mb high; repeats after one wall piece."
 mb=mb or mm;w=int(np.clip(round(L_/mm*2),4,4096));h=int(np.clip(round(5000/mb*2),8,4096));w=min(w,4096);return cv.remap(field(seed,w,h),np.float32((a/L_*w)%w),np.float32((b/mb*2)%h),cv.INTER_LINEAR,borderMode=cv.BORDER_WRAP)
def folds(p,H):
 "Relief of a height field in millimetres."
 gy,gx=np.gradient(cv.GaussianBlur(H.astype('f'),(0,0),.6));return np.stack([-gx,gy],-1)*p.s
@lru_cache(1)
def cells():
 "Number of the stone and distance to its joint line, one point per mm, before bending."
 W,H=int(L_),int(V_)+1;N=np.zeros((H,W),'i4');E=np.zeros((H,W),'f');S=stones()
 for a,b,c,d,r,_,k in S:
  x=np.arange(int(np.ceil(a)),int(np.ceil(b)));y=np.arange(int(np.ceil(c)),min(H,int(np.ceil(d))));r=r+9;ax=np.minimum(x-a,b-x)[None];ay=np.minimum(y-c,d-y)[:,None];q=np.where((ax<r)&(ay<r),r-np.hypot(r-ax,r-ay),np.minimum(ax,ay));i=np.ix_(y,x%W);N[i]=k;E[i]=q
 return N,E,len(S)
def stone(p,w):
 own(p);a,v=p.a,p.z-600.;u_,v_=bend(a.astype('f8'),np.clip(v,0,V_).astype('f8'));N,E,n_=cells();X,Y=np.float32(u_%L_),np.float32(np.clip(v_,0,V_));k=cv.remap(N.astype('f'),X,Y,cv.INTER_NEAREST,borderMode=cv.BORDER_WRAP).astype(int)%n_;d=cv.remap(E,X,Y,cv.INTER_LINEAR,borderMode=cv.BORDER_WRAP)
 g=np.random.default_rng(5);lev=g.normal(0,1,n_).astype('f')[k];hue=g.random(n_).astype('f')[k];sh=(g.random(n_)*900).astype('f')[k]
 f=[soft(20+i,a,v+sh,m) for i,m in enumerate((95.,34.,12.,5.,2.4))];o=np.abs(soft(27,a,v+sh,90,20));split=np.maximum(0,1-o*2.1);pit=step(-f[2]-.6*f[3],1.6,2.5)
 e=d+2.6*f[1]+1.4*f[2]+.5*f[3];j=1-step(e,10.5,16.);edge=1-step(e,9,44)
 H=1.4*f[0]+1.1*f[1]+.8*np.abs(f[2])+.35*f[3]+.16*f[4]-1.2*split-1.5*pit;H=H*(1-j)-3.6*j-3.2*edge+j*(.5*f[2]+.3*f[3]+.18*f[4])
 c=full(p,(87,84,72))*(1+.11*lev+.06*f[0]+.05*f[1]+.045*f[2]+.05*f[3]+.035*f[4])[...,None];c=mix(c,.24*step(hue,.84,.86),(103,87,69));c=mix(c,.22*step(.20-hue,0,.02),(84,88,88));c=mix(c,.40*split,(60,57,49));c=mix(c,.45*pit,(40,38,34));c=mix(c,.25*step(f[3]+.7*f[4],1.4,2.2),(112,110,98))
 m=full(p,(146,142,128))*(1+.06*f[1]+.05*f[3]+.05*f[4])[...,None];c=c*(1-.9*j)[...,None]+m*(.9*j)[...,None];r=.78+.035*f[1]+.04*f[2]+.045*lev+.05*soft(46,a,v,420)+.07*j
 if not w:return c,sat(r),0*r,.5+.012*H,folds(p,H)
 lo,hi=sat(1-v/420.),sat(1-(V_-v)/330.);n1,n2=soft(40,a,v,420),soft(41,a,v,130)
 dk=.40*step(lo+.18*n1+.08*n2,.15,1.)+.34*step(hi+.16*n1+.08*n2,.1,1.)+.08*step(n1,.2,1.6);dr=step(soft(42,a,v,46,900)+.4*soft(43,a,v,17,500),.7,2.)*sat(1-(V_-v)/1500.);c=c*(1-dk-.16*dr)[...,None]
 ms=step(j*1.1+.5*n2+.5*f[2]+1.3*lo,1.75,2.7)*step(v,-5,20);c=mix(c,.42*ms,(50,58,34));pl=step(soft(44,a,v,210,150)+.4*f[1],1.0,2.3)*(1-lo);c=mix(c,.14*pl,(150,148,138));r=r+.03*ms
 return c,sat(r),0*r,.5+.012*H,folds(p,H)
def cast(p,w):
 own(p);a,z=p.a,p.z;end=(np.abs(p.out)<.5)&(np.abs(p.top)<.5);b=np.where(end,p.z,np.where(p.top>.7,p.cs+700,p.z));a=np.where(end,p.cs+HL,np.where(p.top>.7,p.al+HL,a));f=[soft(60+i,a,b,m) for i,m in enumerate((640.,210.,60.,18.,6.,2.6))]
 st=soft(70,a,b,14,520);s2=soft(71,a,b,5.,260);up=(p.top<.7)&~end;bd=L_/26;x=(a+.5*bd)%bd;ln=np.maximum(0,1-np.abs(x-bd/2)/1.8)*up;num=((a+.5*bd)//bd).astype(int)%26;tn=np.random.default_rng(9).normal(0,1,26).astype('f')[num]*up
 hol=step(.5*f[3]+f[4]+.7*f[5],2.5,3.2);H=.55*f[2]+.30*f[3]+.20*f[4]+.12*f[5]+.30*tn+.03*st*up-.7*ln-1.0*hol
 c=full(p,(126,126,123))*(1+.045*f[0]+.04*f[1]+.04*f[2]+.035*f[3]+.035*f[4]+.03*f[5]+.035*tn+(.018*st+.012*s2)*up)[...,None];c=c*(1-.16*ln)[...,None];c=mix(c,.4*hol,(80,79,76));r=.78+.04*f[0]+.045*f[1]+.045*f[2]+.03*f[3]+.02*tn
 if not w:return c,sat(r),0*r,.5+.02*H,folds(p,H)
 g=step(f[1]+.6*f[2],-.2,1.8);t=sat(p.top);c=mix(c,.42*t*step(f[0]+.8*f[1]+.5*f[2],-.6,1.6),(84,84,76));dr=step(soft(72,a,b,38,700)+.5*soft(73,a,b,13,400),.5,2.)*up;c=c*(1-.11*dr)[...,None]
 soil=step(1-z/170.+.25*f[1]+.15*f[2],.1,1.);c=mix(c,.55*soil*(z<700),(72,64,52));ms=step(f[1]+.7*f[2]+.6*sat(1-z/500.)+.5*t,1.3,2.6);c=mix(c,.30*ms,(70,76,54));wr=step(p.crest+.3*f[3],.3,.9);c=mix(c,.25*wr,(152,151,147));r=r+.05*soil
 return c,sat(r),0*r,.5+.02*H,folds(p,H)
if __name__=='__main__':run(globals())
