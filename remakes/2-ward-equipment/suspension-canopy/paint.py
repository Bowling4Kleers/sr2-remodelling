"""python -X utf8 paint.py [sheet names] [clean] [worn]. Ceiling cover: dark machine paint of the lamp column, dirt in the joints of the halves, ceiling paint on the rim, grime under the ring as on the original."""
from pathlib import Path
_s=(Path.cwd().parents[1]/'OperatingLamp/R1/paint.py').read_text(encoding='utf8');exec(compile(_s[:_s.rindex('run(globals())')],'lamp_paint.py','exec'))
J0=np.radians(17)
def joint(p):
 "Distance from the joint of the two halves, to one side and the other."
 t=-np.sin(J0)*p.x+np.cos(J0)*p.y;return t
_soil=soil
def soil(p):
 "No floor dirt up here."
 q=_soil(p);q.grime=sat(q.grime-.22*q.low*(.4+q.film));return q
def coat(p,w):
 a=n(p.S('PaintedMetal014','Roughness',5,61));c=full(p,(72,68,64))*(1+.014*a+.02*n(p.S('Metal041A','Color',4,62)))[...,None]
 return c,.52+.042*a+.052*n(p.S('SurfaceImperfections008',k=.6,i=84)),np.zeros(p.shape,'f'),.5+.006*a,.35*p.slope('PaintedMetal014',5,8.,64)+.8*p.slope('Plastic010',9,8.,65)
def rub(p,q,c,r,m,h,k,rusty=.18):
 "Paint rubbed through to dull steel."
 k=step(k+.30*spots(p,31,5.,.5)-.75,0,.35);s=mix(full(p,(140,136,128)),step(spots(p,33,3.,.4)+rusty-.5,0,.5),(108,74,50));c=c*(1-.85*k[...,None])+s*.85*k[...,None];return c,r-.10*k,m+.55*k,h-.07*k
def iron(p,w):
 c,r,m,h,s=coat(p,w);k0=p.key.split('/')[0];an=np.arctan2(p.y,p.x);R=np.hypot(p.x,p.y);z=-p.z;side=sat(1.4-2*np.abs(p.N[...,2]));up=sat(p.N[...,2]);dn=sat(-p.N[...,2])
 t=joint(p);drum=k0.startswith('lower')
 if not w:return c,r,m,h,s
 q=soil(p);far=n(p.S('SurfaceImperfections008',k=.6,i=81));c=c*(1+.03*q.cloud+.05*far)[...,None];edge=np.zeros(p.shape,'f')
 if drum:
  edge=(.75*ga(z-156,2.8)+.62*ga(z-164.6,2.2))*sat(.8+.5*far)+.42*step(z,154,157)*step(z,167,164)*sat(.6+.6*q.cloud)+.18*ga(z-151,4) # light worn slope
  band=np.exp(-np.maximum(z-34,0)/(15+5*np.clip(q.cloud,-1.5,2)))*sat(.75+.45*far+.3*q.film);c=mix(c,.80*band,(28,24,20));r=r+.10*band # grime under the ring
  k=runs(p,5,(an+np.pi)*291,-34,46,22,95)*sat(.45+.6*q.film);c=mix(c,.42*k,(36,31,25));r=r-.10*k
  for t,l,a_ in((-1.9,64,.8),(.42,48,.6),(-.72,38,.55)): # brown water lines from the ring's joint
   d=np.angle(np.exp(1j*(an-t)))*291+1.4*np.sin(z*.11+t*9);k=ga(d,1.6+.03*(z-34))*step(z,34+l,34+l*.45)*a_*sat(.6+.4*q.cloud);c=mix(c,k,(104,66,40));r=r+.08*k
  k=q.scr*sat(.35+.6*q.cloud);c=mix(c,.4*k,(132,127,118));h=h-.04*k
  k=ga(t,2.6)*sat(.55+q.film);c=mix(c,.62*k,(34,29,23)) # dirt drawn into the joint
 else:
  lip=lambda a,b:ga(z-a,b);out=sat((R-330)/2.5);edge=.52*out*1.1*lip(32.8,1.6)*sat(.7+.6*far)
  k=ga(z-19.2,1.7)*out*sat(.6+.5*q.film);c=mix(c,.75*k,(32,28,23)) # dirt under the edge of the seal
  e=np.full(p.shape,99.,'f')
  for a in [J0+8/314,J0+8/314+np.pi]+[np.radians(62+90*j) for j in range(4)]:e=np.minimum(e,np.hypot(p.x-314*np.cos(a),p.y-314*np.sin(a)))
  k=dn*step(z,30,33)*ga(np.maximum(e-5.2,0),4.5)*sat(.35+.5*q.cloud);c=mix(c,.7*k,(94,66,48));k=dn*np.exp(-np.maximum(R-296,0)/9)*sat(.6+.5*q.film);c=mix(c,.7*k,(30,26,21));k=ga(t,2.2)*sat(.55+q.film);c=mix(c,.6*k,(34,29,23))
 k=up*sat(.7+.4*q.lint+.3*q.cloud);c=mix(c,.7*k,(134,127,114));r=r+.25*k
 c,r,m,h=rub(p,q,c,r,m,h,edge+.42*p.crest);q.grime=q.grime*.9;return dirt(p,q,c,r,m,h,s)
def cover(p,w):
 "Flat underside in two halves: screw places, grease from the turning neck."
 c,r,m,h,s=coat(p,w);x,y=p.x,p.y;R=np.hypot(x,y);t=joint(p);g=ga(R-128,.8);h=h-.10*g;c=c*(1-.10*g)[...,None] # faint pressed ring round the hole, as on the maker's cover
 if not w:return c,r,m,h,s
 q=soil(p);far=n(p.S('SurfaceImperfections008',k=.6,i=82));c=c*(1+.03*q.cloud+.055*far)[...,None]
 k=np.maximum(.4*ga(R-128,2.5),ga(t,3.4))*sat(.45+.6*q.film);c=mix(c,.6*k,(36,31,25))
 k=np.exp(-np.maximum(R-107,0)/(13+5*np.clip(far,-1.5,2)))*sat(.8+.4*q.film);c=mix(c,.85*k,(24,20,16));r=r-.18*k # grease ring
 for a0,l,b in((.6,120,.7),(2.3,78,.55),(4.4,96,.6)): # wiped fingers out of the grease
  for j in range(3):a=a0+.085*j;u=x*np.cos(a)+y*np.sin(a);v=-x*np.sin(a)+y*np.cos(a)+.0009*(u-107)**2;k=ga(v,6.5)*step(u,107+l+14*j,107+.35*l)*(u>100)*b*sat(.55+.5*q.film);c=mix(c,.6*k,(32,27,22));r=r-.10*k
 e=np.full(p.shape,99.,'f')
 for s_ in(0,1):
  for r_ in(232.,132.):a=J0+np.pi*s_+(8 if s_ else -8)/r_;e=np.minimum(e,np.hypot(x-r_*np.cos(a),y-r_*np.sin(a)))
 k=ga(e-8.4,1.8)*sat(.45+.6*q.cloud);c=mix(c,.55*k,(122,117,108));m=m+.3*k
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
def bright(p,w):
 c,r,m,h,s=metal(p,w,(186,186,182),'Metal041A',5.,2.,.27,.03,.2,.35,.5)
 if w:q=soil(p);k=sat(.3+.8*p.crease+.3*q.film);c=mix(c,.45*k,(62,52,42));r=r+.12*k;m=m*(1-.3*k)
 return c,sat(r),sat(m),h,s
def seal(p,w):
 "Gray soft seal that takes up the unevenness of the ceiling, painted over along the ceiling line."
 a=n(p.S('Rubber004','Roughness',5,3));c=full(p,(116,115,112))*(1+.03*a)[...,None];h=(.5+.02*a).astype('f')
 if w:q=soil(p);c=mix(c,.55*sat(.35+.7*q.film),(74,68,60));k=step(3.2+1.3*q.cloud+.8*q.film+p.z,0,.7);c=mix(c,.85*k,(186,180,166));k=ga(p.z+17.6,1.2)*sat(.5+.5*q.film);c=mix(c,.6*k,(46,41,36))
 return c,np.full(p.shape,.7,'f')+.04*a,np.zeros(p.shape,'f'),h,p.slope('Rubber004',6,8.,4)
def ring_(p,w):return plastic(p,w,(58,57,55),.5,relief=9.)
run(globals())
