"""python -X utf8 paint.py [sheet names] [clean] [worn]"""
import sys;from pathlib import Path
sys.path.insert(0,str(Path.cwd().parents[1]/'Kit'))
import steel_paint;from steel_paint import *
def run_(p):
 "Distance from the middle of the panel this sheet was laid on, along its run (panels stand 950 and 2950 out from the cross)."
 a=np.maximum(np.abs(p.x),np.abs(p.y));return np.minimum(np.abs(a-950),np.abs(a-2950))
def coat(p,w,base,chip=1.,slots=None,bump=.8,texture='PaintedMetal014'):
 "Baked office enamel: fine orange peel, chips on folds and corners, shoe marks low down, skin grease where hands go."
 a=n(p.S(texture,'Roughness',7,61));c=np.broadcast_to(np.array(base,'f'),(*p.shape,3))*(1+.014*n(p.S('Metal041A','Color',5,62))+.008*a)[...,None];r=.47+.025*a;m=np.zeros(p.shape,'f');h=np.full(p.shape,.5,'f');s=bump*p.slope('Plastic010',4,6.,64)
 if slots is not None:k=slots;c=mix(c,.93*k,(22,22,22));r=r+.35*k;h=h-.22*k
 if not w:return c,r,m,h,s
 q=soil(p);q.film=q.film*.6;up=q.up;c=c*(1+.014*q.cloud+.012*n(p.S('SurfaceImperfections008',k=.8,i=71)))[...,None]
 bias=1.25*p.crest*(.5+.38*q.cloud)*chip+.35*np.exp(-np.maximum(0,p.z-12)/18)
 ch=step(bias+spots(p,11,3.2,.5)*.30-.98,0,.10);deep=step(spots(p,12,2.,.4),-.1,.5)*ch;tone_=mix(np.broadcast_to(np.array([152,149,142],'f'),(*p.shape,3)).copy(),deep,(98,72,52));c=c*(1-ch[...,None])+tone_*ch[...,None];r=r*(1-ch)+.55*ch;m=m+.6*ch*(1-deep);h=h-.07*ch
 sr=sat(p.S('Scratches003',k=1.6,i=66)*1.4)*sat(.15+.45*q.cloud);c=mix(c,.42*sr,np.minimum(np.array(base)*1.25,225));h=h-.03*sr
 kick=.45*step(p.z,230,30)*step(.8*n(p.S('SurfaceImperfections008',k=1.3,i=31))+.45*q.cloud,.5,2.4)*sat(.3+q.film)*(np.abs(p.N[...,2])<.4);kick=np.maximum(kick,heel(p,q));c=mix(c,.85*kick,(42,40,38));r=r+.05*kick
 floor=(np.abs(p.N[...,2])<.5)*np.exp(-np.maximum(0,p.z-10)/95)*sat(.42+.5*q.film+.25*q.cloud);c=mix(c,.46*floor,(72,63,51));r=r+.08*floor # mop water and shoe dirt climb from the floor
 hand=np.exp(-((p.z-1010)/170)**2)*sat(.25+.4*q.cloud+.3*q.hand)*p.crest;c=mix(c,.50*hand,(74,66,55));r=r-.08*hand
 d=up*step(p.ao,.35,.8)*sat(.35+.6*q.film*q.speck+.2*q.cloud);c=mix(c,.36*d,(149,143,131));r=r+.22*d
 q.dust=q.dust*.7;q.grime=q.grime*(.45+.55*sat(p.crease+1.4*sat(.8-p.ao)+q.low));return dirt(p,q,c,r,m,h,s)
def heel(p,q,low=(40,190)):
 "Black rubber smears from shoes and chair feet: short, nearly level, feathered at both ends."
 g=np.random.default_rng(p.seed+77);k=np.zeros(p.shape,'f');W=float(p.t['w'])
 if p.key.startswith('leg/'):W=0. # round tubes: only short touches, no line that runs round the pipe
 if 0<W<120 or float(p.z.min())>low[1] or np.abs(p.N[...,2]).mean()>.4:return k
 for _ in range(int(4+W/110)):
  x0,z0,L,sl,b,t=g.uniform(20,(W or 160)-20),g.uniform(*low),g.uniform(35,130) if W else g.uniform(12,34),g.normal(0,.16),g.uniform(1.,3.4),g.uniform(.35,1.);e=p.u-x0;d=p.z-z0-sl*e-e*e/L*g.uniform(-.12,.12)
  k=np.maximum(k,t*np.exp(-(d/b)**2)*step(np.abs(e),L*.5,L*.12)*sat(.35+.9*q.film))
 return k
def slotrow(p,x):
 "Punched hanging slots: 6 by 16, every 25."
 return step(np.abs(x),3.4,2.6)*step(np.abs((p.z-60)%25-12.5),8.4,7.4)*step(p.z,40,55)*step(p.z,1560,1550)
def steel(p,w):
 k=p.key.split('/')[0];sl=None
 if k.startswith('frame') and '/u' in p.key:sl=slotrow(p,run_(p)-852)
 light=k.startswith(('frame','cap','post','endpost','middle','trim'));c,r,m,h,s=coat(p,w,(172,171,164) if light else (134,136,134),slots=sl) # light trim round darker cloth; cases and legs keep the grey of the game
 if k.startswith('trim') and p.t['h']>60: # snap joint in the middle, folded upper edge, vacuum cleaner and shoes
  j=np.exp(-((p.u-p.t['w']/2)/1.1)**2);h=h-.35*j;c=c*(1-.6*j)[...,None];e=np.exp(-((p.v-p.t['h']+5)/1.2)**2);h=h-.15*e;c=c*(1-.22*e)[...,None]
  if w:
   q=soil(p);g=np.random.default_rng(p.seed+5);k_=np.zeros(p.shape,'f')
   for _ in range(26):x0,y0,L,b,t,sl_=g.uniform(0,1651),g.uniform(12,74),g.uniform(40,260),g.uniform(.8,3.4),g.uniform(.3,.9),g.normal(0,.05);k_=np.maximum(k_,t*np.exp(-((p.v-y0-sl_*(p.u-x0))/b)**2)*step(np.abs(p.u-x0),L*.5,L*.2))
   c=mix(c,.7*k_*sat(.4+.6*q.film),(66,63,58));k_=np.exp(-np.maximum(p.v,0)/14)*sat(.6+.4*q.film);c=mix(c,.5*k_,(104,94,78));r=r+.2*k_
 if k.startswith('cap') and '/top' in p.key: # clip marks pressed near both ends
  e=np.maximum(np.abs(run_(p)-790)-26,np.minimum(np.abs(p.x),np.abs(p.y))-17);h=h-.05*np.exp(-(e/1.4)**2)
 if k.startswith('ped') and '/side' in p.key: # spot weld row beside the rear edge
  d=np.hypot((p.v%80)-40,np.minimum(p.u,694-p.u)-16);wd=np.exp(-((d-3)/1.)**2);h=h-.10*wd;c=c*(1-.06*wd)[...,None]
 if k.startswith('drawer') and '/face' in p.key and w:
  q=soil(p);cu,cv_=p.t['w']/2,p.t['h']/2;g=np.exp(-(np.hypot((p.u-cu)/170,(p.v-cv_-8)/52))**2.4)*sat(.45+.35*q.cloud+.3*q.hand);c=mix(c,.60*g,(70,62,51));r=r-.08*g
  dn=np.exp(-((p.u-430)/16)**2-((p.v-52)/11)**2);h=h-.15*dn
 return c,r,m,h,s
def plategrey(p,w):return coat(p,w,(104,105,104))
def blacksteel(p,w):return coat(p,w,(42,43,44),.8)
def zinc(p,w):return metal(p,w,(158,157,152),'Metal049B',9.,2.,.36,.04,.5,.55,.5)
def pale(p,w):
 c,r,m,h,s=coat(p,w,(158,159,157),.9)
 if w and p.key.startswith('bindoor'): # hands take the door along its lower edge; papers and tape scuff the middle
  q=soil(p);u_,v_=(p.u-p.t['w']/2),p.v;g_=np.exp(-(u_/330)**2)*np.exp(-np.maximum(v_-8,0)/34)*sat(.4+.5*q.hand+.4*q.film);c=mix(c,.52*g_,(84,76,64));r=r-.08*g_
  if p.t['h']>200:
   sm=sat(p.S('Scratches002',k=1.7,i=23)*1.6)*sat(.15+.5*q.cloud);c=mix(c,.30*sm,(104,99,90));r=r+.05*sm;tp=0.
   for x0,y0,a0 in((-300,235,.05),(-190,232,-.04),(250,150,.02)):A_=np.abs((u_-x0)*np.cos(a0)+(v_-y0)*np.sin(a0));B_=np.abs(-(u_-x0)*np.sin(a0)+(v_-y0)*np.cos(a0));tp=np.maximum(tp,step(np.maximum(A_-26,B_-9),1.5,-1.)*sat(.55+.5*q.cloud))
   c=mix(c,.42*tp,(168,150,112));r=r+.12*tp # tape left behind
 if w and '/top' in p.key:q=soil(p);k=sat(.3+.6*q.film*q.speck+.25*q.cloud);c=mix(c,.34*k,(142,135,122));r=r+.2*k
 return c,r,m,h,s
def slotarm(p,w):
 k=step(np.abs(p.u-17.5),3.2,2.4)*step(np.abs(p.v%50-25),9,8);return coat(p,w,(158,159,157),.9,slots=k)
def fabric(p,w):
 "Two-colour panel weave: coarse crossed threads, pulled tight over the tile edge."
 t=n(p.S('Fabric036','Color',3.4,3));f=n(p.S('Fabric066','Color',4.2,4));c=np.broadcast_to(np.array((122,127,131),'f'),(*p.shape,3))*(1+.075*t+.045*f)[...,None];th=np.clip(t+.6*f,-2,2);c=mix(c,sat(.26*(-th-.2)),(78,82,87));c=mix(c,sat(.16*(th-.7)),(158,161,162));r=.90+.02*t;m=0*r;h=.5+.03*np.clip(t,-2,2);s=1.1*p.slope('Fabric036',3.4,16,3)
 if not w:return c,r,m,h,s
 q=soil(p);W_,H_=1651.,(628. if p.key.startswith('lower') else 730.);u,v=p.u,p.v;face='/face' in p.key
 c=c*(1+.022*q.cloud)[...,None]
 if face:
  band=np.exp(-((v-32)/58)**2)*sat(.55+.4*q.cloud+.25*n(p.S('SurfaceImperfections008',k=.7,i=5)));c=mix(c,.42*band,(84,79,71));fade=step(v,560,730);c=c*(1+.03*fade)[...,None]
  g=p.rng
  for cx,cy,k_ in((g.uniform(350,650),g.uniform(330,520),9),(g.uniform(950,1350),g.uniform(260,520),12)): # groups of pin holes where notes hung
   for _ in range(k_):
    x,y=cx+g.normal(0,95),cy+g.normal(0,70);d=np.hypot(u-x,v-y);c=mix(c,.8*step(d,1.3,.5),(44,43,42));h=h-.12*np.exp(-(d/1.2)**2);c=c*(1+.05*np.exp(-((d-2.6)/1.)**2))[...,None]
  x,y=cx-40,cy+60;e=np.maximum(np.abs(u-x)-105,np.abs(v-y)-140);c=c*(1+.028*step(e,2,-3))[...,None] # cleaner patch left by a sheet of paper
  if p.key.startswith('upper2'):d=np.hypot((u-520),(v-70)*1.2)+9*n(p.S('SurfaceImperfections008',k=1.8,i=9));k=np.exp(-((d-44)/3.5)**2)*.8+.35*step(d,46,38);c=mix(c,.4*k,(112,84,58))
  k=np.exp(-np.minimum(np.minimum(u,W_-u),np.minimum(v,H_-v))/14);c=mix(c,.16*k*(.4+q.film),(104,99,90))
  r=r-.20*band # skin oil and rubbing sleeves lay the threads flat
 far=n(p.S('SurfaceImperfections008',k=.35,i=35));r=r+.045*t-.05*q.cloud-.05*far-.06*sat(q.film) # flattened, oily and dusty patches
 k=.5*q.grime;c=mix(c,k*.6,(92,85,75));return c,np.clip(r,.5,.97),m,h,s
def tile(p,w):
 "The same cloth below the desk: knees, shoes and chair backs have been at it."
 if '/face' in p.key:p.ao=np.minimum(p.ao*0+1.,1-.16*np.exp(-np.abs(p.v-553)/90)*(p.v<553)) # panels share these faces: the shadow of one drawer unit must not show on all of them
 c,r,m,h,s=fabric(p,w)
 if w and '/face' in p.key:
  q=soil(p);k=np.zeros(p.shape,'f')
  for x0,y0,a,b in((420,250,170,60),(1130,300,210,75)):k=np.maximum(k,np.exp(-(((p.u-x0)/a)**2+((p.v-y0)/b)**2))*sat(.4+.6*q.cloud))
  c=mix(c,.30*k,(88,82,74));k=heel(p,q,(150,420))*.6;c=mix(c,.5*k,(62,60,58));k=np.exp(-p.v/40)*sat(.5+.5*q.film);c=mix(c,.4*k,(98,90,78))
 return c,r,m,h,s
def laminate(p,w):
 "Off-white laminate with the original's fine grey speckle. World positions, so wear follows each seat."
 g=p.rng;a=n(cv.GaussianBlur(g.standard_normal(p.shape,dtype='f'),(0,0),.75));b=n(cv.GaussianBlur(g.standard_normal(p.shape,dtype='f'),(0,0),1.5));c=np.broadcast_to(np.array((184,183,177),'f'),(*p.shape,3)).copy();c=mix(c,.70*step(a,1.05,1.7),(112,112,109));c=mix(c,.55*step(b,1.1,1.8),(148,140,124));c=mix(c,.3*step(-a,1.7,2.3),(222,221,216));r=.40+.015*a;m=0*r;h=.5+.006*a;s=.45*p.slope('Plastic010',4,5,64)
 if not w:return c,r,m,h,s
 q=soil(p);k=p.key.split('/')[0];c=c*(1+.012*q.cloud)[...,None]
 seat=dict(corner0=(-1130,-1130),corner1=(1130,-1130),corner2=(1130,1130),straight0=(2620,-690),straight1=(2620,690),straight2=(690,2620))[k];x,y=p.x-seat[0],p.y-seat[1];d=np.hypot(x,y);z=np.exp(-(d/330)**4)
 swirl=sat(p.S('Scratches002',k=1.9,i=41)*1.5)*sat(.35+.4*q.cloud);dirt_=sat(.30+.55*q.film+.22*q.cloud);c=mix(c,.15*dirt_,(146,137,120));r=r-.07*z+.07*q.film+.12*swirl*(.4+z);c=mix(c,.38*swirl*(.35+z),(128,122,112));arm=np.exp(-np.abs(d-300)/120)*sat(.45+.45*q.cloud+.3*q.film);c=mix(c,.30*arm,(128,118,102));c=mix(c,.34*z*sat(.6+.4*q.cloud),(150,138,118))
 sc_=sat(p.S('Scratches003',k=1.6,i=31)*1.5)*sat(.2+.5*q.cloud);c=mix(c,.55*sc_,(116,111,102));h=h-.04*sc_
 u_=np.array(seat,float);u_=u_/np.hypot(*u_) if k[0]=='c' else np.where(np.abs(u_)<1000,np.sign(u_),0.);t=np.array((-u_[1],u_[0]))
 for A_,B_,R,e in((330,120,39,.5),(290,180,41,.35),(-360,60,37,.45),(355,150,39,.42),(-420,150,42,.38),(240,40,36,.30)): # cup rings beside the seat, toward the panels
  o=np.array(seat)-u_*B_+t*A_;d=np.hypot(p.x-o[0],p.y-o[1]);an=np.arctan2(p.y-o[1],p.x-o[0]);k_=np.exp(-((d-R)/1.3)**2)*sat(.45+.6*np.sin(an+A_)+.3*q.cloud)*min(.85,1.5*e);c=mix(c,k_,(118,84,51));r=r+.1*k_
 for j in range(16): # pen slips
  o=np.array(seat)+u_*g.uniform(-250,-20)+t*g.uniform(-330,330);an=g.uniform(0,3.1);L=g.uniform(14,60);a1=(p.x-o[0])*np.cos(an)+(p.y-o[1])*np.sin(an);b1=-(p.x-o[0])*np.sin(an)+(p.y-o[1])*np.cos(an)-(a1/L)**2*4;k_=np.exp(-(b1/.7)**2)*step(np.abs(a1),L*.5,L*.42);c=mix(c,.6*k_,((38,50,104),(30,30,32),(120,36,34))[j%3])
 tone_=np.exp(-((x*.8+y*.6-60)/120)**4-((y*.8-x*.6)/150)**2)*sat(.4+.5*q.cloud+.3*q.film);c=mix(c,.10*tone_,(150,128,98)) # tea stain wiped too late
 gap=.55*sat(1.1-p.ao)*(.5+q.film);c=mix(c,gap,(96,88,76))
 du=sat(np.exp(-np.minimum(np.abs(p.x),np.abs(p.y)).clip(50)/90)*2.2)*sat(.2+.7*q.film*q.speck+.2*q.cloud);c=mix(c,.34*du,(142,135,122));r=r+.25*du # dust along the panels where nobody wipes
 sp=step(spots(p,21,5.,.012),0,.4);c=mix(c,.45*sp,(118,96,70)) # dried drops
 r=r-.10*z+.05*q.cloud*(1-z)+.06*n(p.S('SurfaceImperfections008',k=.5,i=36))*(1-.6*z) # polished where arms lie, dull and smeared elsewhere
 return c,sat(r),m,h,s
def edgev(p,w):
 a=n(p.S('Plastic012A','Roughness',5,3));c=np.array([84,85,85],'f')*(1+.018*a)[...,None];r=.52+.03*a;m=0*r;h=.5+.006*a;s=p.slope('Rubber004',6,5.,4)
 if not w:return c,r,m,h,s
 q=soil(p);rub=sat(p.crest*(.3+.5*q.cloud));c=mix(c,.3*rub,(128,127,123));k=sat(q.scr*(.35+.5*q.cloud));c=mix(c,.4*k,(136,134,129));h=h-.04*k;nick=step(spots(p,5,3.5,.02),0,.25);c=mix(c,.75*nick,(116,92,66));h=h-.09*nick;c=mix(c,.55*sat(.4+.6*q.film+.3*q.cloud)*step(p.z,751,722),(78,68,55));return c,sat(r),m,h,s
def backer(p,w):
 if p.key.startswith('straight'):p.ao=.93+0*p.ao # two mirrored tops share this sheet; shadows of legs and brace would lie in the wrong place on one of them
 c,r,m,h,s=steel_paint.backer(p,0);
 if w:
  q=soil(p);k=p.key.split('/')[0];far=n(p.S('SurfaceImperfections008',k=.35,i=35));c=c*(1+.05*q.cloud+.04*far)[...,None];c=mix(c,.42*sat(.35+.8*q.film+.35*far),(88,82,73)) # years of dust settle into the open grain and grey it
  e_=np.minimum(np.minimum(p.u,p.t['w']-p.u),np.minimum(p.v,p.t['h']-p.v)).clip(0);g_=np.exp(-e_/(48+16*far.clip(-1.5,1.5)))*sat(.55+.6*q.film+.35*q.cloud);c=mix(c,.66*g_,(58,45,31));r=r+.05*g_ # hand grease and glue along the edges
  r=r+.05*q.cloud+.05*far+.02*n(p.S('SurfaceImperfections008',k=1.6,i=38))
  g=p.rng
  for x0,y0,R_ in((.26,.18,150),(.70,.86,105),(.86,.40,80)): # spills that crept through the seams: tide line darker than its middle
   d=np.hypot((p.u-x0*p.t['w']),(p.v-y0*p.t['h'])*1.25)+R_*.20*far+R_*.05*n(p.S('SurfaceImperfections008',k=1.4,i=36));k_=.34*step(d,R_,R_-26)+.50*np.exp(-((d-R_+9)/8.)**2);c=mix(c,k_,(62,45,29));r=r-.05*k_
  sp=step(spots(p,33,46.,.03),0,.5);c=mix(c,.45*sp,(74,56,38))
  if k in('corner1','straight1'): # two old wads of gum, pressed flat, grey with dust
   for x0,y0 in((.38,.62),(.435,.655)):gum=step(np.hypot(p.u-x0*p.t['w'],(p.v-y0*p.t['h'])*1.2)+2*n(p.S('SurfaceImperfections008',k=4,i=37)),13,10);c=mix(c,.85*gum,(112,103,95));h=h+.10*gum
  im=Image.new('L',(1000,380),0);D=ImageDraw.Draw(im);D.text((500,115),'ULTOR',font=ImageFont.truetype(FONT+'arialbd.ttf',210),fill=255,anchor='mm');D.text((500,290),'AVW-36 TOP',font=ImageFont.truetype(FONT+'arialbd.ttf',150),fill=255,anchor='mm');t=cv.GaussianBlur(np.asarray(im).astype('f')/255,(0,0),1.6/max(p.s,.2));o=dict(corner0=(-1220,-190),corner1=(1220,-190),corner2=(1220,190),straight0=(2615,-190),straight1=(2615,190),straight2=(190,2615))[k];i_=np.unravel_index(int(np.argmin((p.x-o[0])**2+(p.y-o[1])**2)),p.shape);x0,y0=np.broadcast_to(p.u,p.shape)[i_],np.broadcast_to(p.v,p.shape)[i_] # near the panel, clear of brace and brackets; 250 x 95 so it reads at this sheet's 0.44 pixels per mm
  t=cv.remap(t,np.float32((p.u-x0+125)*4),np.float32((p.v-y0+47)*4),cv.INTER_LINEAR,borderValue=0)*sat(.8+.3*q.cloud);c=mix(c,.80*t,(38,32,50))
 return c,r,m,h,s
def black(p,w):
 a=n(p.S('Plastic012A','Roughness',5,3));c=np.array([32,32,33],'f')*(1+.05*a)[...,None];r=.56+.03*a;m=0*r;h=.5+.008*a;s=.9*p.slope('Plastic012A',5,6.,4)
 if w:q=soil(p);k=sat(q.scr*(.4+.5*q.cloud));c=mix(c,.45*k,(92,90,87));rub=sat(p.crest*(.4+.5*q.cloud));c=mix(c,.25*rub,(74,73,71));r=r-.08*rub;return dirt(p,q,c,r,m,h,s)
 return c,r,m,h,s
def ivory(p,w):
 a=n(p.S('Plastic010','Roughness',6,3));c=np.array([206,199,181],'f')*(1+.012*a)[...,None];r=.40+.02*a;m=0*r;h=.5+.005*a;s=.7*p.slope('Plastic010',6,5.,4)
 if p.key.split('/')[-1] in('f0','f1','f2','f3'): # the openings, for the far levels that no longer cut them
  x,y=p.u-p.t['w']/2,p.v-p.t['h']/2;e=np.minimum(np.maximum(np.abs(x-9.3)-1.4,np.abs(y-4.4)-5.2),np.maximum(np.abs(x+9.3)-1.4,np.abs(y-4.4)-6.6));e=np.minimum(e,np.maximum(np.hypot(x,y+13.1)-4.2,y+10.8));k_=step(e,.4,-.4);c=mix(c,k_,(20,19,18))
 if 'screw' in p.key and '/t' in p.key:k=step(np.abs(p.v-p.t['h']/2),.95,.6);c=mix(c,.95*k,(30,28,25));h=h-.45*k;r=r+.2*k # slotted head, as on every duplex plate
 if not w:return c,r,m,h,s
 q=soil(p);y=step(p.z,340,260);c=c*(1-.035*y[...,None]*np.array([.3,.7,1.6],'f'));k=sat(q.scr*(.4+.5*q.cloud))*('/f' in p.key);c=mix(c,.5*k,(150,141,122));f=sat(.45*q.hand+.35*q.cloud+.2);c=mix(c,.30*f,(150,134,108));r=r-.05*f;sm=sat(p.S('Scratches002',k=5,i=17)*1.6)*sat(.2+.6*q.cloud+.4*q.film);c=mix(c,.42*sm,(96,88,76));r=r+.08*sm;e_=np.exp(-np.minimum(np.minimum(p.u,p.t['w']-p.u),np.minimum(p.v,p.t['h']-p.v)).clip(0)/5)*sat(.35+q.film);c=mix(c,.40*e_,(112,98,76))
 if p.key.startswith('outlet1/p'):t=np.abs((p.u-128)+.55*(p.v-60)+3*n(p.S('SurfaceImperfections008',k=6,i=3)));k=np.exp(-(t/.5)**2)*(p.v<84);c=mix(c,.85*k,(70,60,48));h=h-.12*k # cracked at one screw
 return dirt(p,q,c,r,m,h,s)
def chrome(p,w):
 c,r,m,h,s=metal(p,w,(196,197,198),'Metal049B',8,1.2,.16,.03,.18,.2,.3)
 if 'plug' in p.key and '/face' in p.key:
  x,z=p.u-p.t['w']/2,p.v-p.t['h']/2;im=Image.new('L',(160,240),0);ImageDraw.Draw(im).text((80,120),'7',font=ImageFont.truetype(FONT+'arialbd.ttf',200),fill=255,anchor='mm');t=cv.remap(cv.GaussianBlur(np.asarray(im).astype('f')/255,(0,0),12),np.float32((x+3.6)/1.6*160+80),np.float32(120-(z)/2.4*240),cv.INTER_LINEAR,borderValue=0);h=h-.2*t;c=c*(1-.35*t)[...,None]
  if w:k=np.exp(-((np.hypot(x,z)-3.6)/1.8)**2)*step(n(p.S('Scratches003',k=20,i=5)),.6,1.6);c=c*(1-.12*k)[...,None];r=r+.2*k
 if w:k=sat(1.1*sat(.75-p.ao));c=mix(c,.6*k,(48,43,37));r=r+.3*k
 return c,r,m,h,s
def alu(p,w):
 c,r,m,h,s=metal(p,w,(165,164,160),'Metal009',5.,2.2,.36,.04,.35,.0,.7)
 if w:q=soil(p);g=('bar' in p.key)*np.exp(-((p.v-p.t['h']/2)/60)**2 if p.t['h']>p.t['w'] else -((p.u-p.t['w']/2)/60)**2);r=r-.12*g;c=c*(1+.07*g)[...,None];k=sat(1.15*sat(.80-p.ao)+.6*p.crease);c=mix(c,.6*k,(54,48,41));r=r+.25*k;m=m*(1-.6*k)
 return c,r,m,h,s
def pullflat(p,w):
 c,r,m,h,s=metal(p,w,(165,164,160),'Metal009',5.,2,.38,.04,.35,.0,.7);x,y=np.abs(p.u-120),np.abs(p.v-34);k=step(np.maximum(x-114,y-28),.6,-.6)*(1-step(y,16,14.6));c=mix(c,k,(24,23,22));r=r+.4*k;m=m*(1-k);return c,r,m,h,s
def badge(p,w):
 a=np.asarray(Image.open(BR/'wordmark.png').getchannel('A')).astype('f')/255;ys,xs=np.where(a>.5);a=a[ys.min():ys.max()+1,xs.min():xs.max()+1];H,W_=a.shape;hh=6.;k=H/hh;f=min(1,max(.02,p.s*2/k));a=cv.resize(a,None,fx=f,fy=f,interpolation=cv.INTER_AREA);k*=f
 x,z=p.u-25.5,p.v-5;t=cv.remap(a,np.float32((x+a.shape[1]/k/2)*k),np.float32((hh/2-z)*k),cv.INTER_LINEAR,borderValue=0);print('badge word',round(a.shape[1]/k,1),'mm wide');c,r,m,h,s=coat(p,w,(58,60,61),.8);q=soil(p);t2=t*sat(.85+.25*q.cloud) if w else t;c=mix(c,t2,(186,186,182));m=m+t2*(1-m);r=r*(1-t2)+.34*t2;h=h+.2*t;return c,r,m,h,s
run(globals())
