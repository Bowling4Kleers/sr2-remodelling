"""Nearly black painted tube frame with rusted welds and bolts, and a bar worn bright by hands. See guide/paint.md."""
from painter import *
X0=514.5;BY,BZ=-196.,313.;BOLTS=(42.,222.,512.)
ga=lambda a,b:np.exp(-(a/b)**2)
def full(p,c):return np.broadcast_to(np.array(c,'f'),(*p.shape,3)).copy()
def grain(p,seed,mm):
 "Soft random patches of about mm size, laid out by real position so they run on from piece to piece."
 g=np.random.default_rng(seed);o=np.zeros(p.shape,'f')
 for ax in range(3):
  t=cv.GaussianBlur(g.standard_normal((512,512),dtype='f'),(0,0),1.1);t/=t.std();a,b=[(p.y,p.z),(p.x,p.z),(p.x,p.y)][ax];o+=np.abs(p.N[...,ax])*cv.remap(t,np.float32((a/mm*2+256)%510),np.float32((b/mm*2+256)%510),cv.INTER_LINEAR)
 return o
_grain0=grain
def grain(p,seed,mm,*a):
 "The soft patches with finer and finer ones on top: a stain or a chip gets a broken edge like a real one."
 o=_grain0(p,seed,mm,*a);t=1.
 for i,(k,f) in enumerate(((.42,.45),(.17,.27),(.07,.16))):
  if mm*k*p.s>2.5:o=o+f*_grain0(p,seed+700+i,mm*k,*a);t+=f*f
 return o/t**.5
def rusted(p,G2,G3,G4):c=full(p,(88,63,49))*(1+.08*G3+.05*G4)[...,None];c=mix(c,.4*step(G2+.5*G4,.2,1.6),(124,83,55));return mix(c,.4*step(-G2+.6*G3,.3,1.6),(58,45,39))
def tube(p,w):
 o=n(p.S('PaintedMetal014','Roughness',3,4));c=full(p,(43,46,51))*(1+.025*o)[...,None];r=.52+.05*o;m=np.zeros(p.shape,'f');h=.55+.015*o;s=p.slope('PaintedMetal009',3.,16.,4);sx=np.abs(p.x)-X0
 if not w:return c,r,m,h,s
 p.ao=np.maximum(p.ao,.35);G0,G1,G2,G3,G4=[grain(p,a,b) for a,b in((3,240),(5,90),(6,32),(7,11),(8,4.))];up=step(p.N[...,2],.3,.9)
 c=mix(c,.40*step(G0+.5*G1,-.3,1.5),(56,59,63));c=mix(c,.35*step(-G0+.5*G1,.1,1.6),(33,36,40));c=mix(c,.30*up,(66,68,71));r=r+.14*up
 wall='wall' in p.key;arm='arm' in p.key
 # near welds and bolts the paint has burst
 dw=np.full(p.shape,1e3,'f')
 if not arm or 1:
  dw=np.minimum(dw,np.where(wall|('brace' in p.key),1,0)*0+np.hypot(np.maximum(np.abs(p.z-312)-34,0) if wall else p.y-213,(p.y-213) if wall else 0.*p.y)) if (wall or arm) else np.minimum(np.abs(p.y-213),np.abs(p.z-278))
  if wall:dw=np.minimum(dw,np.hypot(np.maximum(np.abs(p.z-148.5)-23,0),np.hypot(np.maximum(np.abs(sx)-12,0),p.y-213)))
  if arm:dw=np.minimum(dw,np.hypot(np.maximum(np.abs(p.y-83.5)-23,0),np.hypot(np.maximum(np.abs(sx)-12,0),p.z-278)));dw=np.minimum(dw,np.hypot(np.abs(np.hypot(p.y-BY,p.z-BZ)-24),sx+24.5))
 db=np.full(p.shape,1e3,'f')
 if wall:
  for z in BOLTS:db=np.minimum(db,np.hypot(np.hypot(sx,p.z-z)-13,(p.y-213)*1.2)*(np.hypot(sx,p.z-z)>13))
 e=1.0*p.crest+.42*G2+.36*G3+.22*G4+1.0*np.exp(-dw/11.)+.7*np.exp(-db/7.)-.65+.35*(arm*step(-p.y,238,262));gone=step(e,.98,1.12);R=rusted(p,G2,G3,G4);bare=full(p,(104,101,97));ru=step(.6*G2+.5*G3+.4*G4+1.2*np.exp(-dw/16.)+.8*np.exp(-db/9.)-.6*arm*step(-p.y,200,260),-.3,.6)
 ring_=sat(cv.GaussianBlur(gone,(0,0),max(1.,1.3*p.s))*1.8)*(1-gone);c=mix(c,.4*ring_,(76,77,79));halo=sat(cv.GaussianBlur(gone,(0,0),max(1.,5*p.s))*1.5)*(1-gone)*ru;c=mix(c,.38*halo,(92,68,52))
 c=c*(1-gone)[...,None]+mix(bare,ru,R)*gone[...,None];r=r*(1-gone)+(.45+.35*ru)*gone;m=.8*gone*(1-ru);h=h-.13*gone
 # rust runs down from bolts and welds
 fr=p.N[...,1]<-.5;run=np.zeros(p.shape,'f')
 if wall:
  for z,L in zip(BOLTS,(38,75,110)):run=np.maximum(run,ga(sx-4*np.sin(p.z*.03+z),6.+2*G2*0)*(p.z<z-8)*np.exp(-(z-p.z)/L)*fr)
  run=np.maximum(run,step(.7*G2+.6*grain(p,11,7),.2,1.6)*(p.z<278)*np.exp(-(278-p.z)/60.)*.9)
 if arm:run=np.maximum(run,ga(p.y-BY,16)*(p.z<BZ-18)*.8*step(-sx,20,24)*step(G3+.8,-.4,.8))
 c=mix(c,.36*run*step(G3+.6*G4+1.1,-.5,1.),(116,76,50));r=r+.12*run
 hand=arm*step(-p.y,225,262)*step(G2+.6,-.6,1.);c=mix(c,.22*hand,(84,80,75));r=r-.10*hand
 return dirt(p,soil(p),c,sat(r),sat(m),h,s,grime=(56,48,41),dust=(146,140,128))
def weld(p,w):
 a=n(p.S('Metal009','Roughness',4,3));G2,G3,G4=[grain(p,a_,b) for a_,b in((6,32),(7,9),(8,3.))];c=full(p,(118,116,113))*(1+.05*a)[...,None];r=.55+.05*a;m=np.zeros(p.shape,'f');h=.5+.10*np.sin(p.u*1.5+.8*G3)*.6+.04*G4;s=p.slope('Rust004',4.,12.,3)
 if w:k=step(G2+.7*G3+.5*G4,-1.,.5);c=mix(c,.92*k,rusted(p,G2,G3,G4)) if 0 else c*(1-.92*k)[...,None]+rusted(p,G2,G3,G4)*(.92*k)[...,None];r=r+.25*k;return dirt(p,soil(p),c,sat(r),m,h,s,grime=(52,44,38),dust=(140,132,118))
 return c,r,m,h,s
def bolt(p,w):
 a=n(p.S('PaintedMetal014','Roughness',4,3));c=full(p,(150,149,145))*(1+.04*a)[...,None];r=.42+.05*a;m=np.full(p.shape,.9,'f');h=.5+.02*a;s=p.slope('Rust004',4.,10.,3)
 if w:G2,G3,G4=[grain(p,a_,b) for a_,b in((6,24),(7,8),(8,3.))];k=step(.6*G2+.6*G3+.4*G4-.4*p.crest,.5,2.);c=c*np.clip(1+.20*grain(p,9,2.6)+.10*G4,.45,1.5)[...,None];c=c*(1-.75*k)[...,None]+rusted(p,G2,G3,G4)*(.75*k)[...,None];r=r+.35*k;m=m*(1-.92*k);return dirt(p,soil(p),c,sat(r),sat(m),h,s,grime=(52,44,38),dust=(140,132,118))
 return c,r,m,h,s
def pipe(p,w):
 x=np.abs(p.x);a=n(p.S('PaintedMetal014','Roughness',3,3));c=full(p,(172,173,181))*(1+.03*a)[...,None];r=.34+.05*a;m=np.full(p.shape,.85,'f');h=.5+.015*a;s=p.slope('Plastic004',4.,6.,3)
 if not w:return c,r,m,h,s
 p.ao=np.maximum(p.ao,.4);ang=np.arctan2(p.z-BZ,p.y-BY)*20;g=[cv.remap(cv.GaussianBlur(np.random.default_rng(i).standard_normal((512,512),dtype='f'),(0,0),1.1)*3.9,np.float32((p.x/mm*2+256)%510),np.float32((ang/mm*2+256)%510),cv.INTER_LINEAR) for i,mm in((5,120),(6,34),(7,11),(8,4.))];G1,G2,G3,G4=g
 grip=step(x,130,190)*step(-x,-470,-425);e=.5*G1+.45*G2+.4*G3+.3*G4-1.7*grip+.8*step(x,462,490)-.6;k=step(e,.55,1.6);R=rusted(p,G2,G3,G4);c=c*(1-.88*k)[...,None]+R*(.88*k)[...,None];r=r+.36*k;m=m*(1-.92*k);h=h+.03*k*G4
 t=step(G2+.5*G3,-.2,1.4)*(1-k);c=mix(c,.25*t,(146,145,147));r=r+.08*t;r=r-.06*grip;c=mix(c,.22*grip*step(G3+.6*G4,.2,1.4),(96,86,76))
 tp=step(np.abs(p.x+196),24,22)*step(G2+.8*G3+.5*G4,.6,1.);c=mix(c,.85*tp,(58,55,52));r=r*(1-tp)+.85*tp;m=m*(1-tp);h=h+.08*tp # rest of old cloth tape
 return dirt(p,soil(p),c,sat(r),sat(m),h,s,grime=(56,48,41),dust=(146,140,128))
if __name__=='__main__':run(globals())
