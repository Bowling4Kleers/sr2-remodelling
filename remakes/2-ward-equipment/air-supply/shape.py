"""Bench air source of the ward lab (SR2 compressorTatA02..A05). Millimetres, bottom of the box at z 0 less its feet, front toward -y (game mesh turned half round, z + 47).
Gauge upper left, red name upper right, knob lower right as in the unmirrored game mesh; folded cover, printed back, inlet and hose fitting from the photographed Hokanson AG101/E20 and ACI units."""
exec(compile((K/'steel_file.py').read_text(encoding='utf8'),'steel_file.py','exec'))
from contextlib import contextmanager
@contextmanager
def onto(m):
 global M0
 a,M0=M0,m;yield;M0=a
def _on(f):
 "Builders use the sheet that is current when they are called."
 import inspect
 i=list(inspect.signature(f).parameters).index('mat')
 def g(*a,**k):
  if len(a)<=i:k.setdefault('mat',M0)
  return f(*a,**k)
 return g
along=_on(along);sheet=_on(sheet)
BX,BZ=120.,94.;YF,YB=-92.,91.5;FT=3.6
CV='cover';FP='front';BP='back';ZN='nickel';BK='black'
F0=Fr((0,YF,47+FT),(1,0,0),(0,0,1));B0=Fr((0,YB,47+FT),(-1,0,0),(0,0,1))
def slots(cx,cy,w,h,rows,n):
 "Rows of upright slots with round ends: (loop, depth, floor)."
 o=[]
 for j in range(rows):
  hh=(h-(rows-1)*4)/rows;y=cy-h/2+hh/2+j*(hh+4)
  for i in range(n):x=cx-w/2+1.1+i*(w-2.2)/(n-1);o.append((rr(2.2,hh,1.09,2)[::-1]+[x,y],2.4,'dark'))
 return o
def face(name,fr,w,h,H=()):
 L=box(w,h)[:-1];Q=[]
 for i,(q,d,fl) in enumerate(H):
  q=np.asarray(q,float);a=q[:-1];loops(f'{name}_s{i}',CV,[(q,0),(q,-d)],fr,tol=.02,corners=False,dens=.6);poly(f'{name}_f{i}',fl,fr(a[:,0],a[:,1],-d),a,dens=.4);Q.append((fr(a[:,0],a[:,1],0),a))
 poly(name,CV,fr(L[:,0],L[:,1],0),L,Q)
def cover():
 n=2 if lod<1 else 1 if lod<2 else 0;R=3. if lod<2 else 0
 O=lambda d:rr(BX-2*d,BZ-2*d,max(R-d,.3) if R else 0,n)
 zc=47+FT;ym=(YF+YB)/2;L=YB-YF-1.
 with part('cover'):
  e=[(4.4,F0),(5.6,B0)]
  if lod<3:
   for nm,(dp,fr) in zip(('rimf','rimb'),e):loops(nm,CV,[(O(0),-.5),(O(.35),-.05),(O(.8),0),(O(1.2),-.4),(O(1.2),-dp)] if lod<1 else [(O(0),-.5),(O(.6),0),(O(1.2),-dp)] if lod<2 else [(O(0),-.5),(O(1.2),-dp)],fr,tol=.001,corners=False,least=((5,16),(3,8),(2,5))[lod],dens=1.2)
  # the punched vents (23 to 75 mm from the back edge) are painted with depth at every level
  face('right',Fr((BX/2,ym,zc),(0,1,0),(0,0,1)),L,BZ-2*R);face('left',Fr((-BX/2,ym,zc),(0,-1,0),(0,0,1)),L,BZ-2*R);face('top',Fr((0,ym,zc+BZ/2),(1,0,0),(0,1,0)),BX-2*R,L)
  face('bottom',Fr((0,ym,zc-BZ/2),(-1,0,0),(0,1,0)),BX-2*R,L)
  if R:
   for i,(sx,sz,a0) in enumerate(((1,1,0),(-1,1,pi/2),(-1,-1,pi),(1,-1,1.5*pi))):
    a=np.linspace(a0,a0+pi/2,n+1);sheet(f'bend{i}',CV,np.array([[(sx*(BX/2-R)+R*cos(t),y,zc+sz*(BZ/2-R)+R*sin(t)) for t in a] for y in(ym+L/2,ym-L/2)]),tol=.001)
 if 1:
  j=0
  for s in(1,-1):
   for y in(YF+7,YB-12):
    for z in(-38,38):screw(f'cover_screw{j}',Fr((s*BX/2,y,zc+z),(0,s,0),(0,0,1)).at(turn=j*37%90),3.1,2.,BK);j+=1
  for x in(-51,51):
   for y in(YF+7,YB-12):screw(f'cover_screw{j}',W.at(x,y,zc+BZ/2,j*29%90),3.1,2.,BK);j+=1
def plates():
 f=F0.at(0,0,-3 if lod<3 else -.5);b=B0.at(0,0,-5 if lod<3 else -.5)
 with part('front_plate'):
  L=box(117.4,91.4)
  if lod<2:plate('p',FP,L,1.6,f.at(0,0,-1.6),0,holes=[circle(3.6,22,-18,8)[::-1],circle(18,-28.2,15.2,16)[::-1]] if lod<1 else [],tol=.2,dens=1.25)
  else:L=L if lod<3 else box(BX,BZ);poly('p_top',FP,f(L[:-1,0],L[:-1,1],0),L[:-1],dens=1.25)
 with part('back_plate'):
  L=box(117.4,91.4)
  if lod<2:
   H=[inlet(27.4,20.4,3.4)[::-1]+[-29,-21]]+([circle(5.2,25.5,-29,10)[::-1]] if lod<1 else [])
   plate('p',BP,L,1.6,b.at(0,0,-1.6),0,holes=H,tol=.2,dens=1.25)
  else:L=L if lod<3 else box(BX,BZ);h=(inlet(27.4,20.4,3.4)[::-1]+[-29,-21])[:-1];poly('p_top',BP,b(L[:-1,0],L[:-1,1],0),L[:-1],[(b(h[:,0],h[:,1],0),h)] if lod<3 else (),dens=1.25)
 if 1:
  for i,(x,y) in enumerate(((-51,-38),(51,-38),(51,38),(-51,38))):screw(f'face_screw{i}',f.at(x,y,0,i*31+9),3.1,1.9,BK);screw(f'back_screw{i}',b.at(x,y,0,i*47+20),3.1,1.9,BK)
def inlet(w,h,c):
 "C14 outline: two cut corners at the top."
 L=np.array([(-w/2,-h/2),(w/2,-h/2),(w/2,h/2-c*1.6),(w/2-c*1.6,h/2),(-w/2+c*1.6,h/2),(-w/2,h/2-c*1.6)]);return np.vstack([L,L[:1]])
def gauge():
 g=F0.at(-28.2,15.2,-3 if lod<3 else -1.8)
 with part('gauge_ring'):turn('r',BK,[(17.4,1.),(17.4,3.4),(18.,4.2),(19.,4.4),(20.2,3.8),(20.6,2.8),(20.6,-.2),(16,-.2),(16,1.)] if lod<1 else [(17.2,1.),(18.4,4.3),(20.6,3.),(20.6,-.2),(16,-.2)] if lod<2 else [(17,2.),(18.4,4),(20.6,-.2)],g,28,tol=(.3,.7,1,1)[lod],least=(32,16,10,8)[lod],shape=(lambda t,r_:1.) if 0 else None,dens=1.4)
 with part('gauge_face',face=F0.z):q=circle(17.6,0,0,(32,16,10,8)[lod])[:-1];poly('g','dial',g(q[:,0],q[:,1],1. if lod<2 else 2.2),q,dens=2.2)
 if 1:
  a=np.radians(222);d=np.array([cos(a),sin(a)]);t=np.array([-d[1],d[0]]);P=np.array([d*13.6+t*.25,-d*5+t*1.,-d*5-t*1.,d*13.6-t*.25]);z=1.9 if lod<2 else 2.8
  P=P if np.cross(P[1]-P[0],P[2]-P[1])>0 else P[::-1]
  with part('needle',3,face=F0.z):poly('n_top',BK,g(P[:,0],P[:,1],z+.4),P,dens=1.4)
  if lod<3:
   with part('needle_hub',2,face=F0.z):q=circle(1.9,0,0,(10,6,4)[lod])[:-1];poly('h',"brass",g(q[:,0],q[:,1],z+.8),q,dens=1.4)
  with onto('Clear'):
   with part('lens',2,face=F0.z):
    if lod<3:turn('l','glass',[(17.5,3.),(10,3.75),(0,4.)] if lod<1 else [(17.5,3.+(lod>1)*.6),(0,4.+(lod>1)*.6)],g,32,tol=.5,least=(16,10,8)[lod])
def knob():
 "Round instrument knob, 29 mm: smooth skirt, 20 grip ribs, domed face with a raised pointer. The six flat sides in the game were a saving; real knobs of these units are round and black."
 k=F0.at(22,-18.2,-3);R=14.6
 with part('knob'):
  if lod<3:turn('skirt',GR,[(R-.2,-.1),(R,2.9),(12.8,3.4)],k,24,tol=(.8,1.4,1.2)[lod],dens=1.4)
  a=np.radians(-90)+np.arange(20)*2*pi/20;d=2*pi/20;q=np.array([(r*cos(t),r*sin(t)) for v in a for t,r in((v,13.),(v+.3*d,14.),(v+.7*d,14.))]);q=np.vstack([q,q[:1]]);o=q/np.hypot(*q.T)[:,None]*12.6
  c=loops('ribs',GR,[(q,3.2),(q,11.3),(o,12.2)],k,tol=(.01,1.9,1.1,.75)[lod],corners=False,least=((3,3,2,2)[lod],61 if lod<1 else 5),dens=1.6);o=o[c[:-1]];poly('t',GR,k(o[:,0],o[:,1],12.2),o,dens=1.8)
 r=k.at(0,0,0,14)
 if lod>2:
  with part('pointer',3,face=F0.z):q=box(11.3,3)[:-1]+[-6.7,0];poly('p_top',GR,r(q[:,0],q[:,1],12.6),q,dens=1.8)
 else:
  with part('pointer',2):plate('p',GR,rounded([(-12.3,-1.5),(-1.,-1.5),(-1.,1.5),(-12.4,1.5)],[.7]*4,1 if lod<1 else 0),1.7+.4,r.at(0,0,11.8),.4 if lod<1 else 0,dens=1.8)
 if lod<3:
  f=Fr(k(0,-13.6,7.),k.x,k.z*-1.) # set screw between two ribs, underneath
  if f.z@np.array([0,0,-1.])<0:f=Fr(f.o,-k.x,-k.z)
  with part('set_screw',0):turn('s',BK,[(1.5,-.8),(1.5,.12),(0,.12)],f,8,tol=2 if lod<1 else .3,least=(6,4,3)[lod])
GR='grey'
def rear():
 b=B0.at(0,0,-5)
 p=b.at(-29,-21,0);i=inlet(24.2,16.6,2.9);fl=(rr(32,34.4,1.4,1) if lod<1 else box(32,34.4))+[0,4.4];a=fl[:-1];c=i[::-1][:-1] # mains inlet: real C14 shroud with three blades; the farthest level paints the well
 with part('inlet',3,orient=False):
  loops('rim',BK,[(fl,0),(fl,1.6)],p,tol=.05,corners=False);poly('front',BK,p(a[:,0],a[:,1],1.6),a,[(p(c[:,0],c[:,1],1.6),c)] if lod<3 else (),dens=1.3)
  if lod<3:loops('well',BK,[(i,1.6),(i,-13)],p,tol=.01,corners=False);c=i[:-1];poly('floor',BK,p(c[:,0],c[:,1],-13),c)
 with part('fuse_drawer',3,face=B0.z):q=box(23,6.6)+[0,14.7];plate('d',BK,q,.9,p.at(0,0,1.6),0,dens=1.4) if lod<3 else poly('d_top',BK,p(q[:-1,0],q[:-1,1],2.4),q[:-1],dens=1.4) # pulls out with the fuse in it, as on the photographed unit
 if lod<3:
  for j,(x,y) in enumerate(((-7,-2),(7,-2),(0,2.2))):
   with part(f'blade{j}',2):plate('b',ZN,box(2,4),11.5,p.at(x,y,-13),0,dens=1.2)
 # hose fitting low at the side, barbed tail
 q=b.at(25.5,-29,0)
 if lod<3:
  with part('washer',2):turn('w',ZN,[(10.6,-.3),(10.6,1.2),(5,1.2)],q,16,tol=1.)
 with part('port_hex',3):h=circle(14/2/cos(pi/6),0,0,6);loops('h',ZN,[(h,1.2),(h,8.2),(h*.9,9.4)] if lod<1 else [(h,1.2 if lod<3 else 0),(h,9.4)],q,tol=.05,corners=False,least=(2,7),dens=1.5);a=h[:-1]*(.9 if lod<1 else 1);poly('t',ZN,q(a[:,0],a[:,1],9.4),a)
def hose():
 from math import tau
 z0=4.05;cx,cy=-222.,18.;P0=[(-25.5,YB+5,18.+FT),(-25.5,YB+14,18.+FT),(-25.5,YB+23,17.9+FT),(-28.5,YB+38,16.6),(-41,YB+52,12.),(-66,YB+57,6.4),(-100,YB+46,z0),(-150,YB+20,z0)] # straight out of the ferrule before it may bend
 n=26;S=[]
 for t in np.linspace(0,1,n):a=np.radians(62+t*690);r=84-22*t;S.append((cx+r*cos(a)*1.04,cy+r*sin(a),z0+.25*sin(9*t)**2))
 E=[(cx+q*cos(np.radians(752+j)),cy+q*sin(np.radians(752+j)),4.2+.6*i) for i,(q,j) in enumerate(((56,22),(45,46),(30,72)))]
 C=np.array(P0+S+E,float);m=3;Q=[]
 V_=np.vstack([2*C[0]-C[1],C,2*C[-1]-C[-2]])
 for i in range(1,len(V_)-2):
  a,b,c,dd=V_[i-1:i+3]
  for t in np.arange(m)/m:Q.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-dd)*t*t+(3*b-a-3*c+dd)*t**3))
 Q.append(C[-1]);Q=np.array(Q);Q[:,2]=np.maximum(Q[:,2],4.0)
 with part('hose'):along('h','hose',circle((4,4,4,4.6)[lod],0,0,(10,6,5,4)[lod]),Q,(0,0,1),tol=(1.25,1.2,.95,.45)[lod],least=(20,(11,7,6,5)[lod]),dens=.8)
 if 1:
  a,b=Q[-2],Q[-1];d=unit(b-a);f=Fr(b-d*2,unit(np.cross((0,0,1),d)),(0,0,1))
  if f.z@d<0:f=Fr(f.o,-f.x,(0,0,1))
  with part('coupling',3):turn('c',ZN,[(4,-6),(5.4,-5),(5.4,6),(6.6,7),(6.6,9),(5.6,10),(5.6,16),(6.6,17),(6.6,24),(5.8,25),(3.2,25),(3.2,19),(0,19)],f,12,tol=(1.,2.6,1.3,1.)[lod],dens=1.3)
  g=Fr((-25.5,YB-5,18.+FT),(-1,0,0),(0,0,1))
  with part('clip',3):turn('w',ZN,[(4.6,9.2),(5.5,9.7),(5.5,12.2),(5.,12.8),(5.,16.6),(5.5,17.2),(5.5,20.2),(5.,20.9),(3.85,20.9)],g,12,tol=1.,dens=1.4) # crimped ferrule: the hose sits 11 mm deep in it and its lip closes on the rubber
def feet():
 if lod>2:return
 for i,(x,y) in enumerate(((-49,-80),(49,-80),(49,80))):
  with part(f'foot{i}',2):turn('f','rubber',[(0,0),(5.4,0),(6.,.8),(5.6,FT+.2)] if lod<1 else [(0,0),(6,0),(6,FT)],W.at(x,y,0),12,tol=1.)
def model():cover();plates();gauge();knob();rear();hose();feet()
