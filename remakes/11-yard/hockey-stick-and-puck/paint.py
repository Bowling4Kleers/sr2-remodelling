"""Wood olive yellow like the old picture, varnished, straight grain; the game's own CROSS CHECK print three times on both faces, red through white to blue with a black outline. Blade white plastic with dark scuffs, grip black cloth tape. See guide/paint.md."""
from painter import *
from settings import font_named
from math import pi
ga=lambda a,b:np.exp(-(a/b)**2)
def full(p,c):return np.broadcast_to(np.array(c,'f'),(*p.shape,3)).copy()
def soft(seed,u,v):
 "Soft random field, u and v already divided by the size wanted."
 t=cv.GaussianBlur(np.random.default_rng(seed).standard_normal((512,512),dtype='f'),(0,0),1.1);t/=t.std();return cv.remap(t,np.float32((u*2+256)%510),np.float32((v*2+256)%510),cv.INTER_LINEAR)
def grain(p,seed,mm):
 "Laid out by real position so it runs on from piece to piece."
 o=np.zeros(p.shape,'f')
 for ax in range(3):a,b=[(p.y,p.z),(p.x,p.z),(p.x,p.y)][ax];o+=np.abs(p.N[...,ax])*soft(seed,a/mm,b/mm)
 return o
def folds(p,H):
 "Relief of a height field in millimetres."
 gy,gx=np.gradient(cv.GaussianBlur(H.astype('f'),(0,0),.6));return np.stack([-gx,gy],-1)*p.s
def ink(size=12):
 "The print, read along x: coverage of the black outline and of the letters, 12 pixels per mm, 232 x 44 mm."
 q=size;W_,H_=232*q,44*q;f=font_named('ariblk.ttf',21*q);out=Image.new('L',(W_,H_),0);let=Image.new('L',(W_,H_),0)
 for word,x0,y0 in(('CROSS',14,18.5),('CHECK',80,31.5)):
  x=int(x0*q)
  for i,ch in enumerate(word):
   t=Image.new('L',(40*q,40*q),0);d=ImageDraw.Draw(t);d.text((20*q,20*q),ch,fill=255,font=f,anchor='mm');t=t.resize((int(40*q*1.45),40*q)).rotate(6,resample=Image.BICUBIC);y=int(y0*q)-int(i*1.9*q)
   a=np.zeros((H_,W_),'u1');w=t.width;cx=x+int(12*q);l,u=cx-w//2,y-20*q;A_=np.asarray(t);l0,u0=max(l,0),max(u,0);l1,u1=min(l+w,W_),min(u+40*q,H_);a[u0:u1,l0:l1]=A_[u0-u:u1-u,l0-l:l1-l]
   let=Image.fromarray(np.maximum(np.asarray(let),a));x+=int(24.5*q)
 L=np.asarray(let);k=cv.getStructuringElement(cv.MORPH_ELLIPSE,(int(8.4*q)|1,)*2);O=cv.dilate(L,k);return [cv.GaussianBlur(z.astype('f')/255,(0,0),1.5) for z in(O,L)]
LOGO=(357.,752.,1160.)
_I=[]
def wood(p,w):
 if not _I:_I.extend(ink())
 X,Y=np.abs(p.N[...,0]),np.abs(p.N[...,1]);b=np.where(Y>X,p.x-139,40+p.y+90*(p.N[...,0]>0)).astype('f');b=b+200*(p.N[...,1]>.5);a=p.z
 q=b+2.2*soft(1,a/420,b/60);g1=soft(2,a/900,q/9);g2=soft(3,a/420,q/2.6);g3=soft(4,a/160,q/1.);po=step(soft(5,a/20,q/.6),1.3,2.3)
 c=full(p,(163,151,80))*(1+.075*g1+.06*g2+.035*g3)[...,None];c=mix(c,.30*step(g1+.4*g2,.8,2.),(134,108,52));c=mix(c,.45*po,(98,78,40))
 side=step(X-Y,.1,.5);gl=np.minimum(np.abs(p.y+2.2),np.abs(p.y-8.2));c=mix(c,.55*side*(1-step(gl,.2,.7)),(92,70,34));c=c*(1+.05*side*np.sign(np.abs(p.y-3)-5.2))[...,None] # three glued layers on the narrow sides
 H=.05*g1+.12*g2+.09*g3-.24*po-.12*side*(1-step(gl,.2,.7));r=.42+.03*g2+.02*g3;s=folds(p,H)+p.slope('Plastic004',5.,7.,3)
 on=step(Y,.8,.95);O=np.zeros(p.shape,'f');L=O.copy();t=O.copy()
 for z0 in LOGO:
  x=np.where(p.N[...,1]<0,p.z-z0,z0-p.z)+116;y=(p.x-139)+22;m=[cv.remap(i,np.float32(x*12),np.float32(y*12),cv.INTER_LINEAR) for i in _I];O=np.maximum(O,m[0]);L=np.maximum(L,m[1]);t=np.where((x>0)&(x<232),x/232,t)
 O,L=O*on,L*on;worn=1-.75*step(soft(7,p.x/9,p.z/14)+.6*soft(8,p.x/2.5,p.z/5),1.6,2.2)
 K=np.stack([np.interp(t,(.16,.33,.45,.55,.66,.85),v) for v in((196,204,222,214,92,30),(26,34,178,206,104,42),(30,38,178,226,216,186))],-1).astype('f')
 c=mix(c,.95*O*worn,(20,18,20));k=(.95*L*worn)[...,None];c=c*(1-k)+K*k;r=r-.05*O*worn
 if not w:return c,r,0*r,.5+.04*H,s
 G=[grain(p,i,g) for i,g in((11,170),(12,45),(13,12))];p.ao=np.maximum(p.ao,.5);e=step(p.crest+.25*G[2]+.2*G[1],.45,.95);c=mix(c,.38*e,(178,160,112));r=r+.14*e
 k=step(G[0]+.5*G[1]+.4*g2,.7,2.1);c=mix(c,.22*k,(96,78,44));r=r+.05*G[0]+.05*G[1]+.02*G[2];d=step(soft(14,p.x/3.+p.y/3,p.z/3.)+.5*soft(15,p.z/1.6,p.y/2+p.x/2),2.3,2.8);c=mix(c,.6*d,(82,64,36));s=s+folds(p,-.35*d) # dents
 q=soil(p);q.dust=.3*q.dust;q.grime=.6*q.grime;return dirt(p,q,c,sat(np.clip(r,.25,.95)),0*r,.5+.04*H,s,grime=(58,48,30),dust=(150,140,112))
def white(p,w):
 G=[grain(p,i,g) for i,g in((21,120),(22,34),(23,9),(24,2.6))];c=full(p,(232,231,227))*(1+.006*G[0]+.006*G[1]+.006*G[2])[...,None];H=.012*G[2]+.02*G[3];r=.40+.02*G[1]+.02*G[2];s=folds(p,H)+p.slope('Plastic004',6.,7.,3)
 if not w:return c,r,0*r,.5+.04*H,s
 p.ao=np.maximum(p.ao,.45);far=step(-.77*p.x+.64*(p.z-1600),20,190);out=step(.64*(p.x+31)+.77*(p.z-1692),40,78) # floor side of the blade
 u=-.77*p.x+.64*p.z;v=.64*p.x+.77*p.z;sc_=np.zeros(p.shape,'f') # single short scratches, most of them toward the toe and the floor side
 for i,(a,l,wd) in enumerate(((.05,34,.8),(-.12,20,.7),(.35,14,.6),(-.5,11,.6),(1.1,9,.5))):
  x=u*np.cos(a)+v*np.sin(a);y=v*np.cos(a)-u*np.sin(a);sc_=np.maximum(sc_,step(soft(50+i,x/l,y/wd)+.7*soft(60+i,u/45,v/22)+.7*far*(.3+out),3.0,3.7))
  if i>3:sc_=sc_*step(np.abs(p.N[...,1]),.85,.97)
 c=mix(c,.50*sc_,(96,96,98));s=s+folds(p,-.10*sc_);k=step(G[0]+.6*G[1]+.6*far+.5*out,.9,2.4);c=mix(c,.13*k,(170,162,142));e=step(1-np.abs(p.N[...,1]),.05,.3)*step(p.crest+.3*G[2]+.5*out*far,.6,1.2);c=mix(c,.18*e,(140,138,134));r=r+.07*G[0]+.04*G[1]+.10*sc_+.06*k
 q=soil(p);q.dust=.35*q.dust;q.grime=.7*q.grime;return dirt(p,q,c,sat(np.clip(r,.25,.95)),0*r,.5+.04*H,s,grime=(104,98,86),dust=(176,172,160))
def cloth(p,w):
 "Black friction tape: one spiral up the grip, tighter round the knob, each turn over the last."
 an=np.arctan2((p.y-3)*1.25,p.x-139)/(2*pi);kn=1-step(p.z,43,47);pt=np.where(p.z<45,9.5,16.);wv=.10*soft(31,an*6,p.z/20)+.05*soft(32,an*24,p.z/7);t=np.mod(p.z/pt+an+wv,1);ed=np.minimum(t,1-t)*pt
 th=np.sin(p.z*2*pi/.95+.6*soft(33,an*30,p.z/6))*np.sin(an*2*pi*150);f1,f2,f3=[grain(p,i,g) for i,g in((34,40),(35,11),(36,2.2))]
 step_=step(t,0,.07)*(1-.55*t);wr=step(soft(37,an*7,p.z/2.6)+.4*f2,1.2,2.2);H=.75*step_+.09*th+.24*f3+.12*f2+.28*wr
 c=full(p,(37,37,38))*(1+.10*f1+.07*f2+.09*f3+.08*th)[...,None];c=mix(c,.5*(1-step(ed,.2,1.1)),(18,18,19));r=.86+.03*f2+.02*f3;s=folds(p,H)
 if not w:return c,r,0*r,.5+.05*H,s
 p.ao=np.maximum(p.ao,.45);k=step(p.crest+.5*f2+.4*f1+.3*kn,.6,1.5);c=mix(c,.30*k,(88,86,82));gl=step(f1+.5*f2-.6*kn,.6,1.9);c=mix(c,.3*gl,(26,25,24));r=r-.16*gl+.03*f1
 q=soil(p);q.dust=.5*q.dust;q.grime=.5*q.grime;return dirt(p,q,c,sat(np.clip(r,.4,.97)),0*r,.5+.05*H,s,grime=(40,37,33),dust=(112,108,100))
def zinc(p,w):
 a=n(p.S('Metal049B','Roughness',2.4,5));f=grain(p,41,6);c=full(p,(150,150,150))*(1+.05*f+.03*a)[...,None];return c,.42+.05*f+.04*a,0*f+1,.5+0*f,folds(p,.05*f)+p.slope('Metal055A',2.6,4.,12)
if __name__=='__main__':run(globals())
