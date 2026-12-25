"""Clipboard: brown hardboard with a smooth pressed face and darker edges, satin steel clip, a printed gate log after the layout of the old picture (dark badge, heading, gray bars, boxes, narrow table, two pale red blocks, red foot line). Nothing filled in: it lies in several booths. See guide/paint.md."""
from painter import *
from functools import lru_cache
from PIL import Image,ImageDraw,ImageFont
ga=lambda a,b:np.exp(-(a/b)**2)
def full(p,c):return np.broadcast_to(np.array(c,'f'),(*p.shape,3)).copy()
def soft(seed,u,v):
 "Soft random field, u and v already divided by the size wanted."
 t=cv.GaussianBlur(np.random.default_rng(seed).standard_normal((512,512),dtype='f'),(0,0),1.1);t/=t.std();return cv.remap(t,np.float32((u*2+256)%510),np.float32((v*2+256)%510),cv.INTER_LINEAR)
def grain(p,seed,mm):
 o=np.zeros(p.shape,'f')
 for ax in range(3):a,b=[(p.y,p.z),(p.x,p.z),(p.x,p.y)][ax];o+=np.abs(p.N[...,ax])*soft(seed,a/mm,b/mm)
 return o
def folds(p,H):
 "Relief of a height field in millimetres."
 gy,gx=np.gradient(cv.GaussianBlur(H.astype('f'),(0,0),.6));return np.stack([-gx,gy],-1)*p.s
def fibre(p):return grain(p,31,.9)+.7*grain(p,32,2.6)
Q=10 # picture points per mm
F=lambda n,s:ImageFont.truetype('C:/Windows/Fonts/'+n,int(s))
@lru_cache(1)
def form():
 "Black, gray and red ink. s across from the left edge (0 to 220), q down from the top (0 to 337), in mm."
 S=(2200,3370);k,g,r=[Image.new('L',S,0) for _ in range(3)];K,G,R=[ImageDraw.Draw(i) for i in(k,g,r)]
 def text(d,s,q,t,cap,font='arial.ttf',mid=0.,v=255):
  if cap<2.7:v,font=175,'arialbd.ttf'
  f=F(font,400);b=f.getbbox('H');f=F(font,400*cap*Q/(b[3]-b[1]));b=f.getbbox('H');a=f.getbbox(t);d.text((s*Q-mid*(a[2]-a[0])-a[0],q*Q-b[3]),t,fill=v,font=f)
 def line(d,s0,q0,s1,q1,w=.25,v=255):h=max(w,.5)*Q/2;v=int(v*(.42 if w<1 else 1));d.rectangle([s0*Q-h,q0*Q-h,s1*Q+h,q1*Q+h],fill=v)
 def box(d,s0,q0,s1,q1,w=.3,v=255):line(d,s0,q0,s1,q0,w,v);line(d,s0,q1,s1,q1,w,v);line(d,s0,q0,s0,q1,w,v);line(d,s1,q0,s1,q1,w,v)
 K.rectangle([140,240,350,470],fill=255);K.ellipse([205,275,285,355],fill=0);K.ellipse([227,297,263,333],fill=255);K.rectangle([236,350,254,440],fill=0);K.rectangle([254,395,280,410],fill=0);K.rectangle([254,422,274,437],fill=0) # badge with a plain key
 text(K,110,32,'STILWATER CORRECTIONAL',5.7,'arialbd.ttf',.5,165);text(K,110,41,'GATE AND DOCK LOG',4.,'arialbd.ttf',.5,180);text(K,206,30,'FORM',2.6,'arialbd.ttf',1);text(K,206,35.5,'14-D',3.4,'arialbd.ttf',1)
 G.rectangle([140,510,2060,585],fill=150);G.rectangle([140,600,2060,640],fill=95);text(K,17,56.8,'COMPLETE ONE LINE FOR EVERY ARRIVAL AND DEPARTURE',2.5,'arialbd.ttf')
 for s,t,e in((14,'GATE',58),(64,'SHIFT',108),(114,'OFFICER IN CHARGE',206)):text(K,s,71,t,2.1);line(K,s,80,e,80)
 for s,t,e in((14,'WEATHER',66),(72,'TIDE',116),(122,'SEAL CHECKED',160),(166,'RADIO CHECK',206)):box(K,s,87,e,108,.35);text(K,s+2,91.5,t,1.9)
 text(K,14,118,'NOTES',2.1)
 for i in range(5):line(G,14,126+8*i,206,126+8*i,.25,190)
 T0,T1,L=172,300,(52,68,87,106,137,164,186,206);G.rectangle([L[0]*Q,T0*Q,L[-1]*Q,(T0+11)*Q],fill=70)
 for i,s in enumerate(L):line(K,s,T0,s,T1,.3 if i in(0,7) else .2)
 n=12
 for i in range(n+1):q=T0+11+(T1-T0-11)*i/n;line(K if i in(0,n) else G,L[0],q,L[-1],q,.4 if i in(0,n) else .25,255 if i in(0,n) else 210)
 line(K,L[0],T0,L[-1],T0,.25)
 for i,w in enumerate((('DATE',),('TIME','IN'),('TIME','OUT'),('NAME',),('BOAT OR','TRUCK'),('CARGO',),('SEARCH',))):
  for j,x in enumerate(w):text(K,(L[i]+L[i+1])/2,T0+(6.9 if len(w)<2 else 4.9+4*j),x,1.9,'arialbd.ttf',.5)
 for q,w in((172,('NO ENTRY','AFTER','DARK')),(212,('CALL THE','TOWER','FIRST'))):
  R.rectangle([140,q*Q,460,(q+30)*Q],fill=95)
  for j,x in enumerate(w):text(R,30,q+9.5+8*j,x,2.9,'arialbd.ttf',.5)
 for j,x in enumerate(('White copy: gate','Yellow copy: dock','Pink copy: office')):text(K,14,262+6.5*j,x,2.2)
 text(K,82,310,'SIGNED',2.1);line(K,96,310,150,310);text(K,156,310,'DATE',2.1);line(K,166,310,206,310);R.rectangle([820,3166,2060,3194],fill=150)
 return [cv.GaussianBlur(np.asarray(i,'f')/255,(0,0),.8) for i in(k,g,r)]
def paper(p,w):
 u,v=np.float32((p.y+110)*Q),np.float32((p.x+150)*Q);k,g,r_=[cv.remap(cv.resize(i,None,fx=.7,fy=.7,interpolation=cv.INTER_AREA),u*.7,v*.7,cv.INTER_LINEAR) for i in form()];n=fibre(p)
 c=full(p,(222,221,214))*(1+.010*n+.012*grain(p,41,40))[...,None];c=mix(c,.85*g,(112,116,122));c=mix(c,np.clip(1.05*k,0,.86),(40,44,55));c=mix(c,.85*r_,(186,62,58));r=.76+.035*n+.065*grain(p,46,44)+.04*grain(p,47,12)-.05*k
 if w:
  e=np.minimum(np.minimum(p.y+110,110-p.y),187-p.x);y=step(14-e+6*grain(p,42,22),0,22);c=mix(c,.30*y,(196,178,138));h=step(grain(p,43,30)+.4*grain(p,44,9),1.0,2.6)*step(p.x,60,150);c=mix(c,.16*h,(128,116,98))
 return c,sat(r),0*r,.5+.02*n,folds(p,.05*n+.10*grain(p,45,26))
def under(p,w):n=fibre(p);c=full(p,(212,210,201))*(1+.02*n)[...,None];return c,.84+.01*n,0*n,.5+.02*n,folds(p,.05*n)
def block(p,w):
 l=np.sin(p.z*2*np.pi/.32)+.6*grain(p,51,3.);s=np.abs(p.N[...,2])<.5;c=full(p,(208,206,196))*(1+(.05*l*s)+.02*grain(p,52,30))[...,None];return c,.86+.02*grain(p,52,30),0*l,.5+.05*l*s,folds(p,.05*l*s+.03*fibre(p))
def hard(p,w):
 G=[grain(p,60+i,g) for i,g in enumerate((60,16,2.6,.9))];side=step(1-np.abs(p.N[...,2]),.2,.6);c=full(p,(134,92,52))*(1+.05*G[0]+.05*G[1]+.03*G[2]+.05*G[3])[...,None];c=mix(c,.28*step(G[3]+.5*G[2],1.5,2.3),(164,120,74));c=mix(c,.25*step(-G[3]-.4*G[2],1.5,2.3),(58,38,22));c=mix(c,.55*side,(60,40,24))
 r=.56+.05*G[1]+.05*G[3]+.2*side;e=np.minimum(np.minimum(p.x+172,203-p.x),125-np.abs(p.y))
 if w:b=step(G[1]+.6*G[2]-e/2.2,.5,1.6);c=mix(c,.5*b,(160,124,84));r=r+.12*b;h=step(G[0]+.3*G[1],.6,2.2);c=c*(1-.12*h)[...,None];r=r-.08*h
 return c,sat(r),0*r,.5+.05*G[3],folds(p,.007*G[3]+.012*G[2]+.02*G[1]+(.10*G[2]*side))
def clip(p,w):
 G=[grain(p,80+i,g) for i,g in enumerate((38,11,3.4))];b=soft(91,p.x/.9,p.y/38.);c=full(p,(170,170,168))*(1+.03*G[0]+.02*G[1]+.012*b)[...,None];r=.40+.03*G[0]+.04*G[1]+.015*b;m=np.full(p.shape,.72,'f')
 if w:u=step(.7*G[2]+.5*G[1]+1.0*sat(.7-p.ao),2.0,2.8);c=mix(c,.35*u,(112,100,88));r=r+.25*u;m=m*(1-.6*u);p.ao=np.maximum(p.ao,.45);d=sat(1-p.ao)*.25;c=mix(c,d,(84,80,74));r=r+.3*d
 return c,sat(r),sat(m),.5+.02*b,folds(p,.03*G[1]+.012*G[2])
def rod(p,w):c,r,m,h,s=clip(p,w);return c*.88,sat(r+.05),m,h,s
if __name__=='__main__':run(globals())
