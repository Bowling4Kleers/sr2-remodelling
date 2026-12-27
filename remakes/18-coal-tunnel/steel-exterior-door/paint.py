"""Riveted steel door in a rough concrete frame. Paint islands, drip lines and the red edge follow the game's own picture; the layers follow the vault door of the 1940s: rust, red primer, grey paint with lifted edges. The concrete has lost most of its skin, so its gravel shows; breaks and cracks come from brk.py."""
from painter import *
from brk import B as BREAKS,CR as CRACKS
from breaks import broken,crack,relief
from scipy.spatial import cKDTree
ga=lambda a,b:np.exp(-(a/b)**2)
H_=lambda mm:sat(.5+.015*mm) # the height map only; what the light sees comes from relief()
def full(p,c):return np.broadcast_to(np.array(c,'f'),(*p.shape,3)).copy()
def over(a,b,k):k=np.asarray(k,'f');return a*(1-k[...,None] if a.ndim==3 else 1-k)+b*(k[...,None] if np.ndim(b)==3 else k)
def sc1(p,name,kind,k,i):
 a=p.S(name,kind,k,i);return n(a.mean(2) if a.ndim==3 else a)
def streaks(u,z,seed,wide,tall):
 o=0
 for i,f in((0,1.),(1,.5)):
  t=cv.GaussianBlur(np.random.default_rng(seed+i).standard_normal((256,512),dtype='f'),(0,0),1.2);t/=t.std();o=o+f*cv.remap(t,np.float32((u/(wide/(1+1.6*i))*2+3000)%510),np.float32((z/tall*2+20)%254),cv.INTER_LINEAR)
 return o/1.12
# --- the game's picture of the leaf: which place carries grey paint, red paint or bare rust, and the broad colour of each
@lru_cache(1)
def game():
 a=cv.imread(str(D/'art/game_leaf.png'))[:,:,::-1].astype('f');L=cv.cvtColor(a/255,cv.COLOR_RGB2LAB);g=step(L[...,0]+.9*(18-np.hypot(L[...,1],L[...,2])),50,70);red=step(L[...,1]-.72*L[...,2]-.03*L[...,0],2.,9.)*(1-g);h,w=g.shape
 for x0,x1,y0,y1 in((0,4,0,h),(w-4,w,0,h)):g[y0:y1,x0:x1]=0;red[y0:y1,x0:x1]=1
 g[98:145,8:20]=0;g[98:145,106:124]=0 # hardware the old picture carried is built now
 def broad(m,s):k=cv.GaussianBlur(m,(0,0),s)+.02;return np.dstack([cv.GaussianBlur(a[...,i]*m,(0,0),s)/k for i in range(3)])
 W_,H_=1340,2237;up=lambda q:cv.resize(q,(W_,H_),interpolation=cv.INTER_CUBIC);ru=(1-g)*(1-red);return cv.GaussianBlur(up(g),(0,0),3.5),cv.GaussianBlur(up(red),(0,0),3.5),up(broad(ru+.02,5.)),up(broad(g+.02,7.))
def at(p,q):return cv.remap(q,np.float32(670-p.x-.5),np.float32(2237-p.z-.5),cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
def G_(p,o=0):return patches(p,o+3,190),patches(p,o+5,60),patches(p,o+6,20),patches(p,o+7,7),patches(p,o+8,2.8)
def rust_(p,G,tone,dark=1.):
 "Rusted plate: scan of real rust, clouds, scale that lifts in flakes, pits and rain lines. Colour, roughness, true height in mm."
 G0,G1,G2,G3,G4=G;a=sc1(p,'Rust004','Color',2.4,3);b=sc1(p,'Rust004','Roughness',2.4,3);t=tone if np.ndim(tone)==3 else full(p,tone);st=streaks(p.x+p.y,p.z,17,13,360)
 c=t*(1+.13*a+.05*G4)[...,None];c=mix(c,.38*step(G1+.6*G2,.2,1.5),(98,52,34));c=mix(c,.42*step(-G1+.7*G2,.5,1.7),(196,122,62));c=mix(c,.34*step(st+.4*G2,.4,1.8)*(np.abs(p.N[...,2])<.5),(84,46,34))
 sca=step(.8*G2+.7*G3+.3*G1,.95,1.08);c=mix(c,.62*sca*dark,(70,42,34));edge=sat(cv.GaussianBlur(sca,(0,0),max(.8,.8*p.s))*2)*(1-sca);c=mix(c,.5*edge,(204,128,62))
 pit=step(-(.8*G3+.6*G4),.95,1.5)*step(G1,-.6,.8);c=mix(c,.6*pit,(54,32,26));mm=.05*G3+.03*G4+.16*sca-.22*pit;return c,.86+.04*b-.05*sca,mm
def net(u,z,seed,cell,where):
 "Paint that has crazed: distance to the nearest line of a net of small plates, mm."
 o=np.full(u.shape,99.,'f')
 if not where.any():return o
 lo=A_(u[where].min()-cell,z[where].min()-cell);hi=A_(u[where].max()+cell,z[where].max()+cell);nx,ny=np.ceil((hi-lo)/cell).astype(int)+1;g=np.random.default_rng(seed);X,Y=np.meshgrid(np.arange(nx),np.arange(ny),indexing='ij');q=np.c_[X.ravel(),Y.ravel()]*cell+lo+g.uniform(0,cell,(nx*ny,2));d,_=cKDTree(q).query(np.c_[u[where],z[where]],k=2,workers=4);o[where]=(d[:,1]-d[:,0])/2;return o
A_=lambda *q:np.array(q,float)
def layers(p,G,grey,red,rtone,gtone,redtone=(164,76,62),o_=0):
 "Paint as it comes off in layers. grey and red: 0-1, how sure that layer is still there."
 G0,G1,G2,G3,G4=G;j=.13*G2+.10*G3+.07*G4+.05*G1;v=grey+j*step(grey,.02,.2)*step(1.02-grey,-.02,.2)+.06*G4*(grey>.4);g=step(v,.47,.53);near=ga(v-.5,.16)
 pin=step(.9*G3+.8*G4+.5*G2-1.6*step(np.abs(grey-.5),.12,.49),.55,.75)*(grey>.3);g=g*(1-pin) # clusters of small chips along the edge of the paint
 lone=step(patches(p,71,11)+.6*patches(p,72,34),2.15,2.3);g=g*(1-lone);r=step(red+.8*j+.55*g+.25*ga(v-.44,.10),.45,.53)*(1-g);r=np.maximum(r,(1-g)*step(cv.GaussianBlur(g,(0,0),max(.8,1.7*p.s))+.12*G3,.34,.48))
 c,ro,mm=rust_(p,G,rtone);a=sc1(p,'PaintedMetal014','Roughness',3.,3);fade=step(red,.3,.9)
 pr=full(p,redtone)*(1+.05*G2+.035*G4+.03*a)[...,None];pr=mix(pr,.45*step(G1+.7*G2,.1,1.5),(118,58,52));pr=mix(pr,.35*step(-G1+.7*G2,.5,1.6),(176,96,82));st=streaks(p.x+p.y,p.z,33,11,300);pr=mix(pr,.35*step(st+.4*G2,.6,1.9),(98,52,44))
 c=over(c,pr,r);ro=over(ro,.68+.05*a,r);mm=over(mm,.10+.012*G4,r)
 gr=(gtone if np.ndim(gtone)==3 else full(p,gtone))*(1+.018*a+.014*G4)[...,None];st=streaks(p.x+p.y,p.z,23,16,420);gr=mix(gr,.30*step(st+.5*G2,.5,1.9),(148,140,120));cr=net(p.x+.37*p.y+2.4*G3+1.3*G4,p.z+2.2*patches(p,o_+73,17)+1.1*patches(p,o_+74,5),5,11.,(g>.5)&(near+.25*G2+.12*G1>.62));keep=step(patches(p,o_+75,26)+.35*G4,-.25,.35);k=ga(cr,.38)*keep;lift=sat(1-cr/3.)*(cr<90)*keep
 bub=step(patches(p,o_+76,9.)+.45*G1+.5*near,1.75,2.5) # blisters: rust pushes the paint up before it breaks
 gr=mix(gr,.72*k,(92,58,46));e=cv.GaussianBlur(g,(0,0),max(.7,1.1*p.s));lip=sat((1-e)*2.2)*g;gr=mix(gr,.4*lip,(214,216,212));ha=lambda mm,f:sat(cv.GaussianBlur(1-g,(0,0),max(.8,mm*p.s))*f);gr=mix(gr,.45*ha(16,1.5)*step(st+.4*G2,-.3,1.3),(172,132,86));gr=mix(gr,.55*ha(5,1.7)*step(G3+.6*G2,-.9,.9),(158,98,56));gr=mix(gr,.8*ha(1.6,1.35)*step(G4+.6*G3,-1.3,.5),(128,70,40));gr=mix(gr,.45*bub*step(G4,.2,1.2),(150,88,50))
 c=over(c,gr,g);ro=over(ro,.55+.05*a+.10*step(G1,-.3,1.2),g);mm=over(mm,.30+.010*G4+.24*lip*(1+.5*G2)+.12*lift+.30*bub-.25*k,g)
 sh=sat(cv.GaussianBlur(g,(0,0),max(.8,1.2*p.s))*1.5)*(1-g);c=mix(c,.42*sh,(58,34,28)) # dark line where rust creeps under the paint
 return c,ro,mm,g,r
def runs(p,c,r,L,tone=(104,56,34),k0=.6):
 "Rust water that runs down from a fastener: (x, z, width, length)."
 q=streaks(p.x,p.z,77,3.5,170)
 for x,z,w,l in L:k=ga(p.x-x-.4*w*patches(p,91,30)*sat((z-p.z)/60),w)*step(z-p.z,-3,6)*np.exp(-np.maximum(z-p.z,0)/l)*(.65+.35*step(q,-.6,1.));c=mix(c,k0*k,tone);r=r+.08*k
 return c,r
BOLTS=[(x,1185+s) for x in(-519,528) for s in(-118,118)];HZ=(398.,905.,2050.)
def leaf(p,w):
 a=sc1(p,'PaintedMetal014','Roughness',3.,3)
 if not w:return full(p,(168,175,184))*(1+.02*a)[...,None],.5+.05*a,np.zeros(p.shape,'f'),.5+.004*a,p.slope('PaintedMetal014',3.,7.,3)
 back=p.N[...,1].mean()>.3;p.ao=np.maximum(p.ao,.42);G=G_(p,40*back);G0,G1,G2,G3,G4=G;gm,rm,rt,gt=game();grey,red=at(p,gm),at(p,rm);side=np.abs(p.N[...,1])<.6
 if side.mean()>.5:grey=.35+.22*G1+.1*G2;red=.62+.2*G1
 c,r,mm,g,rd=layers(p,G,grey,red,at(p,rt)*np.array((1.06,1.02,1.),'f'),at(p,gt)*.55+np.array((168,176,186),'f')*.45);q=soil(p)
 L=[(x,z-14,7,150) for x,z in BOLTS]+[(x,1010,5,130) for x in(-550,-500,-490,497,560)]+([(XE_-d,z-26,6,110) for z in HZ for d in(32,120,208,300,384,452)] if not back else [])+[(-140,1310,5,120),(-60,1306,8,190),(70,1308,6,150),(160,1310,5,110)]*(not back);c,r=runs(p,c,r,L)
 sc=step(q.scr,.5,.95)*(~side);bare=sc*g;c=mix(c,.5*bare,(206,206,200));mm=mm-.07*sc
 d=np.abs((p.x+305)*.88+(p.z-262)*.47)+1.3*G3;t=np.abs((p.x+305)*-.47+(p.z-262)*.88);k=step(4.2-d,0,1.6)*step(104-t+9*G3,0,14);m=.75*k*step(G4+.5*G3,-.8,.2);c=mix(c,.85*k,(186,176,152));r=over(r,.42,k);mm=mm-.28*k+.3*ga(d-5.2,1.2)*(t<104) # fresh gouge of the old picture, bright steel with a thrown up lip
 k=step(150-p.z+45*G1+22*G2,0,130);c=mix(c,.42*k,(62,46,38));r=r+.05*k
 if not back:d=np.maximum(np.abs(p.x-15)-190,np.abs(p.z-1528.5)-222.5);k=np.exp(-np.maximum(d,0)/7.);c=mix(c,.45*k,(58,44,38))
 s=p.slope('Rust004',2.4,20.,3)*(1-.93*np.maximum(g,.75*rd))[...,None]+relief(p,mm*1.6);return dirt(p,q,c,sat(np.clip(r,.3,.97)),sat(m),H_(mm),s,grime=(54,40,33),dust=(150,134,116))
XE_=667.
face=inside=leaf
def grain(p,c,mm,seed,k):
 "Skin of small rusted iron: grains and pits of about a millimetre, darker in the pits, orange on the crusts."
 f1,f2=patches(p,seed+91,2.1),patches(p,seed+92,1.05);f3=patches(p,seed+93,max(.42,1.6/max(p.s,.5)))*np.maximum(step(p.s,3.,4.5),1.6*(np.max(k)>2));c=c*(1+k*(.20*f1+.15*f2+.17*f3))[...,None];mm=mm+k*.03*f3;pit=step(-f1-.5*f2,.75,1.25)*step(k,0,.4);cr=step(f1+.6*f2,.9,1.6)*step(k,0,.4)
 return mix(mix(c,.62*pit,(58,36,30)),.40*cr,(188,112,66)),mm+k*(.05*f1+.03*f2)-.16*pit
def old(p,w,tone,keep,seed,rt=(132,72,44),metal_=None,bright=0.,fine=0.):
 """Painted iron that has rusted: keep is how much of its paint is left (about -1 to 1). Edges go first. metal_: colour of bare metal where hands and moving parts keep it bright."""
 a=sc1(p,'PaintedMetal014','Roughness',3.,seed)
 if not w:return full(p,tone)*(1+.03*a)[...,None],.55+.05*a,np.zeros(p.shape,'f'),.5+.004*a,p.slope('PaintedMetal014',3.,8.,seed)
 p.ao=np.maximum(p.ao,.4);G=G_(p,seed);G0,G1,G2,G3,G4=G;crest=cv.GaussianBlur(p.crest,(0,0),max(.6,.8*p.s));v=sat(.5+.45*(keep+.45*G1+.25*G0+.4*G2)-.55*crest);c,r,mm,g,rd=layers(p,G,v*0,v,rt,tone,tone);q=soil(p);m=np.zeros(p.shape,'f')
 if fine:c,mm=grain(p,c,mm,seed,fine*(1-.35*rd))
 if metal_ is not None:k=step(bright+.6*crest+.25*G3+.2*G2,.55,.85);c=over(c,full(p,metal_)*(1+.06*a+.05*G4)[...,None],k);r=over(r,.36+.05*a+.05*G3,k);m=k;mm=over(mm,.02*G4,k)
 s=p.slope('Rust004',2.8,24.,seed)*(1-.85*np.maximum(rd,m))[...,None]+relief(p,mm*1.6);return dirt(p,q,c,sat(np.clip(r,.22,.97)),m,H_(mm),s,grime=(48,36,30),dust=(148,132,114))
RED=(152,74,63)
def angle(p,w):
 o=old(p,w,(192,90,74),.85-.4*step(260-p.z,0,220).mean(),7)
 return o
def rivet(p,w):return old(p,w,(250,132,100),1.35,9,rt=(250,138,90),fine=1.7) if 'rivet_e' in p.key or 'rivet_b' in p.key else old(p,w,(134,90,78),.6,9,rt=(116,78,60),fine=2.4)
def channel(p,w):
 o=list(old(p,w,(160,78,67),.75,11))
 if w and np.abs(p.N[...,1]).mean()>.4:o[0],o[1]=runs(p,o[0],o[1],[(x,z-10,6,70) for x,z in BOLTS],k0=.7)
 return tuple(o)
def iron(p,w):
 z=np.min([np.abs(p.z-h) for h in HZ],0);bar='wall_leaf' in p.key or 'strap' in p.key;knee=bar and (p.y.mean()<-66);o=old(p,w,RED,-.35,13,rt=(122,68,44),metal_=(152,149,142),bright=(.5*ga(np.abs(z-25.4),3.)+.12) if knee else -.05)
 return o
def irivet(p,w):
 if 'notice' in p.key:return old(p,w,(110,76,54),-.9,16,rt=(122,66,38),fine=4.4)
 if 'strap' in p.key:return old(p,w,(126,72,64),-.75,15,rt=(118,72,60),fine=3.4)
 return old(p,w,(255,136,84),-.75,15,rt=(255,138,80),fine=3.8)
def bolt(p,w):
 if 'ch_nut' in p.key:return old(p,w,(142,96,88),-.7,19,rt=(126,92,80),metal_=(142,138,142),bright=.12,fine=1.) # brown and purple crust, grey steel on the flats
 if 'wall_' in p.key:return old(p,w,RED,-.6,18,rt=(140,80,48),fine=1.)
 return old(p,w,(160,76,64),.35,17,rt=(124,68,44),fine=1.)
def zinc_(p,w,left,seed,tone=(170,173,174),bloom=1.):
 "Zinc plated steel out of doors: dull white bloom, rust at every edge and hole, worn bright where parts rub."
 a=sc1(p,'Metal055A','Roughness',2.6,seed);p.ao=np.maximum(p.ao,.72);c=full(p,tone)*(1+.03*a)[...,None];z=np.zeros(p.shape,'f')
 if not w:return c,.34+.04*a,z+.95,z+.5+.004*a,p.slope('Metal055A',2.6,2.,seed)
 G=G_(p,seed);G0,G1,G2,G3,G4=G;crest=cv.GaussianBlur(p.crest,(0,0),max(.6,.8*p.s));k=step(-left+.5*G1+.55*G2+.4*G3+.25*G4+.7*crest+.8*sat(.8-p.ao),.0,.30);rc,rr,mm=rust_(p,G,(136,76,44));bl=bloom*step(G2+.8*G3+.5*G1,.1,1.2);c=mix(c,.55*bl,(196,198,194));r=.40-.13*(1-bloom)+.06*a+.26*bl;m=.95-.22*bl;halo=sat(cv.GaussianBlur(k,(0,0),max(.8,2.2*p.s))*1.8)*(1-k);c=mix(c,.55*halo,(168,118,70));r=r+.15*halo;m=m*(1-.6*halo)
 c=over(c,rc,k);r=over(r,rr,k);m=m*(1-k);s=p.slope('Rust004',3.,24.,seed)*k[...,None]+relief(p,over(.12+0*mm,mm,k)*1.6);return dirt(p,soil(p),c,sat(np.clip(r,.2,.96)),sat(m),H_(over(.12+0*mm,mm,k)),s,grime=(46,36,30),dust=(150,136,118))
def hasp(p,w):return zinc_(p,w,.62 if 'leaf' in p.key or 'staple' in p.key else .45,21)
def pinbolt(p,w):return zinc_(p,w,1.25,23,(182,183,181),1.)
def rebar(p,w):
 a=sc1(p,'Rust004','Color',3.,5);c=full(p,(104,62,42))*(1+.1*a)[...,None];z=np.zeros(p.shape,'f');rib=step(np.cos((p.z+.8*(p.x-781)+.2*(p.y))*2*np.pi/8.5),.55,.85)
 if not w:return c,.8+.04*a,z,z+.5+.004*a,relief(p,.9*rib)
 G=G_(p,25);rc,rr,mm=rust_(p,G,(118,66,42));return dirt(p,soil(p),rc,rr,z,H_(mm),p.slope('Rust004',3.,26.,5)+relief(p,mm+.9*rib),grime=(50,36,30),dust=(152,138,120))
# --- concrete
def flat2d(p):
 "Two directions in the face a point lies on; the faces are square to each other nearly everywhere."
 i=np.abs(p.N).argmax(2);return np.where(i==0,p.y+400*(p.x>0),p.x),np.where(i==2,p.y+3000,p.z)
def gravel(u,v,seed,cell,lo,hi,where):
 "Stones that lie bare: height mm, own number, 0-1 how deep between them."
 H=np.zeros(u.shape,'f');I_=np.zeros(u.shape,'f')
 if not where.any():return H,I_
 a,b=u[where],v[where];g=np.random.default_rng(seed);L=A_(a.min()-cell,b.min()-cell);nx,ny=np.ceil((A_(a.max(),b.max())+2*cell-L)/cell).astype(int)+1;X,Y=np.meshgrid(np.arange(nx),np.arange(ny),indexing='ij');m=nx*ny;q=np.c_[X.ravel(),Y.ravel()]*cell+L+g.uniform(0,cell,(m,2));R=g.uniform(lo,hi,m);el=g.uniform(.62,1.,m);an=g.uniform(0,3.14,m);sq=g.uniform(2.,3.4,m);_,j=cKDTree(q).query(np.c_[a,b],k=3,workers=4);best=np.zeros(len(a));idn=np.zeros(len(a))
 for c in range(3):
  i=j[:,c];x,y=a-q[i,0],b-q[i,1];x,y=x*np.cos(an[i])+y*np.sin(an[i]),(-x*np.sin(an[i])+y*np.cos(an[i]))/el[i];r=(np.abs(x)**sq[i]+np.abs(y)**sq[i])**(1/sq[i])/R[i];h=np.where(r<1,(1-np.clip(r,0,1)**2.6)*R[i]*.34*(.75+.5*((i*7)%5)/5),0);t=h>best;best[t]=h[t];idn[t]=i[t]%89+1
 H[where]=best;I_[where]=idn;return H,I_
STONE=np.array([(120,122,126),(142,144,146),(104,108,114),(158,156,150),(132,126,118),(150,138,122),(112,112,112),(172,172,168),(126,130,136),(98,96,96),(146,128,112)],'f')
def stones(c,I_,k):t=STONE[(I_.astype(int)*5)%len(STONE)]*(1+.012*((I_%7)-3))[...,None];return over(c,t,k)
def concrete(p,w):
 a=sc1(p,'Concrete034','Color',2.4,3);b=sc1(p,'Concrete047A','Color',2.2,4);u,v=flat2d(p);z=np.zeros(p.shape,'f');W=broken(p,BREAKS);G=G_(p,60);G0,G1,G2,G3,G4=G;hole=W.on
 e=.30+.42*G0*.6+.34*G1+.24*G2+.14*G3+.05*G4+.5*p.crest+.5*ga(W.rim-1,.5)*W.rim+.35*step(420-p.z,0,400);wash=step(e,.0,.10)*(1-hole);deep=step(e,.05,.9)*(1-hole);w1=(e>-.05)&(hole<.99)
 H1,I1=gravel(u,v,7,15.,5.5,9.5,w1);H2,I2=gravel(u,v,8,7.,2.4,4.2,w1);H1=H1*(I1%10<3.5);H2=H2*(I2%10<3);H1=np.minimum(H1,1.5+.25*G3);H2=np.minimum(H2,.8);big=H1>.02;H=np.maximum(H1,.75*H2);I_=np.where(big,I1,I2);on=step(H+.12*G4,.15,.6) # few stones, half buried, tops worn flat
 sand=patches(p,83,2.2);pit=step(patches(p,84,4.)+.5*patches(p,85,11),1.35,2.)
 skin=full(p,(160,160,157))*(1+.10*a+.065*b+.05*sand)[...,None];skin=mix(skin,.35*step(G1+.5*G2,.2,1.5),(132,133,134));skin=mix(skin,.35*step(-G1+.6*G2,.4,1.6),(172,171,166))
 mort=full(p,(134,132,127))*(1+.10*b+.09*G4+.05*G3)[...,None];mort=mix(mort,.35*step(G2,.3,1.5),(98,98,97));mort=mort*(1+.10*sand)[...,None];mort=mix(mort,.55*pit,(78,77,74));ex=stones(mort,I_,on*(.12+.55*deep));ex=ex*(1+.05*G4+.05*a)[...,None]
 c=over(skin,ex,wash);r=over(.74+.05*a+.05*G1-.04*G2+.02*G3,.93+.03*G4-.12*on+.03*G2,wash);mm=over(.0*a+.12*G3+.05*G4,-.7-1.2*deep+H*(.25+.75*deep)+.20*sand+.12*G4-1.1*pit,wash)
 hol=step(patches(p,81,5.)+.3*G1,2.05,2.25)*(1-wash)*(1-hole);c=mix(c,.75*hol,(84,83,80));mm=mm-1.6*hol # air holes in the skin
 bf=full(p,(164,161,153))*(1+.08*b+.06*G4)[...,None];bf=mix(bf,.35*step(G2+.6*G3,.2,1.4),(138,133,124));so=step(W.stone,.4,.6);bf=stones(bf,W.stone,.85*so)*(1+.04*G4)[...,None];c=over(c,bf,hole);r=over(r,.93-.10*so,hole);mm=over(mm,W.mm+.22*G4+.14*G3,hole)
 rim=W.rim*(1-hole);c=mix(c,.30*rim*step(G3,-.6,.9),(182,180,173))
 K_=crack(p,CRACKS);c=mix(c,.92*K_.on,(34,32,30));c=mix(c,.30*K_.lip*(1-K_.on),(88,84,78));mm=mm+K_.mm;r=r+.04*K_.on
 if w:
  q=soil(p);st=streaks(u,p.z,51,22,520);vert=np.abs(p.N[...,2])<.5;k=step(st+.5*G2,.35,1.9)*vert;c=mix(c,.38*k*(1-.6*hole),(92,92,88));k=step(streaks(u,p.z,53,9,260)+.4*G2-.8,.0,1.4)*vert*step(2376-p.z,0,30);c=mix(c,.28*k,(70,70,68))
  k=step(260-p.z+90*G1+40*G2,0,260);c=mix(c,.38*k,(88,82,72));k=step(G1+.6*G2+.9*step(200-p.z,0,200)-.9,.0,1.1)*(1-.5*hole);c=mix(c,.26*k,(96,104,78)) # damp foot, green film
  fr=step(-p.N[...,1],-.2,.5)+(1-step(-p.N[...,1],-.2,.5))*.35
  L=[(717.5,h+s-14,5.5,150) for h in HZ for s in(-50,0,50)]+[(724,h-78,20,170) for h in HZ]+[(752,h-78,9,120) for h in HZ]+[(-713,1128,12,190),(-690,1128,7,120)];c1,r=runs(p,c,r,L,(126,68,36),.72);c=over(c,c1,sat(fr))
  d=np.hypot(p.x-781,p.y+32.5);k=np.exp(-np.maximum(d-7,0)/9.)*step(212-np.abs(p.z-660),-8,10);c=mix(c,.75*k*(.7+.3*step(G3,-.8,.8)),(134,72,38));k=ga(p.x-790-6*G1,22)*step(478-p.z,-5,20)*np.exp(-np.maximum(478-p.z,0)/170)*step(streaks(u,p.z,57,7,240),-.7,1.);c=mix(c,.6*k,(132,74,40)) # the bar bleeds rust
  k=K_.lip*step(streaks(u,p.z,59,12,90)+.4*G2,.5,1.5)*(1-K_.on);c=mix(c,.4*k,(206,204,196)) # lime washed out of the cracks
  mk=dirt(p,q,c,sat(np.clip(r,.5,.98)),z,H_(mm*.4),p.slope('Concrete034',2.4,10.,3)*.6+relief(p,mm),grime=(74,70,63),dust=(158,152,140));return mk
 return c,sat(np.clip(r,.5,.98)),z,H_(mm*.4),p.slope('Concrete034',2.4,10.,3)*.6+relief(p,mm)
# --- notice: enamelled steel plate
K=5
@lru_cache(1)
def art():
 "White letters on red and dark letters below, 380 by 445, words and places of the game's sign."
 W_,H_=380*K,445*K;a=Image.new('L',(W_,H_),0);b=Image.new('L',(W_,H_),0)
 for im,ft,rows in((a,'ariblk.ttf',(('DANGER',.05,.95,18,118),('HIGH',.24,.76,134,235),('VOLTAGE',.05,.95,250,350))),(b,'arial.ttf',(('NOT FOR PUBLIC',.14,.88,445,508),('USE. VIOLATORS WILL',.05,.95,555,615),('BE PROSECUTED.',.15,.89,660,722)))):
  f=font(ft,420)
  for t,x0,x1,y0,y1 in rows:
   q=f.getbbox(t);cap=f.getbbox('H');g=Image.new('L',(q[2]-q[0],cap[3]-cap[1]+60),0);ImageDraw.Draw(g).text((-q[0],30-cap[1]),t,fill=255,font=f);k=(y1-y0)/900*H_/(cap[3]-cap[1]);g=g.resize((int((x1-x0)*W_),int(g.height*k)),Image.LANCZOS);im.paste(g,(int(x0*W_),int(y0/900*H_-30*k)),g)
 return np.asarray(a).astype('f')/255,np.asarray(b).astype('f')/255
def notice(p,w):
 fr=(p.N[...,1]<-.6).astype('f');x,y=(p.x-15+190),(1751-p.z);look=lambda t:cv.remap(cv.GaussianBlur(t,(0,0),max(.3,.35*K/max(p.s,1e-3))),np.float32(x*K-.5),np.float32(y*K-.5),cv.INTER_LINEAR)*fr;W1,B1=art();wh,bl=look(W1),look(B1);top=step(181.-y,-.25,.25)*fr
 a=sc1(p,'PaintedMetal009','Roughness',3.,3);c=full(p,(208,209,200))*(1+.012*a)[...,None];c=mix(c,top*(1-wh),(146,26,27));c=mix(c,.93*bl,(34,30,34));r=.24+.04*a;m=np.zeros(p.shape,'f')
 if not w:return c,r,m,m+.5+.004*n(top),relief(p,.05*np.maximum(top*(1-wh),bl))
 G=G_(p,21);G0,G1,G2,G3,G4=G;q=soil(p);c=mix(c,.25*step(G0+.6*G1,-.3,1.5),(186,182,158));t=streaks(p.x,p.z,41,13,330);k=step(t+.5*G2+.35*step(y,170,440),.3,1.6)*(.35+.65*step(y,120,380));c=mix(c,.66*k,(110,118,58));k2=step(streaks(p.x,p.z,43,6,220)+.4*G2,.9,1.9)*(.3+.7*step(y,100,300));c=mix(c,.5*k2,(74,82,44));r=r+.30*k+.1*k2 # algae in the rain lines, as on the game's sign
 e=np.minimum(np.minimum(x,380-x),np.minimum(y,445-y));holes=np.min([np.hypot(x-X,y-Y) for X in(14,366) for Y in(14,431)],0);chip=np.full(p.shape,9.,'f');g=np.random.default_rng(12)
 spots=[(X+g.uniform(-3,3),Y+g.uniform(-3,3),g.uniform(9,14)) for X in(14,366) for Y in(14,431)]+[(238,2,15),(262,-2,11),(379,214,17),(381,236,10),(1,300,13),(96,444,16),(118,447,9),(302,151,9.5),(71,236,6),(183,386,7.5),(346,96,5),(24,160,4.5)]
 for X,Y,R in spots:chip=np.minimum(chip,np.hypot(x-X,(y-Y)*g.uniform(.8,1.2))/R*(1+.16*G2+.13*G3+.06*G4))
 ch=step(1-chip,-.02,.03)*fr;core=step(.72-chip+.09*G3+.05*G4,-.02,.05)*fr;ring=ch*(1-core);c=over(c,full(p,(30,33,42)),ch);r=over(r,.30+.05*G3,ch);rc,rr,mm=rust_(p,G,(134,70,40));c=over(c,rc,core);r=over(r,rr,core) # enamel springs off in shells: dark ground coat first, then rusting steel
 lipc=ga(chip-1.03,.035)*fr*(1-ch);c=mix(c,.6*lipc,(226,226,218));hair=np.min([np.abs(chip-f-.05*G2) for f in(1.28,1.55)],0);c=mix(c,.30*step(.02-hair,0,.012)*(chip<1.7),(90,84,72))
 L=[(X-175,1751-Y-.6*R,R*.38,55+5*R) for X,Y,R in spots];c,r=runs(p,c,r,L,(136,76,40),.72);ed=step(3.2-e+1.1*G3+.8*G2,0,1.);c=mix(c,.8*ed*(1-ch),(92,56,40));r=r+.3*ed
 k=step(q.scr,.5,.95);c=mix(c,.25*k,(206,202,190));r=r+.12*k+.16*step(G1+.5*G2,-.2,1.2);h=.35*(1-ch)-.0+.06*np.maximum(top*(1-wh),bl)*(1-ch)+.18*ring*0+core*(.0+mm)
 return dirt(p,q,c,sat(np.clip(r,.2,.95)),m,H_(h),relief(p,h*1.7)+p.slope('PaintedMetal009',3.,2.5,3)*(1-core)[...,None],grime=(64,60,46),dust=(158,150,130))
if __name__=='__main__':run(globals())
