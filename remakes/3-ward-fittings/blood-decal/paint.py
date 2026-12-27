"""python -X utf8 paint.py [sheet names] [clean] [worn]. Dried blood: thin serum film with drying lines, dark cracked clots, wiped streaks, small drops."""
from pathlib import Path
exec(compile((Path.cwd().parents[2]/'Office/Kit/vessel_paint.py').read_text(encoding='utf8'),'vessel_paint','exec'))
from scipy.spatial import cKDTree
import re,ast
ga=lambda d,s:np.exp(-(np.asarray(d,'f')/s)**2)
_t=Path('shape.py').read_text(encoding='utf8');WASH=np.array(ast.literal_eval(re.search(r'^WASH=(.*)$',_t,re.M)[1]));CLOTS={k:np.array(v) for k,v in ast.literal_eval(re.search(r'^CLOTS=(.*)$',_t,re.M)[1]).items()}
X0,Y0,Q=-560.,-460.,2. # field pictures: corner and points per millimetre
def field(L):
 "Distance to an outline in millimetres, positive inside."
 m=np.zeros((int(1050*Q),int(1050*Q)),'uint8');cv.fillPoly(m,[np.int32((L-[X0,Y0])*Q*16)],1,shift=4);return ((cv.distanceTransform(m,cv.DIST_L2,5)-cv.distanceTransform(1-m,cv.DIST_L2,5))/Q).astype('f')
FW=field(WASH);FC={k:field(v) for k,v in CLOTS.items()};FA=np.max(np.stack(list(FC.values())),0);FB=np.max(np.stack([f for k,f in FC.items() if k[0]!='s']),0)
def at(F,x,y):return cv.remap(F,np.float32((x-X0)*Q),np.float32((y-Y0)*Q),cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
def cells(x,y,size,seed,on):
 "Crack net: distance to the nearest border between plates, and a value of its own for each plate."
 g=np.random.default_rng(seed);n=int(1100/size);G=np.stack(np.meshgrid(np.arange(n),np.arange(n)),-1).reshape(-1,2)*size+g.uniform(-.42,.42,(n*n,2))*size+[X0,Y0];E_=np.full(x.shape,99.,'f');V_=np.full(x.shape,.5,'f');
 if not on.any():return E_,V_
 d,i=cKDTree(G).query(np.stack([x[on],y[on]],1),k=2,workers=-1);a,b=G[i[:,0]],G[i[:,1]];w=np.linalg.norm(a-b,axis=1);e=(d[:,1]**2-d[:,0]**2)/(2*np.maximum(w,1e-3));E_[on]=e;V_[on]=g.uniform(0,1,len(G)).astype('f')[i[:,0]];return E_,V_
def crust(p,x,y,d,mid):
 "Color, roughness and height of a clot; d = distance to its edge, positive inside; mid = its middle. Smooth black rim with short cracks running in, a fine pale net inside, one side still dark red."
 on=d>-.6;G1,G2,G3=patches(p,3,60),patches(p,5,14),patches(p,7,2.6);u,v=x-mid[...,0],y-mid[...,1];R=np.hypot(u,v);an=np.arctan2(v,u);arc=an*np.maximum(np.round(R/18)*18,18.)
 e,k1=cells(x+1.6*patches(p,11,9),y+1.6*patches(p,13,9),9.,5,on);f,k2=cells(x+.7*G3,y-.6*patches(p,15,2.6),3.4,9,on);q,k3=cells(np.clip(arc*1.+.5*G3,-400,400),d*.16+60,5.5,21,on)
 inn=step(d,7,15);red=step(np.cos(an-.7)+.5*G1+.25*G2,.55,1.15)*step(d,26,3);open_=sat(.6+.45*G1+.35*G2)*inn*(1-.8*red);cr=ga(e,.15+.22*open_)*step(open_,.15,.5);fi=ga(f,.15)*sat(open_*1.1-.05)*step(G2+.6*G3,-1.2,.3);rad=ga(q,.17)*step(d,1.,2.5)*step(d,19,8)*(1-.85*red)*step(G2+.8*(k3-.5),-.9,.1)
 c=full(p,(40,9,7))*(1+.12*(k1-.5)*inn+.05*G2+.04*G3)[...,None];c=mix(c,.80*red,(74,10,10));c=mix(c,.55*ga(d-.5,1.2),(66,12,10));c=mix(c,.55*cr,(104,66,48));c=mix(c,.36*fi,(90,56,42));c=mix(c,.45*rad,(96,58,42))
 r=.44+.05*G2+.30*inn+.08*(k1-.5)*inn+.2*cr+.1*rad+.05*G3-.04*red;h=.22*ga(d-4.,2.8)+.09*inn*(k1-.5)-.34*cr-.14*fi-.13*rad+.05*G3*inn;return c,r,h,inn
def middle(x,y):
 "Middle of the clot each point belongs to."
 K=list(FC);i=np.argmax(np.stack([at(FC[k],x,y) for k in K]),0);return np.array([CLOTS[k].mean(0) for k in K],'f')[i]
def film(p,w):
 x,y=p.x,p.y;p.ao=np.maximum(p.ao,.9);G1,G2,G3,G4=patches(p,31,95),patches(p,33,26),patches(p,35,8),patches(p,37,2.4);X,Y=x+4.*G2+1.7*G3+.45*G4,y+4.*patches(p,39,26)+1.7*patches(p,41,8)+.45*patches(p,43,2.4)
 d=at(FW,X,Y);dc=at(FA,x+.8*G3,y+.8*patches(p,45,8));db=at(FB,X,Y);ins=step(d,-.3,.5);cx,cy=x+40,y-35;R=np.hypot(cx,cy);A_=np.arctan2(cy,cx)
 near=np.exp(np.minimum(db,0)/52.);wipe=np.sin(R/13.+2.2*G1+1.1*G2)+.5*np.sin(R/4.6+1.4*G2+.6*G3);wipe=wipe*sat(.5+.6*G1) # wiped round with a cloth while it was still wet
 lines=1.*ga(d-1.1,.95+.35*G3)+.42*ga(d-24-7*G1-3*G2,1.3)*sat(.6+.5*G2)+.28*ga(d-49-10*G1-4*G2,1.6)*sat(.5+.6*G3)+.5*ga(db+15+5*G2,1.5)*sat(.55+.5*G2)
 a=ins*sat(.36+.24*np.exp(-(R/270)**2)+.06*G1+.04*G2+.018*G4+.085*wipe*np.exp(-(R/330)**2)+.42*near**1.2+.5*lines);c=full(p,(92,30,24));c=mix(c,sat(1.05*near+.55*lines),(82,14,10));c=c*(1+.04*G3+.03*G4)[...,None];r=.40+.06*G2-.08*sat(lines)+.05*wipe*.5+.05*G3
 h=.06*lines*ins+.012*G3
 g=np.random.default_rng(17) # drops: round, a dark ring at the edge; the farther ones are drawn out
 for i in range(112):
  t=g.normal(.9,.9) if i%3 else g.uniform(-pi,pi);q=g.uniform(150,455) if i<74 else g.uniform(190,400);px,py=-40+q*np.cos(t),35+q*np.sin(t);s=min(9.,.9*np.exp(g.normal(.35,.75))) if i<74 else g.uniform(3.5,11.5);k=1+.35*(q>300)*g.random()*(2 if i<74 else .8);u,v=(x-px)*np.cos(t)+(y-py)*np.sin(t),-(x-px)*np.sin(t)+(y-py)*np.cos(t);m=(np.abs(u)<4*s*k+3)&(np.abs(v)<4*s+3)
  if not m.any():continue
  e=np.full(p.shape,9.,'f');e[m]=np.hypot(u[m]/k,v[m])/s+.08*G3[m];on=step((e-1)*s,.22,-.22);ring=ga((e-.88)*s,.5);a=np.maximum(a,on*(.86+.12*ring));c=mix(c,on*.95,(58,12,8));c=mix(c,on*ring*.7,(40,9,6));r=r*(1-on)+.30*on;h=h+.12*on*ring
 for x0,y0,n_,sg in((80,-330,9,-1),(-230,-345,6,-1),(-60,430,7,1)): # streaks where a cloth lifted off
  for j in range(n_):
   xs=x0+(j-n_/2)*g.uniform(9,15);L_=g.uniform(30,95);v=(x-xs)-.18*(y-y0)*g.uniform(.4,1.3)-1.5*G2;u=(y-y0)*sg;k=ga(v,g.uniform(1.2,4.6))*step(u,-45,-10)*step(u,L_,L_*.25)*sat(.6+.5*G4+.3*G3);a=np.maximum(a,.42*k);c=mix(c,.5*k,(92,28,18))
 on=step(dc,-.35,.35);C,rc,hc,_=crust(p,x,y,dc,middle(x,y));halo=np.exp(np.minimum(dc,0)/3.2);a=np.maximum(a,.90*halo*(dc<0));c=mix(c,.85*halo*(dc<0),(58,12,8));a=a*(1-on)+on;c=c*(1-on[...,None])+C*on[...,None];r=r*(1-on)+rc*on;h=h*(1-on)+hc*on
 if w:
  du=sat(.10+.10*G1+.08*G2)*(1-.6*on);c=mix(c,du*.6,(132,112,96));r=r+.22*du*ins
  for x0,y0,L_,an in((-300,-60,120,.5),(170,190,90,-.7),(-120,300,150,.15)):u=(x-x0)*np.cos(an)+(y-y0)*np.sin(an);v=-(x-x0)*np.sin(an)+(y-y0)*np.cos(an)+.0006*u*u;k=ga(v,.55)*step(np.abs(u),L_/2,L_/2-25)*sat(.6+.6*G3)*(1-on);a=a*(1-.75*k);r=r+.15*k # scratched through later
 return c,sat(r),np.zeros(p.shape,'f'),np.clip(.5+h*p.s/6.,0,1),p.slope('Plastic013B',2.,2.,1)*(1-on)[...,None]+p.slope('Leather032',min(5.,1.2*float(np.median(p.s))),8.,1)*on[...,None],sat(a)
def clot(p,w):
 p.ao=np.maximum(p.ao,.8);x,y=p.x,p.y
 if p.key.startswith('flake'):d=np.full(p.shape,12.,'f')
 else:k=p.key.split('/')[0].replace('clot_','');d=at(FC.get(k,FA),x,y)
 c,r,h,inn=crust(p,x,y,d,middle(x,y));G1,G2=patches(p,3,60),patches(p,5,14)
 if w:du=sat(.16+.14*G1+.10*G2)*inn;c=mix(c,.26*du,(120,98,84));r=r+.30*du
 return c,sat(r),np.zeros(p.shape,'f'),np.clip(.5+h*p.s/6.,0,1),p.slope('Leather032',min(5.,1.2*float(np.median(p.s))),10.,1)
def back(p,w):G2,G3=patches(p,5,5),patches(p,7,1.4);return full(p,(92,38,27))*(1+.06*G2+.06*G3)[...,None],.72+.05*G2,np.zeros(p.shape,'f'),np.clip(.5+.03*G3,0,1),p.slope('Leather032',4,12.,1)
if __name__=='__main__':run(globals())
