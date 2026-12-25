"""Worn-out mattress: old beige ticking with faded stripes, wave quilting, water and sweat stains; in the big patch the padding is gone and thin, grimy cloth lies over the springs, whose rings press through; torn places with rusty wire. See guide/paint.md."""
from painter import *
ga=lambda a,b:np.exp(-(a/b)**2)
def full(p,c):return np.broadcast_to(np.array(c,'f'),(*p.shape,3)).copy()
def grain(p,seed,mm):
 "Soft random patches of about mm size, laid out by real position so they run on from piece to piece."
 g=np.random.default_rng(seed);o=np.zeros(p.shape,'f')
 for ax in range(3):
  t=cv.GaussianBlur(g.standard_normal((512,512),dtype='f'),(0,0),1.1);t/=t.std();a,b=[(p.y,p.z),(p.x,p.z),(p.x,p.y)][ax];o+=np.abs(p.N[...,ax])*cv.remap(t,np.float32((a/mm*2+256)%510),np.float32((b/mm*2+256)%510),cv.INTER_LINEAR)
 return o
def sc1(p,name,kind,k,i):
 a=p.S(name,kind,k,i);return n(a.mean(2) if a.ndim==3 else a)
def G_(p):return [grain(p,i,k) for i,k in((3,300),(5,95),(6,32),(7,11),(8,3.8))]
def soft(seed,u,v):
 t=cv.GaussianBlur(np.random.default_rng(seed).standard_normal((512,512),dtype='f'),(0,0),1.1);t/=t.std();return cv.remap(t,np.float32((u*2+256)%510),np.float32((v*2+256)%510),cv.INTER_LINEAR)
WY=np.array([-1016.,-900,-553,-250,5,240,460,905,1016]);WZ=np.array([193.,193,165,186,207,190,171,163,163]);SX=np.array([-20.,-18,-18.5,4,20,14,5,-16,-22])
def curve(x,xs,ys):
 "Smooth curve that never swings past its points."
 h=np.diff(xs);d=np.diff(ys)/h;m=np.r_[d[0],np.where(d[:-1]*d[1:]>0,2*d[:-1]*d[1:]/np.where(d[:-1]+d[1:]==0,1,d[:-1]+d[1:]),0),d[-1]];x=np.clip(x,xs[0],xs[-1]);i=np.clip(np.searchsorted(xs,x)-1,0,len(h)-1);t=(x-xs[i])/h[i]
 return ys[i]*(1+2*t)*(1-t)**2+m[i]*h[i]*t*(1-t)**2+ys[i+1]*t*t*(3-2*t)+m[i+1]*h[i]*t*t*(t-1)
HOLE=np.array([(-566,905),(-300,928),(0,934),(250,930),(520,936),(588,800),(560,560),(600,330),(520,170),(430,-60),(330,-230),(300,-420),(180,-590),(30,-742),(-120,-640),(-230,-440),(-300,-250),(-420,-60),(-500,180),(-545,420),(-560,700)],float);CE=np.array([0.,200.])
HOLE=np.vstack([np.linspace(a,b,12,endpoint=False) for a,b in zip(HOLE,np.roll(HOLE,-1,0))]) # straight between the points
_a=np.unwrap(np.arctan2(*(HOLE-CE).T[::-1]));_r=np.hypot(*(HOLE-CE).T);_o=np.argsort(_a%(2*np.pi));_a,_r=(_a%(2*np.pi))[_o],_r[_o]
def rad0(t):return np.interp(t%(2*np.pi),np.r_[_a[-1]-2*np.pi,_a,_a[0]+2*np.pi],np.r_[_r[-1],_r,_r[0]])
def rad(t):return sum(w*rad0(t+a) for a,w in((-.09,.15),(-.045,.2),(0,.3),(.045,.2),(.09,.15)))
def wob(t,s,*n):return sum(np.sin(k*t+s*(i+1.7)*k)/(i+1)**.5 for i,k in enumerate(n))
def folds(p,H):
 "Relief of a height field in millimetres."
 gy,gx=np.gradient(cv.GaussianBlur(H.astype('f'),(0,0),.7));return np.stack([-gx,gy],-1)*p.s
def hole(p):
 "Distance outward from the edge of the hole in mm, along the ray from its middle, and that ray's angle."
 x=p.x-curve(p.y,WY,SX);dx,dy=x-CE[0],p.y-CE[1];t=np.arctan2(dy,dx);r=np.hypot(dx,dy);return (r-np.interp(t%(2*np.pi),TT,TR)).astype('f'),t,x
TT=np.linspace(0,2*np.pi,721);TR=rad(TT)
def weave(p,x,y):
 "Coarse threads both ways: -1 to 1."
 return .5*(soft(51,x/1.7,y/34)+soft(52,x/34,y/1.7))
def sides(y):
 t=np.linspace(0,2*np.pi,1441);P=CE+rad(t)[:,None]*np.stack([np.cos(t),np.sin(t)],1);a=t<=np.pi/2;b=t>=3*np.pi/2;R=np.vstack([P[b],P[a]]);L=P[~a&~b][::-1];return np.interp(y,L[:,1],L[:,0]),np.interp(y,R[:,1],R[:,0])
def spots():
 g=np.random.default_rng(12);R=[]
 for j in range(15):
  for i in range(8):
   x,y=-493+153*i+g.normal(0,6),847-107*j+g.normal(0,5);R.append((j,i,x,y,g.uniform(45,49),g.uniform(0,2*np.pi),g.uniform(.4,1.)))
 return [q for q in R if max(sides(q[3]+40)[0],sides(q[3]-40)[0],sides(q[3])[0])+58<q[2]<min(sides(q[3]+40)[1],sides(q[3]-40)[1],sides(q[3])[1])-58]
# where a coil has come through: row, column -> middle of the bare arc and its length in degrees
OPEN={(0,2):(200,330),(0,5):(60,170),(2,1):(300,150),(3,5):(110,320),(5,2):(20,190),(6,4):(250,140),(7,6):(160,200),(8,3):(320,330),(10,4):(80,180),(11,2):(210,150),(13,3):(30,300)}
def wear_edge(d,t,G):
 "How dirty the padded layer is toward the worn patch, and where its yellowed filling shows at the edge."
 G0,G1,G2,G3,G4=G;e=d+22*G1+20*G2+10*G3+5*G4;turn_=lambda m,b:np.exp(-(np.angle(np.exp(1j*(t-m)))/b)**2);fill=sat(1.1*turn_(.35,.30)+.8*turn_(.93,.13)+.8*turn_(2.2,.13)+.5*turn_(4.2,.2))
 return e,fill
def cloth(p,w):
 top=p.key.startswith('cloth');d,t,x=hole(p);G=G_(p);G0,G1,G2,G3,G4=G;y=p.y
 c=full(p,(170,165,149))*(1+.03*G4)[...,None];r=.90+.02*G4;m=np.zeros(p.shape,'f');h=.6+.01*G4;s=p.slope('Fabric030',7.,9.,31);H=np.zeros(p.shape,'f');wv=weave(p,x,y) if top else weave(p,p.x+p.y,p.z*1.);c=c*(1+.05*wv)[...,None];H=H+.16*wv
 if top:
  st=step(np.abs((x+3000)%62-31),24.2,24.8)+.7*step(np.abs((x+3000)%62-22),2.,1.4);c=mix(c,.38*st,(122,128,132))
  # quilting: two mirrored waves of stitches, the cloth pulled down along them
  for sg in(-1,1):
   a=(x+sg*36*np.sin(y/86.)+75)%150-75;q1=ga(a,6.);sti=ga(a,1.3)*step(np.sin(y*2*np.pi/7.),-.5,.2);H=H-2.6*q1+.35*sti;c=mix(c,.16*q1,(128,120,102));c=mix(c,.4*sti,(150,146,134))
  H=H+1.5*soft(5,x/120+y/500,y/70)+.9*soft(6,x/40+y/90,y/150)
 else:H=H+1.0*soft(7,(p.x+p.y)/70,p.z/50)
 s=s+folds(p,H)
 if not w:return c,r,m,h,s
 p.ao=np.maximum(p.ao,.35);q=soil(p)
 # body soil and tide rings of old water
 c=mix(c,.55*step(.8*G0+.7*G1,-.8,1.2),(134,122,92));c=mix(c,.36*step(-G0+.6*G2,-.1,1.5),(118,119,98));gr_=step(.8*G1+.5*G2+.2*G3,.2,1.6);c=mix(c,.30*gr_,(112,100,74));r=r-.20*gr_
 for sx,sy,R,col,o in((330,-560,250,(136,108,66),.50),(-420,-640,230,(134,128,74),.50),(-120,-880,170,(120,104,66),.40),(590,-180,190,(134,106,70),.50),(-600,120,130,(126,118,72),.36),(560,-900,150,(112,108,84),.36)):
  if not top:break
  e=np.hypot(x-sx,(y-sy)*.85)+.20*R*G1+.09*R*G2+6*G3;c=mix(c,o*1.1*step(R-e,0,R*.5),col);c=mix(c,.55*o*ga(e-R+8,16.)*step(G1+.5*G2+.6,-.5,1.),tuple(v*.7 for v in col))
 mold=step(.8*G2+.7*G3+.7*G4+.5*G0,1.3,2.6);c=mix(c,.42*mold,(74,74,58))
 un=p.key.startswith('under') or p.key.startswith('side/v')
 if un:p.ao=np.full(p.shape,.62,'f')
 low=step(p.z-curve(y,WY,WZ)+163.,46,2)*(1-top*1.);c=mix(c,(.45*step(.7*G1+.4*G2+.6,-1.2,1.6) if un else .6*step(G2+.6*G3+.6,-.4,1.2))*low,(74,66,52))
 if top: # rubbed and dirty toward the worn patch, threadbare right at its edge
  e,fill=wear_edge(d,t,G);c=mix(c,.50*step(e,150,20),(122,108,80));c=mix(c,.62*step(e,58,8),(86,77,58));c=mix(c,.80*step(e,20,-4),(48,44,33));f_=fill*step(d+9*G2+7*G3,22,8)*step(d+5*G3,-15,-6);c=mix(c,.85*f_,(176,142,84));c=mix(c,.4*f_*step(G3+.5*G4,.1,1.2),(122,90,50))
  s=s+folds(p,(1.2*G3+.7*G4)*step(e,46,8));r=r-.05*step(e,58,8);fr=step(soft(41,t*420.,d/40)+.4*G4,.7,1.4)*step(d,16,4);c=mix(c,.22*fr,(140,130,106)) # loose threads
 pil=step(G4+.4*G3,1.7,2.2);c=mix(c,.25*pil,(200,194,178))
 return dirt(p,q,c,sat(np.clip(r,.6,.98)),m,h,s,grime=(60,52,40),dust=(140,132,114))
def pad(p,w):
 "Thin cloth over the springs: rings of coils press up from below, greasy and pale on top, grime at their feet; some are torn open."
 d,t,x=hole(p);G=G_(p);G0,G1,G2,G3,G4=G;y=p.y;f1,f2,f3=soft(21,x/19,y/19),soft(22,x/6.5,y/6.5),soft(23,x/2.6,y/2.6)
 ridge=np.zeros(p.shape,'f');foot=ridge.copy();dish=ridge.copy();torn=ridge.copy();lip=ridge.copy();coil=ridge.copy();rst=ridge.copy();H=ridge.copy()
 for j,i,X,Y,R,s0,a in spots():
  dx,dy=x-X,y-Y;k=np.abs(dx)+np.abs(dy)<150
  if not k.any():continue
  op=OPEN.get((j,i));a=max(a,.8) if op else a;dx,dy=dx[k],dy[k];q=np.hypot(dx,dy);an=np.arctan2(dy,dx);g2,g3,g4=G2[k],G3[k],G4[k]
  part_=1 if a>.6 else step(np.cos(an-s0)+.35*g2,-.75,.2) # a faint one shows only part of its ring
  R_=R+1.2*np.sin(2*an+s0);one=ga(q-R_,4.6)*a*part_;v=((an-s0)%(2*np.pi))/(2*np.pi);R2=R_-5-22*v;two=ga(q-R2,3.6)*a*step(v,.03,.12)*step(v,1.,.8)*part_
  H[k]+=8.5*one+4.*a*part_*ga(q-R_,17.)+3.6*two-4.*a*step(R_-6-q,0,20);ridge[k]=np.maximum(ridge[k],np.maximum(one,.55*two));foot[k]=np.maximum(foot[k],a*part_*np.maximum(ga(q-R_-11,6.5),.95*ga(q-R_+11,6.5)));dish[k]=np.maximum(dish[k],a*step(R_-8-q,0,14))
  rst[k]=np.maximum(rst[k],a*ga(q-R_,9.)*step(np.cos(an-s0-1.)+.6*g2+.3*g3,.2,1.3))
  if op:
   mi,L=np.radians(op);z=np.abs(np.angle(np.exp(1j*(an-mi))))*R_;full_=L>5.;e=np.maximum(q-R_-8.5,-1e3 if full_ else R_-25-q);fl_=z-L/2*R_+4;e=np.maximum(e,fl_-(60*step(R_*.95-q,0,R_*.45) if full_ else 0));e=e+3.2*g3+2.2*g2+1.4*g4;T_=step(-e,-.6,1.2);torn[k]=np.maximum(torn[k],T_);lip[k]=np.maximum(lip[k],ga(e-2.6,2.6));rst[k]=np.maximum(rst[k],.8*step(-e,-20,0))
   R3=R_-7-27*v;coil[k]=np.maximum(coil[k],T_*np.maximum(ga(q-R_,2.7),.85*ga(q-R3,2.5)*(v>.06)))
 low=1-torn;wv=weave(p,x,y);cr=ga(soft(28,x/95+y/330,y/420),.17)*step(G1+.2,-.4,1.)+ga(soft(29,x/420,y/95+x/300),.17)*step(-G1+.2,-.4,1.);H=(H+1.6*f1+.5*f2+.2*f3+1.6*G2-2.4*cr+.24*wv)*low+1.1*lip+torn*(-5.5+1.5*f2+.8*f3)+3.6*coil
 st=step(np.abs((x+3000)%62-31),24.2,24.8)+.7*step(np.abs((x+3000)%62-22),2.,1.4)
 c=full(p,(106,101,80))*(1+.05*f2+.03*f3)[...,None];c=mix(c,.42*st,(70,78,82));r=.90+.02*f3;m=np.zeros(p.shape,'f');h=.55+.04*ridge-.12*torn;s=p.slope('Fabric030',7.,11.,31)*low[...,None]+folds(p,H)
 dark_=(26,22,18);c=mix(c,torn,dark_);c=mix(c,.8*coil,(84,52,34))
 if not w:return c,r,m,h,s
 p.ao=np.maximum(p.ao,.35);q=soil(p)
 # years of dirt: broad stains, olive damp, dark in the hollows between the springs
 c=mix(c,.72*step(.7*G0+.7*G1+.3*G2,-1.2,.9)*low,(60,57,41));c=mix(c,.50*step(-G0+.6*G1+.4*G2,-.3,1.4)*low,(48,55,41));c=mix(c,.34*cr*low,(38,36,28));c=mix(c,.45*step(G1-.5*G2+.3*G3,.3,1.7)*low,(88,69,44));c=mix(c,.42*step(-f1-.5*f2,.1,1.5)*low,(36,35,26));gr_=step(.8*G1+.5*G2+.2*f1,-.3,1.5);r=r-.24*gr_
 far_=step(y+30*G2+16*G3,790,930);c=mix(c,.70*far_*low,(35,28,21)) # the far end lies darkest, as in the game
 c=mix(c,.85*foot*step(G2+.5*G3+1.4,-.6,.9)*low,(27,26,19));c=mix(c,.42*dish*step(G3+.6*G2,-.6,1.2)*low,(40,38,28))
 c=mix(c,.55*rst*step(G3+.6*G2+.5*f2+.4,-.4,1.3)*low,(92,57,33))
 k=step(ridge,.12,.85)*step(G3+.5*G2+.3*wv+1.2,-.6,1.2);c=mix(c,.46*k*low,(136,127,99));r=r-.22*k # rubbed pale and greasy on the wire
 thr=step(soft(27,x/1.8,y/16)+.5*f3,.9,1.7)*step(ridge+lip,.3,.8);c=mix(c,.4*thr*low,(176,168,146))
 c=mix(c,.75*sat(lip)*low*step(f3+.6*f2+.5,-.5,.9),(148,138,112));c=mix(c,torn*(1-coil)*.55*step(f2+.5*f3,.2,1.3),(84,70,48)) # frayed edge, tufts of old filling in the tear
 wire_=coil*torn;c=mix(c,.9*step(wire_,.35,.8),(84,51,33));c=mix(c,.5*step(wire_,.5,.9)*step(f2,.2,1.2),(118,72,42));r=r-.12*wire_
 e,fill=wear_edge(d,t,G);c=mix(c,.55*step(e,-46,-8)*low*(.5+.5*step(G3+.6*G4,-.6,1.)),(38,35,26));c=mix(c,.65*step(d+3*G3,-40,-20)*low,(26,24,18));c=mix(c,.6*fill*step(d+12*G2+8*G3,-34,-12)*low,(150,120,72))
 c=c*(1+.11*wv*low)[...,None];q.dust=q.dust*.35;return dirt(p,q,c,sat(np.clip(r,.48,.97)),m,sat(h),s,grime=(40,37,28),dust=(96,90,72))
def wire(p,w):
 G0,G1,G2,G3,G4=G_(p);a,b=soft(31,p.x/14+p.z/9,p.y/14),soft(32,p.x/5+p.z/5,p.y/5);c=full(p,(98,86,74))*(1+.07*a+.05*b)[...,None];r=.52+.05*b;m=np.full(p.shape,.6,'f');h=.55+.03*b;s=p.slope('Metal009',5.,2.,11,True)+folds(p,.10*b)
 if not w:return c,r,m,h,s
 p.ao=np.maximum(p.ao,.5);k=step(a+.6*b,-.9,.3);c=mix(c,.88*k,(76,50,37));c=mix(c,.6*k*step(b+.3*a,.3,1.3),(102,66,42));c=mix(c,.6*step(-b-.3*a,.7,1.6),(46,34,27));m=m*(1-.85*k);r=r+.28*k
 return c,sat(r),sat(m),h,s
if __name__=='__main__':run(globals())
