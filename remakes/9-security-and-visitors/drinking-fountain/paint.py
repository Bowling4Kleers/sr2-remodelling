"""Prison drinking fountain: olive brown vinyl on steel sheet, brushed steel basin with lime where the water runs, chromed bubbler, grey push bars with raised letters. See guide/paint.md."""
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
DR=(-160.,44.);BU=(211.,-114.)
def push():
 im=Image.new('L',(1160,280),0);f=font('arialbd.ttf',250);d=ImageDraw.Draw(im);b=d.textbbox((0,0),'PUSH',font=f);d.text((580-(b[0]+b[2])/2,140-(b[1]+b[3])/2),'PUSH',fill=255,font=f);return np.asarray(im,'f')/255
def steel(p,w):
 c,r,m,h,s=brushed(p,w,(168,168,164),.32);G0,G1,G2,G3,G4=G_(p)
 if not w:return c,r,m,h,s
 p.ao=np.maximum(p.ao,.4);q=soil(p);z0=473+(p.y+211)/422*16;low=step(z0-p.z,6,30);up=step(p.N[...,2],.6,.95);lip=(p.N[...,2]<.4)&(low<.5)
 c=mix(c,.30*step(G0+.5*G1,-.3,1.5),(150,150,148));r=r+.08*step(G0+.4*G2,-.2,1.5);k=step(q.scr,.42,.92);c=mix(c,.32*k,(202,201,197));r=r+.10*k
 d=np.hypot(p.x-DR[0],p.y-DR[1]);k=low*step(118-d+22*G1+9*G2,0,70);c=mix(c,.40*k,(156,150,136));r=r+.18*k # lime where the water stands
 k=low*ga(d-88-16*G1-6*G2,4.5)*step(G2+.8,-.6,1.);c=mix(c,.42*k,(205,200,187));r=r+.18*k;k=low*ga(d-40-3*G3,6);c=mix(c,.55*k,(104,92,74));r=r+.16*k
 # the stream lands in the middle and runs to the drain
 a=np.array(BU);b=np.array(DR);u=(b-a)/np.linalg.norm(b-a);t=(p.x-a[0])*u[0]+(p.y-a[1])*u[1];v=-(p.x-a[0])*u[1]+(p.y-a[1])*u[0];k=low*step(t,95,170)*ga(v-7*G1-2.5*G2,22);c=mix(c,.30*k,(190,184,168));r=r+.14*k
 rng=np.random.default_rng(12)
 for i in range(46): # dried drops
  x,y=rng.uniform(-240,240),rng.uniform(-150,205);R=rng.uniform(2.5,6.5);e=np.hypot(p.x-x,p.y-y)+.8*G4;k=up*(ga(e-R,1.)+.25*step(R-e,0,1.));c=mix(c,.38*sat(k),(206,203,194));r=r+.13*sat(k)
 k=ga(np.hypot(p.x-BU[0],p.y-BU[1])-22-1.5*G3,4.)*up;c=mix(c,.6*k,(112,98,76));r=r+.2*k;k=step(p.y,196,209)*step(G2+1.,-.5,1.)*up;c=mix(c,.45*k,(116,106,90));r=r+.16*k
 k=lip*step(G1+.6*G2,-.4,1.3);c=mix(c,.34*k,(122,117,108));r=r+.16*k;k=step(p.crest+.3*G2,.9,1.4);c=mix(c,.3*k,(200,199,195))
 return dirt(p,q,c,sat(np.clip(r,.16,.95)),sat(m),h,s,grime=(64,56,46),dust=(150,144,132))
def drain(p,w):
 c,r,m,h,s=brushed(p,w,(158,157,152),.34,3.);G0,G1,G2,G3,G4=G_(p);x,y=p.x-DR[0],p.y-DR[1];R=np.hypot(x,y);sl=np.zeros(p.shape,'f')
 for i in range(-3,4):
  for j in range(-3,4):
   u,v=(i+.5*(j%2))*7.6,j*6.6
   if np.hypot(u,v)<22:sl=np.maximum(sl,step(np.hypot(x-u,y-v)-2.5,.3,-.3))
 c=mix(c,.97*sl,(9,9,8));h=h-.5*sl;r=r+.4*sl;m=m*(1-sl)
 if w:k=sat(cv.GaussianBlur(sl,(0,0),max(1.,1.2*p.s))*1.5)*(1-sl);c=mix(c,.55*k,(96,82,62));r=r+.2*k;m=m*(1-.5*k);k=step(.6*G3+.6*G4+.4,-.4,1.2)*(1-sl);c=mix(c,.4*k,(176,168,150));r=r+.15*k;return dirt(p,soil(p),c,sat(r),sat(m),h,s,grime=(58,48,36),dust=(150,143,130))
 return c,r,m,h,s
def chrome(p,w):
 a=sc1(p,'Metal049B','Roughness',2.,5);c=full(p,(184,184,181));r=.15+.03*a;m=np.ones(p.shape,'f');h=.55+.01*a;s=p.slope('Metal049B',2.,2.,5);_,G1,G2,G3,G4=G_(p)
 if w:
  if 'mouth' in p.key:k=step(-np.hypot(np.hypot(p.x-BU[0]+5,p.y-BU[1]-3),p.z-532),-7,-3)*0;c=mix(c,k,(20,20,20))
  z=p.z-476;k=sat(step(9-z+2.5*G3,0,6)+(.75*step(G2+.6*G3+.5*G4,.3,1.3)));c=mix(c,.45*k,(188,182,166));r=r+.24*k;m=m*(1-.35*k);k=step(.6*G3+.8*G4,1.15,1.5);c=mix(c,.6*k,(74,66,56));r=r+.2*k;m=m*(1-.5*k);r=r+.10*step(G2,-.4,1.2)
  return dirt(p,soil(p),c,sat(np.clip(r,.1,.9)),sat(m),h,s,grime=(66,56,42),dust=(150,143,130))
 return c,r,m,h,s
def vinyl(p,w):
 a=sc1(p,'Leather032','Roughness',2.2,7);b=sc1(p,'Plastic004','Roughness',3.4,8);G0,G1,G2,G3,G4=G_(p);c=full(p,(80,75,57))*(1+.05*a+.025*b+.02*G4)[...,None];r=.52+.05*a+.04*b;m=np.zeros(p.shape,'f');h=.55+.025*a;s=p.slope('Leather032',2.2,8.,7);body='body' in p.key;panel='panel' in p.key;apron='apron' in p.key;lv='louver' in p.key
 side=np.abs(p.N[...,0])>.9
 if body: # screens of dark behind the louvers
  k=side*step(-np.maximum(np.abs(p.y-95.5)-57,np.abs(p.z-245)-70),-1.,1.);h=h-.0*k
 if apron:
  k=ga(np.abs(p.x)-246,.7)*(p.N[...,1]<-.2);h=h-.35*k;c=mix(c,.75*k,(24,22,18))
 if not w:return c,r,m,h,s
 p.ao=np.maximum(p.ao,.38);q=soil(p)
 c=mix(c,.38*step(G0+.5*G1,-.3,1.4),(92,86,67));c=mix(c,.36*step(-G0+.6*G1,0,1.5),(62,58,45));r=r+.09*step(G1+.5*G2,-.3,1.4);k=step(q.scr,.55,1.);c=mix(c,.18*k,(110,104,84));r=r+.08*k
 e=.95*p.crest+.40*G2+.42*G3+.28*G4-.1
 if panel:e=e+.35*step(26-p.z,0,20)
 if apron:e=e+.32*step(332-p.z,0,8)
 gone=step(e,1.42,1.54);ru=step(.6*G2+.5*G3+.5*G4,-.5,.6);R=rusted(p,G2,G3,G4);st=full(p,(134,131,124));c=c*(1-gone)[...,None]+mix(st,ru,R*.62)*gone[...,None];r=r*(1-gone)+(.42+.38*ru)*gone;m=.8*gone*(1-ru);h=h-.18*gone;halo=sat(cv.GaussianBlur(gone,(0,0),max(1.,3*p.s))*1.6)*(1-gone);c=mix(c,.35*halo,(80,60,42))
 if panel or body: # shoes and mop on the lower cabinet
  t=cv.GaussianBlur(np.random.default_rng(31).standard_normal((120,260),dtype='f'),(0,0),1.2);t/=t.std();u=p.x+.7*p.y;k=step(cv.remap(t,np.float32((u+500)/1000*255),np.float32((p.z+.35*u+260)/760*116),cv.INTER_LINEAR)+.35*G2,1.05,1.9)*step(215-p.z,0,90)*(p.N[...,1]<-.3);c=mix(c,.45*k,(38,35,31));r=r+.10*k
  k=step(58-p.z+20*G2+8*G3,0,52);c=mix(c,.42*k,(66,57,43));r=r+.14*k;k=ga(p.z-62-10*G1,3.)*step(G2+.6,-.6,1.);c=mix(c,.25*k,(140,130,108))
 if apron: # drips under the lip, film round the bars
  u=np.where(np.abs(p.N[...,0])>.7,p.y+900*np.sign(p.x),p.x);t=cv.GaussianBlur(np.random.default_rng(8).standard_normal((24,900),dtype='f'),(0,0),1.1);t/=t.std();k=step(cv.remap(t,np.float32((u+1200)/2400*890),np.float32(np.clip((470-p.z)/150*20,0,22)),cv.INTER_LINEAR)+.25*G2,.95,2.)*step(p.z,330,372);c=mix(c,.20*k,(126,119,99));r=r+.10*k
  k=step(p.z,372,392)*step(462-p.z,0,14)*step(G1+.7*G2+.5,-.6,1.2);c=mix(c,.30*k,(66,60,47));r=r-.10*k;k=step(p.z,448,458);c=mix(c,.4*k,(58,52,41))
 if lv:k=step(p.N[...,2],.2,.8);c=mix(c,.5*k*step(G2+1.,-.5,1.),(104,96,78));r=r+.14*k;k=step(-p.N[...,2],.5,.9);c=mix(c,.85*k,(18,16,13))
 return dirt(p,q,c,sat(np.clip(r,.25,.95)),sat(m),h,s,grime=(46,40,30),dust=(142,133,114))
def rubber(p,w):
 a=sc1(p,'Rubber004','Color',1.8,3);_,G1,G2,G3,G4=G_(p);c=full(p,(34,33,32))*(1+.05*a)[...,None];r=.62+.04*a;m=np.zeros(p.shape,'f');h=.5+.02*a;s=p.slope('Rubber004',1.8,6.,3)
 if w:c=mix(c,.5*step(G2+.6*G3,-.2,1.4),(62,57,49));r=r+.10*step(G2,-.3,1.3);return dirt(p,soil(p),c,sat(r),m,h,s,grime=(38,33,27),dust=(128,120,104))
 return c,r,m,h,s
def bar(p,w):
 Y,Z=p.y+(p.z-422)*16/422,p.z-(p.y-52)*16/422 # along and square to the sloping rim
 a=sc1(p,'Plastic010','Roughness',2.6,3);_,G1,G2,G3,G4=G_(p);c=full(p,(116,118,126))*(1+.02*a)[...,None];r=.38+.05*a;m=np.zeros(p.shape,'f');h=.5+.012*a;s=p.slope('Plastic010',2.6,4.,3)
 t=cv.remap(push(),np.float32((Y-52+58)*10),np.float32((422-Z+14)*10),cv.INTER_LINEAR,borderValue=0)*(p.N[...,0]>.8);h=h+.42*t;c=mix(c,.30*t,(142,144,150))
 if w:
  q=soil(p);k=ga(np.hypot((Y-60)/64,(Z-420)/18),1.)*step(G1+.5*G2+.7,-.6,1.2);c=mix(c,.34*k,(140,141,146));r=r-.10*k;edge=sat(cv.GaussianBlur(t,(0,0),max(1.,1.1*p.s))*1.8)*(1-t);c=mix(c,.55*edge,(62,58,54));r=r+.12*edge
  c=mix(c,.42*step(G2+.6*G3,-.2,1.5),(92,91,93));r=r+.12*step(G2+.5*G3,-.4,1.3);k=step(q.scr,.4,.85);c=mix(c,.42*k,(158,158,160));r=r+.10*k;k=step(np.maximum(np.abs(Y-52)/94,np.abs(Z-422)/23)+.05*G2,.80,1.);c=mix(c,.55*k,(56,51,46));r=r+.14*k
  return dirt(p,q,c,sat(np.clip(r,.2,.95)),m,h,s,grime=(46,41,35),dust=(138,131,118))
 return c,r,m,h,s
def screw(p,w):
 c,r,m,h,s=brushed(p,w,(160,158,152),.32,3.);_,G1,G2,G3,G4=G_(p)
 if w:k=step(.6*G3+.6*G4,-.1,1.)*.6;c=mix(c,k,(104,84,64));r=r+.3*k;m=m*(1-.8*k);return dirt(p,soil(p),c,sat(r),sat(m),h,s,grime=(48,41,31),dust=(140,132,115))
 return c,r,m,h,s
def label(p,w):
 c,r,m,h,s=brushed(p,w,(166,165,160),.36,3.);_,G1,G2,G3,G4=G_(p);k=ga(np.maximum(np.abs(p.x-196)-28.5,np.abs(p.z-32)-8.6),.35);h=h-.15*k;c=mix(c,.7*k,(44,42,38))
 if w:c=mix(c,.4*step(G2+.6*G3,-.3,1.3),(122,112,94));r=r+.16*step(G2,-.4,1.3);return dirt(p,soil(p),c,sat(r),sat(m),h,s,grime=(56,48,37),dust=(140,132,115))
 return c,r,m,h,s
def galv(p,w):
 a=sc1(p,'Metal041A','Roughness',2.,4);_,G1,G2,G3,G4=G_(p);c=full(p,(116,118,116))*(1+.05*a)[...,None];r=.52+.05*a;m=np.full(p.shape,.85,'f');h=.5+.02*a;s=p.slope('Metal041A',2.,4.,4)
 if w:k=step(G2+.6*G3,.1,1.5);c=mix(c,.4*k,(150,150,146));r=r+.15*k;m=m*(1-.5*k);return dirt(p,soil(p),c,sat(r),sat(m),h,s,grime=(56,48,38),dust=(142,134,118))
 return c,r,m,h,s
if __name__=='__main__':run(globals())
