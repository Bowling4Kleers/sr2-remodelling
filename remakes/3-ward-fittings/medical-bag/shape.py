"""Ward: instrument tray wrapped in green cotton for the steam sterilizer, flap held by two strips of indicator tape. Millimetres, origin on the counter under the middle, long side along x, flap from -y.
Sizes from the game; folds after wrapped trays on a hospital shelf and a clinic's own wrapping steps."""
exec(compile((K/"steel_file.py").read_text(encoding="utf8"),"steel_file.py","exec"))
PIECE=1000.;RNG=np.random.default_rng(4)
ZS=[0,5,20,39,60,70,76,79];HX=[112,116.5,120.5,122,119.8,117,113.5,109.];HY=[93,97.5,104,106.5,103.8,100.8,97.2,93.]
def soft(x,y):return 1.5*np.sin(x/31+.7*np.sin(y/40)+.6)*np.sin(y/37+1.1)+.9*np.sin(x/13.+y/21.)
def zt(x,y):
 "Top of the wrapped tray: full in the middle, lower to the ends, tray edge just showing."
 return 79+7.5*np.clip(1-(np.abs(x)/112)**2.4,0,1)*np.clip(1-(np.abs(y)/96)**2.4,0,1)**.8+.8*soft(x,y)*np.clip(1-(np.abs(x)/112)**4,0,1)
def ring(z,n,f=1.,hx=None,hy=None):
 "Outline of the parcel at one height, clockwise from the far left corner: sides bulge, corners are soft. n = steps along x, along y, in a corner."
 a=np.interp(z,ZS,HX);b=np.interp(z,ZS,HY);r=17.;q=[];cut=[]
 for sx,sy,t0,m in((-1,1,180,n[0]),(1,1,90,n[1]),(1,-1,0,n[0]),(-1,-1,-90,n[1])):
  cut.append(len(q));c=[(sx*(a-r)+r*cos(radians(t0-90*i/n[2])),sy*(b-r)+r*sin(radians(t0-90*i/n[2]))) for i in range(n[2]+1)];q+=c;e=np.array(c[-1]);k={(-1,1):(a-r,b),(1,1):(a,-(b-r)),(1,-1):(-(a-r),-b),(-1,-1):(-a,b-r)}[(sx,sy)];q+=[tuple(e+(np.array(k)-e)*i/m) for i in range(1,m)]
 q.append(q[0]);cut.append(len(q)-1);x,y=np.array(q).T;u,v=np.abs(x)/a,np.abs(y)/b;x,y=x*(1-.072*v**2.6*u**3),y*(1-.088*u**2.6*v**3);w=1.3*np.sin(np.arctan2(y,x)*9+z/19)*np.clip(z/30,0,1)*np.clip((82-z)/20,0,1);return np.stack([x*f+w*np.sign(x)*u**4,y*f+w*np.sign(y)*v**4,np.full(len(x),float(z))],1),cut
def round_(v,h):"How far a face draws back near the soft upright corner.";d=np.clip(np.abs(v)-(h-17.),0,16.6);return 17.-np.sqrt(289.-d*d)
def end_x(y,z):"How far out the end face stands.";a=np.interp(z,ZS,HX);b=np.interp(z,ZS,HY);return a*(1-.072*np.clip(np.abs(y)/b,0,1)**2.6)-round_(y,b)
def side_y(x,z):a=np.interp(z,ZS,HX);b=np.interp(z,ZS,HY);return b*(1-.088*np.clip(np.abs(x)/a,0,1)**2.6)-round_(x,a)
EDGE=20.
def edge(x):return EDGE+2.2*np.sin(x/33+.5)+1.1*np.sin(x/14)
def lift_(x,y):"How high the flap lies over the parcel: it bridges the layers folded in under it, and gapes a little between the tapes.";return 3.6+4.6*ga1(y+66,34)+1.7*np.clip(1-np.abs(np.abs(x)-61)/42,-1,0)*-1*np.clip((y+20)/40,0,1)+.7*np.sin(x/19+y/27)
def ga1(d,s):return np.exp(-(np.asarray(d,float)/s)**2)
def flap():
 xs=np.array([(-111,-104,-86,-62,-37,-12,14,39,63,87,104,111),(-111,-98,-60,0,60,98,111),(-110,-60,0,60,110),(-110,0,110)][lod],float);R=[]
 def row(kind,v,off):
  if kind=='s':z=np.full(len(xs),float(v));y=-(side_y(xs,v)+off);return np.stack([xs*(1+.02*sin(pi*v/79)),y,z],1)
  y=float(v)+round_(xs,111.)*np.clip((-v-50)/38,0,1) if kind=='t' else edge(xs)+v;z=zt(xs,y)+lift_(xs,y)+off;return np.stack([xs,y,z],1)
 rows=[('s',37,-3.,3),('s',41,1.9,3),('s',57,3.2,1),('s',65,3.8,0),('s',71.5,4.1,2),('s',77,3.9,0),('t',-88,-2.4 if lod<3 else 1.5,3),('t',-80,-.6,0),('t',-70,0,2),('t',-52,0,1),('t',-28,0,2),('t',-4,0,0),('e',-7,0,1),('e',-1.6,-.2,3),('e',0,-1.6,1),('e',-1.6,-3.,2),('e',-13,-4.,0),('e',-20,-10.,3)]
 P=np.array([row(k,v,o) for k,v,o,l in rows if l>=lod])
 if lod<2:
  L=P[:,:1].copy();L[...,0]+=6.;L[...,2]-=(2.4 if lod<1 else 4.)*(np.array([k!='s' for k,_,_,l in rows if l>=lod])[:,None]);L[...,1]+=2.*(np.array([k=='s' for k,_,_,l in rows if l>=lod])[:,None]);Q=P[:,-1:].copy();Q[...,0]-=6.;Q[...,2]=P[:,-1:,2]-(P[:,:1,2]-L[...,2]);Q[...,1]=P[:,-1:,1]+(L[...,1]-P[:,:1,1]);P=np.concatenate([L,P,Q],1) # hem turned in at both ends
 else: # farther away the ends are closed by a strip that goes down into the parcel
  k_=np.array([k!='s' for k,_,_,l in rows if l>=lod])[:,None];S_=[]
  for j in(0,-1):e=P[:,j:][:,:1].copy();e[...,2]-=(8. if lod<3 else 19.)*k_;e[...,1]+=8.*~k_;e[...,0]*=.985;S_.append(e)
  P=np.concatenate([S_[0],P,S_[1]],1)
 sheet('flap','cotton',P,rows=range(len(P)),cols=range(P.shape[1]),even=True,dens=1.)
def inner():
 "Layers of the two sides folded in, seen in the open ends under the flap."
 if lod>1:return
 for s in(-1,1):
  y=np.linspace(-72,8,(7,5)[lod]);R=[]
  for dx,k in((-3,.05),(-1.5,.42),(-5,.5),(-34,.5)):x=s*(110.+dx)*np.ones(len(y));R.append(np.stack([x,y,zt(x*.97,y)+lift_(x,y)*k+.3],1))
  P=np.array(R);sheet(f'in{s}','cotton',P if s<0 else P[:,::-1],rows=range(4),cols=range(len(y)),even=True,dens=1.)
def fold(sx,sy):
 "Corner of the wrap laid over the end like the paper of a parcel: free edge slants up from the lower corner."
 if lod>1:return
 z=np.array([4.,26,48,66,78.5]);k=(z-4)/74.5;y1=sy*(86-(8+46*k**.85));y0=sy*(np.interp(z,ZS,HY)-9.);R=[]
 for t,o in((0,-4.),(.2,3.5),(.93,4.),(1.,3.3),(1.,-.6)):y=y0+(y1-y0)*t;R.append(np.stack([sx*(end_x(y,z)+(o*(1-.72*np.clip((z-48)/30.5,0,1)**2) if o>0 else o)),y,z],1))
 P=np.array(R);sheet(f'fold{sx}{sy}','cotton',P if sx*sy>0 else P[:,::-1],rows=range(5) if lod<1 else (0,1,2,4),cols=range(len(z)),even=True,dens=1.)
def tape(i,x0,t0):
 W=18.;L=[-41,-22,-6,-1.2,1.6,6,18,37];keep=[range(8),(0,2,3,5,7),(0,3,7),(0,3,7)][lod];c,s_=cos(t0),sin(t0);P=[]
 for j in keep:
  v=L[j];q=[]
  for u in(-W/2,W/2):
   x=x0+u*c-v*s_;y=EDGE+v*c+u*s_;e=float(edge(x));f=lambda y_:float(zt(x,y_)+lift_(x,y_));z=f(y)+.35 if y<e-1 else float(zt(x,y))+.35+max(0.,f(e)-float(zt(x,e)))*np.clip(1-(y-e+1)/13,0,1)**1.4
   if v>12:z+=(1. if i==0 or v<36 else 2.2)*(lod<3)
   q.append((x,y,z+(0,1.1,1.,(.7,-.3)[i])[lod]))
  P.append(q)
 sheet(f't{i}','tape',np.array(P),rows=range(len(P)),cols=(0,1),even=True,dens=1.5)
def model():
 n=((6,4,4),(4,2,4),(3,2,2),(2,1,1))[lod];zs=[z for z,l in zip(ZS,(3,1,2,3,0,2,0,3)) if l>=lod]
 with part('wrap'):
  R=[ring(z,n) for z in zs];P=np.array([r for r,_ in R]);cut=R[0][1]
  for i,(a,b) in enumerate(zip(cut,cut[1:])):sheet(f'side{i}','cotton',P[:,a:b+1],rows=range(len(zs)),cols=range(b+1-a),even=True,dens=1.)
  T=[]
  for f in((1,.8,.5),(1,.5),(1,.5),(1,.5))[lod]:
   q=ring(79,n,f)[0];q[:,2]=np.where(f==1,79,zt(q[:,0],q[:,1]));T.append(q)
  T=np.array(T);sheet('top','cotton',T,rows=range(len(T)),cols=range(T.shape[1]),flat=T[...,:2],dens=1.);q=T[-1][:-1]
  if lod>2:poly('crown','cotton',q,q[:,:2],dens=1.)
  else: # laid out from side to side, so that the dome stays smooth
   N=len(q);h_=n[1]//2;e=n[2]*2+n[0]+h_;A=np.array([q[i%N] for i in range(-h_+1,e)]);B=np.array([q[(-h_-1-i)%N] for i in range(len(A))]);M_=(A+B)/2;M_[0]=q[-h_];M_[-1]=q[e];M_[1:-1,2]=zt(M_[1:-1,0],M_[1:-1,1]);P_=np.array([B,M_,A]);sheet('crown','cotton',P_,rows=range(3),cols=range(len(A)),flat=P_[...,:2],dens=1.)
  q=ring(0,n)[0][:-1][::-1];poly('base','cotton',q,q[:,:2]*[-1,1],dens=.6)
  for sx in(-1,1):
   for sy in(-1,1):fold(sx,sy)
 with part('flap'):flap();inner()
 with part('tape',face=(0,0,1)):tape(0,-61.,.03);tape(1,60.,-.05)
