"""Waiting bench: dark red-brown varnished oak, rubbed pale on seats, arms and edges, cut with names, nearly black hand grease on the cap rail, black painted skirting scuffed by shoes. See guide/paint.md."""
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
def folds(p,H):
 "Relief of a height field in millimetres."
 gy,gx=np.gradient(cv.GaussianBlur(H.astype('f'),(0,0),.7));return np.stack([-gx,gy],-1)*p.s
def look(im,q,x,y):return cv.remap(im,np.float32(x*q),np.float32(y*q),cv.INTER_LINEAR,borderValue=0)
_M={}
def once(name,make):
 if name not in _M:_M[name]=make()
 return _M[name]
def fnt(b,z):return font('arialbd.ttf' if b else 'arial.ttf',z)
def cuts():
 "Carvings of the two bays, drawn stroke by stroke in art/carve.py: no font, every mark has its own hand."
 from pathlib import Path
 return [cv.imread(str(Path(__file__).with_name('art')/f'cuts_{b}.png'),0).astype('f')/255 for b in(0,1)]
def boards(p):
 "Board number, place along the grain, place across it, and the joint lines, for every face."
 k,nm=p.key.split('/')[:2];nm=nm.split('.')[0];N=np.abs(p.N);x,y,z=p.x,p.y,p.z
 if k.startswith('upright'):
  flat=N[...,0]>.7;end=((N[...,2]>.7)&(z<30))|((z>970)&(N[...,2]>.7));u=np.where(flat|(N[...,1]>.6),z,y);a=np.where(flat,y+288,np.where(N[...,1]>.6,x-x.mean(),x-x.mean()));B=np.where(flat,np.digitize(y,(-92,104)),3+(y>0));e=np.minimum(np.abs(y+92),np.abs(y-104));return u,a,B+10*int(k[-1]),np.where(flat,e,99.),end
 b=int(k[-1]);u=x
 if nm=='seat' or nm=='nose':a=y;B=np.where(y<-52,0,1);e=np.abs(y+52)*1.
 elif nm=='back':a=z;B=np.digitize(z,(650,790))+2;e=np.minimum(np.abs(z-650),np.abs(z-790))
 elif nm in('riser','skirt'):a=z;B=np.where(z<74,8,np.where(z<250,5,6));e=np.abs(z-250.)
 elif nm=='rear':a=z;B=np.digitize(z,(190,345,500,690))+11;e=np.min([np.abs(z-q) for q in(190,345,500,690)],0)
 else:a=y+z;B=0*z+(7 if nm=='rail' else 9);e=0*z+99
 return u,a,B.astype(int)+30+30*b,e,np.zeros(p.shape,bool)
def oak(p,w,cap=False):
 k,nm=p.key.split('/')[:2];nm=nm.split('.')[0];u,a,B,e,end=boards(p);x,y,z=p.x,p.y,p.z;post=k.startswith('upright');bay=0 if post else int(k[-1])
 q=np.zeros(p.shape,'f');tone=q.copy();of=q.copy()
 for b in np.unique(B[p.on]) if hasattr(p,'on') else np.unique(B):
  g=np.random.default_rng(int(b)*7+3);i=B==b;c0=float(np.median(a[i]));q[i]=np.hypot(a[i]-c0-g.uniform(-35,35),g.uniform(26,70)) ;tone[i]=g.uniform(-1,1);of[i]=g.uniform(0,300)
 # plain sawn figure: long pointed arches that wander along the board
 q=q/5.6+1.5*soft(4,(u+of*9)/620,a/260+of)+.5*soft(5,(u+of*9)/210,a/70+of)+.10*soft(6,u/60,a/9);f=q%1;late=f**2.2*(1-step(f,.92,1.));fine=soft(7,u/60,(a+of)/1.7);pore=step(soft(8,u/26,(a+of)/1.5),.9,1.8)*(.35+.65*late);bl=soft(9,(u+of*5)/420,(a+of)/36);fib=n(p.S('Wood051','Color',2.4,3,True))
 fig=np.where(end,.25,1.);c=full(p,(80,40,33) if not cap else (58,33,29))*(1+(.075*tone+.05*fine+.05*fib)*fig)[...,None];c=mix(c,.5*late*fig,(50,21,18));c=mix(c,.6*pore*fig,(30,14,13));c=mix(c,.30*step(bl,-.3,1.7),(96,50,39));c=mix(c,.45*end,(44,22,18))
 r=.30+.03*fine-.02*late;m=np.zeros(p.shape,'f');h=.6+.02*late+.012*fine-.05*pore;H=-.10*pore-.05*late;j=step(e,1.3,.5);H=H-.9*j-.35*ga(e,3.2);c=mix(c,.9*j,(14,8,7));h=h-.35*j
 if post and True: # sunk screws in the outer faces
  for sx in(-1,1):
   if (k[-1]=='0' and sx<0) or (k[-1]=='2' and sx>0):
    for yy,zz in((-190,480),(-20,480),(150,480),(228,900),(258,900)):d=np.hypot(y-yy,z-zz);o=step(p.N[...,0]*sx,.6,.9);t=step(d,4.7,4.1)*o;c=mix(c,.95*t,(12,8,7));H=H-1.6*t;h=h-.4*t;c=mix(c,.4*ga(np.maximum(d-5,0),2.4)*o,(42,20,16))
 cut=0*z
 if nm=='back':
  xx=x-(-2154. if bay==0 else 25.);im=once('cuts',cuts)[bay];cut=look(im,2.,xx,905-z);H=H-.7*cut
 s=p.slope('Wood051',2.4,6.,3,True)*(1-.6*end)[...,None]+folds(p,H)
 if not w:return c,r,m,h,s
 p.ao=np.maximum(p.ao,.36);S=soil(p);G0,G1,G2,G3,G4=G_(p);L=soft(12,(u+of*3)/170,(a+of)/4.5)*fig;up=step(p.N[...,2],.6,.95)
 # where people sit, lean, hold on and kick
 W=np.full(p.shape,-.75,'f')
 if not post:
  A0,A1=(-2154.,-35.) if bay==0 else (25.,2154.);t=(x-A0)/(A1-A0);sit=np.exp(-((t-.27)/.12)**2)+(.85 if bay else 1.)*np.exp(-((t-.74)/.13)**2)
  if nm=='seat':W=W+1.15*sit*np.exp(-((y+70)/150)**4)+.35*step(-y,170,250)
  if nm=='nose':W=W+.55*sit+.35
  if nm=='back':W=W+.62*sit*ga(z-800,95)+.2
  if nm=='cap':W=W+.45*sit+.55*step(p.N[...,2],.5,.95)
  if nm=='riser':W=W+.45*ga(z-150,90)
  if nm=='rail':W=W+.3
 else:W=W+.85*ga(z-618,26)*step(-y,-160,-60)+.5*step(z,955,985)+.45*step(160-z,0,120)*step(-y,150,260)+.45*step(-y,262,274)
 E_=W+.40*G1+.34*G2+.16*G3+.62*L+1.35*p.crest;thin=step(E_,-.15,.65);bare=step(E_,.62,1.12);c=mix(c,.42*thin,(124,66,45));r=r+.06*thin;c=mix(c,.78*bare,(150,108,76));c=mix(c,.5*bare*late*fig,(112,68,44));c=mix(c,.5*bare*pore,(60,36,26));r=r+.26*bare;h=h-.02*bare;H2=-.10*bare
 pol=thin*(1-bare)*(1.*(nm in('seat','back')));r=r-.07*pol
 # scratches to the pale wood, most of them along and across the backs and the seat edge
 g=np.random.default_rng(abs(hash(p.key))%1 + sum(map(ord,p.key)));S_=np.zeros(p.shape,'f');lo,hi=float(u.min()),float(u.max());al,ah=float(a.min()),float(a.max());N_={'back':150,'seat':110,'nose':60,'riser':90,'rail':30,'cap':40,'rear':46}.get(nm,34)
 for i in range(N_):
  uu,aa,t,l=g.uniform(lo,hi),g.uniform(al,ah),g.normal(0,.5) if g.random()<.65 else g.uniform(0,3.14),g.uniform(12,110)*g.uniform(.4,1);U=(u-uu)*np.cos(t)+(a-aa)*np.sin(t);V=-(u-uu)*np.sin(t)+(a-aa)*np.cos(t)+.004*g.normal()*U*U/max(l,20)*4;S_=np.maximum(S_,g.uniform(.3,1)*step(np.abs(V),1.1,.35)*step(np.abs(U),l/2,l/2-6)*step(soft(31+i%5,u/14,a/14),-1.3,-.2))
 S_=S_*(1-j);c=mix(c,.72*S_,(172,126,86));r=r+.18*S_;H2=H2-.22*S_
 nick=step(.55*G3+.6*G4+1.5*p.crest+.35*(W+.4),1.75,2.1);c=mix(c,.75*nick,(168,122,82));H2=H2-.3*nick;r=r+.15*nick
 c=mix(c,.85*cut,(176,130,90));c=mix(c,.45*sat(cv.GaussianBlur(cut,(0,0),max(.8,1.*p.s))*1.6)*(1-cut),(48,24,19));r=r+.2*cut
 # dark hand grease on the cap and arms, grime in corners and near the floor
 if nm=='cap' or post:gk=step(G1+.6*G2+(.7 if nm=='cap' else 0),-.1,1.5)*(1. if nm=='cap' else ga(z-600,60)+step(z,930,985));c=mix(c,.55*gk*(1-.8*bare),(26,18,17));r=r-.05*gk
 fl=step(z+26*G2+12*G3,120,14)*(z<200);c=mix(c,.62*fl,(29,20,17));r=r+.22*fl;mop=ga(z-86-14*G1-5*G2,4.)*(z<140)*step(G2+.5,-.4,.6);c=mix(c,.30*mop,(128,108,92));r=r+.15*mop
 if nm=='seat':
  for uu,yy,R in((-1720,-120,41),(-640,20,38),(420,-150,40),(1500,-40,39)):d=np.abs(np.hypot(x-uu,y-yy)-R)-1.4;t=ga(np.maximum(d,0),1.5)*step(G3+.4*G2+.8,-.2,.6);c=mix(c,.42*t,(196,170,148) if R!=40 else (28,14,12))
  for uu,yy in((-1290,-206),(-310,-228),(890,-214),(1980,-220)):d=np.hypot((x-uu)/1.5,y-yy)+1.1*G4;t=step(d,6,3.6);hal=ga(d,11);c=mix(c,.5*hal,(38,20,16));c=mix(c,.92*t,(15,11,10));H2=H2-.5*t;r=r+.3*t
 if nm=='rear':du=step(G0+.5*G1,-.6,1.3);c=mix(c,.34*du,(112,92,80));r=r+.2*du;r=r+.12
 crk=step(np.abs(soft(41,(u+of*3)/420,(a+of)/12)),.03,.0)*step(soft(42,u/190,a/30)+.35,1.1,1.7)*fig;c=mix(c,.85*crk,(18,10,9));H2=H2-.5*crk
 if nm in('rail','nose'): # gum under the front edge
  for uu in(-1880,-930,-450,310,1210,1760):d=np.hypot(x-uu,(z-440)*1.1)+1.6*G4;t=step(d,10,7.4)*(nm=='rail');c=mix(c,.95*t,(150,128,120) if uu%4 else (166,120,124));H2=H2+2.*t;r=r*(1-t)+.7*t
 s=s+folds(p,H2);return dirt(p,S,c,sat(np.clip(r,.16,.92)),m,h,s,grime=(40,29,24),dust=(132,118,104))
def post(p,w):return oak(p,w)
def cap(p,w):return oak(p,w,True)
def foot(p,w):
 u,a,B,e,end=boards(p);G0,G1,G2,G3,G4=G_(p);fine=soft(7,p.x/60,p.z/1.7);br=soft(17,p.x/90,p.z/2.4);c=full(p,(31,29,28))*(1+.05*fine)[...,None];r=.42+.03*fine;m=np.zeros(p.shape,'f');h=.6+.015*fine;s=folds(p,-.05*fine+.05*br)
 if not w:return c,r,m,h,s
 p.ao=np.maximum(p.ao,.36);S=soil(p);E_=.45*G2+.42*G3+.3*G4+1.3*p.crest+.3*br+.25*step(p.z,40,66);old=step(E_,.35,.85);bare=step(E_,.85,1.25);c=mix(c,.55*old,(66,52,46));c=mix(c,.85*bare,(146,104,72));r=r+.2*bare;H=-.22*bare
 g=np.random.default_rng(9+len(p.key));K=np.zeros(p.shape,'f')
 for i in range(70):uu,zz,l=g.uniform(p.x.min(),p.x.max()),g.uniform(6,64),g.uniform(20,130);V=p.z-zz-.02*(p.x-uu)*g.normal();K=np.maximum(K,g.uniform(.3,.9)*step(np.abs(V),2.2,.4)*step(np.abs(p.x-uu),l/2,l/2-12))
 c=mix(c,.45*K*step(G4+.6,-.4,.9),(104,96,90));r=r+.1*K;mo=step(p.z+6*G2+3*G3,22,6);c=mix(c,.6*mo,(74,64,55));r=r+.25*mo;s=s+folds(p,H)
 return dirt(p,S,c,sat(np.clip(r,.2,.92)),m,h,s,grime=(46,38,32),dust=(130,118,106))
def raw(p,w):
 f=soft(3,p.x/80,p.y/2.);c=full(p,(116,88,62))*(1+.07*f+.05*soft(4,p.x/9,p.y/40))[...,None];r=.8+.03*f;m=np.zeros(p.shape,'f')
 if w:p.ao=np.maximum(p.ao,.36);g=grain(p,3,120);c=mix(c,.5*step(g,-.6,1.4),(66,54,44))
 return c,r,m,.55+.03*f,folds(p,.08*f)
if __name__=='__main__':run(globals())
