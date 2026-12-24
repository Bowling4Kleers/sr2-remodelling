"""Grey desk enamel, dull aluminium hardware, red brown cherry laminate in a dark vinyl band, colors taken from the old model's textures. Light use only, no stickers: the same desk can stand more than once in a room. See guide/paint.md."""
from painter import *
ga=lambda a,b:np.exp(-(a/b)**2)
def full(p,c):return np.broadcast_to(np.array(c,'f'),(*p.shape,3)).copy()
def soft(seed,a,b,mm,mk=None,tall=1.):
 "Soft random field of about mm size at the place (a,b)."
 t=cv.GaussianBlur(np.random.default_rng(seed).standard_normal((512,512),dtype='f'),(0,0),1.1);t/=t.std();return cv.remap(t,np.float32((a/mm*2+260)%511),np.float32((b/(mm*tall)*2+260)%511),cv.INTER_LINEAR)
def grain(p,seed,mm):
 "The same on every side, laid out by real position so it runs on from piece to piece."
 o=np.zeros(p.shape,'f')
 for ax in range(3):a,b=[(p.y,p.z),(p.x,p.z),(p.x,p.y)][ax];o+=np.abs(p.N[...,ax])*soft(seed,a,b,mm)
 return o
def clean(p):
 "Dirt only where it gathers: corners and seams, hardly any film on open sheet."
 q=soil(p);q.grime=sat(p.crease*.7+.8*sat(.84-p.ao)*(.6+.4*q.film)+.03*q.film);q.dust=.4*q.dust;return q
def enamel(p,w,tone,kind):
 if '_far' in p.key:p.ao=np.full(p.shape,.96,'f')
 o=n(p.S('Plastic012A','Roughness',4,4));a=n(p.S('SurfaceImperfections008',k=2.,i=5));c=full(p,tone)*(1+.02*o+.006*a)[...,None];r=.375+.025*o+.02*a;m=np.zeros(p.shape,'f');h=np.full(p.shape,.6,'f')+.01*o;s=p.slope('Plastic004',4.,33.,6)
 front=step(-p.N[...,1],.5,.8);side=step(np.abs(p.N[...,0]),.6,.9);rear=step(p.N[...,1],.5,.8)
 if kind=='case': # pressed line 25 mm inside the edges of the big sheets, as on the old model
  ex=np.minimum(p.y+432,438-p.y)*side+np.minimum(np.abs(p.x)-589,1195-np.abs(p.x))*rear+99*(1-np.maximum(side,rear));ez=np.minimum(p.z,848-p.z);e=np.minimum(ex,ez);l=ga(e-25,1.7)*(np.abs(p.x)>585);c=c*(1-.34*l)[...,None];h=h-.12*l;r=r+.05*l
 if not w:return c,r,m,h,s
 q=clean(p);G0=grain(p,3,260);G1=grain(p,5,90);G2=grain(p,6,28);G3=grain(p,7,10);G4=grain(p,8,3.4);low=np.exp(-np.maximum(p.z,0)/60)
 c=c*(1+.018*G0+.01*G1)[...,None];r=r+.015*G1
 if kind=='front' and front.any(): # hands round pulls and latches
  k=np.zeros(p.shape,'f')
  for X in(-893.5,890.5):
   for Z in(785,553,299):k=np.maximum(k,ga(np.hypot((p.x-X)/95,(p.z-Z+68)/42),1.))
  k=np.maximum(k,ga(np.hypot(p.x/170,(p.z-798)/26),1.))*front*step(G2+.6*G3+.7,-.5,1.2);c=mix(c,.24*k,(52,48,43));r=r-.09*k
 inner=side*(np.abs(p.x)<592);t=np.maximum(front,.8*np.maximum(side,.7*rear))*step(p.S('Scratches003',i=5,k=2.),.46,.92)*step(G1+.4*G0+.7*low+.5*inner,.7,2.);c=mix(c,.32*t,(146,146,143));r=r+.04*t
 z=soft(17,p.x+p.y,p.z,70,tall=.14);k=np.maximum(inner*(p.z<330),front*(p.z<130))*step(z,1.1,1.8)*step(G1,-.1,1.1)*step(p.z,14,40);c=mix(c,.5*k,(31,30,29)) # shoes
 e=1.2*p.crest+.42*G2+.34*G3+.16*G4+.8*low+.2*G1;gone=step(e,1.95,2.07);rr=step(1.5*low+.5*G2+.4*G3,.5,1.4)
 b=full(p,(126,125,121));b=mix(b,.85*rr,(86,62,46));c=mix(c,.25*step(e,1.1,1.9)*low,(98,74,54));c=c*(1-gone)[...,None]+b*gone[...,None];r=r*(1-gone)+(.42+.34*rr)*gone;m=.75*gone*(1-rr);h=h-.08*gone
 return dirt(p,q,c,sat(r),sat(m),h,s,grime=(42,39,35),dust=(122,118,108))
def case(p,w):return enamel(p,w,(107,108,109),'case')
def front(p,w):return enamel(p,w,(113,114,115),'front')
def alu(p,w):
 if '_far' in p.key:p.ao=np.full(p.shape,.96,'f')
 a=n(p.S('Plastic012A','Roughness',4,3));c=full(p,(196,196,194))*(1+.025*a)[...,None];r=.36+.035*a;m=np.full(p.shape,.85,'f');h=.5+.015*a;s=p.slope('Plastic004',6.,8.,3)
 if not w:return c,r,m,h,s
 G=grain(p,6,18);G3=grain(p,7,6);k=step(G+.6*G3-.8*p.crest,.1,1.7);c=mix(c,.16*k,(140,137,130));r=r+.08*k;c=mix(c,.35*p.crest,(204,204,200));r=r-.05*p.crest
 return dirt(p,clean(p),c,sat(r),sat(m),h,s,grime=(46,43,38),dust=(132,127,116))
def card(p,w):
 a=n(p.S('Paper004','Color',5,2).mean(2)) if p.S('Paper004','Color',5,2).ndim==3 else n(p.S('Paper004','Color',5,2));t=(int(p.seed)%7-3)*2.;c=full(p,(176+t,167+t,143+.6*t))*(1+.02*a)[...,None];r=.8+.02*a;m=np.zeros(p.shape,'f');h=.5+.01*a;s=p.slope('Paper004',5,5.,2)
 if not w:return c,r,m,h,s
 k=sat(.9-p.ao)*1.2;c=mix(c,sat(k),(112,96,70));c=mix(c,.25*step(grain(p,9,25),.2,1.6),(150,132,98));return dirt(p,soil(p),c,r,m,h,s,grime=(70,60,46),dust=(150,143,126))
def band(p,w):
 if '_far' in p.key:p.ao=np.full(p.shape,.97,'f')
 a=n(p.S('Plastic012A','Roughness',4,2));c=full(p,(47,47,49))*(1+.03*a)[...,None];r=.54+.04*a;m=np.zeros(p.shape,'f');h=.5+.01*a;s=p.slope('Plastic004',5.,14.,3)
 up=step(p.N[...,2],.6,.9);d=np.minimum(1238-np.abs(p.x),476-np.abs(p.y));mit=ga((1238-np.abs(p.x))-(476-np.abs(p.y)),.9)*(d<23)*up;l=np.maximum(ga(d-22,1.1)*up,mit);c=mix(c,.7*l,(20,17,15));h=h-.1*l
 if not w:return c,r,m,h,s
 G=grain(p,12,60);G3=grain(p,13,8);k=step(-p.N[...,1],.3,.8)*ga(p.x,420)*step(G+.8,-.4,1.2);r=r-.13*k;k=step(.9*p.crest+.4*G3+.3*G,.8,1.7);c=mix(c,.4*k,(92,92,92));r=r+.05*k
 return dirt(p,soil(p),c,sat(r),m,h,s,grime=(30,27,24),dust=(112,108,99))
def wood(p,w):
 "Printed cherry laminate: long grain drawn aside by soft clouds, with dark flecks, as in the old texture."
 if '_far' in p.key:p.ao=np.full(p.shape,.98,'f')
 x,y=p.x,p.y;W=26*soft(21,x,y,520,tall=.45)+7*soft(22,x,y,170,tall=.5);f=soft(23,x,y+W,900,tall=.022)*.6+soft(24,x,y+W,420,tall=.012)*.45;fine=soft(25,x,y+W,60,tall=.02);cl=soft(26,x,y+.5*W,300,tall=.4);fig=soft(27,x+y*.5,y,95,tall=.55);kn=step(soft(28,x,y+W,150,tall=.24),1.75,2.9)
 t=sat(.55+.13*f+.08*cl+.09*fig);c=np.array([78,34,15],'f')*(1-t)[...,None]+np.array([137,69,30],'f')*t[...,None];c=c*(1+.035*fine)[...,None];c=mix(c,.4*kn,(52,24,12))
 a=n(p.S('SurfaceImperfections008',k=2.,i=4));r=.40+.02*a;m=np.zeros(p.shape,'f');h=np.full(p.shape,.5,'f')+.006*fine;s=p.slope('Plastic004',5.,7.,3)
 if not w:return c,r,m,h,s
 G=soft(31,x,y,160);G3=soft(32,x,y,14);arm=np.maximum(ga(np.hypot((x+260)/190,(y+350)/95),1.),ga(np.hypot((x-260)/190,(y+350)/95),1.));c=mix(c,.10*arm,(158,100,66));r=r-.07*arm+.02*G
 for X,Y,R_ in((520,-210,41),(566,-176,41)):d=np.hypot(x-X,y-Y);k=ga(d-R_,1.3)*step(G3+.6,-.5,1.);c=mix(c,.24*k,(172,128,98));r=r+.12*k # cup rings
 k=step(p.S('Scratches002',k=2.2,i=6),.4,.9)*step(-y+130*G,-60,330);c=mix(c,.24*k,(166,112,80));r=r+.06*k;h=h-.02*k
 q=soil(p);k=(.10+.16*step(y,150,450))*sat(q.film*.7+.3*q.speck);c=mix(c,k,(142,122,104));r=r+.6*k;e=np.minimum(1216-np.abs(x),454-np.abs(y));c=mix(c,.45*np.exp(-np.maximum(e,0)/3.),(34,20,13));return c,sat(r),m,h,s
def board(p,w):
 a=n(p.S('Paper004','Roughness',2,2));G=grain(p,3,7);c=full(p,(96,78,58))*(1+.05*G+.03*a)[...,None];r=.85+.02*a;return c,r,np.zeros(p.shape,'f'),.5+.02*G,p.slope('Plastic004',3.,16.,3)
if __name__=='__main__':run(globals())
