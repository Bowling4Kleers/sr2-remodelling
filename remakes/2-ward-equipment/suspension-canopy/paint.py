"""python -X utf8 paint.py [sheet names] [clean] [worn]. Ceiling canopy: the lamp column's dark machine paint, lap joint, cover seams, ceiling paint on the rim, grime under the ring as on the original."""
from pathlib import Path
_s=(Path.cwd().parents[1]/'OperatingLamp/R1/paint.py').read_text(encoding='utf8');exec(compile(_s[:_s.rindex('run(globals())')],'lamp_paint.py','exec'))
LAP=np.radians(128);SEAM=np.radians(17)
_soil=soil
def soil(p):
 "No floor dirt up here."
 q=_soil(p);q.grime=sat(q.grime-.22*q.low*(.4+q.film));return q
def coat(p,w):
 a=n(p.S('PaintedMetal014','Roughness',5,61));c=full(p,(72,68,64))*(1+.014*a+.02*n(p.S('Metal041A','Color',4,62)))[...,None]
 return c,.52+.022*a,np.zeros(p.shape,'f'),.5+.010*a,1.5*p.slope('PaintedMetal014',5,8.,64)
def rub(p,q,c,r,m,h,k,rusty=.35):
 "Paint rubbed through to dull steel."
 k=step(k+.30*spots(p,31,5.,.5)-.75,0,.35);s=mix(full(p,(140,136,128)),step(spots(p,33,3.,.4)+rusty-.5,0,.5),(108,74,50));c=c*(1-.85*k[...,None])+s*.85*k[...,None];return c,r-.10*k,m+.55*k,h-.07*k
def iron(p,w):
 c,r,m,h,s=coat(p,w);k0=p.key.split('/')[0];an=np.arctan2(p.y,p.x);R=np.hypot(p.x,p.y);z=-p.z;side=sat(1.4-2*np.abs(p.N[...,2]));up=sat(p.N[...,2]);dn=sat(-p.N[...,2])
 if k0=='drum':
  d=np.angle(np.exp(1j*(an-LAP)))*291;wall=step(z,157,151);on=((d>0)&(d<20)).astype('f')*wall;h=h+.10*on;k=(ga(d,.8)+.5*ga(d-20,.8))*wall;c=c*(1-.5*k)[...,None];h=h-.10*k # lapped joint
  for q_ in(52,82,112,140):e=np.hypot(d-10,z-q_);k=step(e,3.4,2.4);h=h-.10*k+.05*ga(e-3.6,.6);c=c*(1-.18*k)[...,None] # spot welds
  h=h+.02*np.sin(an*7+1)*np.sin(z*.045)
 if not w:return c,r,m,h,s
 q=soil(p);far=n(p.S('SurfaceImperfections008',k=.6,i=81));c=c*(1+.03*q.cloud+.05*far)[...,None];edge=np.zeros(p.shape,'f')
 if k0=='drum':
  edge=(.55*ga(z-155.5,2.6)+.40*ga(z-165,1.8))*sat(.75+.5*far)+.18*ga(z-151,4) # light worn slope
  band=np.exp(-np.maximum(z-34,0)/(15+5*np.clip(q.cloud,-1.5,2)))*sat(.75+.45*far+.3*q.film);c=mix(c,.80*band,(28,24,20));r=r+.10*band # grime under the ring
  k=runs(p,5,(an+np.pi)*291,-34,46,22,95)*sat(.45+.6*q.film);c=mix(c,.42*k,(36,31,25));r=r-.10*k
  for t,l,a_ in((-1.9,64,.8),(.42,48,.6),(-.72,38,.55)): # brown water lines from the ring's joint
   d=np.angle(np.exp(1j*(an-t)))*291+1.4*np.sin(z*.11+t*9);k=ga(d,1.6+.03*(z-34))*step(z,34+l,34+l*.45)*a_*sat(.6+.4*q.cloud);c=mix(c,k,(104,66,40));r=r+.08*k
  k=q.scr*sat(.35+.6*q.cloud);c=mix(c,.4*k,(132,127,118));h=h-.04*k
  k=ga(d:=np.angle(np.exp(1j*(an-LAP)))*291,2.6)*sat(.5+q.film);c=mix(c,.6*k,(34,29,23))
 else:
  lip=lambda a,b:ga(z-a,b);out=sat((R-330)/2.5);edge=.52*out*(lip(12,1.3)+lip(22.4,1.3)+1.1*lip(34,1.6))*sat(.7+.6*far)
  k=step(3.6+2.4*q.cloud+1.6*far-z,0,.8)*out;c=mix(c,.93*k,(196,190,176));r=r+.18*k;h=h+.05*k;m=m*(1-k) # ceiling paint brushed over the rim
  k=ga(z-(3.6+2.4*q.cloud+1.6*far),.9)*out;c=mix(c,.4*k,(48,43,37))
  k=((z>12.1)&(z<21.9)).astype('f')*sat((331-R)/20+.3);c=mix(c,.6*k,(30,26,22)) # dark in the gap
  for j in range(8):
   a=np.radians(22.5+45*j);e=np.hypot(p.x-312*np.cos(a),p.y-312*np.sin(a));k=dn*step(z,30,33)*(ga(e-18.5,2.4)*.7+.35*ga(np.maximum(e-18,0),9))*sat(.55+.5*q.cloud);c=mix(c,k,(94,66,48) if j in(1,4,6) else (44,38,31))
  k=dn*np.exp(-np.maximum(R-291,0)/9)*sat(.6+.5*q.film);c=mix(c,.7*k,(30,26,21))
 k=up*sat(.7+.4*q.lint+.3*q.cloud);c=mix(c,.7*k,(134,127,114));r=r+.25*k
 c,r,m,h=rub(p,q,c,r,m,h,edge+.42*p.crest);q.grime=q.grime*.9;return dirt(p,q,c,r,m,h,s)
def cover(p,w):
 "Flat underside: loose bottom sheet in two halves, screw places, grease from the turning neck."
 c,r,m,h,s=coat(p,w);x,y=p.x,p.y;R=np.hypot(x,y);t=-np.sin(SEAM)*x+np.cos(SEAM)*y;g=np.maximum(ga(R-265.2,.75),ga(t,.6)*(R<265));h=h-.35*g;c=c*(1-.75*g)[...,None]
 if not w:return c,r,m,h,s
 q=soil(p);far=n(p.S('SurfaceImperfections008',k=.6,i=82));c=c*(1+.03*q.cloud+.055*far)[...,None]
 k=np.maximum(ga(R-265.2,4.5),ga(t,3.4)*(R<265))*sat(.45+.6*q.film);c=mix(c,.6*k,(36,31,25))
 k=np.exp(-np.maximum(R-107,0)/(13+5*np.clip(far,-1.5,2)))*sat(.8+.4*q.film);c=mix(c,.85*k,(24,20,16));r=r-.18*k # grease ring
 for a0,l,b in((.6,120,.7),(2.3,78,.55),(4.4,96,.6)): # wiped fingers out of the grease
  for j in range(3):a=a0+.085*j;u=x*np.cos(a)+y*np.sin(a);v=-x*np.sin(a)+y*np.cos(a)+.0009*(u-107)**2;k=ga(v,6.5)*step(u,107+l+14*j,107+.35*l)*(u>100)*b*sat(.55+.5*q.film);c=mix(c,.6*k,(32,27,22));r=r-.10*k
 e=np.full(p.shape,99.,'f')
 for j in range(6):a=np.radians(14+60*j);e=np.minimum(e,np.hypot(x-254*np.cos(a),y-254*np.sin(a)))
 k=ga(e-9.5,2.4)*sat(.45+.6*q.cloud);c=mix(c,.6*k,(122,117,108));m=m+.3*k
 g_=np.random.default_rng(12)
 for j in range(9): # slips of the screwdriver and ladder knocks
  a,b,l,th=g_.uniform(130,250),g_.uniform(0,6.28),g_.uniform(18,70),g_.uniform(0,3.14);u=(x-a*np.cos(b))*np.cos(th)+(y-a*np.sin(b))*np.sin(th);v=-(x-a*np.cos(b))*np.sin(th)+(y-a*np.sin(b))*np.cos(th)-.0015*u*u;k=ga(v,.45)*step(np.abs(u),l*.5,l*.3)*sat(.5+.6*q.cloud);c=mix(c,.7*k,(140,135,126));h=h-.06*k
 stain=step(np.abs(np.hypot(x-172,y+92)*(1+.05*far)-46),5,.6)*sat(.4+.5*q.cloud)+.35*step(np.hypot(x-172,y+92)*(1+.05*far),46,40);c=mix(c,.42*stain,(112,84,56));r=r+.06*stain # dried drip from the ceiling
 edge=.45*ga(R-270,3.)*sat(.6+.6*far);c,r,m,h=rub(p,q,c,r,m,h,edge);return dirt(p,q,c,r,m,h,s)
def plain(p,w):return coat(p,w)
def black(p,w):
 c,r,m,h,s=metal(p,w,(46,45,43),'Metal041A',5.,2.,.45,.05,.5,.6,.8)
 if w:q=soil(p);k=sat(p.crest*1.5)*sat(.6+.4*q.cloud);c=mix(c,.75*k,(158,155,147));k=sat(.4+.8*p.crease);c=mix(c,.4*k,(40,34,27))
 return c,sat(r),m,h,s
def plate(p,w):
 b=(176,176,171);c,r,m,h,s=metal(p,w,b,'Metal009',5.,1.6,.38,.05,.3,.0,.6);an=np.arctan2(p.y,p.x)+np.pi/2;u=an*291+31;v=p.z+128.7;k=40;W,H=62*k,int(25.4*k);im=Image.new('RGB',(W,H),b);d=ImageDraw.Draw(im);ink=(34,34,36)
 t=lambda s_,y,h_,f='arialbd.ttf':d.text((W/2,y*k),s_,font=FT(f,h_*1.39*k),fill=ink,anchor='mm')
 t('Blue2 Science-Technology',4.6,2.8);d.line((9*k,7.7*k,W-9*k,7.7*k),fill=ink,width=8);t('CEILING MOUNT',10.8,2.4);t('MAX 180 KG',16.2,4.1);t('FOR OPERATING LAMP TYPE H-12',21.7,2.2)
 f=np.hypot(p.x,p.y)>291.5;a=stamp(p,im,62.,25.4,u,v);lum=1.25*(1-a.mean(-1)/175.);k_=sat(lum)*f*(1. if not w else np.clip(1.02+.08*n(p.S('SurfaceImperfections008',k=5,i=3)),.86,1.));m=m*(1-k_);r=r*(1-k_)+.6*k_
 if w:
  q=soil(p);e=np.minimum(np.minimum(u,62-u),np.minimum(v,25.4-v));k=ga(np.maximum(e,0),1.5)*sat(.5+q.film);c=mix(c,.7*k,(54,46,36));r=r+.15*k;k=sat(p.S('Scratches003',k=7,i=3)*1.4)*sat(.4+.5*q.cloud);c=mix(c,.4*k,(210,208,200))
  k=sat(q.film*.5+.12);c=mix(c,.3*k,(96,84,66))
 c=mix(c,.97*k_,ink) # dirt lies beside the print, not over it
 return c,sat(r),m,h,s
run(globals())
