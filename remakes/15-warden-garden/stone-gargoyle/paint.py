"""Old gray cast stone: every texture point is measured against the full clay figure (field.npz), so the relief of the sculpture is in the
normal map, and dirt sits where the figure is hollow. All patterns are laid out in space, so nothing shows where texture pieces meet.
The statue stands twice in the garden: no single cracks, letters or stains that would give the copy away."""
from painter import *
from scipy.ndimage import map_coordinates as mc,gaussian_filter as gf
from scipy.spatial import cKDTree
Z=np.load(D/'field.npz');STEP=float(Z['H']);SOLID={}
def solid(n):
 if n not in SOLID:
  f=Z[n+'F'].astype('f4')/100;SOLID[n]=(f,Z[n+'lo'],[gf(f,s)[::2,::2,::2] for s in(2.2,6.)])
 return SOLID[n]
def read(a,lo,P,h):return mc(a,((P-lo)/h).T,order=1,mode='nearest')
def cloud(P,seed,mm,squash=(1,1,1)):
 "Soft noise in space, about -3 to 3, one lump per mm."
 if seed not in SOLID:t=gf(np.random.default_rng(seed).standard_normal((72,)*3).astype('f4'),1.15,mode='wrap');SOLID[seed]=t/t.std()
 return mc(SOLID[seed],(P*np.array(squash)/mm*2.6+36).T%72,order=1,mode='grid-wrap')
def figure(p,n):
 "Relief of the clay figure as slopes, height and hollows, for the points that are painted."
 f,lo,(c1,c2)=solid(n);on=p.on|(np.abs(p.P).sum(2)>0);P=p.P[on].astype('f8');q=np.zeros((len(P),3),'f4')
 for a in range(3):e=np.eye(3)[a]*STEP*.8;q[:,a]=read(f,lo,P+e,STEP)-read(f,lo,P-e,STEP)
 q/=np.linalg.norm(q,axis=1)[:,None]+1e-6;N=p.N[on];N=N/(np.linalg.norm(N,axis=1)[:,None]+1e-6);bad=(q*N).sum(1)<.35;q[bad]=N[bad];t=[]
 for ax in(1,0):
  a=np.roll(p.P,-1,ax)-p.P;b=p.P-np.roll(p.P,1,ax);la,lb=np.linalg.norm(a,axis=2),np.linalg.norm(b,axis=2);far=4./p.s+.6;oa=(la<far)&(la>1e-5)&on&np.roll(on,-1,ax);ob=(lb<far)&(lb>1e-5)&on&np.roll(on,1,ax);v=(a*oa[...,None]+b*ob[...,None])[on];v-=N*(v*N).sum(1)[:,None];t.append(v/(np.linalg.norm(v,axis=1)[:,None]+1e-6))
 c=np.maximum((q*N).sum(1),.35);s=np.zeros((*p.shape,2),'f4');s[on]=np.clip(np.stack([(q*t[0]).sum(1)/c,-(q*t[1]).sum(1)/c],1),-1.6,1.6)
 return on,P,N,q,s,read(c1,lo,P,STEP*2),read(c2,lo,P,STEP*2)
def carved(p,w,n):
 on,P,N,q,S,a,b=figure(p,n);full_=lambda v,z=0.:(lambda o:(o.__setitem__(on,v),o)[1])(np.full(p.shape,z,'f4'))
 g1,g2,g5,g14,g40,g130=[cloud(P,20+i,m) for i,m in enumerate((2.2,3.6,6.5,16,46,150))]
 hollow=sat(-a/2.2)*.75+sat(-b/7.)*.6;ridge=sat((a-1.1)/2.4);ao=sat(p.ao[on]);up=q[:,2];u_=step(-up,.05,.6)*step(P[:,2],60,25);ao=ao*(1-u_)+.62*u_;
 if n=='block':ao=np.maximum(ao,.66*step(up,.4,.8)) # under the paws: the far levels show a little of it
 else:k_=step(np.sqrt((P[:,0]/95)**2+((P[:,1]+425)/95)**2+((P[:,2]-685)/100)**2),1.15,.8);ao=np.maximum(ao,.5*k_);hollow=hollow*(1-.5*k_);k_=step(np.sqrt(((np.abs(P[:,0])-66)/42)**2+((P[:,1]+556)/42)**2+((P[:,2]-830)/30)**2),1.15,.6);ao=np.maximum(ao,.8*k_);hollow=hollow*(1-.72*k_) # closed eyes: no dark corner
 p.ao=np.array(p.ao,'f4');p.ao[on]=ao;H=np.zeros(len(P),'f4')
 g3=cloud(P,27,4.4);pits=.75*np.maximum(step(g5+.35*g2,1.35,2.1),.8*step(g3+.25*g1,1.3,2.0));holes=.7*step(g14+.4*g5,2.2,2.8)
 H+=.15*g1+.15*g2+.13*g5+.32*g14+.35*g40-.75*pits-1.1*holes
 c=np.array([[158,156,149]],'f4')*(1+.075*g130+.05*g40+.055*g1+.055*g2)[:,None];M=lambda c,k,t:c*(1-np.clip(k,0,1)[:,None])+np.array(t,'f4')*np.clip(k,0,1)[:,None]
 c=M(c,.30*step(g40+.5*g14,.1,1.5),(122,122,118));c=M(c,.5*pits+.6*holes,(74,69,62));lo=cloud(P,51,235)+.65*cloud(P,52,100)+.3*cloud(P,53,42);c=M(c,.42*step(lo,.15,1.7),(188,187,180));c=M(c,.46*step(-lo,.2,1.8),(94,93,88));r=.84+.03*g2+.035*g14+.05*g40+.03*g130
 if w:
  # rain keeps ridges and tops pale, dirt stays in hollows and under overhangs, and runs down in soft streaks
  run=cloud(P,31,30,(1,1,.16))+.6*cloud(P,32,11,(1,1,.14))
  c=M(c,.60*ridge*(.65+.35*sat(up+.3))+.30*sat(up-.1)*sat(1-1.4*hollow),(184,180,169))
  dirt_=sat(1.7*hollow*(.8+.16*g14+.10*g5)+1.0*sat(.80-ao)*(1+.2*g14)+.14*step(-up,.1,.8)+.30*step(g40+.8*g130+.5*g14,.9,2.6));c=M(c,.86*dirt_,(66,62,56));r+=.05*dirt_
  c=M(c,.40*step(run+.35*g40,.5,2.0)*sat(1-np.abs(up)*1.1),(88,80,70))
  c=M(c,.24*step(cloud(P,33,55,(1,1,.55))-.5*g130+.55*g14+.25*g5,.2,2.9),(112,103,90)) # brown stain
  zone=step(g130+.5*g40,-.1,1.3)*step(up,-.35,.45)*sat(1.15-hollow)
  for sd,mm,lo_,hi_,k,t in((41,24,1.25,1.5,.62,(164,163,150)),(42,15,1.35,1.7,.55,(142,136,118)),(43,11,2.1,2.4,.40,(98,98,86))): # lichen: pale gray, ochre, dark
   l=cloud(P,sd,mm)+.28*g5+.12*g2;x=zone*step(l,lo_,hi_);rim=x*(1-step(l,hi_+.12,hi_+.55));c=M(c,k*x*(.8+.12*g2),t);c=M(c,.22*rim,(188,184,170));H+=.35*x+.12*rim;r+=.03*x
  low=step(P[:,2],420,40)*step(hollow+.25*g14+.12*g5,.35,1.);c=M(c,.20*low,(84,86,62)) # a breath of moss low down
 ao_=np.maximum(ao,.25);c=c*(.80+.20*ao_)[:,None];C=np.zeros((*p.shape,3),'f4')+np.array([120,116,108],'f4');C[on]=np.clip(c,20,215)
 Hh=full_(H);gy,gx=np.gradient(cv.GaussianBlur(Hh,(0,0),.55));fine=np.stack([-gx,gy],-1)*p.s;edge=cv.erode(on.astype('u1'),np.ones((5,5),'u1'),borderValue=0)>0;fine*=edge[...,None]
 return C,sat(full_(r,.86)),np.zeros(p.shape,'f4'),.5+.03*Hh,S+np.clip(fine,-1.3,1.3)
def stone(p,w):return carved(p,w,'block' if p.key.startswith('block') else 'beast')
def horn(p,w):
 "Claws and teeth: the same stone, rubbed smoother, darker at the root."
 P=p.P.reshape(-1,3).astype('f8');g=[cloud(P,20+i,m).reshape(p.shape) for i,m in enumerate((2.2,3.6,6.5,16))];v=p.v/max(1e-3,float(p.v.max()));tip=np.maximum(v,1-v) if p.key.endswith('root') else v
 c=np.zeros((*p.shape,3),'f4')+np.array([146,141,131],'f4');c*=(1+.05*g[0]+.05*g[1])[...,None];H=.08*g[0]+.10*g[1]+.10*g[2]
 if w:c=mix(c,.75*step(tip,.45,.0),(78,70,60));c=mix(c,.35*step(g[3]+.4*g[2],.4,1.6),(104,92,76));c=mix(c,.30*step(tip,.6,1.),(172,166,154))
 gy,gx=np.gradient(cv.GaussianBlur(H.astype('f4'),(0,0),.6));return c,sat(.80+.03*g[1]),0*H,.5+.03*H,np.stack([-gx,gy],-1)*p.s
if __name__=='__main__':run(globals())
