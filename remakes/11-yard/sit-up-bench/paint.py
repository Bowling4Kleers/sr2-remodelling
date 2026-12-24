"""Grey painted tube frame, sun-bleached vinyl board, black foam rollers. See guide/paint.md."""
import copy
from painter import *
CX,RY,RZ=-2.,835.5,817.;STRIPS=[200.,560.,920.];C,S_=.9064,.4225
def slope_(p):
 "The same places measured along the sloping board: y up the slope, z away from the board."
 q=copy.copy(p);a,b=p.y+820,p.z-47.5;q.y=C*a+S_*b;q.z=C*b-S_*a;N=p.N.copy();N[...,1]=C*p.N[...,1]+S_*p.N[...,2];N[...,2]=C*p.N[...,2]-S_*p.N[...,1];q.N=N;return q
ga=lambda a,b:np.exp(-(a/b)**2)
def full(p,c):return np.broadcast_to(np.array(c,'f'),(*p.shape,3)).copy()
@lru_cache(20)
def noise(seed):t=cv.GaussianBlur(np.random.default_rng(seed).standard_normal((512,512),dtype='f'),(0,0),1.1);return t/t.std()
def tex(seed,a,b,mm):return cv.remap(noise(seed),np.float32((a/mm*2+256)%510),np.float32((b/mm*2+256)%510),cv.INTER_LINEAR)
def grain(p,seed,mm):
 "Soft random patches of about mm size by real position, so they run on from piece to piece."
 o=np.zeros(p.shape,'f')
 for ax in range(3):a,b=[(p.y,p.z),(p.x,p.z),(p.x,p.y)][ax];o+=np.abs(p.N[...,ax])*tex(seed,a,b,mm)
 return o
def rusted(p,G2,G3,G4):c=full(p,(88,63,49))*(1+.08*G3+.05*G4)[...,None];c=mix(c,.4*step(G2+.5*G4,.2,1.6),(122,82,55));return mix(c,.4*step(-G2+.6*G3,.3,1.6),(58,45,39))
@lru_cache(1)
def print_():
 im=Image.new('L',(1140,204),0);f=font('ariblk.ttf',190);d=ImageDraw.Draw(im);b=d.textbbox((0,0),'ULTOR',font=f);g=Image.new('L',(b[2]-b[0],b[3]-b[1]),0);ImageDraw.Draw(g).text((-b[0],-b[1]),'ULTOR',fill=255,font=f);im.paste(g.resize((1128,192),Image.LANCZOS),(6,6));return np.asarray(im).astype('f')/255
def welds(p):
 "How far a place is from the nearest weld seam, in millimetres."
 k=p.key;d=np.full(p.shape,1e3,'f');box=lambda a,b,c,u,v,w:np.sqrt(np.maximum(np.abs(a)-u,0)**2+np.maximum(np.abs(b)-v,0)**2+np.maximum(np.abs(c)-w,0)**2);l=slope_(p)
 if k.startswith('post') or 'highfoot' in k:
  for s in(-1,1):d=np.minimum(d,box(p.x-s*141.5,p.y-838,p.z-66,35,35,1))
 elif 'lowfoot' in k:d=box(p.x,p.y+839,p.z-68,34,34,2)
 elif 'spine' in k:d=np.minimum(box(l.x,l.y-1329,l.z-25,28,24,1),np.abs(l.y-36))
 elif 'stem' in k or 'holder' in k:d=np.minimum(np.abs(l.z-25),box(l.x,l.y-1329,l.z-202,28,24,1))
 return d
def tube(p,w,hook=False):
 o=n(p.S('PaintedMetal014','Roughness',3,4));c=full(p,(110,113,118))*(1+.025*o)[...,None];r=.52+.05*o;m=np.zeros(p.shape,'f');h=.55+.015*o;s=p.slope('PaintedMetal009',3.,16.,4);k='spine' in p.key;l=slope_(p)
 if k:u=(-(l.y-1203)+95)*6;ink=cv.remap(print_(),np.float32(u),np.float32((17-l.z)*6),cv.INTER_LINEAR,borderMode=cv.BORDER_CONSTANT)*(p.N[...,0]<-.7)
 if not w:return (mix(c,.85*ink,(214,212,204)) if k else c),r,m,h,s
 p.ao=np.maximum(p.ao,.35);G0,G1,G2,G3,G4=[grain(p,a,b) for a,b in((3,240),(5,90),(6,32),(7,11),(8,4.))];up=step(p.N[...,2],.3,.9)
 c=mix(c,.40*step(G0+.5*G1,-.3,1.5),(133,135,136));c=mix(c,.35*step(-G0+.5*G1,.1,1.6),(86,89,93));c=mix(c,.30*up,(146,147,145));r=r+.14*up
 if k:c=mix(c,.85*ink*(1-.8*step(G2+.7*G3+.5*G4,.5,1.1)),(206,204,196))
 d=welds(p);low=np.exp(-np.maximum(p.z,0)/45.);e=1.0*p.crest+.42*G2+.36*G3+.22*G4+1.0*np.exp(-d/11.)+.55*low-.35;gone=step(e,.98,1.12);R=rusted(p,G2,G3,G4);bare=full(p,(124,119,112));ru=step(.6*G2+.5*G3+.4*G4+1.2*np.exp(-d/16.)+.8*low,-.3,.6)
 if hook:
  seat=step(p.z,1001,1004)*step(-p.z,-1046,-1020)*step(p.N[...,2]-.45*p.N[...,1],.1,.6);gone=np.maximum(gone,seat*step(G2+.6*G3+1.5,-.2,.5));ru=ru*(1-.85*seat)
 ring_=sat(cv.GaussianBlur(gone,(0,0),max(1.,1.3*p.s))*1.8)*(1-gone);c=mix(c,.4*ring_,(150,148,143));halo=sat(cv.GaussianBlur(gone,(0,0),max(1.,5*p.s))*1.5)*(1-gone)*ru;c=mix(c,.38*halo,(128,92,66))
 c=c*(1-gone)[...,None]+mix(bare,ru,R)*gone[...,None];r=r*(1-gone)+(.45+.35*ru)*gone;m=.8*gone*(1-ru);h=h-.13*gone
 side=step(np.abs(p.N[...,2]),.5,.3);run=side*step(.7*G2+.6*tex(11,p.x+p.y,p.z*.25,9),.3,1.6)
 z0=0.
 if z0:run=run*(p.z<z0)*np.exp(-np.maximum(z0-p.z,0)/75.);c=mix(c,.6*run*(1-gone),(116,76,50));r=r+.10*run
 mud=step(-p.z,-130,-10)*step(G1+.6*G2+.5,-.8,1.2);c=mix(c,.42*mud,(132,117,95));r=r+.16*mud
 if 'spine' in p.key or 'holder' in p.key:hand=step(l.y,1085,1160)*step(G2+.7,-.6,1.);c=mix(c,.25*hand,(84,82,79));r=r-.12*hand
 if p.key.startswith('post'):
  fx=np.abs(p.N[...,0])>.6
  for zh in(RZ-130,RZ-260):
   q=np.hypot(p.y-RY,p.z-zh);hole=step(18.-q,-.4,.4)*fx;rim=np.exp(-np.maximum(q-18,0)/5.)*fx*(1-hole);tr=fx*(p.z<zh)*np.exp(-np.maximum(zh-p.z,0)/70.)*step(13+3*G3-np.abs(p.y-RY),-2,5)*(1-hole);c=mix(c,.6*rim,(104,70,50));c=mix(c,.55*tr,(116,76,50));c=c*(1-hole)[...,None]+np.array((15,13,12),'f')*hole[...,None];r=r*(1-hole)+.95*hole;m=m*(1-hole);h=h-.3*hole
 return dirt(p,soil(p),c,sat(r),sat(m),h,s,grime=(56,48,41),dust=(146,140,128))
def weld(p,w):
 a=n(p.S('Metal009','Roughness',4,3));G2,G3,G4=[grain(p,a_,b) for a_,b in((6,32),(7,9),(8,3.))];c=full(p,(116,115,113))*(1+.05*a)[...,None];r=.55+.05*a;m=np.zeros(p.shape,'f');h=.5+.06*np.sin(p.u*1.5+.8*G3)+.04*G4;s=p.slope('Rust004',4.,12.,3)
 if w:k=step(G2+.7*G3+.5*G4,-.9,.6);c=c*(1-.9*k)[...,None]+rusted(p,G2,G3,G4)*(.9*k)[...,None];r=r+.25*k;return dirt(p,soil(p),c,sat(r),m,h,s,grime=(52,44,38),dust=(140,132,118))
 return c,r,m,h,s
def bolt(p,w):
 a=n(p.S('PaintedMetal014','Roughness',4,3));c=full(p,(150,149,145))*(1+.04*a)[...,None];r=.42+.05*a;m=np.full(p.shape,.9,'f');h=.5+.02*a;s=p.slope('Rust004',4.,10.,3)
 if w:G2,G3,G4=[grain(p,a_,b) for a_,b in((6,24),(7,8),(8,3.))];k=step(.6*G2+.6*G3+.4*G4-.4*p.crest,-.9,.6);c=c*(1-.9*k)[...,None]+rusted(p,G2,G3,G4)*(.9*k)[...,None];r=r+.35*k;m=m*(1-.92*k);return dirt(p,soil(p),c,sat(r),sat(m),h,s,grime=(52,44,38),dust=(140,132,118))
 return c,r,m,h,s
def plastic(p,w):
 a=n(p.S('Plastic004','Roughness',4,3));c=full(p,(40,40,41))*(1+.03*a)[...,None];r=.62+.05*a;m=np.zeros(p.shape,'f');h=.5+.02*a;s=p.slope('Plastic004',4.,8.,3)
 if w:G2,G3=grain(p,6,28),grain(p,7,9);c=mix(c,.45*step(G2+.6*G3,-.8,1.4),(92,88,81));r=r+.1;return dirt(p,soil(p),c,sat(r),m,h,s,grime=(46,42,37),dust=(140,132,118))
 return c,r,m,h,s
def rod(p,w):
 a=n(p.S('PaintedMetal014','Roughness',4,3));c=full(p,(158,155,150))*(1+.05*a)[...,None];r=.36+.05*a;m=np.ones(p.shape,'f');h=.5+.02*a;s=p.slope('Plastic004',4.,8.,3)
 if w:G2,G3,G4=[grain(p,a_,b) for a_,b in((6,30),(7,10),(8,3.5))];pol=np.exp(-((np.abs(p.x)-52)/22.)**4);k=step(.6*G2+.5*G3+.4*G4+.35-1.6*pol,-.1,.9);c=c*(1-.88*k)[...,None]+rusted(p,G2,G3,G4)*(.88*k)[...,None];r=r+.36*k;m=m*(1-.92*k);h=h+.03*k*G4;return dirt(p,soil(p),c,sat(r),sat(m),h,s,grime=(52,44,38),dust=(140,132,118))
 return c,r,m,h,s
def foam(p,w):
 a=n(p.S('Plastic004','Roughness',4,3));G3,G4,G5=[grain(p,a_,b) for a_,b in((37,7),(38,2.6),(39,1.3))];c=full(p,(44,44,45))*(1+.05*a)[...,None];r=.86+.03*a;m=np.zeros(p.shape,'f');pore=step(G4+.8*G5,.9,1.9);h=.5+.03*G3-.12*pore;s=p.slope('Plastic004',4.,10.,3)
 if not w:return c,r,m,h,s
 p.ao=np.maximum(p.ao,.4);G1,G2=grain(p,35,90),grain(p,36,26);up=step(p.N[...,2],-.1,.8);c=mix(c,.45*up*step(G1+.6*G2+.8,-.6,1.6),(98,95,91));c=mix(c,.4*pore,(24,23,23))
 tear=step(.8*G2+.6*G3+.35*G4+.6*p.crest,1.45,1.6);c=c*(1-.8*tear)[...,None]+np.array((112,104,92),'f')*(.8*tear)[...,None];h=h-.2*tear
 shine=step(G2-.5*G3,.6,1.6)*up;r=r-.16*shine;return dirt(p,soil(p),c,sat(r),m,h,s,grime=(54,47,41),dust=(150,141,126))
def crack(p,seed,mm,wd):
 "Thin lines where a soft pattern passes through zero."
 a=tex(seed,p.x+9*tex(seed+1,p.x,p.y,mm*.7),p.y,mm);gx=np.hypot(cv.Sobel(a,cv.CV_32F,1,0,scale=.125),cv.Sobel(a,cv.CV_32F,0,1,scale=.125))*p.s;return np.clip(1-np.abs(a)/np.maximum(gx,.02)/wd,0,1)
def vinyl(p,w,top=True):
 W=p;p=slope_(p)
 o=n(p.S('Leather026','Roughness',4,3));c=full(p,(70,71,73))*(1+.03*o)[...,None];r=.50+.05*o;m=np.zeros(p.shape,'f');h=.55+.03*o;s=p.slope('Leather026',4.,20.,3)
 if not w:return c,r,m,h,s
 p.ao=np.maximum(p.ao,.4);G0,G1,G2,G3,G4=[grain(p,a,b) for a,b in((13,260),(15,95),(16,34),(17,12),(18,4.5))];q=soil(W);x,y=p.x-CX,p.y
 up=step(p.N[...,2],.2,.85);sun=up*(.75+.2*G0);c=mix(c,.55*sat(sun),(104,102,99));c=mix(c,.28*step(G1+.5*G2,-.2,1.5)*(.35+.65*up),(124,120,112));c=mix(c,.30*step(-G1+.6*G2,.1,1.6),(62,61,61));r=r+.16*sat(sun)
 if top:
  body=sum(t*ga(x-a,rx)*ga(y-b,ry) for a,b,rx,ry,t in((0,640,150,190,1.),(8,250,165,170,1.)));body=sat(body*(.8+.3*G2));c=mix(c,.50*body,(66,65,65));r=r-.20*body;h=h-.02*body
  # fine crackle where the back lies, one long split with yellow foam
  zone=step(.9*ga(y-660,190)+.6*ga(y-230,150)+.5*ga(y-1040,50)+.35*G1+.2*G2,.45,1.1);cr=np.maximum(crack(p,21,21.,1.6),.7*crack(p,25,10.,1.3)*step(G2,-.2,.9))*zone;c=mix(c,.75*cr,(46,42,38));h=h-.16*cr;pale=sat(cv.GaussianBlur(cr,(0,0),max(1.,1.2*p.s))*1.6)*(1-cr);c=mix(c,.30*pale,(142,138,130))
  sx=x-118+5*np.sin(y/19+1)+4.*tex(43,y,0*y,26);L=1-((y-455)/58)**2;wd=4.6*np.sqrt(np.clip(L,0,1))+.8*tex(44,y,0*y,9)*(L>0);sp=step(wd-np.abs(sx),-.4,.5)*(L>0);lip=np.exp(-((np.abs(sx)-wd-2.2)/2.2)**2)*step(L,0,.15)*(1-sp)
  foam=mix(full(p,(171,142,86))*(1+.10*G4+.06*G3)[...,None],.5*step(np.abs(sx)/np.maximum(wd,.5),.45,1.),(98,74,46));c=mix(c,.35*lip,(128,125,119));h=h+.10*lip;c=c*(1-sp)[...,None]+foam*sp[...,None];r=r*(1-sp)+.92*sp;h=h-.22*sp+.05*sp*G4
  fold=.5+.5*np.sin((x*.8+y)/11+3.2*G1+1.4*G2);edge_=np.exp(-np.minimum(np.abs(np.abs(x)-232),np.minimum(np.abs(y-1050),np.abs(y-82)))/26.);h=h+.10*fold*edge_;c=c*(1+.10*(fold-.5)*edge_)[...,None]
  t=step(q.scr,.5,.95);c=mix(c,.3*t,(146,142,134));r=r+.08*t
 c=mix(c,.35*sat(q.film-.35)*step(G2+.5*G3,-.4,1.2),(150,138,118));return dirt(W,q,c,sat(r),m,h,s,grime=(58,51,44),dust=(156,147,131))
def band(p,w):return vinyl(p,w,False)
def welt(p,w):return vinyl(p,w,False)
def board(p,w):
 W=p;p=slope_(p)
 v=tex(51,p.x*1.,p.y*.06,7.)+.6*tex(52,p.x,p.y*.09,2.6);c=full(p,(104,84,63))*(1+.06*v)[...,None];r=.80+.03*v;m=np.zeros(p.shape,'f');h=.5+.03*v;s=p.slope('Rust004',3.,7.,3)
 if w:
  G1,G2,G3=tex(15,p.x,p.y,110),tex(16,p.x,p.y,36),tex(17,p.x,p.y,11);c=mix(c,.45*step(G1+.5*G2,-.2,1.4),(70,58,46));d=np.full(p.shape,1e3,'f')
  for y in STRIPS:
   for t in(-1,1):d=np.minimum(d,np.hypot(p.x-CX-t*80,p.y-y))
  c=mix(c,.55*ga(d-34+5*G2,5.),(64,46,33));c=mix(c,.4*np.exp(-d/22.),(96,60,38));return dirt(W,soil(W),c,sat(r),m,h,s,grime=(58,47,37),dust=(140,126,104))
 return c,r,m,h,s
if __name__=='__main__':run(globals())
