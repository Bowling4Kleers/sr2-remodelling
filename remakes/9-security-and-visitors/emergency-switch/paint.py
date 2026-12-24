"""Old meter panel: chipped blue-grey enamel over primer and rust, hammered cast meter plates, dark dials with yellow figures and red needles, tarnished name plates. See guide/paint.md."""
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
BIG=(6.,469.,83/92.);SML=(130.,204.,37.4/92.) # middle and scale of the meters; the small ones are painted from the last copy
def own(p):x,z,k=BIG if p.key.split('/')[0].rstrip('012').endswith('B') else SML;return (p.x-x)/k,(p.z-z)/k,k
Q=14
def scale():
 "Dial print, colored, middle of the meter at the middle of the picture, 92 units each way."
 S_=184*Q;im=Image.new('RGB',(S_,S_),(20,23,33));d=ImageDraw.Draw(im);P=lambda r,a:(S_/2+r*Q*np.cos(np.radians(a)),S_/2-r*Q*np.sin(np.radians(a)));bx=lambda r:(S_/2-r*Q,S_/2-r*Q,S_/2+r*Q,S_/2+r*Q)
 A0,A1=154.,26.
 for a,b,c in((A0,A0-70,(122,118,112)),(A0-70,A0-103,(60,128,116)),(A0-103,A1,(158,40,32))):d.arc(bx(60),-a,-b,fill=c,width=int(6.5*Q))
 d.arc(bx(83.5),-A0,-A1,fill=(214,198,120),width=int(.8*Q))
 for i in range(51):
  a=A0+(A1-A0)*i/50;l=8. if i%10==0 else 6. if i%5==0 else 4.;d.line([P(83,a),P(83-l,a)],fill=(226,206,96),width=int((1.3 if i%10==0 else .7)*Q))
 f=font('arialbd.ttf',int(12.5*Q))
 for i,t in enumerate(('0','20','40','60','80','100')):
  a=A0+(A1-A0)*i/5+(3 if i==0 else -4 if i==5 else 0);q=f.getbbox(t);g=Image.new('L',(q[2]-q[0]+8,q[3]-q[1]+8),0);ImageDraw.Draw(g).text((4-q[0],4-q[1]),t,fill=255,font=f);g=g.rotate(a-90,expand=True,resample=Image.BICUBIC);x,y=P(68.5,a);im.paste((236,205,52),(int(x-g.width/2),int(y-g.height/2)),g)
 f=font('arial.ttf',int(6.2*Q));q=f.getbbox('AMPERES');d.text((S_/2-(q[0]+q[2])/2,S_/2-44*Q-(q[1]+q[3])/2),'AMPERES',fill=(196,190,170),font=f);return np.asarray(im,'f')
def words():
 im=Image.new('L',(78*30,30*30),0);d=ImageDraw.Draw(im)
 for t,y,h in(('ULTOR',10.6,390),('DIRECT CURRENT',22.4,170)):f=font('arialbd.ttf',h);q=f.getbbox(t);d.text((1170-(q[0]+q[2])/2,y*30-(q[1]+q[3])/2),t,fill=255,font=f)
 return np.asarray(im,'f')/255
_C={}
def pic(k):
 if k not in _C:_C[k]=scale() if k=='s' else words()
 return _C[k]
def enamel(p,w):
 a=sc1(p,'Metal041A','Roughness',2.6,4);b=sc1(p,'Leather032','Roughness',1.8,7);G0,G1,G2,G3,G4=G_(p);key=p.key.split('/')[0];front=step(-p.N[...,1],.6,.9);back=step(p.N[...,1],.7,.95);cs=key=='case';fl=key.startswith('field');ho=key=='housing'
 c=full(p,(119,130,137))*(1+.03*a+.02*b+.02*G4)[...,None];r=.44+.05*a+.035*b;m=np.zeros(p.shape,'f');h=.6+.03*b;s=p.slope('Leather032',1.8,9.,7)
 if ho: # pressed frame line on the front and on the slope below, as in the old picture
  low=step(-p.N[...,2],.2,.5);u=np.maximum(np.abs(p.x)-178,np.abs(p.z-97)-21);k=low*ga(u,.9);h=h-.4*k;c=mix(c,.7*k,(30,33,35));k=low*step(-u,2,9);c=mix(c,.42*k,(74,82,87))
 if cs: # two pressed frames on the back and a paper label
  u=np.minimum(np.abs(np.maximum(np.abs(p.x)-196,np.abs(p.z-478)-152)),np.abs(np.maximum(np.abs(p.x)-196,np.abs(p.z-166)-142)));k=back*ga(u,1.1);h=h-.4*k;c=mix(c,.6*k,(36,39,41))
 if not w:return c,r,m,h,s
 p.ao=np.maximum(p.ao,.38);q=soil(p);c=mix(c,.36*step(G0+.5*G1,-.3,1.4),(136,143,143));c=mix(c,.36*step(-G0+.6*G1,0,1.5),(92,103,111));r=r+.10*step(G1+.5*G2,-.3,1.4)
 # chipped edges: grey primer first, then steel and rust
 e=.92*p.crest+.42*G2+.42*G3+.28*G4
 if cs:e=e+.30*step(60-p.z,0,50)+.18*step(p.z,610,650)
 if ho:e=e+.18
 e=e-.12*back;pr=step(e,1.18,1.30);gone=step(e,1.36,1.46);ru=step(.6*G2+.5*G3+.5*G4+.25*step(140-p.z,0,120),-.5,.6);R=rusted(p,G2,G3,G4)
 c=mix(c,pr*(1-gone),(150,142,128));h=h-.08*pr;r=r+.14*pr*(1-gone);c=c*(1-gone)[...,None]+mix(full(p,(128,126,121)),ru,R)*gone[...,None];r=r*(1-gone)+(.42+.4*ru)*gone;m=.85*gone*(1-ru);h=h-.14*gone;k=sat(cv.GaussianBlur(gone,(0,0),max(1.,3*p.s))*1.6)*(1-gone);c=mix(c,.42*k,(104,76,54))
 # rust and dirt that run down
 t=cv.GaussianBlur(np.random.default_rng(8).standard_normal((40,700),dtype='f'),(0,0),1.1);t/=t.std();u=np.where(np.abs(p.N[...,0])>.7,p.y+700*np.sign(p.x),p.x);run_=cv.remap(t,np.float32((u+800)/1600*690),np.float32(np.clip((660-p.z)/660*36,0,38)),cv.INTER_LINEAR);k=step(run_+.35*G2,.95,2.)*(1-back*.4);c=mix(c,.26*k,(74,68,58));r=r+.10*k
 sc_=step(q.scr,.42,.9);c=mix(c,.34*sc_,(158,163,163));r=r+.10*sc_;h=h-.03*sc_
 if fl or cs: # dirt round the meter and along the housing
  d=np.hypot(p.x-6,p.z-469)-126;k=front*np.exp(-np.maximum(d,0)/9)*step(G2+.9,-.6,1.);c=mix(c,.52*k,(52,50,45));r=r+.12*k;k=front*ga(np.abs(p.x-6),70)*step(343-p.z,-8,2)*step(p.z,288,330)*step(G1+.6*G2+.4,-.4,1.2);c=mix(c,.38*k,(68,63,54))
  d=np.maximum(np.abs(p.x)-200,np.abs(p.z-176)-114);k=front*np.exp(-np.maximum(d,0)/7)*step(G2+.9,-.6,1.);c=mix(c,.5*k,(54,51,46));r=r+.1*k
 if fl: # the pale worn middle of the old picture, brown halos under the screws
  z,hh=(478.,312.) if p.key.split('/')[0][-1]=='0' else (166.,290.)
  for sx in(-1,1):
   for sz in(-1,1):X,Z=sx*188,z+sz*(hh/2-10);k=ga(np.hypot(p.x-X,p.z-Z)-4.8-.8*G3,1.8)+.5*ga(p.x-X-.8*G3,2.4)*step(Z-p.z,3,6)*step(p.z-Z+30+8*G2,0,22);c=mix(c,.6*sat(k),(96,64,42));r=r+.16*sat(k)
 if ho:
  top=step(p.N[...,2],.2,.5);c=mix(c,.5*top*step(G1+.5*G2+.7,-.5,1.3),(142,136,122));r=r+.18*top
  for X in(-130.,0.,130.):k=front*np.exp(-np.maximum(np.hypot(p.x-X,p.z-204)-56,0)/5)*step(G2+.9,-.6,1.);c=mix(c,.5*k,(54,51,46));r=r+.1*k
 return dirt(p,q,c,sat(np.clip(r,.2,.95)),sat(m),h,s,grime=(50,46,40),dust=(146,140,126))
def cast(p,w):
 u,v,k0=own(p);G0,G1,G2,G3,G4=G_(p);R=np.hypot(u,v);face='face' in p.key;a=sc1(p,'Leather032','Color',2.2 if k0>.5 else 1.4,5);b=sc1(p,'Metal041A','Roughness',2.6,4)
 c=full(p,(112,112,108))*(1+.05*a+.03*b)[...,None];r=.52+.05*b+.03*a;m=np.full(p.shape,.55,'f');h=.55+.05*a*face;s=p.slope('Leather032',2.2 if k0>.5 else 1.4,14. if face else 7.,5)
 if face:
  lp=np.hypot(u,v);k=ga(lp-86.5,.9)*step(v,-200,30);h=h-.22*ga(lp-94,1.4)
 if not w:return c,r,m,h,s
 p.ao=np.maximum(p.ao,.36);q=soil(p);c=mix(c,.4*step(G1+.6*G2,-.3,1.4),(92,92,89));r=r+.10*step(G2+.4*G1,-.3,1.4);k=step(p.crest*.95+.4*G2+.35*G3,.62,1.05);c=mix(c,.55*k,(172,170,163));r=r-.12*k;m=m+.35*k
 k=step(q.scr,.42,.9);c=mix(c,.4*k,(164,163,157));m=m+.2*k;D=step(.4*G2+.8*G3+.6*G4,1.75,2.2);c=c*(1-.55*D)[...,None]+rusted(p,G2,G3,G4)*.55*D[...,None];r=r+.25*D;m=m*(1-.8*D)
 k=step(p.pit if hasattr(p,'pit') else .5-p.ao,.1,.6)*0;return dirt(p,q,c,sat(np.clip(r,.2,.95)),sat(m),h,s,grime=(46,42,36),dust=(142,136,122))
def dial(p,w):
 u,v,k0=own(p);a=sc1(p,'Plastic010','Roughness',2.4,6);_,G1,G2,G3,G4=G_(p);im=pic('s');px=max(p.s*k0,1.);im=cv.GaussianBlur(im,(0,0),.35*Q/px) if px<Q else im
 c=cv.remap(im,np.float32((u+92)*Q),np.float32((92-v)*Q),cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)*(1+.03*a)[...,None];r=.17+.03*a;m=np.zeros(p.shape,'f');h=.5+.006*a;s=p.slope('Plastic010',2.4,1.6,6)
 if w:
  q=soil(p);c=mix(c,.14*step(G1+.7*G2,-.2,1.5),(150,132,92));k=step(G2+.6*G3,.2,1.7);c=mix(c,.10*k,(130,122,106));r=r+.18*k;k=step(q.scr,.45,.9);c=mix(c,.22*k,(150,146,136));r=r+.16*k;k=step(46-v+6*G2,0,16)*step(np.abs(u),30,80);c=mix(c,.34*k,(92,84,68));r=r+.2*k
  return dirt(p,q,c,sat(np.clip(r,.08,.9)),m,h,s,grime=(40,37,31),dust=(128,122,108))
 return c,r,m,h,s
def needle(p,w):
 a=sc1(p,'Plastic010','Roughness',2.4,6);_,G1,G2,G3,G4=G_(p);c=full(p,(186,28,22))*(1+.04*a)[...,None];r=.42+.05*a;m=np.zeros(p.shape,'f');h=.5+.01*a;s=p.slope('Plastic010',2.4,3.,6)
 if w:c=mix(c,.35*step(G2+.7*G3,-.2,1.3),(130,34,26));r=r+.12*step(G3,-.3,1.2);return dirt(p,soil(p),c,sat(r),m,h,s,grime=(50,34,28),dust=(140,110,98))
 return c,r,m,h,s
def steel(p,w):
 c,r,m,h,s=brushed(p,w,(158,156,150),.34,3.);_,G1,G2,G3,G4=G_(p);u0=float(p.x.min()+p.x.max())/2;v0=float(p.z.min()+p.z.max())/2;R=float(p.x.max()-p.x.min())/2;t=.6;a_=(p.x-u0)*np.cos(t)+(p.z-v0)*np.sin(t);k=step(.13*R-np.abs(a_),-.03*R,.03*R)*step(-p.N[...,1],.6,.9);c=mix(c,.92*k,(16,15,14));h=h-.45*k;m=m*(1-k);r=r+.4*k
 if w:k=step(.6*G3+.6*G4+.15,-.1,1.);Z=rusted(p,G2,G3,G4);c=c*(1-.7*k)[...,None]+Z*.7*k[...,None];r=r+.35*k;m=m*(1-.85*k);return dirt(p,soil(p),c,sat(r),sat(m),h,s,grime=(46,39,30),dust=(140,132,115))
 return c,r,m,h,s
def plate(p,w):
 u,v,k0=own(p);c,r,m,h,s=brushed(p,w,(172,170,162),.32,3.);_,G1,G2,G3,G4=G_(p);px=max(p.s*k0,1.);im=pic('w');im=cv.GaussianBlur(im,(0,0),.35*30/px) if px<30 else im;t=cv.remap(im,np.float32((u+39)*30),np.float32((-38+15-v)*30),cv.INTER_LINEAR,borderValue=0)*step(-p.N[...,1],.6,.9);k=ga(np.maximum(np.abs(u)-36.4,np.abs(v+38)-12.6),.5)*step(-p.N[...,1],.6,.9);t=np.maximum(t,.9*k);c=mix(c,.9*t,(26,26,27));h=h-.22*t;m=m*(1-.9*t);r=r+.25*t
 if w:k=step(G2+.6*G3,-.3,1.4);c=mix(c,.42*k*(1-.6*t),(126,112,86));r=r+.18*k;m=m*(1-.35*k);return dirt(p,soil(p),c,sat(r),sat(m),h,s,grime=(52,44,33),dust=(142,134,118))
 return c,r,m,h,s
if __name__=='__main__':run(globals())
