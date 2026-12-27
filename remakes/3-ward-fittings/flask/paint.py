"""python -X utf8 paint.py [sheet names] [clean] [worn]. Cone flask: clear glass with white print, brown wash, cream tape with a hand-written name."""
from pathlib import Path
exec(compile((Path.cwd().parents[2]/'Office/Kit/vessel_paint.py').read_text(encoding='utf8'),'vessel_paint','exec'))
FRONT=-90.
def scale():
 V=[400,600,800,1000,1200,1400];Z=marks_at(V);g=Print(76,18,Z[-1]+14);x=5.;g.line(x,Z[0],x,Z[-1],.5)
 for v,z in zip(V,Z):g.line(x,z,x+13,z,.5);g.text(x+15,z,str(v),5.2,anchor='lm')
 for a,b in zip(Z,Z[1:]):pass
 g.text(x-3.2,(Z[0]+Z[-1])/2-6,'APPROX. VOL.',2.5,turn=90)
 g.box(-17,41,26,20,3.);g.text(-17,70,'ULTOR',5.,'GOTHICB.TTF');g.text(-17,60.5,'2000 ml',5.2);g.text(-17,54,'U.S.A.',2.3);g.text(-17,27.6,'No. 26650',2.6);return g
def glass(p,w):
 g=scale();k=g.on(p,FRONT);x=around(p,FRONT)
 if w: # felt pen on the writing field, wiped half away
  i=Print(76,18,g.z1);i.text(-17,41,'I-2',9,'Inkfree.ttf');pen=i.on(p,FRONT)*step(patches(p,17,6)+x*0+.7,.0,.5)
 o=list(glassy(p,w,k,27.,(66,34,18),film=(200,64,48),lime=((44,1.1,.30),(33.5,.7,.35)),rim=(35,205.4,(2.6,1.6))));
 if w:o[0]=mix(o[0],.75*pen*k,(52,54,66))
 return tuple(o)
def brown(p,w):return fluid(p,w,(66,34,18),74.,seed=11,bubbles=20,grains=10)
def tape(p,w):
 c,r,m,h,s=full(p,(206,192,155)),np.full(p.shape,.72,'f'),np.zeros(p.shape,'f'),np.full(p.shape,.5,'f'),p.slope('Paper004',7,7.,95);x=around(p,FRONT);cr=n(cv.GaussianBlur(np.random.default_rng(p.seed).standard_normal(p.shape,dtype='f'),(0,0),sigmaX=max(.6,.28*p.s),sigmaY=max(.6,2.2*p.s)));h=h+.010*cr;c=c*(1+.022*cr)[...,None]
 g=Print(48,163,182,26);g.text(-1,172.4,'IODINE WASH',3.9,'segoeprb.ttf')
 if not p.key.startswith('tape_end'):k=np.where(np.abs(x)<23.8,stamp(p,g.im,48,19,np.clip(x+24,0,48),np.clip(p.z-163,0,19))/255.,0).astype('f');c=mix(c,.90*k*(1 if not w else step(patches(p,5,1.6)+2.,.0,.6)),(28,27,31))
 if w:
  q=soil(p);g_=patches(p,23,6);e=np.minimum(p.z-163,182-p.z);c=mix(c,.55*np.exp(-np.maximum(e,0)/1.1)*sat(.6+.4*g_),(140,120,82));c=mix(c,.5*step(g_,1.0,1.5),(122,78,40));c=mix(c,.22*sat(.4+.4*g_),(160,140,100));r=r+.06*g_
 return c,sat(r),m,h,s,np.full(p.shape,1.,'f')
if __name__=='__main__':run(globals())
