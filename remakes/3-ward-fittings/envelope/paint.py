"""python -X utf8 paint.py [sheet names] [clean] [worn]. Brown kraft catalog envelope: fibres and ribs of the paper, glued seams, soft creases over the stack inside, dark print on the front, a pen note on the back."""
from pathlib import Path
exec(compile((Path.cwd().parents[2]/'Office/Kit/vessel_paint.py').read_text(encoding='utf8'),'vessel_paint','exec'))
ga=lambda d,s:np.exp(-(np.asarray(d,'f')/s)**2)
Q=10
@lru_cache(4)
def text(rows,w,h):
 "Rows of (text, font, size mm, x mm, y mm, stroke mm) on a field w by h mm."
 im=Image.new('L',(int(w*Q),int(h*Q)),0);d=ImageDraw.Draw(im)
 for t,f,s,x,y,k in rows:d.text((x*Q,y*Q),t,font=font(f,int(s*Q)),fill=255,anchor='ls',stroke_width=int(k*Q))
 return np.asarray(im).astype('f')/255
def lay(p,T,u,v):return cv.remap(cv.GaussianBlur(T,(0,0),max(.3,.30*Q/max(p.s,1e-3))),np.float32(u*Q),np.float32(v*Q),cv.INTER_LINEAR,borderValue=0)
SEND=(('ULTOR','arialbd.ttf',6.4,2,8,.12),('STILWATER PENITENTIARY','arialbd.ttf',3.5,2,14.5,.0),('MEDICAL RECORDS','arial.ttf',3.5,2,20,.0))
ADDR=(('CENTRAL RECORDS','courbd.ttf',7.6,2,10,.1),('ROOM 114','courbd.ttf',7.6,2,21,.1),('STILWATER','courbd.ttf',7.6,2,32,.1),('CONFIDENTIAL','arialbd.ttf',9.,2,52,.1))
def flapline(p,s,D,slant,r=9.):
 "How far inside the outline of a closing flap a place of the back lies, mm; far levels wear the flap as a picture."
 d=157.5-s*p.y;a,b=D-d,(123-slant*np.clip(d/D,0,1)-np.abs(p.x))*.95;return np.where((a<r)&(b<r),r-np.hypot(r-a,r-b),np.minimum(a,b))
def kraft(p,w):
 k=p.key.split('/')[0];bk=k=='back';fr=k=='front';fl=k in('flap','bottom');s_=-1. if k=='flap' else 1.
 un=step(np.abs(p.N[...,2]),.2,.05) if fl else 0;p.ao=np.maximum(p.ao,.80)
 a=n(p.S('Paper004','Color',9,1).mean(2) if p.S('Paper004','Color',9,1).ndim==3 else p.S('Paper004','Color',9,1));b=n(p.S('Paper004','Roughness',9,1));G1,G2,G3=patches(p,3,70),patches(p,5,22),patches(p,7,6)
 g=np.random.default_rng(p.seed+3).standard_normal(p.shape,dtype='f');fib=n(cv.GaussianBlur(g,(0,0),sigmaX=max(.4,1.9*p.s),sigmaY=max(.35,.13*p.s)));fi2=n(cv.GaussianBlur(np.random.default_rng(p.seed+4).standard_normal(p.shape,dtype='f'),(0,0),sigmaX=max(.4,.5*p.s),sigmaY=max(.35,.16*p.s)))
 rib=np.sin(p.x*2*np.pi/2.1+.5*G3) # fine ribs of machine kraft
 c=np.broadcast_to(np.array([208,161,102],'f'),(*p.shape,3))*(1+.028*a+.012*fib+.016*fi2+.004*rib+.014*G1)[...,None];sp=step(fi2+.5*fib,2.1,2.7);c=mix(c,.38*sp,(150,108,66));c=mix(c,.25*step(-fi2-.5*fib,2.2,2.8),(226,192,144))
 r=.76+.05*b+.045*G2+.04*G1;s=p.slope('Paper001',4,10.,1);W1,W2=patches(p,21,34),patches(p,23,13);hm=.013*fib+.17*W1+.055*W2;m=np.zeros(p.shape,'f')
 if bk:
  # seam: the left half lies over the right one and is glued 19 mm wide
  hm=hm+.10*ga(p.x+19-.3*G3,1.3)*0+.13*step(p.x,-19.4,-18.6)*step(p.x,.3,-.1);c=mix(c,.20*step(p.x,-19.6,-18.4)*step(p.x,.4,0.)*sat(.6+.3*G2),(182,140,92));ln=ga(p.x-.3,.45);c=mix(c,.62*ln,(120,86,54));c=mix(c,.25*ga(p.x+.5,.4),(228,192,146))
  for t_,D,sl in((-1.,40.,12.),(1.,33.,12.)): # picture of the flaps, seen on far levels only
   e=flapline(p,t_,D,sl);on=step(e,-.1,.1);c=mix(c,.70*ga(e+.6,1.),(104,70,40));c=mix(c,.10*on,(208,162,106))
  d=(157.5+p.y);gl=step(d,46,40)*0
 if fl:
  D=40. if k=='flap' else 33.;e=D-(157.5-s_*p.y);w2=123-12*np.clip((D-e)/D,0,1)-np.abs(p.x);e_=np.minimum(e,w2*.95);c=mix(c,.60*ga(e_,.55),(236,206,162)) # cut edge shows pale
  gm=step(e_,3.,4.5)*step(e_,21 if k=='flap' else 30,17 if k=='flap' else 26)*sat(.6+.35*G2);c=mix(c,.17*gm,(172,128,80));hm=hm+.07*gm*(G3*.6+np.sin(p.x/5.+G2)*.5) # gum below makes the paper cockle
 if fr:
  def put(T,x0,y0,k_,col,seed):
   nonlocal c,r
   v,u=p.x-x0,y0-p.y;t=lay(p,T,u,v);t=t*sat(1.04-.5*step(patches(p,seed,1.3)+.4*G3,.9,2.1));c=mix(c,k_*t,col)
  put(text(SEND,66,24),-100,150,.88,(52,34,24),11);put(text(ADDR,106,58),-20,52,.86,(46,32,26),13)
 if w:
  so=soil(p);x,y=p.x,p.y
  L=[(.35,-1.,38,1.9,.8),(-.6,-1.,-52,1.7,-.7),(.08,1.,-96,1.3,.5),(-1.,.32,74,1.5,.55),(.9,1.,118,1.4,.6),(-.8,1.,150,1.2,.5)] if not fr else [(.3,1.,-70,1.8,.6),(-1.,.4,60,1.6,.5),(.7,-1.,96,1.3,.5)]
  for A_,B_,C_,W,H in L:
   q=np.hypot(A_,B_);d=(A_*x+B_*y+C_)/q+1.6*G2*.5+.35*G3;run=sat(.45+.55*patches(p,int(abs(C_))+31,60));hm=hm+H*.55*ga(d,W)*run;c=mix(c,.30*ga(d,.55)*run,(216,176,122));c=mix(c,.10*ga(d-1.6,1.4)*run,(150,112,72)) # soft creases, fibres raised pale on the ridge
  for sx in(-1,1): # papers inside press through
   d=np.abs(x-sx*(105-.6*G2));hm=hm+.22*ga(d,2.2)*sat(.5+.4*G1)*(not fr);c=mix(c,.12*ga(d,1.4)*sat(.5+.4*G1),(228,192,144))
  d=np.minimum(123-np.abs(x),157.5-np.abs(y));c=mix(c,.42*ga(d,1.)*sat(.5+.45*G3),(218,184,138));c=mix(c,.22*ga(d-3,5)*sat(.35+.5*G2),(128,96,64)) # folds rubbed pale, dirt beside them
  cor=np.hypot(123-np.abs(x),157.5-np.abs(y));c=mix(c,.40*step(cor+2.5*G3,13,4),(214,180,136));hm=hm+.4*step(cor,16,3)*G3*.5
  c=mix(c,sat(.12*so.film+.07*G1),(146,110,74));hand=ga(np.hypot(x+8,(y+128)*1.25)-6*G2,34) if not fr else ga(np.hypot(x-70,y+90)-8*G2,38);c=mix(c,.20*hand*sat(.55+.4*G3),(112,84,60));r=r-.05*hand
  if bk: # ring of a coffee cup, and the pen note
   R=np.hypot(x+58,y-62)+.5*G3;an=np.arctan2(y-62,x+58);k_=ga(R-39,.9)*(.35+.65*step(np.sin(an*.5+1.1)+.25*G2,.1,.7))+.35*step(39-R,0,3)*step(R,32,39)*sat(.2+.3*G2);c=mix(c,.42*k_,(110,72,40));hm=hm+.05*k_*G3
   T=text((('DUNN  X-RAY 3/13','segoepr.ttf',10.,2,15,.12),),130,22);t=lay(p,T,(x+100-0.03*y),-(y+72)+.05*x+16);t=np.where(y<-40,t,t);c=mix(c,.86*t*sat(1.05-.35*step(G3,.9,1.8)),(26,36,92));hm=hm-.05*t
  dk=step(patches(p,91,2.4)+.4*G1,2.5,2.9);c=mix(c,.4*dk,(110,80,54));c=mix(c,sat(p.crease*.5)*.25,(120,88,58));scf=step(so.scr if hasattr(so,'scr') else G3*0,.6,.95);c=mix(c,.22*scf,(228,200,158))
 h=np.clip(.5+hm*p.s/6.,0,1);return c,sat(r),m,h,s
if __name__=='__main__':run(globals())
