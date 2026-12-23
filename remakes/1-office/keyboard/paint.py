"""Clean and worn surface sets. Every texel knows its place on the keyboard (texels.py), so wear follows the object, not the texture sheet."""
import sys,json,cv2 as cv,numpy as np
from math import tan,sin,cos
from pathlib import Path
from pbr import write_set
import scans as sc,layout as L
cv.setNumThreads(4);D=Path(__file__).resolve().parent;sat=lambda a:np.clip(a,0,1);n=sc.norm;F32='f'
step=lambda a,lo,hi:(lambda t:t*t*(3-2*t))(np.clip((a-lo)/(hi-lo),0,1))
def lerp(c,tone,a):return c+(np.asarray(tone,F32)-c)*a[...,None]
class Sheet:
 """One atlas with its texel positions, scan samplers and noise fixed to the object."""
 def __init__(s,mat,seed):
  z=np.load(D/f'art/raster_{mat}.npz');i=z['idx'];s.n=len(i);s.P=z['P'].reshape(-1,3)[i];s.N=z['N'].reshape(-1,3)[i].astype(F32);s.C=z['C'].reshape(-1)[i];s.names=[str(a) for a in z['names']];s.seed=seed
  s.x=s.P[...,0];s.y=s.P[...,1];s.z=s.P[...,2];b=s.z-24;s.t=s.y*L.CO+b*L.SI;s.h=-s.y*L.SI+b*L.CO # deck coordinates
  hb=-s.y*L.SI-22.3*L.CO;low=s.z<7+(s.y+L.H/2)*.04;g=np.where(low,2*hb-s.h,s.h) # below the groove the case turns back in, so the fold runs on from the bottom plate
  s.fu=s.x-g*np.clip(s.x/200,-1,1);s.fv=s.t-g*np.clip(s.t/60,-1,1) # unfolded over the case edges
  p=json.loads((D/'art/charts.json').read_text());s.k=next(v['s'] for k,v in p.items() if k.startswith(mat))*s.n;s.g=np.random.default_rng(seed)
  s.ao=cv.resize(cv.imread(str(D/f'art/ao_{mat}.png'),0),(s.n,s.n),interpolation=cv.INTER_CUBIC).astype(F32)/255;s.ao=s.ao.reshape(-1)[i];s.ao=cv.GaussianBlur(s.ao,(0,0),1.5)
 def S(s,id,kind='Opacity',m=1.,i=0):return sc.grab(id,kind,s.n,s.n,8.9/s.k*m,ox=733*i+s.seed,oy=911*i)
 def noise(s,mm,seed=0,stretch=1.):
  """Smooth random field over the object, features about mm across."""
  r=np.random.default_rng(1000*s.seed+seed);a=r.standard_normal((512,512),dtype=F32);u=s.fu/mm*stretch+97.3;v=s.fv/mm+61.7;return cv.remap(a,(u%510).astype(F32),(v%510).astype(F32),cv.INTER_CUBIC)
 def mask(s,f):
  ok=np.array([bool(f(a)) for a in s.names]);return ok[np.maximum(s.C,0)].astype(F32)
 def plan(s,im,x,y,w,h):
  """Sample a printed picture lying flat at centre x,y with size w,h in mm."""
  im=im.astype(F32)/255;q=im.shape[1]/w/s.k
  if q>1.2:im=cv.GaussianBlur(im,(0,0),q*.42)
  return cv.remap(im,((x/w+.5)*im.shape[1]-.5).astype(F32),((.5-y/h)*im.shape[0]-.5).astype(F32),cv.INTER_LINEAR,borderMode=cv.BORDER_CONSTANT,borderValue=0)
 def cuts(s,rows,seed,num=0,area=((-230,230),(-80,80))):
  """Fine tapered scratches drawn on the flat plan at 16 px per mm. rows: x,y,length,angle,count,spread,strength"""
  r=np.random.default_rng(seed);q=10;W,H=480*q,190*q;o=np.zeros((H,W),np.uint8)
  def one(x,y,l,a,v,w=1):
   b=r.uniform(-.05,.05)*l;p=None
   for t in np.linspace(0,1,9):
    e=(round((x+240+t*l*np.cos(a)-np.sin(a)*b*np.sin(np.pi*t))*q*16),round((95-y-t*l*np.sin(a)-np.cos(a)*b*np.sin(np.pi*t))*q*16))
    if p:cv.line(o,p,e,float(255*v*min(1,4*t,4*(1.1-t))),w,cv.LINE_AA,4)
    p=e
  for _ in range(num):one(r.uniform(*area[0]),r.uniform(*area[1]),2+r.exponential(7),r.uniform(0,6.28),r.uniform(.15,.7))
  for x,y,l,a,c,sp,v in rows:
   for j in range(c):k=r.normal()*sp;one(x+r.normal()*.15*l-k*np.sin(a),y+k*np.cos(a),l*r.uniform(.4,1.2),a+r.normal()*.07,v*r.uniform(.4,1),2 if j==0 else 1)
  return s.plan(o,s.x,s.y,480,190)
 def O(s,id,kind='Opacity',m=1.,i=0):
  """Scan laid over the object itself, folding over its edges, so dirt runs on across every texture seam."""
  a=sc.raw(id,kind);H_,W_=a.shape[:2];q=8.9*m;b=np.pad(a,((0,2),(0,2)),mode='wrap');return cv.remap(b,((s.fu*q+733*i)%W_).astype(F32),((-s.fv*q+911*i)%H_).astype(F32),cv.INTER_LINEAR)
 def grime(s):
  O=s.O;s.film=sat(O('SurfaceImperfections016',i=1)*1.5);s.speck=sat(O('SurfaceImperfections014',i=2)*1.5);s.lint=O('SurfaceImperfections013',i=3);s.blot=n(O('SurfaceImperfections008',m=1.4,i=4));s.hair=np.maximum(O('Scratches003',i=5),.9*O('Scratches002',i=6));s.touch=O('Fingerprints002',m=1.35,i=7);s.stain=n(O('Plastic018B','Color',m=1.15,i=8))
BEIGE=np.array([192,183,160],F32);DARKKEY=np.array([138,131,117],F32);MUD=(86,71,52);DUST=(150,141,125);SCUFF=(52,49,46)
def surface(s,c,rough=.44,deg=11,broad=.05):
 c=c+(n(s.S('Plastic013B','Color'))*1.5)[...,None]+(s.noise(60,1)*1.1)[...,None]*np.array([.7,1,1.6],F32);r=rough+broad*n(s.S('Plastic013B','Roughness'))+.022*s.noise(45,2)
 return c,r,.5+.012*n(s.S('Plastic004','Height',1.5)),sc.relief(s.S('Plastic004','Normal',2.7),deg)
def keys():
 s=Sheet('Keys',31);ids=np.array([int(''.join(q for q in a.split('|')[1] if q.isdigit())) if a.startswith('Keys') else 0 for a in s.names]);kid=ids[np.maximum(s.C,0)];K=L.KEYS;per=lambda f:np.array([f(k) for k in K],F32)[kid]
 u=s.x-per(lambda k:k['x']);v=s.t-per(lambda k:k['t']);hw=per(lambda k:k['w'])*L.U/2;hh=per(lambda k:k['h'])*L.U/2;s.fu=s.x-(s.h-8)*np.clip(u/hw*1.3,-1,1)+kid*7.3;s.fv=s.t-(s.h-8)*np.clip(v/hh*1.3,-1,1)+kid*3.1;top=s.mask(lambda a:a.endswith('z+'));tw=hw-3.15;th=hh-2.7;v_=v-.7
 edge=np.minimum(tw-abs(u),th-abs(v_)) # distance in from the rim of the top
 dark=per(lambda k:k['tone']=='dark');base=BEIGE+(DARKKEY-BEIGE)*dark[...,None];c,r,h,sl=surface(s,base,.43,10);legend=sat(1.25*s.plan(cv.imread(str(D/'art/top.png'))[...,2],s.x,s.t,480,190))*top;ink=np.array([17,17,19],F32)
 ao=sat(.30+.70*s.ao);clean=lerp(c,ink,.92*legend);write_set(D/'Clean','Keys',clean,r,0*r,sat(h),ao,2.2,slope=sl)
 s.grime();g=np.random.default_rng(5);hot={'E':.95,'A':.9,'S':.8,'T':.8,'O':.75,'I':.75,'N':.75,'R':.8,'L':.65,'':1.,'H':.6,'D':.65,'C':.55,'M':.5,'U':.5,'Backspace\n<-':.8,'Enter\n<-|':.95,'Tab\n|<->|':.6,'Shift\n^':.75,'Ctrl':.6,'down':.75,'up':.6,'left':.5,'right':.5,'Enter':.7,'Caps Lock':.3}
 use=per(lambda k:hot.get(k['words'],.06 if k['row']==0 or k['words'][:4] in('Paus','Scro','Inse','win','menu') else .42));age=np.clip(g.normal(.55,.22,len(K)),.15,1.);age=np.array([a*(.75 if k['tone']=='dark' else 1) for a,k in zip(age,K)],F32)[kid]
 yel=sat(age*(.85+.12*s.stain+.12*s.noise(14,3))+.10*(1-top));w=c*(1-yel[...,None]*np.array([.045,.095,.265],F32))
 # greasy polish where fingers land, with a darker tide line round it
 du=g.normal(0,1.2,len(K)).astype(F32)[kid];dv=g.normal(-1.0,1.,len(K)).astype(F32)[kid];rad=np.hypot((u-du)/np.maximum(tw*.78,5),(v_-dv)/(th*.8));pad=np.exp(-rad**4)*top*use;tide=.45*np.exp(-((rad-1.02)/.28)**2)*top*use*sat(.5+.35*s.noise(3,4)+.25*s.blot)
 low=sat(1-(s.h+2.6)/6.8);cav=sat((.80-s.ao)*1.5);side=1-top
 streak=sat(.55+.40*s.noise(5,5,1.2)+.25*s.blot)
 dirt=sat(side*(.50*low**1.3*(.35+.8*streak)+.30*cav*streak+.16*s.film)+top*(.16*s.film+.30*tide+.42*np.exp(-np.maximum(edge,0)/.55)*sat(.25+.45*s.noise(5,6)+.3*s.blot)+.15*(1-use)*s.film)+.10*s.speck)
 dust=sat(top*(1-.85*use)*(.30+.45*s.film+.25*s.noise(18,7)*.5)+.55*sat(s.lint-.24)*(1-.5*use)+side*.12*s.film)
 # drips and rings: dried coffee over the numpad side, seen on the photographed boards
 spill=np.zeros_like(u)
 for a,b,q in((-62,8,9),(-57,2,5),(148,-30,12),(156,-22,6),(120,22,5),(-150,-28,4),(30,-44,6)):
  m=np.hypot(s.x-a,(s.t-b)*1.15)+1.3*s.noise(5,8);spill=np.maximum(spill,(.45*(m<q)+.8*np.exp(-((m-q)/.55)**2)))
 spill=cv.GaussianBlur(spill,(0,0),1.2)*sat(.5+.4*s.blot+.3*s.noise(4,9))
 rub=np.exp(-abs(edge-.15)/.4)*top*sat(use*1.1+.1)*sat(.5+.5*s.noise(6,10));scr=sat(s.hair*1.2*(top*.8+.35)*(.35+.65*sat(.5+s.noise(20,11))))
 fade=sat(1-pad*(.16+.22*sat(s.noise(2.2,12)))-.45*sat(s.hair*2-.5))
 for a,tone,q in((dirt,MUD,.66),(spill,(112,80,46),.38),(tide,(120,104,78),.22),(dust,DUST,.42)):w=lerp(w,tone,q*a)
 w=lerp(w,ink,.95*legend*fade) # worn a little, still read at arm's length: the print goes on after the film of dust
 w=w*(1-.05*pad)[...,None]+(rub*9+scr*13*(1-.7*legend))[...,None]
 rw=np.clip(r-.24*pad*(.75+.35*s.noise(4,13))+.24*dust+.17*dirt+.10*spill-.08*rub+.10*scr+.03*s.blot,.13,.95);keep=1-.72*pad-.4*rub
 write_set(D,'Keys',w,rw,0*r,sat(h+.008*dust*s.speck-.018*scr+.02*spill),sat(ao-.10*dirt),2.4,slope=sl*np.clip(keep,.2,1)[...,None])
def case():
 s=Sheet('Case',47);under=s.mask(lambda a:a.split('|')[1]=='under');deck=s.mask(lambda a:a=='Case|deck|z+');well=s.mask(lambda a:a.split('|')[1].startswith(('well','floor','lampwall')));outer=s.mask(lambda a:a.split('|')[1] in('upper','deck') and not a.endswith('z+'));lower=s.mask(lambda a:a.split('|')[1]=='lower');hole=sat(1-under-deck-well-outer-lower)
 c,r,h,sl=surface(s,np.zeros((s.n,s.n,3),F32)+BEIGE,.46,12.5);T=cv.imread(str(D/'art/top.png'));badge=s.plan(T[...,1],s.x,s.t,480,190)*deck;word=sat(1.6*s.plan(T[...,0],s.x,s.t,480,190))*deck
 a,b,e,f=L.LAMP;panel=deck*(s.h<-.4)*(s.h>-.7)*(s.x>a)*(s.x<b)*(s.t>e)*(s.t<f);panel=panel.astype(F32)
 # stickers underneath: read as printed from below, so x runs the other way
 def box(q,rad):x,y,w_,h_=q;d=np.hypot(np.maximum(abs(s.x-x)-w_/2+rad,0),np.maximum(abs(s.y-y)-h_/2+rad,0))-rad;return d
 U_=under*(s.z<2.2);dl,db=box(L.LABEL,1.6),box(L.BAR,.9);dp=np.hypot(s.x-L.PASSED[0],s.y-L.PASSED[1])-L.PASSED[2];dd=np.hypot(s.x-L.DOT[0],s.y-L.DOT[1])-L.DOT[2];dt=box(L.TAG,.5);m=lambda d:sat(.5-d*s.k/1.4)*U_
 pr=lambda f_,q:s.plan(cv.imread(str(D/f'art/{f_}.png'),0),-(s.x-q[0]),s.y-q[1],q[2],q[3])
 silver=m(dl);paper=np.maximum(m(db),m(dt));passed=m(dp);dot=m(dd);inkl=pr('label',L.LABEL)*silver+pr('bar',L.BAR)*m(db)+pr('passed',(*L.PASSED[:2],14,14))*passed+pr('tag',L.TAG)*m(dt);inkl=sat(inkl);stick=np.maximum.reduce([silver,paper,passed,dot]);edge=np.exp(-(np.minimum.reduce([abs(dl),abs(db),abs(dp),abs(dd),abs(dt)])/.13)**2)*U_
 fine=n(s.S('Plastic013B','Color',i=2))
 def lay(c,old=0):
  for a_,tone in((panel,(203,201,193)),(silver,(189,189,185)),(paper,(232,229,220)),(passed,(182,183,181)),(dot,(196,178,44))):c=np.where(a_[...,None]>0,lerp(c,np.array(tone,F32)*(1-.10*old*np.array([.3,.6,1.6],F32))+fine[...,None]*1.7,a_),c)
  return c
 flatish=np.maximum(stick,panel);rr=r*(1-flatish)+flatish*(.30+.035*n(s.S('Plastic013B','Roughness',i=2)));sl=sl*(1-.82*flatish)[...,None];ao=sat(.25+.75*s.ao);INK=np.array([38,38,40],F32);BLUE=np.array([38,46,84],F32);GREY=np.array([52,52,56],F32)
 cc=lerp(lerp(lerp(lay(c),INK,.92*inkl),BLUE,.9*word),GREY,.93*badge);metal=np.zeros_like(r)
 write_set(D/'Clean','Case',cc,rr,metal,sat(h),ao,2.2,slope=sl)
 s.grime();shell=sat(deck+outer);nz=s.N[...,2]*L.CO-s.N[...,1]*L.SI;fold=step(nz,.15,.95);panel0=panel;deck=shell*np.where(panel>0,1,fold).astype(F32);outer=shell-deck;rear=step(s.t,20,88)
 # sunlight yellows the open top unevenly, the underside stays paler
 yel=sat(deck*(.55+.20*step(s.x,-240,200)+.10*s.noise(90,3)+.10*s.stain+.10*rear)+outer*(.62+.08*s.stain)+well*.35+lower*.38+under*(.18+.06*s.stain+.06*s.noise(70,4))+hole*.2)
 w=c*(1-yel[...,None]*np.array([.055,.115,.285],F32));w=lay(w,1)
 lipd=np.exp(-abs(s.t+84)/7)*(deck+outer) # front edge where wrists drag
 palm=np.exp(-(((s.x+95)/42)**2+((s.t+74)/9)**2)**1.5)+.8*np.exp(-(((s.x-18)/38)**2+((s.t+74)/9)**2)**1.5)+.35*np.exp(-(((s.x-178)/30)**2+((s.t+73)/8)**2)**1.5);palm=palm*(deck+outer*.8)
 cav=sat((.90-s.ao)*1.9);rim=np.zeros_like(r)
 for x0,x1,t0,t1 in L.WELLS+[(L.ARROWS[0][0],L.ARROWS[1][0],L.ARROWS[0][1],L.ARROWS[2][1])]:d=np.maximum(np.maximum(x0-s.x,s.x-x1),np.maximum(t0-s.t,s.t-t1));rim=np.maximum(rim,np.exp(-np.maximum(d,0)/1.6)*(d>-2))
 rim*=deck;lampin=np.minimum(np.minimum(s.x-a,b-s.x),np.minimum(s.t-e,f-s.t));lamprim=np.exp(-np.maximum(lampin,0)/.7)*panel
 seamd=abs(s.z-(7+(s.y+L.H/2)*.04));seam=np.exp(-np.maximum(seamd-.3,0)/.8)*(outer+lower)
 pads=np.zeros_like(r)
 for sx in(-1,1):
  pads=np.maximum(pads,np.exp(-np.maximum(np.maximum(abs(s.x-sx*151)-31.8,abs(s.y+59)-8.9),0)/2.2));pads=np.maximum(pads,np.exp(-np.maximum(np.hypot(s.x-sx*153,s.y-54)-6.3,0)/1.8))
 pads*=under;chan=(under*(s.z>6.5)*(s.y>60)).astype(F32)
 dirt=sat(deck*(.13*s.film+.55*rim*sat(.35+.35*s.blot+.4*s.noise(9,5))+.30*palm*(.35+.8*s.touch)+.33*sat(s.noise(28,6)*.55+.25*s.blot-.25)*s.film)+well*(.30+.55*cav+.25*s.film)+outer*(.20*s.film+.18*lipd)+lower*(.30+.35*s.film)+.85*seam*(.4+.7*s.film)+.75*lamprim*(.35+.6*s.film)+under*(.12*s.film+.55*pads*(.35+.8*s.film)+.35*cav+.45*chan*(.4+.7*s.film)+.35*sat(s.noise(34,7)*.6+.3*s.blot-.3)*s.film)+hole*(.30+.6*cav*(.4+.6*s.film)))
 dust=sat(deck*(1-.8*sat(palm))*(.10+.30*rear+.12*s.noise(40,8))*(.35+.95*s.film+.2*s.speck)+well*.35*s.film+panel*.22*s.film+.75*sat(s.lint-.23)*(deck+.4*under+well)+.45*chan*s.film+.10*s.speck)
 # knocks and black rubs: front lip, back edge, corners
 corner=np.exp(-np.hypot(abs(s.x)-234,abs(s.y)-85)/9)
 knock=sat(np.exp(-abs(s.t-86)/1.9)*(deck+outer)+np.exp(-abs(s.t+85)/2.2)*(deck+outer)*.8+np.exp(-abs(abs(s.x)-234)/1.6)*(deck+outer)*.8+corner)
 black=sat(knock*sat(.55*s.noise(11,9)+.30*s.blot+.25*s.noise(3,10)-.30)*1.1+1.0*s.hair*knock*.6)
 marks=s.cuts([(-205,-78,16,.12,5,.8,.6),(60,-79,22,-.06,5,.7,.5),(150,-70,12,.5,3,.6,.45),(-30,79,26,.03,5,.7,.5),(110,77,18,-.10,4,.8,.45),(225,20,14,1.4,4,.6,.5),(-228,-30,20,1.5,4,.7,.5),(-120,70,12,.8,3,.5,.4)],3,24)*(deck+outer)
 belly=s.cuts([(-90,20,60,.15,8,5,.55),(70,-35,80,-.1,8,6,.55),(120,5,50,.4,6,4,.5),(-150,-20,40,-.3,6,4,.5),(20,45,70,.05,6,3,.5),(0,-76,120,.02,7,1.6,.6),(170,40,40,1.2,5,3,.5),(-14,-12,28,.9,4,2,.6),(8,-54,30,.2,4,2,.6)],7,150)*under
 fadei=sat(1-.95*belly-.75*sat(s.hair*1.7-.35)-.25*sat(s.noise(12,11)-.4));w=lerp(w,INK,.9*inkl*fadei);w=lerp(w,BLUE,.92*word*sat(1.05-.5*s.hair-.22*sat(s.noise(4,12))));w=lerp(w,GREY,.9*badge*sat(1.05-.8*s.hair-.35*sat(s.noise(4,13)-.2)))
 thumb=np.maximum(np.exp(-(np.hypot(s.x-24,s.y+34)/9)**4)*silver,np.exp(-(np.hypot(s.x+20,s.y+56)/8)**4)*paper);lift=sat(np.exp(-np.maximum(-dl,0)/1.5)*silver*sat(s.noise(8,14)+.1)+np.exp(-np.maximum(-db,0)/1.6)*paper*sat(s.noise(7,15)+.2)+np.exp(-np.maximum(-dp,0)/1.)*passed*.6)
 for a_,tone,q in((dirt,MUD,.62),(thumb*(.4+.8*s.touch),(118,104,82),.34),(lift,(128,112,86),.55),(black,SCUFF,.46),(dust,DUST,.44)):w=lerp(w,tone,q*a_)
 w=lerp(w,(70,62,50),.72*edge*sat(.5+.4*s.noise(5,16)));w=w+(marks*15+belly*14+s.hair*5*(deck+under))[...,None]
 polish=sat(palm*(.6+.4*s.noise(12,17))+.6*lipd);rw=np.clip(rr-.17*polish*deck+.25*dust+.16*dirt+.12*belly+.10*marks+.08*black+.10*s.hair*flatish+.05*flatish*s.blot+.03*s.blot,.14,.95)
 write_set(D,'Case',w,rw,metal,sat(h+.008*dust*s.speck-.02*marks-.02*belly),sat(ao-.12*dirt),2.4,slope=sl*(1-.45*polish*deck)[...,None])
def small():
 """Tiling sets for screws, rubber, cord, legs and recesses."""
 N=2048
 def run(name,mm,base,rough,deg,metal,scan,wear,size=N,extra=None):
  g=np.random.default_rng(sum(map(ord,name)));k=size/mm;S=lambda id,kind='Opacity',m=1.,i=0:sc.tile(id,kind,size,8.9/k*m,ox=733*i,oy=911*i)
  def noise(c):a=g.standard_normal((c,c),dtype=F32);a=np.pad(a,2,mode='wrap');q=size//c;return cv.resize(a,None,fx=q,fy=q,interpolation=cv.INTER_CUBIC)[2*q:-2*q,2*q:-2*q][:size,:size] if size%c==0 else None
  met=scan.startswith('Metal');c=np.zeros((size,size,3),F32)+np.array(base,F32)+(n(S(scan if met else 'Plastic013B','Color'))*(6 if met else 1.6))[...,None];r=rough+.05*n(S(scan if met else 'Plastic013B','Roughness'))+.02*noise(8);h=.5+.012*n(S('Plastic004','Height',1.5));sl=sc.relief(S('Plastic004','Normal',1.9),deg);mt=np.full_like(r,metal);ao=np.ones_like(r)
  if extra=='mesh': # moulded diamond grip of the front pads
   Y,X=np.mgrid[:size,:size]/k;p=mm/16;a=(X+Y)/p%1;b=(X-Y)/p%1;v=np.minimum(abs(a-.5),abs(b-.5))*2;h=h+.42*cv.GaussianBlur(step(v,.10,.42).astype(F32),(0,0),1.);ao=.55+.45*step(v,0,.4).astype(F32);c=c*(.72+.28*ao)[...,None]
  dep=3.2 if extra=='mesh' else 2.2;write_set(D/'Clean',name,c,r,mt,sat(h),ao,dep,slope=sl)
  film=sat(S('SurfaceImperfections016',i=1)*1.5);speck=sat(S('SurfaceImperfections014',i=2)*1.5);lint=S('SurfaceImperfections013',i=3);blot=n(S('SurfaceImperfections008',i=4));hair=np.maximum(S('Scratches003',i=5),.9*S('Scratches002',i=6));pits=1-ao
  yel,di,du,sc_=wear;w=c*(1-(yel*sat(.7+.2*noise(4)+.15*blot))[...,None]*np.array([.06,.12,.30],F32));dirt=sat(di*(.35+.75*film+.35*noise(16)+.25*blot)+pits*.8*di*(.5+film));dust=sat(du*(.3+.9*film+.3*speck+.25*noise(8))+.5*sat(lint-.24))
  tone=(74,58,40) if met else MUD
  if met:tarn=sat(.45+.35*noise(16)+.3*blot);w=lerp(w,(98,82,52),.55*tarn);r=r+.20*tarn;mt=mt*(1-.45*dirt)
  w=lerp(lerp(w,tone,.62*dirt),DUST,.48*dust)+(sc_*hair*22)[...,None];rw=np.clip(r+.18*dirt+.24*dust+.10*sc_*hair+.03*blot,.16,.96);write_set(D,name,w,rw,mt,sat(h-.02*sc_*hair+.008*speck*dust),sat(ao-.1*dirt),dep,slope=sl)
 run('Putty',150,BEIGE,.47,12,0,'Plastic013B',(.55,.55,.35,.8));run('Rubber',60,(118,117,113),.62,13,0,'Plastic013B',(0,.75,.85,1.2),1024);run('Grip',40,(122,121,116),.60,11,0,'Plastic013B',(0,.6,.6,.8),1024,'mesh')
 run('Cord',120,(206,198,178),.42,4,0,'Plastic013B',(.5,.55,.35,.7));run('Brass',30,(150,131,96),.36,3,1,'Metal048C',(0,.5,.35,1.),1024);run('Ink',80,(30,28,26),.72,12,0,'Plastic013B',(0,.25,.35,.5),1024);run('Lens',40,(70,92,66),.24,3,0,'Plastic013B',(.55,.4,.7,1.3),1024)
if __name__=='__main__':
 for a in sys.argv[1:] or ['small','case','keys']:globals()[a]();print(a,flush=True)
