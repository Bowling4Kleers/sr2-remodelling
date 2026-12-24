"""Alarm keypad: charcoal moulded plastic, greasy round the used keys, dark keys with white digits worn off where fingers press, dull metal frames, one green and one red lamp. See guide/paint.md."""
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
def brushed(p,w,tone,rough,k=5.,deg=.9):
 a=p.S('Metal009','Color',k,11,True);a=a.mean(2) if a.ndim==3 else a;a=n(a) if False else np.clip((a-a[p.on].mean())/(a[p.on].std()+1e-6),-3,3);b=sc1(p,'Metal055A','Roughness',2.6,12)
 return full(p,tone)*(1+.022*a)[...,None],rough+.015*a+.025*b,np.ones(p.shape,'f'),.55+.01*a,p.slope('Metal009',k,deg,11,True)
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
KX=(-27.,0.,27.);KZ=(83.,62.,41.,20.);NAMES=('1','2','3','4','5','6','7','8','9','star','0','hash')
USED=dict(zip(NAMES,(.7,.35,.2,.15,.8,.1,.7,.25,.45,.2,1.,.9)))
def digits():
 "One white character in the middle of each key, as in the game's picture, 90 by 130 mm, 16 pixels per mm."
 Q=16;i=Image.new('L',(90*Q,130*Q),0);d=ImageDraw.Draw(i)
 for k,nm in enumerate(NAMES):
  x,z=KX[k%3]+45,130-KZ[k//3];f=fnt(1,int((9. if nm!='star' else 14)*Q));t={'star':'*','hash':'#'}.get(nm,nm);b=f.getbbox(t);d.text((x*Q-(b[0]+b[2])/2,z*Q-(b[1]+b[3])/2),t,255,font=f)
 return np.array(i,'f')/255
def brand():
 i=Image.new('L',(480,160),0);d=ImageDraw.Draw(i);f=fnt(1,76);w=d.textlength('ULTOR',font=f);d.text(((480-w)/2,38),'ULTOR',255,font=f);return np.array(i,'f')/255
def near(p):
 "Distance to the nearest key edge and how much that key is used."
 D=np.full(p.shape,99.,'f');U=np.zeros(p.shape,'f')
 for k,nm in enumerate(NAMES):x,z=KX[k%3],KZ[k//3];d=np.hypot(np.maximum(np.abs(p.x-x)-10.8,0),np.maximum(np.abs(p.z-z)-7.8,0));D=np.minimum(D,d);U=np.maximum(U,USED[nm]*np.exp(-(d/6.)**2))
 return D,U
def case(p,w):
 a=soft(3,p.u/.7,p.v/.7)+.6*soft(4,p.u/.34,p.v/.34);G=[grain(p,i,k) for i,k in((3,70),(5,26),(6,9),(7,3.6),(8,1.4))];G0,G1,G2,G3,G4=G;front=step(-p.N[...,1],.6,.9)
 c=full(p,(43,42,46))*(1+.03*a)[...,None];r=.46+.015*a;m=np.zeros(p.shape,'f');h=.55+.02*a;H=.018*a
 gv=ga(p.y-3.9,.5)*(1-front);c=mix(c,.7*gv,(12,12,12));t=look(once('b',brand),16.,p.x+15,116.5-p.z)*front;H=H+.22*t;c=mix(c,.18*t,(92,90,92))
 box=np.maximum(np.abs(p.x)-13.4,np.abs(p.z-111.5)-4.4);H=H-.10*ga(box,.28)*front;c=mix(c,.5*ga(box,.25)*front,(18,18,18))
 s=folds(p,H)
 if not w:return c,r,m,h,s
 p.ao=np.maximum(p.ao,.4);q=soil(p);D,U=near(p)
 gr=front*U*step(G2+.6*G3+.8,-.4,1.);c=mix(c,.30*gr,(64,60,54));r=r-.15*gr
 dk=front*ga(np.maximum(D-.2,0),1.5)*step(G3+.5*G4+.9,-.3,1.);c=mix(c,.45*dk,(70,63,52));r=r+.18*dk
 e=1.4*p.crest+.5*G2+.45*G3+.25*G4;wr=step(e,1.05,1.7);c=mix(c,.5*wr,(98,95,92));r=r+.10*wr;H2=-.05*wr
 g=np.random.default_rng(12);K=np.zeros(p.shape,'f')
 for i in range(46):
  x,z,t_,l=g.uniform(-44,44),g.uniform(2,128),g.normal(.5,.9),g.uniform(3,17);u=(p.x-x)*np.cos(t_)+(p.z-z)*np.sin(t_);v=-(p.x-x)*np.sin(t_)+(p.z-z)*np.cos(t_)+.01*u*u*g.normal(0,.4);K=np.maximum(K,g.uniform(.25,1)*step(np.abs(v),.16,.04)*step(np.abs(u),l/2,l/2-1.5))
 K=K*front;c=mix(c,.6*K,(112,109,105));r=r+.10*K;H2=H2-.05*K
 for z in(121.4,7.2):d=np.hypot(p.x,p.z-z);k=ga(np.maximum(d-3.7,0),.8)*front;c=mix(c,.6*k,(22,20,18))
 film=step(G0+.6*G1,-.4,1.5);c=mix(c,.16*film,(92,87,78));r=r+.07*film;up=step(p.N[...,2],.5,.9);c=mix(c,.6*up*step(G1+.7*G2+1.,-.4,1.),(124,117,102));r=r+.25*up
 # cream wall paint that a brush left on the edge
 br=(1-step(np.abs(p.N[...,1]),.5,.8))*step(p.y+1.5*G1+1.1*G2,5.4,6.2)*step(G1+.4*G2,-.1,.4);c=mix(c,.95*br,(188,182,162));r=r*(1-br)+.6*br;H2=H2+.12*br
 s=s+folds(p,H2);return dirt(p,q,c,sat(np.clip(r,.2,.92)),m,h,s,grime=(50,45,37),dust=(140,133,118))
def frame(p,w):
 c,r,m,h,s=brushed(p,w,(150,148,143),.34,2.,.7);G2,G3,G4=grain(p,6,9),grain(p,7,3.6),grain(p,8,1.4)
 if not w:return c,r,m,h,s
 p.ao=np.maximum(p.ao,.42);q=soil(p);D,U=near(p);e=.6*G2+.5*G3+.3*G4-.9*p.crest-.5*U;old=step(e,-.35,.8);c=mix(c,.55*old,(94,87,76));r=r+.18*old;m=m*(1-.5*old);cr=step(p.crest+.25*G4,.45,.9);c=mix(c,.4*cr,(196,194,188));r=r-.08*cr
 return dirt(p,q,c,sat(np.clip(r,.18,.9)),sat(m),h,s,grime=(44,39,31),dust=(136,128,112))
def key(p,w):
 nm=p.key.split('/')[0][4:];u_=USED.get(nm,.3);x=KX[NAMES.index(nm)%3];z=KZ[NAMES.index(nm)//3];a=soft(5,p.u/.5,p.v/.5);G2,G3,G4=grain(p,6,9),grain(p,7,3.6),grain(p,8,1.4);top=step(-p.N[...,1],.7,.95)
 c=full(p,(27,27,29))*(1+.03*a)[...,None];r=.42+.02*a;m=np.zeros(p.shape,'f');h=.55+.02*a;t=look(once('d',digits),16.,p.x+45,130-p.z)*top;tt=t
 if w:gone=step(.7*G3+.6*G4+.80*u_+.20*ga(np.hypot(p.x-x,p.z-z),4.5)*u_,1.45,1.95);tt=t*(1-.88*gone)
 c=mix(c,.95*tt,(214,212,204));r=r+.06*tt;s=folds(p,.012*a-.05*t)
 if not w:return c,r,m,h,s
 p.ao=np.maximum(p.ao,.42);q=soil(p);d=np.hypot((p.x-x)/6.4,(p.z-z)/4.)+.10*G3;k=u_*step(d,1.15,.3)*top;c=mix(c,.24*k*(1-tt),(66,62,57));r=r-.20*k;k=step(d,.95,1.45)*top;c=mix(c,.38*k,(74,67,57));r=r+.12*k
 wr=step(1.3*p.crest+.4*G3+.3*G4,.85,1.4);c=mix(c,.42*wr,(92,89,85));sc_=step(q.scr,.42,.9);c=mix(c,.35*sc_,(88,86,82));r=r+.08*sc_
 return dirt(p,q,c,sat(np.clip(r,.16,.92)),m,h,s,grime=(48,42,34),dust=(140,132,116))
def lens(p,w,col,core,on):
 x=np.sign(float(p.x.mean()))*24;d=np.hypot(p.x-x,p.z-111.5);G3=grain(p,7,3.6);tex=np.abs(np.sin(p.x*3.3)*np.sin(p.z*3.3));k=np.exp(-(d/3.1)**2);c=mix(full(p,col),.75*k,core)*(.92+.10*tex)[...,None];r=.12+.03*tex;m=np.zeros(p.shape,'f');h=.5+.02*tex;s=folds(p,.05*tex)
 g=c*((.35+.65*k)*on)[...,None]
 if w:
  q=soil(p);du=step(d+.5*G3,3.4,5.);c=mix(c,.5*du,(70,62,50));r=r+.3*du;g=g*(1-.65*du)[...,None]
  if x>0:v=np.abs((p.x-x)*.6+(p.z-111.5)*.8+.35*np.sin(p.x*2.2));cr=step(v,.16,.05);c=mix(c,.7*cr,(250,214,204));r=r+.2*cr
  c,r,m,h,s=dirt(p,q,c,sat(r),m,h,s,grime=(48,42,34),dust=(140,132,116))[:5]
 return c,sat(r),m,h,s,None,g
def green(p,w):return lens(p,w,(26,128,44),(176,255,170),1.)
def red(p,w):return lens(p,w,(150,22,22),(255,150,136),.85)
def screw(p,w):
 c,r,m,h,s=brushed(p,w,(112,110,106),.36,2.);z=121.4 if p.z.mean()>60 else 7.2;t_=.5 if z>60 else 1.5;a,b=p.x*np.cos(t_)+(p.z-z)*np.sin(t_),-p.x*np.sin(t_)+(p.z-z)*np.cos(t_);k=np.maximum(step(np.abs(a),.42,.26)*step(np.abs(b),2.2,1.9),step(np.abs(b),.42,.26)*step(np.abs(a),2.2,1.9))*step(-p.N[...,1],.6,.9);c=mix(c,.92*k,(12,12,12));m=m*(1-k);r=r+.4*k;s=s+folds(p,-.5*k)
 if w:p.ao=np.maximum(p.ao,.42);G3,G4=grain(p,7,3.6),grain(p,8,1.4);q=soil(p);bl=step(.6*G3+.5*G4-1.2*p.crest+.5,-.2,.5)*(1-k);c=mix(c,.85*bl,(36,35,36));m=m*(1-.9*bl);r=r+.10*bl;return dirt(p,q,c,sat(np.clip(r,.2,.92)),sat(m),h,s,grime=(44,38,30),dust=(140,132,116))
 return c,r,m,h,s
def dark_(f):
 def k(p,w):q=f(p,w);return (*q[:5],None,np.zeros((*p.shape,3),'f'))
 return k
case,frame,key,screw=map(dark_,(case,frame,key,screw))
if __name__=='__main__':run(globals())
