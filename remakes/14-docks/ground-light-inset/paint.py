"""Weathered light metal casting, black rubber and a frosted glass dome that is switched off: the game brings its own light. See guide/paint.md."""
from painter import *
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
@lru_cache(4)
def words(t):
 f=font('arialbd.ttf',150);im=Image.new('L',(1300,240),0);d=ImageDraw.Draw(im);b=d.textbbox((0,0),t,font=f);d.text((650-(b[0]+b[2])/2,120-(b[1]+b[3])/2),t,fill=255,font=f);return np.asarray(im).astype('f')/255
def cast(p,w):
 o=n(p.S('PaintedMetal014','Roughness',3,4));R=np.hypot(p.x,p.y);a=np.degrees(np.arctan2(p.y,p.x));top=step(p.N[...,2],.3,.6)*(R>84);G4_=grain(p,28,1.5);c=full(p,(158,158,156))*(1+.03*o)[...,None];r=.56+.05*o;m=np.full(p.shape,.72,'f');h=.5+.02*o+0.016*G4_;s=p.slope('PaintedMetal009',3.4,18.5,3);rim='boss' not in p.key
 let=np.zeros(p.shape,'f');slot=np.zeros(p.shape,'f');q=np.full(p.shape,99.,'f')
 if rim and 'body' in p.key:
  # raised letters on the slanted rim and two pry slots, front and back
  for t,mid in(('ULTOR',-128.),('48W 6.6A',-52.)):
   u=np.float32(650+np.radians(a-mid)*100*11.);v=np.float32(120+(R-100)*1.16*11.);let=np.maximum(let,cv.remap(words(t),u,v,cv.INTER_LINEAR,borderMode=cv.BORDER_CONSTANT)*top)
  h=h+.34*cv.GaussianBlur(let,(0,0),max(.6,.35*p.s))
  q=np.maximum(np.maximum(np.abs(p.x)-9,102-R),70-p.z);slot=step(-q,-.4,.4)*1.;h=h-.34*slot
 if not w:return c*(1-.6*slot)[...,None],r,m,h,s
 p.ao=np.maximum(p.ao,.35);G0,G1,G2,G3,G4=[grain(p,k,b) for k,b in((3,120),(5,48),(6,18),(7,6.5),(8,2.4))]
 c=mix(c,.45*step(G0+.6*G1,-.4,1.5),(182,181,176));c=mix(c,.40*step(-G0+.6*G1+.3*G2,0,1.6),(120,119,115)) # white bloom and dull grey patches of weathered light metal
 pit=step(.4*G3+.9*G4,1.5,2.1);c=mix(c,.35*pit,(112,108,102));h=h-.07*pit;r=r+.1*pit
 bright=step(1.1*p.crest+1.3*let+.35*G2+.35*G3+.2*G4,.95,1.4);c=mix(c,.7*bright,(196,196,193));r=r-.18*bright;m=m+.35*bright # edges and letters rubbed bright by boots
 scr=np.maximum(0,cv.remap(noise(61),np.float32((p.x*.9+p.y*.5+300)%510),np.float32((p.y*.035-p.x*.05+200)%510),cv.INTER_LINEAR)-1.7)*top;c=mix(c,sat(1.1*scr),(202,202,199));h=h-.06*sat(scr);r=r-.1*sat(scr)
 rub=step(tex(63,p.x*.35+p.y,p.y*.2-p.x*.1,15)+.5*G3,1.3,2.)*top;c=mix(c,.38*rub,(84,82,79));r=r+.12*rub # black rubber marks
 low=step(-p.z+4*G2,-34,-6);c=mix(c,.5*low,(118,106,88));r=r+.12*low;run=step(-np.abs(p.N[...,2]),-.5,-.2)*step(.8*tex(65,R*np.radians(a),p.z*.12,9)+.4*G1,.5,1.8);c=mix(c,.40*run,(112,104,92))
 d=np.hypot(np.abs(p.x)-100,p.y);st=ga(d-13,5.)*step(G2+.6*G3+.6,-.4,1.)*(p.z>70);c=mix(c,.55*st,(120,88,62)) # brown stain from the bolts
 deep=np.clip(1-(R-102)/16.,0,1)*.45+.40;c=c*(1-deep*slot)[...,None];lipe=ga(q-.9,.8)*(1-slot)*(p.z>68);c=mix(c,.6*lipe,(204,204,200));gro=ga(R-79,2.4)*(p.z<94);c=mix(c,.6*gro,(72,65,56))
 if 'cover' in p.key:c=mix(c,.5*step(G1+.6*G2,-.2,1.3),(110,101,88));r=r+.1
 return dirt(p,soil(p),c,sat(r),sat(m),h,s,grime=(62,55,47),dust=(150,142,126))
def ring(p,w):
 a=n(p.S('Metal009','Roughness',4,3));R=np.hypot(p.x,p.y);c=full(p,(128,127,124))*(1+.04*a)[...,None];r=.5+.05*a;m=np.full(p.shape,.7,'f');h=.5+.02*a;s=p.slope('Rust004',4.,8.,3)
 if w:
  p.ao=np.maximum(p.ao,.35);G1,G2,G3,G4=[grain(p,k,b) for k,b in((5,48),(6,18),(7,6.5),(8,2.4))];e=np.maximum(ga(R-77.6,3.2),ga(R-66,2.6));k=sat(e*1.1+.45*step(G2+.6*G3,.1,1.4));c=mix(c,.75*k,(86,77,64));r=r+.3*k;m=m*(1-.8*k);h=h+.08*k*(1+.4*G4)
  return dirt(p,soil(p),c,sat(r),sat(m),h,s,grime=(58,50,42),dust=(140,130,112))
 return c,r,m,h,s
def bolt(p,w):
 a=n(p.S('PaintedMetal014','Roughness',4,3));c=full(p,(150,148,143))*(1+.04*a)[...,None];r=.40+.05*a;m=np.full(p.shape,.9,'f');h=.5+.02*a;s=p.slope('Plastic004',4.,8.,3)
 if 'screw' in p.key and p.on.any():q=np.hypot(p.x-p.x[p.on].mean(),p.y-p.y[p.on].mean());k=step(2.2-q,-.2,.3);c=c*(1-.8*k)[...,None];h=h-.4*k # hexagon socket
 if w:G2,G3,G4=[grain(p,k_,b) for k_,b in((6,20),(7,7),(8,2.6))];k=step(.6*G2+.6*G3+.4*G4-.5*p.crest,-.5,1.);c=c*(1-.8*k)[...,None]+rusted(p,G2,G3,G4)*(.8*k)[...,None];r=r+.35*k;m=m*(1-.85*k);return dirt(p,soil(p),c,sat(r),sat(m),h,s,grime=(52,44,38),dust=(140,132,118))
 return c,r,m,h,s
def rubber(p,w):
 a=n(p.S('Plastic004','Roughness',4,3));c=full(p,(44,43,43))*(1+.03*a)[...,None];r=.78+.05*a;m=np.zeros(p.shape,'f');h=.5+.02*a;s=p.slope('Plastic004',4.,8.,3)
 if w:G2,G3=grain(p,6,22),grain(p,7,7);c=mix(c,.55*step(G2+.6*G3,-.8,1.4),(104,97,86));return dirt(p,soil(p),c,sat(r),m,h,s,grime=(50,45,39),dust=(140,132,118))
 return c,r,m,h,s
def glass(p,w):
 a=n(p.S('Plastic004','Roughness',4,3));R=np.hypot(p.x,p.y);A=np.arctan2(p.y,p.x);pr=.5+.5*np.cos(R*2*np.pi/6.4);ray=.5+.5*np.cos(A*36);side=step(R,36,48);pat=pr*(1-.6*side)+ray*.6*side
 c=full(p,(226,216,220))*(1+.012*a)[...,None];c=c*(1-.07*pat)[...,None];r=.36+.04*a;m=np.zeros(p.shape,'f');h=.5+.17*pat+.008*a;s=p.slope('Plastic004',4.,2.,3)
 hot=.34+.62*np.exp(-(R/27.)**2);L=np.array((255,238,236),'f')*(hot*(1-.20*pat)*(1-.30*step(R,54,64)))[...,None]
 if w:
  G1,G2,G3=grain(p,5,34),grain(p,6,11),grain(p,7,4.);k=step(G1+.5*G2,.2,1.7);c=mix(c,.25*k,(176,166,154));L=L*(1-.14*k)[...,None];r=r+.22*k-.10+.38*step(R+5*G2,28,60)
  e=step(R+2.5*G2,55,65);c=mix(c,.55*e,(142,128,110));L=L*(1-.45*e)[...,None];r=r+.14*e
  sc=np.maximum(0,cv.remap(noise(71),np.float32((p.x*.8-p.y*.6+300)%510),np.float32((p.y*.05+p.x*.04+90)%510),cv.INTER_LINEAR)-1.8);c=mix(c,sat(.8*sc),(238,234,232));r=r+.2*sat(sc);h=h-.05*sat(sc)
 return c,sat(r),m,h,s
if __name__=='__main__':run(globals())
