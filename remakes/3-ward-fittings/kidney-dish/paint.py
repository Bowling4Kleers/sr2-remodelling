"""Fired enamel on pressed steel: off-white body, dark grey-blue rim, age from use. All marks are placed in real millimetres, each with a cause."""
from painter import *
from math import pi
# the same outline as shape.py, so chips sit on the rim and at the foot of the wall
exec((D/'shape.py').read_text(encoding='utf8').split('# profile')[0].replace('def model','def _m'))
RIM=XY[:-1];T_=np.roll(RIM,-1,0)-np.roll(RIM,1,0);T_/=np.linalg.norm(T_,axis=1)[:,None];IN=np.stack([-T_[:,1],T_[:,0]],1)
def at(x,y,d=0.,z=36.):
 "Point d mm inward from the rim outline, beside (x, y), with the outline's direction there."
 i=int(np.argmin(np.hypot(RIM[:,0]-x,RIM[:,1]-y)));q=RIM[i]+IN[i]*d;return np.array((q[0],q[1],z)),np.array((T_[i,0],T_[i,1],0.))
# chips: place, half length along the rim, half width, seed. The big one on the outer curve is 7 x 3 mm.
CHIPS=[(*at(-45,70,.2,36.6),.9,.8),(*at(10,118,.4,36.4),1.4,.9),(*at(-62,8,.3,35.2),.8,.7),(*at(30,-20,.2,36.5),1.1,.8),(*at(-20,-108,.3,35.5),.9,.7),(*at(-60,-38,.5,35.8),4.2,2.3),(*at(40,95,.3,35.0),1.9,1.3),(*at(15,-112,1.2,36.6),1.3,1.0),(*at(60,-68,.4,34.6),1.1,.9),
 (*at(50,62,19.5,2.8),3.0,2.0),(*at(-55,-60,21.,5.0),1.7,1.3),(np.array((13.,-38.,3.4)),np.array((0.,1.,0.)),1.7,1.4)]
K=8.;X0,Y0=-70.,-125.;W_,H_=int(140*K),int(250*K)
def raster():
 "Instrument lines on the floor and a thin star of crazing near one end, drawn once in floor millimetres."
 g=np.random.default_rng(11);grey=np.zeros((H_,W_),'f');fine=np.zeros((H_,W_),'f');crack=np.zeros((H_,W_),'f')
 px=lambda q:(int((q[0]-X0)*K*16),int((q[1]-Y0)*K*16))
 def line(a,q,v,w=1):cv.polylines(a,[np.array([px(t) for t in q])],False,float(v),w,cv.LINE_AA,4)
 for i in range(520): # short scratches, mostly along the dish, more in the middle where things are set down
  c=np.array((g.normal(0,20),g.normal(0,52)));a=g.normal(pi/2,.5) if g.random()<.7 else g.uniform(0,pi);l=g.uniform(2,11);d=np.array((np.cos(a),np.sin(a)))*l/2;bend=np.array((-d[1],d[0]))*g.normal(0,.12);line(fine,[c-d,c+bend,c+d],g.uniform(.25,.9))
 for i in range(34): # grey metal marks left by instruments
  c=np.array((g.normal(2,17),g.normal(5,42)));a=g.normal(pi/2,.65);l=g.uniform(8,30);d=np.array((np.cos(a),np.sin(a)))*l/2;line(grey,[c-d,c+np.array((g.normal(0,.7),g.normal(0,.7))),c+d],g.uniform(.3,.85),int(g.integers(1,3)))
 c=np.array((-6.,-78.))
 for a in(.3,1.5,2.7,3.6,5.1):
  q=[c];h=a
  for i in range(int(g.integers(4,8))):h+=g.normal(0,.28);q.append(q[-1]+np.array((np.cos(h),np.sin(h)))*g.uniform(1.6,3.2))
  line(crack,q,.9)
 return cv.GaussianBlur(grey,(0,0),.6),fine,crack
GREY,FINE,CRACK=raster()
def look(a,p):return cv.remap(a,np.float32((p.x-X0)*K),np.float32((p.y-Y0)*K),cv.INTER_LINEAR,borderValue=0)
def enamel(p,w):
 big=n(p.S('SurfaceImperfections008','Opacity',1.3,3));mid=n(p.S('SurfaceImperfections016','Opacity',4.,5));fine=n(p.S('PaintedMetal014','Roughness',7,8))
 base=np.zeros((*p.shape,3),'f')+np.array((214,210,197),'f');c=base*(1+.014*big+.006*mid)[...,None];r=.2+.02*big+.012*fine;m=np.zeros(p.shape,'f');h=.5+.002*fine
 s=p.slope('PaintedMetal012',1.6,1.6,21)+p.slope('Plastic010',5.,.7,22) # the slow ripple of fired enamel and a little orange peel
 inner=p.N[...,2]>0
 # dark fired rim: the whole roll, down to where it meets the wall; its border wanders a little
 edge=step(p.z+.15*big+.1*mid,np.where(inner&(p.z<35),32.95,32.),np.where(inner&(p.z<35),33.3,32.4))
 blue=np.zeros_like(c)+np.array((22,25,33),'f');blue*=(1+.07*big+.05*mid)[...,None];thin_=step(p.z,33.2,31.6);blue=mix(blue,.25*thin_,(62,72,88))
 c=c*(1-edge[...,None])+blue*edge[...,None];r=r+.02*edge
 if not w:return c,r,m,h,s
 q=soil(p)
 floor=step(p.z,6.5,4.)*sat((p.N[...,2]-.55)*4);used=floor*step(p.z,2.3,2.8)
 # scratches and metal marks in the floor
 gr=look(GREY,p)*used;fn=look(FINE,p)*used;c=mix(c,.62*gr*(.6+.4*sat(.5+mid)),(98,98,96));r=r+.12*gr;m=m+.35*gr;h=h-.012*fn;c=mix(c,.34*fn,(122,116,104));r=r+.16*fn
 sc=sat(q.scr*1.4)*sat(.35+floor);r=r+.12*sc;h=h-.008*sc;c=mix(c,.08*sc,(130,124,110))
 # dulled where it slides and where a hand takes it
 rub=sat(G(p.x,p.y,24,2,14,34)*used*(.8+.3*big));foot=step(p.z,.7,.15)
 r=r+.13*rub+.05*sat(q.hand*1.5)*sat(.5-big);c=mix(c,.10*rub,(176,170,152));c=mix(c,foot*sat(.75+.3*mid),(138,134,124));r=r+.3*foot
 # pinholes in the wall
 pin=step(p.S('SurfaceImperfections014','Opacity',5.,31),.62,.8)*step(mid,.2,1.2)*(1-edge)*step(p.z,6,12);c=mix(c,.8*pin,(82,68,52));h=h-.04*pin
 # stain dried in the lowest part of the floor: a thin, ragged amber film, its darker edge broken in places
 w1=n(p.S('SurfaceImperfections008','Opacity',2.6,51));w2=n(p.S('SurfaceImperfections016','Opacity',7.,52));w3=n(p.S('PaintedMetal014','Roughness',2.,53))
 fx,fy=p.x+4+3.5*w1,p.y-8+5.*w3
 e=np.minimum(np.hypot(fx/17.,fy/29.),np.hypot((fx-6)/10.,(fy+33)/15.)*1.05)+.13*w1+.09*w2+.06*w3
 film=step(e,1.06,.9)*used*sat(.75+.3*w1);line=np.exp(-((e-.97)/.035)**2)*used*step(w3+.5*w2,-.6,.6)
 c=mix(c,film*(.16+.07*sat(.5+mid)),(158,118,62));c=mix(c,.42*line,(134,96,52));r=r+.12*film+.12*line;h=h+.008*line
 drop=step(n(p.S('SurfaceImperfections014','Opacity',3.,54)),1.6,2.4)*step(e,1.5,1.1)*(1-film)*used;c=mix(c,.25*drop,(146,108,60))
 low=sat(step(p.z,9,4)*step(p.z,2.6,3.6)*sat(p.crease*1.6+1.6*sat(.88-p.ao)+.25)*sat(.35+.5*big+.5*q.film))*sat((p.N[...,2]-.3)*5)*(1-floor*.6)
 c=mix(c,.2*low,(148,120,76));r=r+.1*low
 lip=np.exp(-((p.z-31.0)/.7)**2)*inner*sat(.3+.6*mid);c=mix(c,.2*lip,(150,128,90))
 # crazing: a thin star near one end
 cr=look(CRACK,p)*used;c=mix(c,.6*cr,(116,100,76));h=h-.02*cr
 # rim use: dulled spots where it knocks against other things, a few pale scratches; the breaks in it are the small chips below
 rag=n(p.S('SurfaceImperfections008','Opacity',9.,33))
 dull=edge*step(rag+.5*big,1.0,2.0)*sat(.4+p.N[...,2]+.4*step(np.abs(p.y),80,115));c=mix(c,.45*dull,(78,80,84));r=r+.2*dull;h=h-.006*dull
 ps=edge*sat(q.scr*1.3-.2)*(1-dull);c=mix(c,.2*ps,(110,118,132));r=r+.1*ps
 # chips: dark steel core, rusty edge, brown halo, the enamel's broken lip around it
 jag=n(p.S('SurfaceImperfections008','Opacity',14.,41));jag2=n(p.S('Metal053C','Rust',9.,42))
 for i,(o,t,a,b) in enumerate(CHIPS):
  dx,dy,dz=p.x-o[0],p.y-o[1],p.z-o[2];l=dx*t[0]+dy*t[1];rest=np.sqrt(np.maximum(dx*dx+dy*dy+dz*dz-l*l,0))
  near=(np.abs(l)<a+5)&(rest<b+5)
  if not near.any():continue
  d=np.hypot(l/a,rest/b)+.22*jag*(.6+.4*(i%2))+.1*jag2
  core=step(d,1.02,.88)*near;rustr=sat(step(d,1.0,.75)-step(d,.72,.45))*near;halo=sat(1-(d-1)*b/2.)*(1-core)*near*(d<3);lipw=np.exp(-((d-1.08)/.09)**2)*near
  c=mix(c,.42*sat(halo)*sat(.7+.4*mid),(150,100,52));c=mix(c,.55*lipw,(196,190,172))
  steel=np.zeros_like(c)+np.array((46,42,39),'f');steel*=(1+.14*jag)[...,None];steel=mix(steel,.85*rustr*sat(.7+.5*jag2),(120,68,34));steel=mix(steel,.6*step(d,.5,.2)*step(jag2,.1,1.),(126,80,44))
  c=c*(1-core[...,None])+steel*core[...,None];r=r*(1-core)+core*(.55+.12*rustr+.04*jag);m=m*(1-core)+core*np.clip(.7-.6*rustr,0,1);h=h-.13*core+.025*lipw
 # blue fired spot and three firing-pin dots on the underside (no lettering)
 under=step(p.z,2.3,1.8)*sat(-p.N[...,2]*3-1.5)
 mark=step(np.hypot((p.x+4)/4.,(p.y)/7.)+.03*mid,1.03,.95)*(1-.7*step(np.hypot((p.x+4)/2.4,(p.y)/5.),1.08,.92))*under;c=mix(c,.75*mark,(54,82,132))
 for x,y in((12,42),(-18,-4),(10,-48)):
  d=np.hypot(p.x-x,p.y-y)+.3*jag;dot=step(d,2.5,1.7)*under;c=mix(c,.6*dot,(110,104,94));r=r+.2*dot;h=h-.04*dot
 g_=.22*q.grime*(1-edge*.5)*(1-.65*under);c=mix(c,g_,(116,100,72));r=r+.1*g_
 k=step(p.z,2.3,1.8)*sat(-p.N[...,2]*3-1.5);c=c*(1+k*(.9/(.45+.55*sat(p.ao*1.25))-1))[...,None] # the underside is white enamel too: the painter's shade from the table it stands on is taken back out
 return c,r,m,h,s
if __name__=='__main__':run(globals())
