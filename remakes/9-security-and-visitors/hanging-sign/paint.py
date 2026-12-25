"""Hanging sign: old mint green paint chipped to rust at edges and bolts, thick white army stencil letters, sprayed on, bare dark steel inside with overspray, grey ceiling cups. See guide/paint.md."""
from painter import *
ga=lambda a,b:np.exp(-(a/b)**2)
def full(p,c):return np.broadcast_to(np.array(c,'f'),(*p.shape,3)).copy()
def grain(p,seed,mm):
 "Soft random patches of about mm size, laid out by real position so they run on from piece to piece."
 g=np.random.default_rng(seed);o=np.zeros(p.shape,'f')
 for ax in range(3):
  t=cv.GaussianBlur(g.standard_normal((512,512),dtype='f'),(0,0),1.1);t/=t.std();a,b=[(p.y,p.z),(p.x,p.z),(p.x,p.y)][ax];o+=np.abs(p.N[...,ax])*cv.remap(t,np.float32((a/mm*2+256)%510),np.float32((b/mm*2+256)%510),cv.INTER_LINEAR)
 return o
def rusted(p,G2,G3,G4):c=full(p,(88,63,49))*(1+.08*G3+.05*G4)[...,None];c=mix(c,.4*step(G2+.5*G4,.2,1.6),(124,83,55));return mix(c,.4*step(-G2+.6*G3,.3,1.6),(58,45,39))
def sc1(p,name,kind,k,i):
 a=p.S(name,kind,k,i);return n(a.mean(2) if a.ndim==3 else a)
def G_(p):return [grain(p,i,k) for i,k in((3,300),(5,95),(6,32),(7,11),(8,3.8))]
def brushed(p,w,tone,rough,k=5.,deg=.9):
 a=p.S('Metal009','Color',k,11,True);a=a.mean(2) if a.ndim==3 else a;a=n(a) if False else np.clip((a-a[p.on].mean())/(a[p.on].std()+1e-6),-3,3);b=sc1(p,'Metal055A','Roughness',2.6,12)
 return full(p,tone)*(1+.022*a)[...,None],rough+.015*a+.025*b,np.ones(p.shape,'f'),.55+.01*a,p.slope('Metal009',k,deg,11,True)
def soft(seed,u,v):
 t=cv.GaussianBlur(np.random.default_rng(seed).standard_normal((512,512),dtype='f'),(0,0),1.1);t/=t.std();return cv.remap(t,np.float32((u*2+256)%510),np.float32((v*2+256)%510),cv.INTER_LINEAR)
def folds(p,H):
 "Relief of a height field in millimetres."
 gy,gx=np.gradient(cv.GaussianBlur(H.astype('f'),(0,0),.7));return np.stack([-gx,gy],-1)*p.s
def tight(p,seed,mm):
 "Patches laid out along the piece itself, for thin bars."
 g=np.random.default_rng(seed);t=cv.GaussianBlur(g.standard_normal((512,512),dtype='f'),(0,0),1.1);t/=t.std();return cv.remap(t,np.float32((p.u/mm*2+31)%510),np.float32((p.v/mm*2+77)%510),cv.INTER_LINEAR)
def cells(p,mm,seed):
 "Cracks between old flakes: distance to the border of a random cell, in millimetres."
 g=np.random.default_rng(seed);w,h=int(p.u.max()/mm)+4,int(p.v.max()/mm)+4;P=np.stack(np.meshgrid(np.arange(w),np.arange(h)),-1)+g.uniform(.1,.9,(h,w,2));x,y=p.u/mm+1,p.v/mm+1;i,j=np.floor(x).astype(int),np.floor(y).astype(int);a=np.full(x.shape,9.);b=a.copy()
 for di in(-1,0,1):
  for dj in(-1,0,1):q=P[np.clip(j+dj,0,h-1),np.clip(i+di,0,w-1)];d=np.hypot(x-q[...,0],y-q[...,1]);b=np.where(d<a,a,np.minimum(b,d));a=np.minimum(a,d)
 return ((b-a)*.5*mm).astype('f')
def coat(p,w,lost,seed,big=False,tone=(94,132,108)):
 "Paint over rust. lost says how much paint is gone at each place."
 a=n(p.S('PaintedMetal014','Roughness',5,61));G0,G1,G2,G3,G4=G_(p);T1,T2,T3=tight(p,seed,34),tight(p,seed+1,11),tight(p,seed+2,4.2)
 c=full(p,tone)*(1+.014*a)[...,None];r=.44+.04*a;m=np.zeros(p.shape,'f');h=.62+.012*a+.01*G4;H=.10*T2;s0=p.slope('PaintedMetal009',3.,7.5,64)
 if not w:return c,r,m,h,s0+folds(p,H)
 p.ao=np.maximum(p.ao,.45);q=soil(p);c=mix(c,.34*step(.7*G0+.6*G1,-.3,1.5),(108,132,98));c=mix(c,.22*step(-G1+.5*G2,.2,1.6),(78,118,102))
 e=(.55*T1+.62*T2+.42*T3 if not big else .75*T1+.45*T2+.25*T3)+lost;gone=step(e,1.18,1.26);edge=sat(cv.GaussianBlur(gone,(0,0),max(1.,.8*p.s))*1.8)*(1-gone)
 k_=cells(p,13. if big else 7.,seed+5);crack=step(.42-k_,0,.3)*step(e,.55,1.05)*(1-gone);c=mix(c,.8*crack,(78,54,38));H=H-.16*crack
 rst=full(p,(92,64,48))*(1+.10*G3+.07*T3)[...,None];rst=mix(rst,.5*step(T2+.5*G2,.1,1.5),(112,72,46));rst=mix(rst,.5*step(-T2+.6*T3,.3,1.6),(74,49,38));rst=mix(rst,.3*step(T3,1.,1.8),(128,88,58))
 yellow=step(e,1.02,1.18)*(1-gone);c=mix(c,.42*yellow,(168,158,122));halo=sat(cv.GaussianBlur(gone,(0,0),max(1.,3.5*p.s))*1.4)*(1-gone);c=mix(c,.26*halo,(156,112,74));c=mix(c,.4*edge,(150,176,154))
 c=c*(1-gone)[...,None]+rst*gone[...,None];r=r+(.36+.05*G4)*gone;H=H-.38*gone+.05*T3*gone+.12*edge;h=h-.18*gone
 sc_=step(q.scr,.42,.9)*(1-gone);c=mix(c,.24*sc_,(150,168,150))
 return c,r,m,h,s0*(1-.5*gone[...,None])+folds(p,H),gone,(G1,G2,G3,G4),q
_M={}
def once(name,make):
 if name not in _M:_M[name]=make()
 return _M[name]
def look(im,q,x,y):return cv.remap(im,np.float32(x*q),np.float32(y*q),cv.INTER_LINEAR,borderValue=0)
# Heavy stencil letters, drawn by hand as plates: outline points on a 1380 x 780 grid laid over the sign. S is rounded, the rest is cut straight.
_L=[[(785,420),(937,420),(937,437),(912,452),(912,720),(785,720),(785,705),(808,690),(808,452),(785,437)],[(925,705),(965,685),(995,612),(1012,612),(1012,720),(925,720)]]
_S=[[(875,54),(828,62),(785,100),(768,155),(785,212),(840,250),(900,280),(922,310),(908,338),(880,350),(880,368),(940,355),(985,310),(998,255),(980,203),(930,165),(880,140),(855,110),(858,86),(875,76)]]
_T=[[(893,56),(930,64),(960,64),(985,56),(985,155),(966,155),(945,108),(893,76)],[(768,362),(768,252),(790,252),(815,308),(862,346),(862,368),(816,352),(792,362)]]
_mv=lambda P,d:[[(x+d,y) for x,y in q] for q in P]
PLATES=dict(M=[[(58,60),(175,60),(210,162),(237,118),(237,152),(181,360),(171,360),(95,92),(58,78)],[(88,165),(106,215),(110,325),(142,345),(142,360),(58,360),(58,345),(84,330)],[(250,60),(375,60),(375,78),(354,95),(354,325),(375,345),(375,360),(230,360),(230,345),(252,328)]],
 E=[[(462,60),(585,60),(585,360),(462,360),(462,345),(483,328),(483,95),(462,78)],[(602,60),(697,60),(697,155),(678,155),(655,108),(602,78)],[(602,203),(622,185),(640,132),(658,150),(658,250),(640,265),(622,222)],[(602,343),(650,318),(680,262),(697,262),(697,360),(602,360)]],
 S=_T,s=_mv(_T,301),
 H=[[(70,420),(212,420),(212,437),(192,452),(192,690),(212,705),(212,720),(70,720),(70,705),(93,690),(93,452),(70,437)],[(228,420),(370,420),(370,437),(350,452),(350,690),(370,705),(370,720),(228,720),(228,705),(247,690),(247,577),(212,577),(212,555),(247,555),(247,452),(228,437)]],
 A=[[(532,420),(632,420),(697,690),(715,705),(715,720),(572,720),(572,705),(590,690),(580,648),(518,648),(524,625),(573,625)],[(525,480),(540,520),(490,685),(522,705),(522,720),(432,720),(432,705),(468,685)]],
 L=_L,l=_mv(_L,288))
def words():
 "MESS HALL as the game has it: thick army stencil letters nearly as wide as the sign, 1442 by 442 mm, 4 pixels per mm."
 Q=4;im=np.zeros((442*Q,1442*Q),np.uint8);g=np.random.default_rng(4)
 def put(P,round_):
  P=np.array(P,float)
  if round_:
   # smooth run round the S, but the four corners where the plate ends stay sharp
   o=[]
   for a,b in((0,10),(10,20)):
    R=np.vstack([P[a:b]]);R=np.vstack([2*R[0]-R[1],R,2*R[-1]-R[-2]]);t=np.linspace(0,1,14)[:,None];o+=[.5*(2*b_+(c-a_)*t+(2*a_-5*b_+4*c-d)*t*t+(3*b_-a_-3*c+d)*t**3) for a_,b_,c,d in zip(R,R[1:],R[2:],R[3:])]
   P=np.vstack(o)
  X=(P[:,0]*1.0315+24.8)*Q;Y=(P[:,1]*.5116+46)*Q;cv.fillPoly(im,[np.int32(np.stack([X,Y],1)*16)],255,cv.LINE_AA,4)
 for ch,P in PLATES.items():
  o=g.normal(0,1.6,2)
  for q in P:put(np.array(q)+o,False)
  if ch in'Ss':put(np.array(_mv(_S,301*(ch=='s'))[0])+o,True)
 a=im.astype('f')/255;return sat((cv.GaussianBlur(a,(0,0),5)-.5)*2.6+.5) # corners a little round, edge a little soft: paint gets under the plate
def bolts(p):return np.min([np.hypot(p.x-a,p.z-b) for a,b in((-690,405),(690,408))],0)
def face(p,w):
 t=look(once('w',words),4.,p.x+721,442-p.z);sp=sat(cv.GaussianBlur(t,(0,0),max(.8,7*p.s))*1.15);G0,G1,G2,G3,G4=G_(p);db=bolts(p);e_=np.minimum(721-np.abs(p.x),np.minimum(p.z,442-p.z))
 lost=-.45+.95*ga(np.maximum(e_-2,0),13)+.9*ga(np.maximum(db-14,0),16)+.35*ga(np.hypot((p.x-430)/1.5,p.z-96),44)+.12*G1-.55*sp
 R_=coat(p,w,lost,71,big=True)
 lay=lambda c,k:mix(c,k,(212,211,200))
 if not w:c,r,m,h,s=R_;return lay(c,.96*t),r+.06*t,m,h+.02*t,s+folds(p,.10*t)
 c,r,m,h,s,gone,_,q=R_;p.ao=np.maximum(p.ao,.4)
 # letters: rubbed thin low down, crazed, overspray round them, one run
 thin=step(.75*G1+.6*G2+.3*G3,.25,.8);ink=t*(1-.26*thin)*(1-gone);k_=cells(p,17.,9);crz=step(.40-k_,0,.3)*step(G1+.5*G2,-.5,.7);ink=ink*(1-.35*crz)
 c=mix(c,.42*sp*(1-t)*(1-gone)*step(G3+.7,-.4,1.),(196,200,186));c=lay(c,.94*ink);r=r+.10*ink
 for x0,z0,l in((-78,238,62),(318,38,30)):d=np.abs(p.x-x0-.6*np.sin(p.z/9));k=step(d,2.6,1.6)*step(z0-p.z,-2,4)*step(p.z-(z0-l),0,3)+step(np.hypot(p.x-x0,p.z-z0+l),3.6,2.6);k=sat(k)*(1-gone);c=lay(c,.85*k);s=s+folds(p,.35*k)
 c=mix(c,.16*crz*(1-gone),(62,74,60))
 s=s+folds(p,.12*ink-.17*crz+2.6*np.sin(p.x/210+.6)*np.sin(p.z/150)*.4-5.*ga(np.hypot((p.x-430)/1.5,p.z-96),46)*.45)
 # rust runs below the bolts, smoke film above, soaked dirt along the lower fold
 for a,b,l in((-690,405,210),(690,408,150)):
  for o,wd in((-9,3.4),(3,5.),(11,2.6)):v=ga(p.x-a-o-1.4*np.sin(p.z/17+o),wd)*step(b-14-p.z,0,10)*np.exp(-np.maximum(b-14-p.z,0)/(l*.45));c=mix(c,.62*v,(128,76,44));r=r+.12*v
 c=mix(c,.26*step(p.z+40*G1,230,440),(142,130,88));c=mix(c,.42*step(34-p.z+9*G2,0,34),(70,68,54));sc_=step(q.scr,.40,.9)*(1-gone);c=mix(c,.30*sc_,(172,182,166));r=r+.06*sc_
 g=np.random.default_rng(6)
 for i in range(16):x0,z0,a,l=g.uniform(-640,640),g.uniform(40,400),g.normal(.1,.5),g.uniform(30,190);u=(p.x-x0)*np.cos(a)+(p.z-z0)*np.sin(a);v=-(p.x-x0)*np.sin(a)+(p.z-z0)*np.cos(a)+.0006*u*u;k=step(np.abs(v),.9,.25)*step(np.abs(u),l/2,l/2-14)*(1-gone);c=mix(c,.6*k,(186,192,176));s=s+folds(p,-.2*k)
 return dirt(p,q,c,sat(np.clip(r,.28,.95)),sat(m),h,s,grime=(58,54,42),dust=(150,144,124))
def green(p,w):
 up=step(p.N[...,2],.5,.9);lost=.10+.85*p.crest+.25*up+.6*ga(np.hypot(np.abs(p.x)-696,p.y-8)-14,14)*up;R_=coat(p,w,lost,31)
 if not w:return R_
 c,r,m,h,s,gone,G,q=R_;c=mix(c,.55*up*step(G[0]+.6*G[1]+1.,-.5,1.),(140,134,116));r=r+.25*up;return dirt(p,q,c,sat(np.clip(r,.3,.95)),sat(m),h,s,grime=(58,54,42),dust=(150,144,124))
def bare(p,w,tone=(74,80,83),rough=.5,ru=.0):
 c,r,m,h,s=brushed(p,w,tone,rough,4.,.6);G0,G1,G2,G3,G4=G_(p);a=n(p.S('Metal053C','Color',4,5).mean(2) if p.S('Metal053C','Color',4,5).ndim==3 else p.S('Metal053C','Color',4,5));c=c*(1+.10*a)[...,None];r=r+.05*a;m=m*.75;s=s+p.slope('Metal053C',4.,8.5,5)
 if not w:return c,r,m,h,s
 p.ao=np.maximum(p.ao,.4);q=soil(p);e=.6*G1+.55*G2+.42*G3+.25*G4+ru+.5*p.crest;old=step(e,.35,1.3);c=mix(c,.55*old,(86,64,50));r=r+.18*old;m=m*(1-.7*old);rst=step(e,1.05,1.6);c=c*(1-.85*rst)[...,None]+.85*rst[...,None]*rusted(p,G2,G3,G4);r=r+.15*rst;m=m*(1-.8*rst);s=s+folds(p,.10*rst*G4)
 sc_=step(q.scr,.4,.9);c=mix(c,.35*sc_,(128,130,128));return dirt(p,q,c,sat(np.clip(r,.3,.95)),sat(m),h,s,grime=(44,38,31),dust=(136,128,112))
def steel(p,w):
 k=p.key.split('/')[0]
 if k.startswith('rod'):
  R_=list(bare(p,w,(78,82,84),.44,.1));th=step(p.z,1052,1056)+step(456-p.z,0,4)*step(p.z,380,390);H=.55*(np.abs((p.z/2.+np.arctan2(p.y-8,np.abs(p.x)-696)/6.283)%1-.5)*2)*sat(th);R_[4]=R_[4]+folds(p,1.6*H);R_[0]=mix(R_[0],.45*sat(th)*(1-H/.55),(34,30,26));return R_
 if k.startswith(('nut','under')):return bare(p,w,(112,112,108),.4,.25)
 ru=.0
 if w and k=='tray':
  ru=.8*ga(np.maximum(bolts(p)-12,0),24)+.55*step(40-p.z,0,40)
  for a in(-690,690):ru=ru+.9*ga(np.abs(p.x)-690+3*np.sin(p.z/23),7)*step(405-p.z,0,14)*np.exp(-np.maximum(405-p.z,0)/130)*.5
 R_=list(bare(p,w,(76,83,86),.5,ru))
 if w and k=='tray': # green overspray that came round the folds
  G=G_(p);e_=np.minimum(721-np.abs(p.x),np.minimum(p.z,442-p.z));o=step(17-e_+6*G[2]+3*G[3],0,16)*step(G[1]+1.,-.4,1.);R_[0]=mix(R_[0],.8*o,(88,122,100));R_[2]=R_[2]*(1-.9*o)
 return R_
def cup(p,w):
 d=p.z;R_=coat(p,w,-.1+.75*p.crest+.5*ga(p.z-1113,8),17,tone=(168,168,158))
 if not w:return R_
 c,r,m,h,s,gone,G,q=R_;return dirt(p,q,c,sat(np.clip(r,.3,.95)),sat(m),h,s,grime=(62,56,45),dust=(150,144,126))
def bolt(p,w):
 R_=list(bare(p,w,(96,94,88),.42,.55));k=p.key.split('/')[0]
 if w and k.startswith('washer'):d=np.hypot(np.abs(p.x)-690,p.z-406.5);t=ga(np.maximum(np.abs(d-13)-.4,0),.9);R_[0]=mix(R_[0],.6*t,(44,34,26))
 return R_
if __name__=='__main__':run(globals())
